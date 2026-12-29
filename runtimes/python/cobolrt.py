"""Runtime of Python programs translated from COBOL. GnuCOBOL 3.1.2 is the reference of their behaviour.

TRUSTED, except the calculations proved in lean/Library: modelled by Cobol/Runtime.lean, tested against GnuCOBOL (tests/).
Programs only use native Python for control flow, `+ - *`, comparisons and and/or/not;
everything about COBOL storage (PICTURE, groups, REDEFINES, files) lives here.
"""

import bisect
import calendar
import datetime
import decimal
import functools
import importlib
import math
import operator
import os
import re
import struct
import sys
import time
from decimal import Decimal

TYPE_CHECKING = False  # as in typing, whose import would slow every start
if TYPE_CHECKING:
    from typing import Any

decimal.setcontext(decimal.Context(prec=decimal.MAX_PREC, Emax=decimal.MAX_EMAX, Emin=decimal.MIN_EMIN))
sys.setrecursionlimit(20000)
sys.set_int_max_str_digits(0)  # intermediate results have no limit


class CobolError(Exception):
    """Behaviour outside the model (invalid digits, subscript out of range...): stop, never guess."""


class SizeError(ArithmeticError):
    """ON SIZE ERROR: division by zero, or a value that does not fit its PICTURE."""


class StopRun(BaseException):
    pass


class GoBack(BaseException):
    pass


class GoTo(BaseException):
    def __init__(self, target):
        self.target = target


# -- literals ------------------------------------------------------------------------------------
class ALL:
    """Figurative constant: a pattern repeated to the size of the receiving field."""

    def __init__(self, s):
        self.s = s


SPACES, ZEROS, HIGH_VALUES, LOW_VALUES, QUOTES = ALL(" "), ALL("0"), ALL("\xff"), ALL("\0"), ALL('"')
EBCDIC_HIGH_VALUES = ALL("\x9f")  # the character of the EBCDIC byte FF


# -- pictures --------------------------------------------------------------------------------------
class Num:
    """`usage`: disp, lead, sepT, sepL (sign separate), comp3, comp, comp5, compx, index. With a `z` in front, the
    same formats of IBM Enterprise COBOL: EBCDIC sign zones, big-endian binary of 2, 4 or 8 bytes."""

    def __init__(self, digits, scale=0, signed=False, usage="disp"):
        self.digits, self.scale, self.signed, self.usage = digits, scale, signed, usage
        self.size = (
            digits
            if usage in ("disp", "lead", "zdisp", "zlead")
            else digits + 1
            if usage in ("sepT", "sepL")
            else digits // 2 + 1
            if usage in ("comp3", "zcomp3")
            else (2 if digits <= 4 else 4 if digits <= 9 else 8)
            if usage in ("zcomp", "zcomp5")
            else 1
            if digits <= 2
            else 2
            if digits <= 4
            else 4
            if digits <= 9
            else 8
        )


class Text:
    def __init__(self, size, right=False):
        self.size, self.right = size, right


class Edited:
    """`comma`: DECIMAL-POINT IS COMMA."""

    def __init__(self, pic, blank_when_zero=False, comma=False):
        self.pic, self.bwz, self.comma = pic, blank_when_zero, comma
        self.size = len(pic) - pic.count("V")


class Float:
    """COMP-2 (`long`) or COMP-1 of GnuCOBOL: binary64 or binary32, low byte first."""

    def __init__(self, long):
        self.long, self.size = long, 8 if long else 4


class Item:
    def __init__(self, name, kind=None, children=(), occurs=0, redefines=None, value=None):
        self.name, self.kind, self.children = name, kind, children
        self.occurs, self.redefines, self.value = occurs, redefines, value


class File:
    def __init__(
        self,
        name,
        assign,
        record,
        org="line",
        access="sequential",
        key=None,
        alt=(),
        varying=0,
        depending=None,
        status=None,
        assign_to=None,
        optional=False,
        declared=False,
    ):
        self.name, self.assign, self.assign_to, self.record = name, assign, assign_to, record
        self.org, self.access, self.key, self.alt = org, access, key, alt
        self.varying, self.depending = varying, depending  # smallest record size (0: fixed size)
        self.status, self.optional = status, optional
        self.declared, self.opened = declared, ""  # a USE procedure handles the errors; mode of the last OPEN
        self.handle, self.path, self.mode, self.eof, self.code, self.recs = None, None, None, False, "00", None
        self.bof = self.done = self.absent = self.newline = self.lost = False


# -- storage ---------------------------------------------------------------------------------------
class _Info:
    __slots__ = ("name", "off", "size", "kind", "dims", "children", "redefines", "top", "end", "spans", "ways")


class Loc:
    """The address of a field, for statements that write into it."""

    __slots__ = ("info", "off")

    def __init__(self, info, off):
        self.info, self.off = info, off


class _View:
    """ws.text, ws.show, ws.digits, ws.ref (reads); ws.raw, ws.rounded, ws.checked... (writes)."""

    __slots__ = ()


class _Table:
    __slots__ = ("info", "load", "store", "slow")

    def __init__(self, info, load, store, slow):
        """`slow`: what `load` does, for the numbers that it does not read."""
        self.info, self.load, self.store, self.slow = info, load, store, slow

    def _off(self, ix):
        ix = ix if isinstance(ix, tuple) else (ix,)
        dims = self.info.dims
        if len(ix) != len(dims):
            raise CobolError("number of subscripts")
        off = self.info.off
        for i, (n, stride) in zip(ix, dims, strict=False):
            if type(i) is not int or not 1 <= i <= n:
                raise CobolError("subscript out of range")
            off += (i - 1) * stride
        return off

    def __getitem__(self, ix):
        off = self._off(ix)
        try:
            return self.load(off)
        except CobolError:
            return self.slow(off)

    def __setitem__(self, ix, v):
        self.store(self, v, self._off(ix))

    def __set__(self, _, v):
        """The table is an attribute of the class of the fields, which this makes read-only."""
        raise CobolError("table without subscript")


def _row(st, info, mode):
    """A table with one subscript, at a fixed address. Its class is made for it, so that an access is one call."""
    load, store = st._access(info, mode)
    ((count, stride),) = info.dims
    base = info.off - stride

    def __getitem__(self, i):
        off = base + i * stride if type(i) is int and 0 < i <= count else self._off(i)
        try:
            return load(off)
        except CobolError:
            return self.slow(off)

    if mode == "text":
        mem, size = st._mem, info.size

        def __getitem__(self, i):
            off = base + i * stride if type(i) is int and 0 < i <= count else self._off(i)
            return mem[off : off + size].decode("iso-8859-1")

    def __setitem__(self, i, v):
        store(self, v, base + i * stride if type(i) is int and 0 < i <= count else self._off(i))

    return type("_Row", (_Table,), {"__slots__": (), "__getitem__": __getitem__, "__setitem__": __setitem__})(info, load, store, st._slow(info, mode))


_MODES = ("text", "show", "zoned", "digits", "filled", "calculated", "ref", "raw", "rounded", "checked", "checked_rounded")
_WRITES = ("value", "rounded", "checked", "checked_rounded")


class Storage:
    """WORKING-STORAGE: one block of bytes; attributes read and write fields through their PICTURE.

    `_load` and `_store` say what an access does. `_access` gives functions that do the same faster, because they
    remember the last number of each field; the attributes of `_fields` classes use them."""

    __slots__ = ("_comma", "_ibm", "_items", "_mem", "_tops", "_linked", "_files", "_last")

    def __init__(self, items, linkage=(), files=(), comma=False, ibm=False):
        """`ibm`: EBCDIC order and files, no initial value for the fields without VALUE."""
        s = object.__setattr__
        s(self, "_comma", comma)
        s(self, "_ibm", ibm)
        s(self, "_items", {})
        s(self, "_mem", bytearray())
        off = 0
        tops = {}
        for it in items:
            if it.redefines:
                self._lay(it, tops[it.redefines], ())
            else:
                tops[it.name] = off
                size = self._lay(it, off, ())
                off += size
        s(self, "_mem", bytearray(off))
        s(self, "_tops", {it.name: it for it in items})
        s(self, "_last", {})
        records = {f.record for f in files}  # records of files are not initialised
        for it in items:
            if not it.redefines and it.name not in records:
                info = self._items[it.name]
                self._init(it, info.off, True)  # GnuCOBOL: only the first occurrence at level 01
        s(self, "_linked", {})
        for it in linkage:
            before = set(self._items)
            self._lay(it, 0, ())
            mine = [self._items[n] for n in self._items if n not in before]
            self._linked[it.name] = mine, [i.off for i in mine], mine[0].size * max(1, it.occurs)
            for i in mine:
                i.top, i.end = it.name, None  # no address yet
        for it in items:
            t = self._items[it.name]
            self._mark(it, it.name, t.off + t.size * max(1, it.occurs))
        s(self, "_files", {f.name: f for f in files})
        self.__class__ = self._fields(Storage, "value")

    def _fields(self, base, mode):
        """A class whose attributes are the fields, read and written with `mode`."""
        return type(
            base.__name__,
            (base,),
            {"__slots__": (), "__setattr__": object.__setattr__, **{name: self._field(info, mode) for name, info in self._items.items()}},
        )

    def _field(self, info, mode):
        if info.dims:

            def read(view):
                fixed = len(info.dims) == 1 and info.top not in self._linked
                table = _row(self, info, mode) if fixed else _Table(info, *self._access(info, mode), self._slow(info, mode))
                setattr(type(view), info.name, table)  # the class is for this view alone: the next access finds the table at once
                return table

            def write(_, v):
                raise CobolError("table without subscript")

            return property(read, write)
        load, store = self._access(info, mode)
        if info.end is None or info.top in self._linked:  # LINKAGE: the address changes
            return property(lambda _: self._load(info, info.off, mode), lambda _, v: store(None, v, info.off))
        mem, off, end = self._mem, info.off, info.off + info.size
        if mode == "text":
            return property(lambda _: mem[off:end].decode("iso-8859-1"), store)  # the same as latin-1, but Python finds this name faster

        if mode == "ref":
            here = Loc(info, off)
            return property(lambda _: here, store)

        def get(_):
            try:
                return load(off)
            except CobolError:
                return self._load(info, off, mode)

        return property(get, store)

    def _slow(self, info, mode):
        return lambda off: self._load(info, off, mode)

    def _access(self, info, mode):
        """The functions load(off) and store(_, v, off): a property calls the second one itself, `off` is then the field's."""
        k, mem, size, home = info.kind, self._mem, info.size, info.off
        last = self._last.setdefault(info.name, [b"", None])

        def load(off):
            return self._load(info, off, mode)

        def store(_, v, off=home):
            self._store(info, off, mode, v)

        if mode == "text":

            def load(off):
                return mem[off : off + size].decode("iso-8859-1")

        elif mode == "ref":

            def load(off):
                return Loc(info, off)

        elif mode in ("value", "filled", "calculated") and isinstance(k, Num):
            load = _reader(k, mem, last) or load
        elif mode == "digits" and isinstance(k, Num) and k.usage == "disp":

            def load(off):
                b = mem[off : off + size]
                return b.decode() if b.isdigit() else self._load(info, off, mode)

        if mode in _WRITES and isinstance(k, Num):
            store = _writer(k, mem, last, mode, store, home) or store
        elif mode == "value" and isinstance(k, Edited):
            store = _edited_writer(k, mem, self._ibm, store, home)
        elif mode == "raw" or mode == "value" and isinstance(k, Text) and not k.right:
            store = _text_writer(mem, size, home)

        return self._addressed(info, load, store) if info.top in self._linked else (load, store)

    def _addressed(self, info, load, store):
        """The same functions for a LINKAGE item, which may have no address."""

        def check():
            if info.end is None:
                raise CobolError("LINKAGE item without address")

        return lambda off: check() or load(off), lambda _, v, off: check() or store(None, v, off)

    def _lay(self, it, off, dims):
        """Registers an item (and its children); returns the bytes it occupies."""
        info = _Info()
        self._items[it.name] = info
        info.name, info.off, info.kind, info.children = it.name, off, it.kind, it.children
        info.redefines = it.redefines
        info.spans = None  # what INITIALIZE writes, once it is known
        info.ways = None  # the functions of `_access` for its value, once a statement has needed them
        if it.kind is not None:
            info.size = it.kind.size
        else:
            info.size = sum(self._size(c) for c in it.children if not c.redefines)
        info.dims = dims + ((it.occurs, info.size),) if it.occurs else dims
        o, at = off, {}
        for c in it.children:
            if c.redefines:
                at[c.name] = at[c.redefines]
                self._lay(c, at[c.redefines], info.dims)
            else:
                at[c.name] = o
                o += self._lay(c, o, info.dims)
        return info.size * max(1, it.occurs)

    def _mark(self, it, top, end):
        i = self._items[it.name]
        i.top, i.end = top, end
        for c in it.children:
            self._mark(c, top, end)

    def _bind(self, name, loc):
        """Gives the LINKAGE item `name` the address of an argument."""
        infos, offs, size = self._linked[name]
        end = loc.info.end
        if end is None:
            raise CobolError("LINKAGE item without address")
        if loc.off + size > end:
            raise CobolError("LINKAGE item larger than the argument")
        for i, o in zip(infos, offs, strict=False):
            i.off, i.end = loc.off + o, end

    def _size(self, it):
        s = it.kind.size if it.kind is not None else sum(self._size(c) for c in it.children if not c.redefines)
        return s * max(1, it.occurs)

    def _init(self, it, off, values):
        """VALUE clauses (values=True) or INITIALIZE (values=False)."""
        size = self._items[it.name].size
        if values and it.value is not None:
            if isinstance(it.kind, (Num, Text, Float)) or isinstance(it.value, (int, Decimal)):
                self._put(it.kind, off, it.value, "value")
            else:
                self._mem[off : off + size] = _fit(it.value, size)
        elif values and self._ibm and it.kind is not None:
            pass
        elif isinstance(it.kind, Num):
            if values or it.name[:7] != "filler_":
                self._put(it.kind, off, 0, "value")
        elif it.kind is None:
            o = off
            for c in it.children:
                if c.redefines:
                    continue
                n = self._items[c.name].size
                for _ in range(max(1, c.occurs)):
                    self._init(c, o, values)
                    o += n
        elif values or it.name[:7] != "filler_":
            if isinstance(it.kind, (Edited, Float)):
                self._put(it.kind, off, 0, "value")
            else:
                self._mem[off : off + size] = b" " * size

    # reads
    def _load(self, info, off, mode):
        if info.end is None:
            raise CobolError("LINKAGE item without address")
        if mode == "ref":
            return Loc(info, off)
        k = info.kind
        if mode == "text":
            return self._mem[off : off + info.size].decode("latin-1")
        if isinstance(k, Float):
            n, s = _float_read(k, self._mem[off : off + k.size])
            if mode not in ("value", "show"):
                raise CobolError("floating-point number as text")
            return _dec(n, s) if mode == "value" else _float_shown(k, n, s)
        if not self._ibm and isinstance(k, Num) and k.usage == "disp" and (mode == "show" or mode == "digits" and not k.signed):
            b = self._mem[off : off + k.size]
            if 32 in b and b.replace(b" ", b"0").isdigit():  # spaces, copied as they are before the point
                t = b.decode()
                if k.scale and mode == "show":
                    t = t[: k.digits - k.scale] + t[k.digits - k.scale :].replace(" ", "0")
                return t if mode == "digits" else _swap(_dress(k, t, False)) if self._comma else _dress(k, t, False)
        if not self._ibm and mode != "zoned" and (found := self._unusual(k, self._mem[off : off + k.size], mode)) is not None:
            return found
        if mode in ("filled", "calculated"):
            mode = "value"
        v = _get_num(k, self._mem[off : off + k.size])
        if mode == "value":
            return Decimal(v).scaleb(-k.scale) if k.scale else v
        if mode == "digits":
            if k.usage in ("comp5", "index", "zcomp5"):
                raise CobolError("COMP-5 as text")
            if k.usage in ("comp", "compx") and abs(v) >= 10**k.digits:
                raise CobolError("binary field over its PICTURE")
            return str(abs(v)).rjust(k.digits, "0")
        if mode == "zoned":
            return _zoned(k, v, self._mem[off : off + k.size])
        if mode == "show":
            return _swap(_show(k, v)) if self._comma else _show(k, v)
        raise CobolError("mode " + mode)

    def _unusual(self, k, b, mode):
        """What is read of a DISPLAY number with other bytes than digits, or of a COMP-3 field without a sign; else None."""
        if _can_be_raw(k) and _is_raw(k, b):
            return self._raw(k, b, mode)
        b = _unsigned_packed(k, b)
        if not b or mode == "digits":  # a comparison with SPACES looks at the bytes, and a MOVE to a text at the digits
            return None
        if mode == "show":
            return _swap(_show(k, int(b))) if self._comma else _show(k, int(b))
        return Raw(k.scale, b, k.signed) if mode == "value" else _dec(int(b), k.scale)

    def _raw(self, k, b, mode):
        """A DISPLAY number with other bytes than digits."""
        if mode == "digits":
            return b.decode("latin-1")
        if mode == "show":
            if self._comma and (b"." in b or b"," in b):
                raise CobolError("point or comma in a number")
            return _swap(_raw_shown(k, b)) if self._comma else _raw_shown(k, b)
        if mode == "value":
            return Raw(k.scale, b, k.signed)
        return _dec((_raw_calculated if mode == "calculated" else _raw_sum if k.signed else _raw_filled)(b), k.scale)

    def _raw_text(self, k, v):
        if k.comma and (b"." in v.b or b"," in v.b):
            raise CobolError("point or comma in a number")
        t = _raw_edited(_swap(k.pic) if k.comma else k.pic, k.bwz, v)
        return (_swap(t) if k.comma else t).encode("latin-1")

    # writes
    def _store(self, info, off, mode, v):
        if info.end is None:
            raise CobolError("LINKAGE item without address")
        if mode == "raw":
            self._mem[off : off + info.size] = _fit(v, info.size)
        else:
            self._put(info.kind, off, v, mode)

    def _put(self, k, off, v, mode):
        if isinstance(k, Text):
            self._mem[off : off + k.size] = _fit(v, k.size, k.right)
            return
        if type(v) is Raw and v.b.isdigit():
            if isinstance(k, Num) and (k.usage, k.digits, k.scale, k.signed) == ("comp3", len(v.b), v.scale, v.signed):
                raise CobolError("packed data without a sign")  # MOVE copies the bytes, and COMPUTE writes a sign
            v = _settled(v)
        if type(v) is Raw and isinstance(k, (Num, Edited)):
            if mode not in ("value", "move"):
                raise CobolError("invalid digits")
            self._mem[off : off + k.size] = _raw_moved(k, v) if isinstance(k, Num) else self._raw_text(k, v)
            return
        n, s = _num(v)
        if isinstance(k, Float):
            self._mem[off : off + k.size] = _float_bytes(k, *(_float_rounded(k, n, s) if mode in ("rounded", "checked_rounded") else (n, s)))
            return
        if isinstance(k, Edited):
            if mode in ("rounded", "checked_rounded"):
                below = n < 0
                n, s = _round(n, s, (_scale_ibm if self._ibm else _edit_scale)(_swap(k.pic) if k.comma else k.pic))
                if self._ibm and below and n == 0 and any(c in k.pic for c in "+-CD"):
                    raise CobolError("negative number edited as zero")
            t = _edited(k.pic, k.bwz, k.comma, self._ibm)(n, s)
            self._mem[off : off + k.size] = t.encode("latin-1")
            return
        self._mem[off : off + k.size] = _put_num(k, _kept(k, n, s, mode))


def _view(mode):
    def view(st):
        v = st._fields(_View, mode)()
        setattr(type(st), mode, v)  # the class of `st` is its own: the next access finds the view at once
        return v

    return property(view)


for _m in _MODES:
    setattr(Storage, _m, _view(_m))


def _swap(s):
    return s.translate({44: 46, 46: 44})


def _pointed(s):
    """The text as the numeric conversions see it: with DECIMAL-POINT IS COMMA, `.` and `,` swap roles."""
    s = _text(s)
    return _swap(s) if W.ws._comma else s


def _tdiv(a, b):
    if a >= 0 and b > 0:
        return a // b
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q


def _num(v):
    """int / Decimal -> (coefficient, scale)."""
    if type(v) is int:
        return v, 0
    if isinstance(v, Decimal):
        whole, point, decimals = str(v).partition(".")
        if point and decimals.isdigit():
            return int(whole + decimals), len(decimals)
        e = v.as_tuple()[2]  # no decimals, or an exponent
        return (int(v), 0) if e > 0 else (int(v.scaleb(-e)), -e)
    raise CobolError("number without digits" if type(v) is Raw else "number expected")


def _dec(n, s):
    return Decimal(n).scaleb(-s) if s else n


def _text(v):
    if isinstance(v, str):
        return v
    if isinstance(v, ALL):
        return v.s
    raise CobolError("text expected")


def _fit(v, size, right=False):
    if type(v) is str and not right:
        return v[:size].ljust(size).encode("latin-1")
    if isinstance(v, ALL):
        return (v.s * (size // len(v.s) + 1))[:size].encode("latin-1")
    if not isinstance(v, str):
        raise CobolError("text expected")
    return v.rjust(size)[len(v.rjust(size)) - size :].encode("latin-1")


def _chop(n, d):
    """n / d without its fraction, toward zero."""
    q = abs(n) // abs(d)
    return q if (n < 0) == (d < 0) else -q


def _tidy(n, s):
    """The same number at its smallest scale."""
    while s > 0 and n % 10 == 0:
        n //= 10
        s -= 1
    return n, s


def _near(n, d):
    """n / d to the nearest whole number, ties up; n and d positive."""
    return (2 * n + d) // (2 * d)


def _round(n, s, t):
    """ROUNDED (nearest, ties away from zero): n / 10**s at t decimals."""
    if s <= t:
        return n, s
    unit = 10 ** (s - t)
    q = _near(abs(n), unit)
    return (-q if n < 0 else q), t


def _fits(k, n):
    if k.usage in ("comp5", "compx", "index", "zcomp5"):
        m = n if k.signed else abs(n)
        return m.bit_length() <= k.size * 8 - k.signed
    return abs(n) < 10**k.digits


# In the IBM mode the storage holds, for each EBCDIC byte, the Latin-1 character it stands for: only
# the order of characters, binary fields seen as text and files need the real byte.
_TO_EBCDIC = bytes(range(256)).decode("latin-1").encode("cp037")
_OF_EBCDIC = bytes(range(256)).decode("cp037").encode("latin-1")
_PLUS, _MINUS = b"{ABCDEFGHI", b"}JKLMNOPQR"  # +0..9 and -0..9 in an EBCDIC sign zone


def _get_num(k, b):
    if not isinstance(k, Num):
        raise CobolError("number expected")
    if k.usage in ("zcomp", "zcomp5"):
        n = int.from_bytes(b.translate(_TO_EBCDIC), "big", signed=k.signed)
        if k.usage == "zcomp" and abs(n) >= 10**k.digits:  # TRUNC(STD) does not say what is read then
            raise CobolError("binary field over its PICTURE")
        return n
    if k.usage in ("comp", "comp5", "compx", "index"):
        return int.from_bytes(b, "big" if k.usage in ("comp", "compx") else "little", signed=k.signed)
    if k.usage in ("comp3", "zcomp3"):
        h = (b.translate(_TO_EBCDIC) if k.usage == "zcomp3" else b).hex()
        if not h[:-1].isdigit() or h[-1] not in "cdf":
            raise CobolError("invalid packed data")
        if k.digits % 2 == 0 and h[0] != "0":
            raise CobolError("invalid packed data")
        if h[-1] == "d" and not k.signed:  # GnuCOBOL reads a negative number in a calculation, a positive one in a MOVE
            raise CobolError("negative packed data without S")
        return -int(h[:-1]) if h[-1] == "d" else int(h[:-1])
    neg = False
    b = bytearray(b)
    if k.usage in ("sepT", "sepL"):
        c = b.pop(-1 if k.usage == "sepT" else 0)
        if c not in b"+-":
            raise CobolError("invalid sign")
        neg = c == 45
    elif k.usage in ("zdisp", "zlead"):
        i = 0 if k.usage == "zlead" else -1
        if k.signed and b[i] in _PLUS + _MINUS:  # NUMPROC(NOPFD): zones C, D or F
            neg = b[i] in _MINUS
            b[i] = 48 + (_MINUS if neg else _PLUS).index(b[i])
    elif k.signed:
        i = 0 if k.usage == "lead" else -1
        if 0x70 <= b[i] <= 0x79:
            neg = True
            b[i] -= 0x40
    if not b.isdigit():
        raise CobolError("invalid digits")
    return -int(b) if neg else int(b)


def _kept(k, n, s, mode):
    """The whole number that a statement stores in the number `k` for n / 10**s."""
    neg = n < 0
    if mode in ("rounded", "checked_rounded"):
        n, s = _round(n, s, k.scale)
    n = n * 10 ** (k.scale - s) if s <= k.scale else _tdiv(n, 10 ** (s - k.scale))
    if mode in ("checked", "checked_rounded") and not _fits(k, n):
        raise SizeError()
    lost = neg and k.signed and k.usage not in ("comp", "comp5", "compx", "index", "zcomp", "zcomp5") and abs(n) % 10**k.digits == 0
    if lost and (mode == "value" or mode == "rounded" and n):
        raise CobolError("negative zero")
    if k.usage in ("comp", "compx") and mode == "value" and abs(n) >= 2**64:
        raise CobolError("binary overflow")
    return n


def _put_num(k, n):
    neg = n < 0 and k.signed
    if k.usage == "zcomp5":
        m = (n if k.signed else abs(n)) % 256**k.size
        return m.to_bytes(k.size, "big").translate(_OF_EBCDIC)
    if k.usage in ("comp5", "compx", "index"):
        m = (n if k.signed else abs(n)) % 256**k.size
        return m.to_bytes(k.size, "big" if k.usage == "compx" else "little")
    m = abs(n) % 10**k.digits
    if k.usage == "comp":
        return (-m if neg else m).to_bytes(k.size, "big", signed=k.signed)
    if k.usage == "zcomp":
        return (-m if neg else m).to_bytes(k.size, "big", signed=k.signed).translate(_OF_EBCDIC)
    if k.usage in ("comp3", "zcomp3"):
        neg = neg and m != 0
        b = bytes.fromhex(str(m).rjust(k.size * 2 - 1, "0") + ("d" if neg else "c" if k.signed else "f"))
        return b.translate(_OF_EBCDIC) if k.usage == "zcomp3" else b
    neg = neg and m != 0
    d = str(m).rjust(k.digits, "0")
    if k.usage == "sepT":
        return (d + ("-" if neg else "+")).encode()
    if k.usage == "sepL":
        return (("-" if neg else "+") + d).encode()
    b = bytearray(d.encode())
    if k.usage in ("zdisp", "zlead"):
        if k.signed:
            i = 0 if k.usage == "zlead" else -1
            b[i] = (_MINUS if neg else _PLUS)[b[i] - 48]
        return bytes(b)
    if neg:
        b[0 if k.usage == "lead" else -1] += 0x40
    return bytes(b)


# The functions below repeat _get_num, _put and _put_num for the usual formats, with all that can be known from the
# PICTURE computed once. Anything unusual (invalid digits...) goes back to them. tests/unit/cobolean/test_field_access.py compares the two.
# `last` holds the bytes and the value of the number that the field held at its last access: programs often read a field
# several times, or just after they have written it. The value depends on the bytes only, so they may have moved since.
_SIGNED_LAST = {48 + d: (1, d) for d in range(10)} | {0x70 + d: (-1, d) for d in range(10)}
_ZONE_LAST = {48 + d: (1, d) for d in range(10)} | {c: (1, d) for d, c in enumerate(_PLUS)} | {c: (-1, d) for d, c in enumerate(_MINUS)}


def _reader(k, mem, last):
    """load(off) for the value of a number, or None."""
    value, size = _value_of(k), k.size
    if value is None:
        return None

    def load(off):
        b = mem[off : off + size]
        if b != last[0]:
            last[1] = value(b)
            last[0] = b
        return last[1]

    return load


def _value_of(k):
    """The function that gives the value of a number from its bytes, or None."""
    size, scale = k.size, k.scale
    exponent = f"E-{scale}" if scale > 0 else None
    if k.usage in ("comp3", "zcomp3"):
        pad, order = k.digits % 2 == 0, _TO_EBCDIC if k.usage == "zcomp3" else None
        signs = "cdf" if k.signed else "cf"

        def whole(b):
            h = (b.translate(order) if order else b).hex()
            d, sign = h[:-1], h[-1]
            if not d.isdigit() or pad and d[0] != "0" or sign not in signs:
                return _get_num(k, b)
            if exponent and sign != "d":
                return Decimal(d + exponent)
            return -int(d) if sign == "d" else int(d)

    elif k.usage in ("comp", "comp5", "compx", "index"):
        whole = functools.partial(int.from_bytes, byteorder="big" if k.usage in ("comp", "compx") else "little", signed=k.signed)
    elif k.usage in ("disp", "zdisp", "lead", "zlead"):
        lasts = {} if not k.signed or k.usage[-4:] == "lead" else _SIGNED_LAST if k.usage == "disp" else _ZONE_LAST

        def whole(b):
            if b.isdigit():
                return Decimal(b.decode() + exponent) if exponent else int(b)
            last = lasts.get(b[-1])
            if last and (size == 1 or b[:-1].isdigit()):
                return last[0] * (int(b[:-1] or b"0") * 10 + last[1])
            return _get_num(k, b)

    else:
        return None
    if not scale:
        return whole

    def value(b):
        n = whole(b)
        return Decimal(n).scaleb(-scale) if type(n) is int else n

    return value


def _binary_writer(k, mem, last, slow, home):
    size = k.size
    order, room = "big" if k.usage in ("comp", "compx") else "little", 10**k.digits if k.usage == "comp" else 2 ** (8 * size - k.signed)

    def store(_, v, off=home):
        if type(v) is int and 0 <= v < room:
            mem[off : off + size] = last[0] = v.to_bytes(size, order)
            last[1] = v
        else:
            slow(None, v, off)

    return store


def _writer(k, mem, last, mode, slow, home):
    """store(_, v, off) for a number, or None. `slow` is the general way to do the same."""
    size, scale, digits, signed = k.size, k.scale, k.digits, k.signed
    if k.usage in ("comp", "comp5", "compx", "index") and not scale:
        return _binary_writer(k, mem, last, slow, home)
    if k.usage not in ("disp", "zdisp", "comp3") or scale < 0:
        return None
    plain = str if scale <= 6 else "{:f}".format  # beyond, str may write an exponent
    packed, zoned, width = k.usage == "comp3", k.usage == "zdisp" and signed, 2 * size - 1
    plus, unit, cut = "c" if signed else "f", Decimal(1).scaleb(-scale), -scale - 1
    rounding = decimal.ROUND_HALF_UP if mode[-7:] == "rounded" else decimal.ROUND_DOWN

    def store(_, v, off=home):
        if scale:
            if type(v) is int:
                v = Decimal(v)
            elif type(v) is not Decimal:
                return slow(None, v, off)
            n = v.quantize(unit, rounding)
            d = plain(n)
            neg = d[0] == "-"
            d = d[neg:cut].lstrip("0") + d[-scale:]
        elif type(v) is int:
            n, neg = v, v < 0
            d = str(v)[neg:]
        else:
            return slow(None, v, off)
        if len(d) > digits or neg and not (signed and n):
            return slow(None, v, off)
        if packed:
            b = bytes.fromhex(d.zfill(width) + ("d" if neg else plus))
        else:
            b = d.zfill(size).encode()
            if zoned:
                b = b[:-1] + (_MINUS if neg else _PLUS)[b[-1] - 48 : b[-1] - 47]
            elif neg:
                b = b[:-1] + bytes((b[-1] + 0x40,))
        mem[off : off + size] = last[0] = b
        last[1] = n

    return store


def _text_writer(mem, size, home):
    """store(_, v, off) for a text or the bytes of any field."""
    seen, kept = object(), b""  # the last text and its bytes: a program often writes the same constant again

    def store(_, v, off=home):
        nonlocal seen, kept
        if v != seen:
            kept = (v if len(v) == size else v[:size].ljust(size)).encode("latin-1") if type(v) is str else _fit(v, size)
            seen = v
        mem[off : off + size] = kept

    return store


def _edited_writer(k, mem, ibm, slow, home):
    """store(_, v, off) for an edited field. `slow` is the general way to do the same."""
    size, text, decimals = k.size, None, 0

    def store(_, v, off=home):
        nonlocal text, decimals
        if text is None:
            text = _edited(k.pic, k.bwz, k.comma, ibm)
            decimals = (_places_ibm if ibm else _places_of)(_swap(k.pic) if k.comma else k.pic)[1]
        if type(v) is int:
            t = text(v, 0)
        elif type(v) is Decimal and (n := int(v.scaleb(decimals))):  # the digits that the PICTURE loses change nothing, unless only the sign is left
            t = text(n, decimals)
        else:
            return slow(None, v, off)
        mem[off : off + size] = t.encode("latin-1")

    return store


# -- floating point --------------------------------------------------------------------------------
# Measured: a calculation is exact. A field gives the decimal number that it holds, and the result is cut only when it is
# stored. lean/Cobol/Floats.lean says the same.
HELD_DIGITS = 96  # significant digits that GnuCOBOL keeps of the number that a field holds
SMALLEST = {True: 2.0**-1022, False: 2.0**-126}


def _float_read(k, b):
    """The number that the bytes hold: (coefficient, scale)."""
    x = struct.unpack("<d" if k.long else "<f", b)[0]
    if x - x != 0:
        raise CobolError("infinity in a floating-point field")
    if x == 0 and b[-1]:
        raise CobolError("negative zero")
    n, d = x.as_integer_ratio()
    s = d.bit_length() - 1
    n *= 5**s
    over = len(str(abs(n))) - HELD_DIGITS
    if over <= 0:
        return n, s
    if over == 1 and s:
        raise CobolError("floating-point number halfway between two decimal numbers")
    q = _near(abs(n), 10**over) * (-1 if n < 0 else 1)
    return _tidy(q, s - over) if over <= s else (q * 10 ** (over - s), 0)


def _float_bytes(k, n, s):
    """The bytes of n / 10**s: cut to binary64, then the nearest binary32 for COMP-1."""
    if n == 0:
        return bytes(k.size)
    d = 10**s
    e = abs(n).bit_length() - d.bit_length() - 53
    q = abs(n) // (d << e) if e > 0 else (abs(n) << -e) // d
    over = q >> 53  # 1 if q has 54 bits
    try:
        x = math.ldexp(q >> over, e + over)
        b = struct.pack("<d" if k.long else "<f", -x if n < 0 else x)
    except OverflowError:
        x = 0
    if x == 0 or abs(struct.unpack("<d" if k.long else "<f", b)[0]) < SMALLEST[k.long]:
        raise CobolError("result too large or too small for a floating-point field")
    return b


def _float_rounded(k, n, s):
    """ROUNDED: 5 is added just after the decimal 17, or 8 for COMP-1, and the rest is cut."""
    kept = 18 if k.long else 9
    if s < kept or n == 0:
        return n, s
    unit = 10 ** (s - kept)
    q = (abs(n) + 5 * unit) // unit
    return (-q if n < 0 else q), kept


def _float_shown(k, n, s):
    """What DISPLAY prints: 16 significant digits, or 8 for COMP-1, without the zeros that end the decimals."""
    if n == 0:
        return "0"
    digits = 16 if k.long else 8
    d = str(abs(n))
    e = len(d) - 1 - s
    if len(d) > digits:
        unit = 10 ** (len(d) - digits)
        q, r = divmod(abs(n), unit)
        q += 2 * r > unit or 2 * r == unit and q % 2
        d = str(q)
        if len(d) > digits:
            e += 1
    d = d[:digits].ljust(digits, "0")
    if e < -4 or e >= digits:
        whole, decimals, power = d[0], d[1:], f"E{e:+d}"
    elif e < 0:
        whole, decimals, power = "0", "0" * (-e - 1) + d, ""
    else:
        whole, decimals, power = d[: e + 1], d[e + 1 :], ""
    decimals = decimals.rstrip("0")
    return ("-" if n < 0 else "") + whole + ("." + decimals if decimals else "") + power


def float_order(a, b):
    """How a comparison orders two numbers when one is in a floating-point field: equal within a ten-millionth of the larger
    one. GnuCOBOL calculates this in floating point: too close to the limit, the program stops."""
    (n, s), (m, t) = _num(a), _num(b)
    x, y = n * 10 ** (max(s, t) - s), m * 10 ** (max(s, t) - t)
    if x == y:
        return 0
    most, apart = max(abs(x), abs(y)), abs(x - y) * 10**7
    if abs(apart - most) * 10**8 <= most:
        raise CobolError("floating-point numbers at the limit of equality")
    return 0 if apart < most else -1 if x < y else 1


def float_max(a, b):
    """FUNCTION MAX of two numbers when one is in a floating-point field: the first one if they are equal for `float_order`."""
    return b if float_order(b, a) > 0 else a


def float_min(a, b):
    return b if float_order(b, a) < 0 else a


_ZONED = ("disp", "lead", "sepT", "sepL", "zdisp", "zlead")


COMP5_WIDTH = {1: 3, 2: 5, 4: 10, 8: 20}
INDEX_WIDTH = 9


def _show(k, v):
    """What DISPLAY prints for a numeric field holding the integer v."""
    if k.usage == "index":
        return ("-" if v < 0 else "+") + str(abs(v)).rjust(INDEX_WIDTH, "0")
    if k.usage == "comp5":
        if k.scale:
            raise CobolError("DISPLAY of a COMP-5 field with decimals")
        return _dress(k, str(abs(v)).rjust(COMP5_WIDTH[k.size], "0"), v < 0)
    kept = abs(v) % 10**k.digits
    # Measured on COMP fields: the minus sign goes when the digit above the kept ones is zero too.
    neg = v < 0 and v % 10 ** (k.digits + 1) != 0
    return _dress(k, str(kept).rjust(k.digits, "0"), neg)


def _dress(k, d, neg):
    """Digits d with the decimal point and the sign that DISPLAY shows for field k."""
    if k.scale:
        d = d.rjust(k.scale, "0")
        cut = len(d) - k.scale
        d = d[:cut] + "." + d[cut:]
    if not k.signed:
        return d
    sign = "-" if neg else "+"
    return d + sign if k.usage == "sepT" else sign + d


def _zoned(k, v, b):
    """DISPLAY on IBM, DISPSIGN(COMPAT): the digits without decimal point; the zone of the last digit
    shows a negative sign, and both signs if the field is itself zoned."""
    if k.usage in _ZONED:
        return b.decode("latin-1")
    digits = k.digits
    if k.usage in ("comp5", "index", "zcomp5"):
        digits = {1: 3, 2: 5, 4: 10, 8: 19 if k.signed else 20}[k.size]
    d = str(abs(v)).rjust(digits, "0")
    return d[:-1] + chr(_MINUS[int(d[-1])]) if v < 0 else d


SIGNS = "+-"
DIGIT_CELLS = "9Z*+-$"


def _run(cells: str) -> list[int]:
    """Indices of the floating symbols; empty when the PICTURE has none."""
    for symbol in "$+-":
        if cells.count(symbol) > 1:
            return [i for i, c in enumerate(cells) if c == symbol]
    return []


def _closing(cells: str) -> bool:
    """A fixed sign or currency symbol in the last position."""
    return len(cells) > 1 and cells[-1] in "+-$" and cells.count(cells[-1]) == 1


def _edit_scale(pic: str) -> int:
    """Decimals that ROUNDED keeps. Measured: a floating currency symbol counts for none."""
    body = pic[:-1] if _closing(pic) else pic
    point = next((i for i, c in enumerate(body) if c in ".V"), len(body))
    return sum(c in "9Z*+-" for c in body[point:])


def _scale_ibm(pic):
    """The decimals of an edited field: every digit position after the point, a floating symbol being one."""
    after = pic.replace("V", ".").partition(".")[2]
    return sum(c in "9Z*" or c in "+-$" and pic.count(c) > 1 for c in after)


@functools.lru_cache(4096)
def _edited(pic, bwz, comma, ibm):
    """The function that edits a number n / 10**s. For a sign and a number of leading zeros, the same positions show the same
    digits and the others never change: `_edit` and `_edit_ibm` are asked once for each such form, then only the digits move."""
    edit, pic = _edit_ibm if ibm else _edit, _swap(pic) if comma else pic
    if ibm and re.search(r"9.*([Z*]|([-+$]).*\2)", pic):  # zeros are suppressed after a 9: the form depends on more digits
        return lambda n, s: _swap(edit(pic, bwz, n, s)) if comma else edit(pic, bwz, n, s)
    whole, decimals = (_places_ibm if ibm else _places_of)(pic)
    places, forms = whole + decimals, {}
    over, unit = 10**places, 10**decimals

    def form(zeros, below):
        """The constant characters, and where to find each character of the result in them followed by the digits."""

        def ask(digit):
            n = int("1" + "0" * zeros + "".join(str(digit(i) % 9 + 1) for i in range(zeros, places)))  # the 1 does not fit
            t = edit(pic, bwz, -n if below else n, decimals)
            return _swap(t) if comma else t

        a, b, c = ask(lambda i: i), ask(lambda i: i // 9), ask(lambda i: i + 1)
        spots = [i if x == z else len(a) + int(x) - 1 + 9 * (int(y) - 1) for i, (x, y, z) in enumerate(zip(a, b, c, strict=False))]
        return a, operator.itemgetter(*spots) if spots else lambda _: ""

    def text(n, s):
        d = str(abs(n) * unit // 10**s % over).rjust(places, "0") if places else ""
        key = places - len(d.lstrip("0")), n < 0
        if key not in forms:
            forms[key] = form(*key)
        fixed, taken = forms[key]
        return "".join(taken(fixed + d))

    return text


def _places_ibm(pic):
    """The number of digits before and after the point."""
    floating = next((c for c in "+-$" if pic.count(c) > 1), None)
    before, _, after = pic.replace("V", ".").partition(".")
    whole, decimals = (sum(c in "9Z*" or c == floating for c in part) for part in (before, after))
    return whole - (floating is not None), decimals


def _edit_ibm(pic, bwz, n, s):
    """The editing rules of the Language Reference of Enterprise COBOL (PICTURE clause editing)."""
    floating = next((c for c in "+-$" if pic.count(c) > 1), None)
    whole, scale = _places_ibm(pic)
    x = abs(n) * 10 ** (scale - s) if s <= scale else abs(n) // 10 ** (s - scale)
    x %= 10 ** (whole + scale)
    if n < 0 and x == 0 and re.search("[-+CD]", pic):
        raise CobolError("negative number edited as zero")
    fill = "*" if "*" in pic else " "
    if x == 0 and (bwz or "9" not in pic and (floating or re.search("[Z*]", pic))):
        if bwz or fill == " ":
            return " " * (len(pic) - pic.count("V"))
        return "".join("." if c == "." else fill for c in pic if c != "V")
    signs = {"+": "-" if n < 0 else "+", "-": "-" if n < 0 else " ", "$": "$"}
    digits = iter(str(x).rjust(whole + scale, "0"))
    out, zone, started = [], False, False  # zone: leading zeros are being suppressed

    def significant():
        nonlocal zone
        if zone and floating:
            out[-1] = signs[floating]
        zone = False

    for i, c in enumerate(pic):
        if c == floating and not started or c in "Z*" and not started:
            zone = started = True
            if c == floating:
                out.append(" ")
                continue
        if c in "9Z*" or c == floating:
            d = next(digits)
            if c == "9" or d != "0":
                significant()
            out.append(fill if zone else d)
        elif c in ".V":
            significant()
            out.append(c if c == "." else "")
        elif c in ",0B/" and pic[i - 1 : i + 1] != "DB":
            out.append(fill if zone else " " if c == "B" else c)
        elif c in "+-$":
            out.append(signs[c])
        else:  # CR, DB
            out.append(c if n < 0 else " ")
    return "".join(out)


def _place_digits(cells: str, point: int, n: int, s: int) -> list[int]:
    """The digit under each position, 0 under an insertion character."""
    places = [i for i, c in enumerate(cells) if c in DIGIT_CELLS]
    decimals = sum(i >= point for i in places)
    v = abs(n) * 10**decimals // 10**s
    under = [0] * len(cells)
    for i in reversed(places):
        v, under[i] = divmod(v, 10)
    return under


def _check(cells: str, pic: str, run: list[int]) -> None:
    """Stop on the PICTUREs whose printed form was not established."""
    tail = cells.rstrip("+-CRDB")
    if len(tail) > 1 and tail != cells and tail[-1] == "$" and cells.count("$") == 1 and tail[:-1].strip("+-"):
        raise CobolError("PICTURE with a currency symbol before a closing sign")
    if run and run[0] > min(pic.find(c) % (len(pic) + 1) for c in ".V"):
        raise CobolError("PICTURE floating after the decimal point only")


def _layout(pic: str, cells: str, run: list[int]) -> tuple[bool, int]:
    closing = _closing(cells)
    # GnuCOBOL: a sign that closes a purely floating currency string holds a digit.
    odd = closing and cells[run[0]] == "$" and not set(cells) & set("9Z*") if run else False
    end = len(cells) - (closing and not odd)
    return odd, min(next((i for i, c in enumerate(pic) if c in ".V"), end), len(cells))


def _places_of(pic: str) -> tuple[int, int]:
    """The number of digits before and after the point."""
    cells = pic.replace("V", "")
    _, point = _layout(pic, cells, _run(cells))
    return sum(c in DIGIT_CELLS for c in cells[:point]), sum(c in DIGIT_CELLS for c in cells[point:])


def _edit(pic: str, bwz: bool, n: int, s: int) -> str:
    cells = pic.replace("V", "")
    run = _run(cells)
    _check(cells, pic, run)
    odd, point = _layout(pic, cells, run)
    under = _place_digits(cells, point, n, s)
    star = "*" in cells
    if not any(under) and (bwz or "9" not in cells):
        return "".join("." if star and c == "." else "*" if star else " " for c in cells)
    firm = next((i for i, c in enumerate(cells) if c == "9" or under[i]), len(cells))
    firm = min(firm, point)
    sign = _signs(cells, n < 0 and any(under))
    out = [_cell(cells, i, under, firm, run, sign, odd, point) for i in range(len(cells))]
    if run:
        _float(cells, out, run, firm, sign, odd)
    elif cells[0] in SIGNS and "$" in cells[:-1]:
        out[0] = cells[0]
    return "".join(out)


def _signs(cells: str, negative: bool) -> dict[str, str]:
    """What each editing symbol prints."""
    return {
        "$": "$",
        "+": "-" if negative else "+",
        "-": "-" if negative else " ",
        "C": "C" if negative else " ",
        "R": "R" if negative else " ",
        "D": "D" if negative else " ",
        "b": "B" if negative else " ",
    }


def _cell(cells: str, i: int, under: list[int], firm: int, run: list[int], sign: dict[str, str], odd: bool, point: int) -> str:
    """One position, before the floating symbol is dropped in."""
    c = cells[i]
    quiet = i < firm
    first = next((j for j, x in enumerate(cells) if x in "Z*9"), i)
    fill = "*" if "*" in cells and i > first else " "
    if c in "CRD" or cells[i - 1 : i + 1] == "DB":
        return sign["b" if c == "B" else c]
    if c in "0/.":
        return c
    if c in "B,":
        if quiet:
            return fill
        late = i >= point and not any(under[:i]) and "9" not in cells[:i]
        return "0" if late else " " if c == "B" else ","
    if c in "9Z*":
        return str(under[i]) if not quiet else "*" if c == "*" else " "
    if i == 0 or (i == len(cells) - 1 and c in "+-$" and i not in run and not odd):
        return sign[c]
    if i in run or odd:
        return " " if quiet else str(under[i])
    return sign[c] if quiet else "\0"  # measured: a digit falls on the currency sign


def _float(cells: str, out: list[str], run: list[int], firm: int, sign: dict[str, str], odd: bool) -> None:
    """Drop the floating symbol next to the first printed position."""
    symbol = cells[run[0]]
    if run[0] == 0 and firm > 1:
        out[0] = " "
    spot = max(firm - 1, 0)
    while spot > 0 and cells[spot] in "0/":
        spot -= 1
    if odd:
        last = next(i for i in run if i + 1 not in run)
        out[last] = "$"
        spot -= spot == last
    if spot >= run[0]:
        out[spot] = sign[symbol]
    elif spot and out[spot] == " " and cells[0] in "+-$":
        out[spot] = sign[cells[0]]  # measured: the fixed symbol is repeated there
    if symbol == "$" and cells[0] in SIGNS and spot:
        out[0] = cells[0]  # measured: the sign is then printed as written


# -- unsigned DISPLAY numbers without digits --------------------------------------------------------
_RAW_DIGITS = 18


class Raw:
    """A number whose bytes are not all digits, such as spaces. GnuCOBOL goes on, and the number that it reads depends on the
    statement (lean/Cobol/Raw.lean): this one is for MOVE, comparisons and calculations. What takes any other number stops.
    If `b` is made of digits, it is a COMP-3 field whose sign is 0: ADD can leave that sign."""

    __slots__ = ("scale", "b", "signed")
    __hash__ = None

    def __init__(self, scale, b, signed=False):
        self.scale, self.b, self.signed = scale, bytes(b), signed

    def __index__(self):
        raise CobolError("integer expected")

    def __add__(self, o):
        o = _not_zero(o)
        if not self.scale and self.b.isdigit() and o == int(o):
            raise CobolError("a whole number added to packed data without a sign")
        return o + _amount(self)

    def __radd__(self, o):
        return o + _amount(self)

    def __sub__(self, o):
        return _amount(self) - _not_zero(o)

    def __rsub__(self, o):
        return o - _amount(self)

    def __mul__(self, o):
        return _amount(self) * _amount(o)

    def __rmul__(self, o):
        return o * _amount(self)

    def __neg__(self):
        return -_amount(self)

    def __eq__(self, o):
        return _agreed(self, o, equal=True) == 0

    def __ne__(self, o):
        return _agreed(self, o, equal=True) != 0

    def __lt__(self, o):
        return _agreed(self, o) < 0

    def __le__(self, o):
        return _agreed(self, o) <= 0

    def __gt__(self, o):
        return _agreed(self, o) > 0

    def __ge__(self, o):
        return _agreed(self, o) >= 0


def _can_be_raw(k):
    return isinstance(k, Num) and k.usage == "disp" and 0 <= k.scale <= k.digits <= _RAW_DIGITS


def _unsigned_packed(k, b):
    """The digits of a COMP-3 field whose sign is 0, as in a field full of bytes 00 or of spaces; else None."""
    if not isinstance(k, Num) or k.usage != "comp3" or b[-1] % 16 or not 0 <= k.scale <= k.digits <= _RAW_DIGITS:
        return None
    h = b.hex()[:-1]
    return h[len(h) - k.digits :].encode() if h.isdigit() and (len(h) == k.digits or h[0] == "0") else None


def _settled(v):
    """A COMP-3 field without a sign as the number that it is for everything but ADD."""
    return _dec(int(v.b), v.scale) if type(v) is Raw and v.b.isdigit() else v


def _is_raw(k, b):
    """With a sign, only spaces and digits."""
    return not b.isdigit() and (not k.signed or b.replace(b" ", b"0").isdigit())


def _raw_fold(b):
    v = 0
    for c in b:
        v = (v * 10 + c - 48) % 2**64
    return v


def _raw_calculated(b):
    """What a calculation reads. A first byte 00 or FF stands for a number too small or too large."""
    if b[0] in (0, 255):
        return 10 ** len(b) if b[0] else -(10 ** len(b))
    return _raw_fold(b[next((i for i, c in enumerate(b) if c % 16), len(b) - 1) :])


def _raw_sum(b):
    """What the comparison with a whole number reads."""
    v = _raw_fold(b)
    return v if v < 2**63 else v - 2**64


def _raw_filled(b):
    """What ADD A TO B reads: a byte that is not a digit counts as 0."""
    return int(bytes(c if 48 <= c <= 57 else 48 for c in b))


def _raw_shown(k, b):
    """Before the point the bytes, without the 00 and with a space for `B`; after it 0 for what is neither a digit nor one of `B+-,/`."""
    point, t = k.digits - k.scale, b.decode("latin-1")
    decimals = re.sub("[^0-9B+,/-]", "0", t[point:])
    return (t[:point].replace("\0", "") + "." * (k.scale > 0) + decimals).replace("B", " ")


def _amount(v):
    """The number that a calculation reads."""
    return _dec(_raw_calculated(v.b), v.scale) if type(v) is Raw else v


def _not_zero(o):
    """What is added to a raw number: ADD of 0 leaves its bytes as they are, COMPUTE does not."""
    o = _settled(o)
    if type(o) is not Raw and o == 0:
        raise CobolError("0 added to a number without digits")
    return _amount(o)


def _raw_orders(a, w, t):
    """The orders that GnuCOBOL can find between a raw number and the number w / 10**t: a constant, a field of the same PICTURE,
    whose bytes are then compared, or another field."""
    b, s, found = a.b, a.scale, set()
    if a.signed:
        return _signed_orders(a, w, t)
    if s == 0:
        found.add(_cmpdec(_raw_sum(b), _dec(w, t)))
    if s or t:
        found.add(_cmpdec(_amount(a), _dec(w, t)))
    if s == t and 0 <= w < 10 ** len(b):
        other = str(w).rjust(len(b), "0").encode()
        found.add((b > other) - (b < other))
    if w < 0:
        found.add(1)
    elif w * 10**s >= 10 ** (len(b) + t):  # the PICTURE cannot hold this number
        found.add(-1)
    return found


def _signed_orders(a, w, t):
    """The same for a field with a sign. A whole number on the left of the comparison counts its last byte as 0 when it is a space."""
    found = set()
    if a.scale == 0:
        found = {_cmpdec(x, _dec(w, t)) for x in (_raw_sum(a.b), _raw_left(a))}
    if a.scale or t:
        found.add(_cmpdec(_amount(a), _dec(w, t)))
    if abs(w) * 10**a.scale >= 10 ** (len(a.b) + t):  # the PICTURE cannot hold this number
        found.add(1 if w < 0 else -1)
    return found


def _raw_left(a):
    return _raw_sum(a.b[:-1] + b"0" if a.signed and a.b[-1] == 32 else a.b)


def _raw_order(a, o):
    """The order of two raw numbers one of which has a sign."""
    if o.scale:
        return _cmpdec(_amount(a), _amount(o))
    x, y = _amount(a) if a.scale else _raw_left(a), _raw_sum(o.b)
    return 1 if not a.signed and x < 0 and y < 0 else _cmpdec(x, y)


def _agreed(a, o, equal=False):
    """The order of a raw number and another number, if all the ways to compare them agree. `equal`: only whether they are equal."""
    a, o = _settled(a), _settled(o)
    if type(a) is not Raw:
        return _cmpdec(a, o) if type(o) is not Raw else -_agreed(o, a, equal)
    if type(o) is not Raw:
        found = _raw_orders(a, *_num(o))
    elif a.signed or o.signed:
        found = {_raw_order(a, o)}
    elif a.scale == o.scale and len(a.b) == len(o.b):
        found = {(a.b > o.b) - (a.b < o.b)}
    elif a.scale and o.scale:
        found = {_cmpdec(_amount(a), _amount(o))}
    elif a.scale or o.scale:
        found = ()
    else:
        x, y = _raw_sum(a.b), _raw_sum(o.b)
        found = {1 if x < 0 and y < 0 else (x > y) - (x < y)}  # two sums below 0: GnuCOBOL finds the one on the left greater
    if len(found) == 1 or equal and found and 0 not in found:
        return min(found)
    raise CobolError("comparison of a number without digits")


def _raw_aligned(v, whole, decimals):
    """The bytes as the digits of a PICTURE with `whole` places before the point and `decimals` after it."""
    point = len(v.b) - v.scale
    return v.b[:point].rjust(whole, b"0")[max(0, point - whole) :] + v.b[point:].ljust(decimals, b"0")[:decimals]


def _raw_moved(k, v):
    """MOVE to a number: the bytes that it receives."""
    copied = k.usage == "disp" and not k.signed
    if copied and not v.signed and k.digits == len(v.b) and k.scale == v.scale:
        return v.b
    if k.usage not in ("comp3", "disp", "lead", "sepT", "sepL") or k.digits < k.scale:
        raise CobolError("number without digits in a binary field")
    t = _raw_aligned(v, k.digits - k.scale, k.scale).replace(b" ", b"0")
    if k.usage != "comp3":
        t = t.replace(b"\0", b"0")
    if t.isdigit():
        return _put_num(k, int(t))
    if not copied:
        raise CobolError("invalid digits")
    return t


def _raw_edited(pic, bwz, v):
    """MOVE of bytes that are not all digits to an edited field. Before the point such a byte is printed as it is, and it stops the
    suppression of the zeros; after the point it is a 0, but for `B+-,/`. `B` is a space. A floating symbol falls on the last space
    before the point."""
    cells = pic.replace("V", "")
    run = _run(cells)
    if run and not v.b.replace(b" ", b"0").isdigit():
        raise CobolError("invalid digits")
    _check(cells, pic, run)
    whole, decimals = _places_of(pic)
    t = _raw_aligned(v, whole, decimals)
    if not t.strip(b"0"):
        return _edit(pic, bwz, 0, 0)
    odd, point = _layout(pic, cells, run)
    under, copied = [0] * len(cells), {}
    for i, c in zip([i for i, c in enumerate(cells) if c in DIGIT_CELLS], t[:whole] + re.sub(rb"[^0-9B+,/-]", b"0", t[whole:]), strict=True):
        under[i] = c - 48 if 48 <= c <= 57 else 1
        if not 48 <= c <= 57:
            copied[i] = " " if c == 66 else chr(c)
    firm = min(next((i for i, c in enumerate(cells) if c == "9" or under[i]), len(cells)), point)
    if "*" in cells and t.lstrip(b"0")[:1] == b"B":
        raise CobolError("letter B under an asterisk")
    sign = _signs(cells, False)
    out = [copied[i] if i in copied and (cells[i] in "9Z*" or i in run) else _cell(cells, i, under, firm, run, sign, odd, point) for i in range(len(cells))]
    if run and not copied:
        _float(cells, out, run, firm, sign, odd)
    elif run:
        if odd or run[0]:
            raise CobolError("spaces in a PICTURE with a floating symbol")
        out[0] = " "
        out[max(i for i in range(point) if out[i] == " ")] = sign[cells[0]]
    elif cells[0] in SIGNS and "$" in cells[:-1]:
        out[0] = cells[0]
    return "".join(out)


# -- arithmetic -------------------------------------------------------------------------------------
QUOTIENT_DECIMALS = 38


_CUT = decimal.Context(prec=200, rounding=decimal.ROUND_DOWN)
_UNIT = Decimal(1).scaleb(-QUOTIENT_DECIMALS)


def div(a, b):
    """Quotient cut at 38 decimals, plus one for each decimal the dividend has over the divisor."""
    if type(a) is Decimal and type(b) is int and a and b and a.adjusted() < 60 and (s := -a.as_tuple()[2]) < 60:  # by the decimal module
        q = _CUT.quantize(_CUT.divide(a, b), _UNIT.scaleb(-s) if s > 0 else _UNIT)
        return q or q.copy_abs()
    (n, s), (m, t) = _num(a), _num(b)
    if m == 0:
        raise SizeError()
    if n == 0:
        return 0
    scale = QUOTIENT_DECIMALS + max(0, s - t)
    return _dec(_chop(n * 10 ** (scale + t - s), m), scale)


def argument_quotient(a, b, results):
    """A division in the argument of a FUNCTION: 0 by zero. `results`: 1 if `a` is itself the result of an operation, plus 2
    if `b` is; such an operand first loses the zeros that end its decimals."""
    (n, s), (m, t) = _num(a), _num(b)
    if m == 0:
        return 0
    if results % 2 == 1:
        n, s = _tidy(n, s)
    if results >= 2:
        m, t = _tidy(m, t)
    return div(_dec(n, s), _dec(m, t))


def quotient(a, b, decimals):
    """IBM: an intermediate quotient keeps a number of decimals known at compile time."""
    (x, s), (y, t) = _num(a), _num(b)
    if y == 0:
        raise SizeError()
    return _dec(_tdiv(x * 10 ** (decimals + t), y * 10**s), decimals)


def _low_digits(n: int, digits: int, decimals: int) -> int | Decimal:
    """Drop the digits on the left that the field cannot hold."""
    kept = abs(n) % 10**digits
    return _dec(-kept if n < 0 else kept, decimals)


def as_picture(a: int | Decimal, digits: int, decimals: int) -> int | Decimal:
    n, s = _num(a)
    q = abs(n) * 10**decimals // 10**s
    return _low_digits(-q if n < 0 else q, digits, decimals)


def as_picture_rounded(a: int | Decimal, digits: int, decimals: int) -> int | Decimal:
    n, s = _num(a)
    q = (2 * abs(n) * 10**decimals + 10**s) // (2 * 10**s)
    return _low_digits(-q if n < 0 else q, digits, decimals)


def cut(a, digits, decimals):
    """IBM: an intermediate result cut to a number of digits known at compile time."""
    n, s = _num(a)
    n = n * 10 ** (decimals - s) if s <= decimals else _tdiv(n, 10 ** (s - decimals))
    if abs(n) >= 10 ** (digits + decimals):
        raise CobolError("intermediate result too large")
    return _dec(n, decimals)


def remainder(a, b, scale):
    """REMAINDER of DIVIDE: a - q * b, q being the quotient cut to the decimals of its field."""
    q, u = _num(div(a, b))
    (n, s), (m, t) = _num(a), _num(b)
    if u > scale:
        q, u = _chop(q, 10 ** (u - scale)), scale
    out = max(s, u + t)
    return _dec(n * 10 ** (out - s) - q * m * 10 ** (out - u - t), out)


MAX_EXPONENT = 9999


def power(a, b):
    """a ** b, exact, for a whole exponent from 0 to 9999."""
    (n, s), (e, t) = _num(a), _num(b)
    if n == 0 and e != 0:
        return 0  # even for a negative or fractional exponent
    e, t = _tidy(e, t)
    if t or e < 0 or e > MAX_EXPONENT:
        raise CobolError("exponent outside 0..9999 or not whole")
    if e == 0:
        if n == 0:
            raise CobolError("0 ** 0")
        return 1
    n, s = _tidy(n, s)
    return _dec(n**e, s * e)


def _cmpdec(a, b):
    (x, s), (y, t) = _num(a), _num(b)
    m = max(s, t)
    x, y = x * 10 ** (m - s), y * 10 ** (m - t)
    return (x > y) - (x < y)


def _integer(n):
    if type(n) is not int:
        raise CobolError("integer expected")
    return n


_DAY0 = 584388  # ordinal of 1600-12-31: day 1 is 1601-01-01


def test_date(n):
    """FUNCTION TEST-DATE-YYYYMMDD: 0, or 1, 2, 3 for a wrong year, month, day."""
    s = -1 if _integer(n) < 0 else 1
    y, m, d = s * (abs(n) // 10000), s * (abs(n) // 100 % 100), s * (abs(n) % 100)
    if not 1601 <= y <= 9999:
        return 1
    if not 1 <= m <= 12:
        return 2
    return 0 if 1 <= d <= calendar.monthrange(y, m)[1] else 3


def integer_of_date(n):
    if test_date(n):
        return 0
    return datetime.date(n // 10000, n // 100 % 100, n % 100).toordinal() - _DAY0


def integer_of_day(n):
    """The number of the day of a date YYYYDDD, 0 if there is no such day."""
    y, d = _integer(n) // 1000, n % 1000
    if not 1601 <= y <= 9999 or not 1 <= d <= 365 + calendar.isleap(y):
        return 0
    return datetime.date(y, 1, 1).toordinal() - _DAY0 + d - 1


ROOT_DIGITS = 96
ROOT_WORDS = 6
WORD = 64


def sqrt(v):
    """Square root rounded to 96 significant digits; 0 for a negative number.

    Measured: the root is first cut to six 64-bit words, counted from the word that
    holds its leading bit. That cut decides the last digit when it is close to a tie."""
    n, s = _num(v)
    if n <= 0:
        return 0
    d = 10**s
    top = 0  # words before the binary point, negative when the root starts after it
    while n >= d << (2 * WORD * top):
        top += 1
    while top <= 0 and n << (2 * WORD * (1 - top)) < d:
        top -= 1
    bits = WORD * (ROOT_WORDS - top)  # the root is a whole number of 2**-bits
    root = math.isqrt((n << 2 * max(bits, 0)) // (d << 2 * max(-bits, 0)))
    num, den = root << max(-bits, 0), 1 << max(bits, 0)
    k = ROOT_DIGITS - len(str(num // den))  # decimals to keep, one too few below 0.1
    while num * 10 ** max(k + 1, 0) < den * 10 ** (ROOT_DIGITS + max(-k - 1, 0)):
        k += 1
    if k < 0:
        return _near(num, den * 10**-k) * 10**-k
    return _dec(*_tidy(_near(num * 10**k, den), k))


# -- EXP, LOG and the functions of an angle. A number is a whole number of 2**-REAL_BITS, and each step is cut to it.

REAL_BITS = 1280  # 20 words
REAL_ONE = 1 << REAL_BITS
REAL_LARGEST = 200  # EXP and EXP10: the largest power of e that was compared
REAL_DOUBT = 16  # units of the last word; 5 were seen


def _real_product(x, y):
    return _real_signed(x, abs(x) * y >> REAL_BITS)


def _real_ratio(x, y):
    return (x << REAL_BITS) // y


def _real_signed(x, y):
    """y with the sign of x."""
    return -y if x < 0 else y


def _real_quotient(x, y):
    """Of numbers with a sign, cut toward zero."""
    return _real_signed(x, _real_signed(y, _real_ratio(abs(x), abs(y))))


def _real_atan_series(x, square, sign):
    """x + sign x**3 / 3 + x**5 / 5 + ... where `square` is x**2."""
    total, term, n, s = x, x, 1, 1
    while term:
        term, n, s = _real_product(term, square), n + 2, s * sign
        total += s * (term // n)
    return total


def _real_pi():
    a, b = REAL_ONE // 5, REAL_ONE // 239
    return 16 * _real_atan_series(a, _real_product(a, a), -1) - 4 * _real_atan_series(b, _real_product(b, b), -1)


def _real_log(x):
    """The logarithm of x > 0: x is 2**k (1 - z) / (1 + z)."""
    k = x.bit_length() - REAL_BITS
    m = x >> max(k, 0) << max(-k, 0)
    z, third = _real_ratio(REAL_ONE - m, REAL_ONE + m), REAL_ONE // 3
    log_2 = 2 * _real_atan_series(third, _real_product(third, third), 1)
    return k * log_2 - 2 * _real_atan_series(z, _real_product(z, z), 1)


def _real_exp(x):
    """The power of e: of x / 2**16, squared 16 times."""
    y = abs(x) >> 16
    total, term, k = REAL_ONE, REAL_ONE, 0
    while term:
        k += 1
        term = _real_product(term, y) // k
        total += term
    for _ in range(16):
        total = _real_product(total, total)
    return total if x >= 0 else _real_ratio(REAL_ONE, total)


def _real_sin_cos(x):
    half = _real_pi() // 2
    turns, r = divmod(abs(x), half)
    sums, term, k = [0, 0, 0, 0], REAL_ONE, 0  # the terms of the power of e, by the rest of their rank by 4
    while term:
        sums[k % 4] += term
        k += 1
        term = _real_product(term, r) // k
    c, s = sums[0] - sums[2], sums[1] - sums[3]
    s, c = ((s, c), (c, -s), (-s, -c), (-c, s))[turns % 4]
    return _real_signed(x, s), c


def _real_atan(x):
    """The arc tangent of x >= 0, whose half has the tangent x / (1 + sqrt(1 + x**2))."""
    if x > REAL_ONE:
        return _real_pi() // 2 - _real_atan(_real_ratio(REAL_ONE, x))
    for _ in range(2):
        x = _real_ratio(x, REAL_ONE + math.isqrt((REAL_ONE << REAL_BITS) + x * x))
    return 4 * _real_atan_series(x, _real_product(x, x), -1)


def _real_asin(x):
    """The arc sine of x, from 0 to 1."""
    other = math.isqrt((REAL_ONE << REAL_BITS) - x * x)
    return _real_atan(_real_ratio(x, other)) if other else _real_pi() // 2


def _real_digits(x):
    """The number, to 96 digits. Measured: it is first cut to six 64-bit words, as a square root is. Below 2**-60 and above 2**127,
    GnuCOBOL can be a few units of the last word away. This shows when the first word is nearly empty: the program then stops."""
    size = abs(x).bit_length()
    if not size:
        return 0
    drop = ((size + WORD - 1) // WORD - ROOT_WORDS) * WORD
    if drop < 0:
        raise CobolError("result of a function too close to zero")
    bits, num = REAL_BITS - drop, abs(x) >> drop
    k = ROOT_DIGITS - len(str(num >> bits))  # decimals to keep, one too few below 0.1
    while num * 10 ** (k + 1) < 10**ROOT_DIGITS << bits:
        k += 1
    doubt = 0 if REAL_BITS - 60 < size <= REAL_BITS + 127 else REAL_DOUBT
    kept, least, most = (_near((num + d) * 10**k, 1 << bits) for d in (0, -doubt, doubt))
    if least != most:
        raise CobolError("last digit of a function")
    return _dec(*_tidy(_real_signed(x, kept), k))


def real_function(v, name):
    """EXP, EXP10, LOG, LOG10, SIN, COS, TAN, ASIN, ACOS and ATAN. 0 where the function has no value."""
    n, s = _num(v)
    x = (abs(n) << REAL_BITS) // 10**s
    x = -x if n < 0 else x
    if name in ("EXP", "EXP10"):
        x = x if name == "EXP" else _real_product(x, _real_log(10 << REAL_BITS))
        if abs(x) > REAL_LARGEST << REAL_BITS:
            raise CobolError("power of e above 200")
        return _real_digits(_real_exp(x))
    if name in ("LOG", "LOG10"):
        if x <= 0:
            return 0
        return _real_digits(_real_log(x) if name == "LOG" else _real_quotient(_real_log(x), _real_log(10 << REAL_BITS)))
    if name in ("SIN", "COS", "TAN"):
        s, c = _real_sin_cos(x)
        return _real_digits({"SIN": s, "COS": c}[name] if name != "TAN" else _real_quotient(s, c))
    if name == "ATAN":
        return _real_digits(_real_signed(x, _real_atan(abs(x))))
    if abs(x) > REAL_ONE:
        return 0
    y = _real_signed(x, _real_asin(abs(x)))
    return _real_digits(y if name == "ASIN" else _real_pi() // 2 - y)


def date_of_integer(n):
    if not 1 <= _integer(n) <= datetime.date.max.toordinal() - _DAY0:
        return 0
    d = datetime.date.fromordinal(n + _DAY0)
    return d.year * 10000 + d.month * 100 + d.day


def fmax(*v):
    r = v[0]
    for x in v:
        if _cmpdec(x, r) > 0:
            r = x
    return r


def fmin(*v):
    r = v[0]
    for x in v:
        if _cmpdec(x, r) < 0:
            r = x
    return r


def floor(a):
    n, s = _num(a)
    return n // 10**s


def intpart(a):
    n, s = _num(a)
    return _tdiv(n, 10**s)


def round_to(a, scale, mode):
    """ROUNDED MODE: `a` with at most `scale` decimals."""
    n, s = _num(a)
    if s <= scale:
        return a
    unit = 10 ** (s - scale)
    q, r = divmod(abs(n), unit)
    more = {"even": 2 * r > unit or 2 * r == unit and q % 2 == 1, "near-zero": 2 * r > unit, "away": r > 0, "up": r > 0 and n > 0, "down": r > 0 and n < 0}[
        mode
    ]
    return _dec((q + more) * (-1 if n < 0 else 1), scale)


def within(a, digits):
    """`a`, which must have at most `digits` digits before the point."""
    n, s = _num(a)
    if abs(n) >= 10 ** (digits + s):
        raise CobolError("number over its PICTURE, or not translated: a key of 0 in a RELATIVE file, a text not made of digits for a PICTURE with P")
    return a


def whole_within(a, digits, negative):
    """`a`, which must be a whole number of at most `digits` digits, and not below zero unless `negative` is 1."""
    n, s = _num(a)
    whole, rest = divmod(n, 10**s)
    if rest or abs(whole) >= 10**digits or whole < 0 and not negative:
        raise CobolError("number that the calculation of IBM could round")
    return whole


def float_error(a, digits):
    """IBM: how far the floating-point number that stands for `a` can be from it: 0 for a small whole number, which it holds exactly."""
    n, s = _num(a)
    if n % 10**s == 0 and abs(n) < 10 ** (s + digits + 2):
        return 0
    return _dec(abs(n), s + digits)


def settled(a, error, scale):
    """IBM: the floating-point result `a`, known within `error`, rounded to `scale` decimals as it is stored."""
    (n, s), (e, t) = _num(a), _num(error)
    u = max(s, t, scale)
    n, e, unit = n * 10 ** (u - s), e * 10 ** (u - t), 10 ** (u - scale)
    low, high = (_near(abs(x), unit) * (-1 if x < 0 else 1) for x in (n - e, n + e))
    if e < 0 or low != high:
        raise CobolError("floating-point result too close to the middle of two values of the field")
    return _dec(low, scale)


def certain(a, error):
    """IBM: the floating-point result `a`, known within `error`, whose sign must be sure."""
    if _cmpdec(error, 0) != 0 and _cmpdec(fabs(a), error) <= 0:
        raise CobolError("floating-point result too close to zero")
    return a


def positive_root(a):
    """IBM: FUNCTION SQRT, whose argument cannot be negative."""
    if _num(a)[0] < 0:
        raise CobolError("square root of a negative number")
    return sqrt(a)


def fabs(a):
    n, s = _num(a)
    return _dec(abs(n), s)


def fmod(a, b):
    if type(a) is type(b) is int and b:
        return a % b
    (x, s), (y, t) = _num(a), _num(b)
    u = max(s, t)
    x, y = x * 10 ** (u - s), y * 10 ** (u - t)
    if y == 0:
        raise CobolError("MOD by zero")
    return _dec(*_tidy(x - y * (x // y), u))


def frem(a, b):
    (x, s), (y, t) = _num(a), _num(b)
    u = max(s, t)
    x, y = x * 10 ** (u - s), y * 10 ** (u - t)
    if y == 0:
        raise CobolError("REM by zero")
    return _dec(*_tidy(x - y * _tdiv(x, y), u))


_DIGITS = frozenset("0123456789")


# -- text --------------------------------------------------------------------------------------------
def compare_ebcdic(a, b):
    """`compare` in the EBCDIC order."""
    return _compare(a, b, _TO_EBCDIC)


def compare(a, b):
    if type(a) is str:
        if type(b) is ALL and len(b.s) == 1:
            b = b.s * len(a)
        if type(b) is not str:
            return _compare(a, b, None)
        if len(a) > len(b):
            b = b.ljust(len(a))
        elif len(a) < len(b):
            a = a.ljust(len(b))
        return 0 if a == b else 1 if a > b else -1
    return _compare(a, b, None)


def _compare(a, b, order):
    """Characters, the shorter side padded with spaces: -1, 0, 1."""
    if type(a) is type(b) is str:
        pass
    elif isinstance(a, ALL) and isinstance(b, ALL):
        raise CobolError("two figurative constants")
    elif isinstance(b, ALL):
        b = (b.s * (len(a) // len(b.s) + 1))[: len(a)]
    elif isinstance(a, ALL):
        a = (a.s * (len(b) // len(a.s) + 1))[: len(b)]
    if len(_text(a)) != len(_text(b)):
        n = max(len(a), len(b))
        a, b = a.ljust(n), b.ljust(n)
    if order:
        a, b = a.encode("latin-1").translate(order), b.encode("latin-1").translate(order)
    return (a > b) - (a < b)


def part(s, start, length):
    """Reference modification s(start:length). GnuCOBOL touches no character if the length is 0."""
    s = _text(s)
    if type(start) is not int or type(length) is not int or start < 1 or length < W.ws._ibm or start - 1 + length > len(s):
        raise CobolError("reference modification out of range")
    return s[start - 1 : start - 1 + length]


def overlay(s, start, length, v):
    part(s, start, length)
    return s[: start - 1] + _fit(v, length).decode("latin-1") + s[start - 1 + length :]


def _ascii(s, f):
    return "".join(f(c) if c < "\x80" else c for c in _text(s))


def upper(s):
    return _ascii(s, str.upper)


def lower(s):
    return _ascii(s, str.lower)


def reverse(s):
    return _text(s)[::-1]


def trim(s):
    return _text(s).strip(" ")


def trim_left(s):
    return _text(s).lstrip(" ")


def trim_right(s):
    return _text(s).rstrip(" ")


def concatenate(*s):
    return "".join(map(_text, s))


def char_ebcdic(n):
    return bytes([n - 1 if 1 <= _integer(n) <= 256 else 0]).translate(_OF_EBCDIC).decode("latin-1")


def ord_ebcdic(s):
    return _TO_EBCDIC[ord(_text(s)[:1] or " ")] + 1


def char(n):
    return chr(n - 1) if 1 <= _integer(n) <= 256 else "\0"


def length(s):
    return len(_text(s))


def ord_(s):
    if not (s := _text(s)):
        raise CobolError("ORD of no character")  # GnuCOBOL reads the character that stands there
    return ord(s[0]) + 1


BLANKS = " \t\n\v\f\r"
BINARY_LIMIT = 2**63
BINARY_ROOM = 38  # int_digits + scale that the caller gives for a binary or packed field


def _digit(c: str) -> bool:
    return "0" <= c <= "9"


def _split_sign(s: str) -> tuple[bool, str]:
    text = s.lstrip(BLANKS)
    return text[:1] == "-", text[1:] if text[:1] in ("+", "-") else text


def _is_plain(text: str) -> bool:
    """Digits, spaces, commas and one point at most."""
    return text.count(".") <= 1 and all(_digit(c) or c in BLANKS + ",." for c in text)


def _fill(text: str, whole: int, scale: int) -> int:
    """The digits of a field of whole + scale positions, as one integer.

    The digits before the point are aligned on the units. Filling ends with the last position;
    measured: a foreign character met on the way gives zero, one met before the first position
    or after the last is not seen.
    """
    room = whole + scale
    place = whole - sum(map(_digit, text.partition(".")[0]))
    value, pointed = 0, False
    for c in text:
        if place >= room:
            break
        if _digit(c):
            if place >= 0:
                value += int(c) * 10 ** (room - 1 - place)
            place += 1
        elif c == "." and not pointed:
            pointed = True
        elif c not in BLANKS + "," and place >= 0:
            return 0
    return value


def text_to_num(s: str, int_digits: int, scale: int) -> int | Decimal:
    if type(s) is str and len(s) == int_digits < 19 and not scale and s.isascii() and s.isdigit():
        return int(s)
    s = _pointed(s)
    if W.ws._ibm and not (s and all(map(_digit, s))):
        raise CobolError("text that is not made of digits")
    negative, text = _split_sign(s)
    value = _fill(text, int_digits, scale)
    if negative and value == 0:
        raise CobolError("negative zero")
    if int_digits + scale != BINARY_ROOM or W.ws._ibm:
        return _dec(-value if negative else value, scale)
    if _is_plain(text):
        whole = "".join(filter(_digit, text.partition(".")[0]))
        if int(whole or "0") * 10**scale >= BINARY_LIMIT:
            raise CobolError("more digits than a binary field reads exactly")
    elif value:
        raise CobolError("text that a binary field may read as zero")
    return _dec(-value if negative else value, scale)


def _number_to_edit(s: str) -> int | Decimal:
    """The number that a text gives to an edited field: 0 if anything but its sign is not made of digits."""
    negative, text = _split_sign(s)
    count = sum(map(_digit, text))
    if count > BINARY_ROOM:
        raise CobolError("more than 38 digits into an edited field")
    if not count or not _is_plain(text):
        return 0
    value = int("".join(filter(_digit, text)))
    return _dec(-value if negative else value, sum(map(_digit, text.partition(".")[2])))


def _unedit(s: str) -> int | Decimal:
    s = _pointed(s)
    digits = "".join(filter(_digit, s))
    decimals = sum(map(_digit, s.partition(".")[2]))
    value = int(digits or "0")
    negative = "-" in s or "C" in s  # measured: DB does not count
    if value and "." in s and not decimals:
        raise CobolError("point without decimals: the PICTURE would be needed")
    if negative and value == 0:
        raise CobolError("negative zero")
    return _dec(-value if negative else value, decimals)


def unedit(s):
    v = _unedit(s)
    if W.ws._ibm and "D" in s:  # DB is a negative sign too
        if v == 0:
            raise CobolError("negative zero")
        return -v
    if W.ws._ibm and not any(map(_digit, s)):
        raise CobolError("edited field without digits")
    return v


def unedit_as(s, pic, bwz):
    """The number of an edited field whose picture is `pic`. IBM describes no result for a text that this picture cannot give."""
    v = unedit(s)
    if "V" in pic:
        n, d = _num(v)
        v = _dec(n, d + _places_ibm(pic)[1])
    if W.ws._ibm and _edited(pic, bool(bwz), W.ws._comma, True)(*_num(v)) != s:
        raise CobolError("text that is not of the PICTURE of its edited field")
    return v


DIGITS_MAX = 38


class _Reader:
    """Reads a NUMVAL argument one character at a time."""

    def __init__(self, money: bool) -> None:
        self.money = money
        self.value = self.decimals = self.count = 0
        self.started = self.gap = self.pointed = False
        self.signed = self.negative = self.closed = False

    def take(self, c: str) -> bool:
        """Read one character; False when it cannot stand there."""
        if c == " ":
            self.gap = self.started
        elif _digit(c) and not self.gap and self.count < DIGITS_MAX:
            self.count, self.started = self.count + 1, True
            if not self.closed:
                self.value = self.value * 10 + int(c)
                self.decimals += self.pointed
        elif c == "." and not self.gap and not self.pointed:
            self.pointed = self.started = True
        elif c in "+-" and not self.signed:
            self.signed, self.negative = True, c == "-"
        else:
            return self.money and self._takes_money(c)
        return True

    def _takes_money(self, c: str) -> bool:
        if c == "$":
            return not self.started
        return c == "," and self.count > 0 and not self.gap and not self.pointed

    def close(self, more: bool) -> None:
        """Read CR or DB. Measured: at the very end of the text it leaves the number positive,
        and the digits that follow it are checked but not read."""
        self.signed, self.negative, self.closed = True, more, True


_USUAL = re.compile(r" *([+-]?)([0-9]*)(?:\.([0-9]*))? *")


def _read(s: str, money: bool) -> tuple[int, _Reader]:
    """The position of the first fault, 0 when there is none, and what was read."""
    r, i = _Reader(money), 0
    usual = _USUAL.fullmatch(s)  # a sign, digits, a point: the loop below would read the same, one character at a time
    if usual:
        sign, whole, decimals = usual.groups("")
        if 0 < len(whole) + len(decimals) <= DIGITS_MAX:
            r.value, r.decimals, r.count, r.negative = int(whole + decimals), len(decimals), len(whole) + len(decimals), sign == "-"
            return 0, r
    while i < len(s):
        if s[i] in "CD" and r.started and not r.signed:
            if s[i + 1 : i + 2] != {"C": "R", "D": "B"}[s[i]]:
                return i + 2, r
            i += 1
            r.close(i + 1 < len(s))
        elif not r.take(s[i]):
            return i + 1, r
        i += 1
    if r.count:
        return 0, r
    return len(s) + (s[-1:] != "$"), r


def _value(r: _Reader) -> int | Decimal:
    """Measured: the zeros that end the decimals are dropped."""
    n, s = r.value, r.decimals
    while s and n % 10 == 0:
        n, s = n // 10, s - 1
    return _dec(-n if r.negative else n, s)


# IBM mode: the two formats of the manuals, [sign] [$] number and [$] number [sign, CR or DB],
# with spaces between the parts and commas between digits only. Phases of the reading:
START, SIGNED, MONEY, WHOLE, COMMA, DECIMALS, GAP, CLOSED = range(8)
IBM_EXACT = 15  # digits that the default ARITH(COMPAT) converts exactly
IBM_DIGITS = 18  # digits that it allows


def _ibm_phase(phase: int, c: str, count: int, signed: bool, money: bool) -> int | None:
    """The phase after `c` ("C" stands for CR or DB), None when `c` cannot stand there."""
    read = count > 0 and phase in (WHOLE, DECIMALS, GAP)
    if c == " ":
        return phase if phase in (START, SIGNED, MONEY, CLOSED) else GAP if read else None
    if _digit(c):
        return DECIMALS if phase == DECIMALS else WHOLE if phase < DECIMALS else None
    if c == ".":
        return DECIMALS if phase <= WHOLE else None
    if c in "+-" and phase == START:
        return SIGNED
    if c in "+-C":
        return CLOSED if read and not signed else None
    if money and c == "$":
        return MONEY if phase <= SIGNED else None
    return COMMA if money and c == "," and phase == WHOLE else None


def _read_ibm(s: str, money: bool) -> tuple[int, _Reader]:
    """As _read, by the formats above."""
    r, phase, i = _Reader(money), START, 0
    while i < len(s):
        c = "C" if s[i : i + 2] in ("CR", "DB") else s[i] if s[i] != "C" else "?"
        after = _ibm_phase(phase, c, r.count, r.signed, money)
        if after is None:
            if any(x in s.upper() and x not in s for x in ("CR", "DB")):
                raise CobolError("CR or DB in lower case: the IBM rule was not established")
            return i + 1, r
        phase = after
        if _digit(c):
            r.count, r.value = r.count + 1, r.value * 10 + int(c)
            r.decimals += phase == DECIMALS
        elif c in "+-C":
            r.signed, r.negative = True, c != "+"
        i += 2 if c == "C" else 1
    if r.count > IBM_DIGITS:
        raise CobolError("more digits than ARITH(COMPAT) allows")
    return 0 if r.count and phase != COMMA else len(s) + 1, r


def _ibm_number(s: str, money: bool) -> int | Decimal:
    fault, r = _read_ibm(s, money)
    if fault:
        raise CobolError("NUMVAL of a text that is not a number")
    if r.count > IBM_EXACT:
        raise CobolError("more digits than ARITH(COMPAT) converts exactly")
    return _value(r)


def numval(s: str) -> int | Decimal:
    s = _pointed(s)
    if W.ws._ibm:
        return _ibm_number(s, False)
    fault, r = _read(s, False)
    return 0 if fault else _value(r)


def numval_c(s: str) -> int | Decimal:
    s = _pointed(s)
    if W.ws._ibm:
        return _ibm_number(s, True)
    fault, r = _read(s, True)
    if fault and not s.strip(" $"):
        return 0  # measured: an amount left blank is zero
    if fault:
        raise CobolError("NUMVAL-C of a text that is not an amount")
    return _value(r)


def test_numval(s: str) -> int:
    s = _pointed(s)
    if not W.ws._ibm:
        return _read(s, False)[0]
    fault, _ = _read_ibm(s, False)
    # IBM, APAR PH12484: a text without any digit is reported after its end
    return len(s) + 1 if fault and not any(map(_digit, s)) else fault


def numval_c_error(s: str) -> int:
    s = _pointed(s)
    return int((_read_ibm(s, True) if W.ws._ibm else _read(s, True))[0] != 0)


def is_numeric(s):
    s = _text(s)
    return bool(s or not W.ws._ibm) and all("0" <= c <= "9" for c in s)


def is_class(s, chars):
    """SPECIAL-NAMES CLASS: all the characters are among `chars`."""
    return all(c in chars for c in _text(s))


def edit_text(v, mask):
    """MOVE to an alphanumeric-edited field: `mask` is its picture, where B, 0 and / are inserted."""
    s = iter(_fit(v, sum(c not in "B0/" for c in mask)).decode("latin-1"))
    return "".join(" " if c == "B" else c if c in "0/" else next(s) for c in mask)


def is_alpha(s):
    return all(c == " " or "a" <= c <= "z" or "A" <= c <= "Z" for c in _text(s))


def is_upper(s):
    return all(c == " " or "A" <= c <= "Z" for c in _text(s))


def is_lower(s):
    return all(c == " " or "a" <= c <= "z" for c in _text(s))


# -- program state ------------------------------------------------------------------------------------
class _World:
    ws: "Any" = None  # the storage of the program that runs
    paras: "Any" = []
    now = date = None  # the instant of the run, and FUNCTION CURRENT-DATE
    outside = None  # what answers EXEC SQL and EXEC CICS
    terminal = None  # what answers a DISPLAY or an ACCEPT with a position (terminal.py)
    line = b""  # the screen line in progress: see _Screen
    whole = True  # is the start of that line still in `line`?
    arg = 0  # the last argument of the command line that was read


W = _World()


def is_numeric_field(loc):
    k = loc.info.kind
    if isinstance(k, Num) and k.usage == "comp3":
        h = W.ws._mem[loc.off : loc.off + k.size].hex()
        return h[:-1].isdigit() and h[-1] in ("cd" if k.signed else "f")
    try:
        _get_num(k, W.ws._mem[loc.off : loc.off + k.size])
        return True
    except CobolError:
        return False


def _minus_zero(k):
    """Zero with a minus sign, which no calculation gives; none in a binary field."""
    zeros = b"0" * (k.size - 1)
    return {"disp": zeros + b"p", "lead": b"p" + zeros, "sepT": zeros + b"-", "sepL": b"-" + zeros, "comp3": bytes(k.size - 1) + b"\r"}.get(k.usage)


def moved(source, target):
    """The bytes of `target` after a MOVE from `source`: two numbers with a sign, DISPLAY or COMP-3.

    GnuCOBOL copies the sign apart from the digits, so that a zero can keep a minus. Between two COMP-3 of
    other sizes it looks at the number instead, once its decimals are cut."""
    k, a = target.info.kind, source.info.kind
    if not (isinstance(k, Num) and isinstance(a, Num) and k.signed and a.signed):
        raise CobolError("numbers with a sign expected")
    b = bytes(W.ws._mem[source.off : source.off + a.size])
    if not W.ws._ibm and _can_be_raw(a) and _is_raw(a, b):
        return _raw_moved(k, Raw(a.scale, b, True)).decode("latin-1")
    digits = None if W.ws._ibm else _unsigned_packed(a, b)
    if digits and (k.usage, k.digits, k.scale) == ("comp3", a.digits, a.scale):
        return b.decode("latin-1")
    n = int(digits) if digits else _get_num(a, b)
    minus = n < 0 or b == _minus_zero(a)
    n = n * 10 ** (k.scale - a.scale) if k.scale >= a.scale else _tdiv(n, 10 ** (a.scale - k.scale))
    if k.usage == a.usage == "comp3" and (k.digits, k.scale) != (a.digits, a.scale):
        minus = n < 0
    kept = _minus_zero(k) if minus and n % 10**k.digits == 0 else None
    return (kept or _put_num(k, n)).decode("latin-1")


def _now():
    """The clock is read once: a run sees a single instant."""
    if W.now is None:
        W.now = time.localtime()
    return W.now


def clock(u):
    t = _now()
    return {
        "DATE8": time.strftime("%Y%m%d", t),
        "DATE6": time.strftime("%y%m%d", t),
        "DAY7": time.strftime("%Y%j", t),
        "DAY5": time.strftime("%y%j", t),
        "TIME": time.strftime("%H%M%S", t) + "00",
        "DAY-OF-WEEK": str(t.tm_wday + 1),
    }[u]


def environment(name):
    return os.environ.get(name.rstrip(" ")) or " "


def has_environment(name):
    return name.rstrip(" ") in os.environ


def set_environment(name, value):
    """SET ENVIRONMENT. The names that begin with COB set how GnuCOBOL runs, and TZ its clock."""
    name, value = name.rstrip(" "), value.rstrip(" ")
    if not name or any(not " " <= c <= "~" for c in name + value) or "=" in name or name[:3] == "COB" or name == "TZ":
        raise CobolError("value of an environment variable")
    os.environ[name] = value


def command_line():
    return " ".join(sys.argv[1:]) or " "


def argument_count():
    return len(sys.argv) - 1


def accept_argument(loc):
    """ACCEPT ... FROM ARGUMENT-VALUE: the next argument; without any, the field is unchanged and the result is false."""
    W.arg += 1
    if W.arg < len(sys.argv):
        _put_text(loc, sys.argv[W.arg])
    return W.arg < len(sys.argv)


def argument_position(n):
    """DISPLAY n UPON ARGUMENT-NUMBER: the argument that the next ACCEPT ... FROM ARGUMENT-VALUE gives."""
    if 0 <= _integer(n) < len(sys.argv):
        W.arg = n - 1


RAND_MAX = 2**31 - 1


def _rand_seed(seed):
    """Last 31 terms of the additive generator x[i] = x[i-3] + x[i-31] mod 2**32, oldest first."""
    x = [seed or 1]
    while len(x) < 31:
        x.append(16807 * x[-1] % RAND_MAX)
    x = x[3:] + x[:3]
    for _ in range(310):
        x = _rand_next(x)
    return x


def _rand_next(x):
    return x[1:] + [(x[28] + x[0]) % 2**32]


_rand = []


def draw(loc, seed):
    """Store the next integer of the sequence in loc, restarting it when a seed is given."""
    global _rand
    if seed is not None:
        n, s = _num(seed)
        whole = max(0, _chop(n, 10**s))
        if whole >= RAND_MAX:
            raise CobolError("RANDOM seed too large")
        _rand = _rand_seed(whole)
    elif not _rand:
        _rand = _rand_seed(1)
    _rand = _rand_next(_rand)
    _put_int(loc, _rand[-1] >> 1)


def drawn(n):
    """n / (2**31 - 1) as the nearest binary64 number, written out exactly."""
    if n == 0:
        return 0
    m, e = n, 0
    while m < RAND_MAX * 2**52:
        m, e = 2 * m, e + 1
    q, r = divmod(m, RAND_MAX)
    if 2 * r > RAND_MAX:  # RAND_MAX is odd: no tie
        q += 1
    return _dec(*_tidy(q * 5**e, e))


def sleep(n, per_second):
    """C$SLEEP, CBL_OC_NANOSLEEP"""
    sys.stdout.flush()
    time.sleep(max(0, float(n) / per_second))


#: commands that touch no file, and the characters that would let another command run
_NO_FILES = {"clear", "cls", "color", "echo", "pause", "printf", "sleep", "stty", "tput"}
_SHELL = set("<>|&;`$()\n")


def _put_end(loc, n):
    """The end of a command, cut to the digits of the field as by MOVE."""
    if loc.info.kind.usage in ("comp5", "index"):
        _put_int(loc, n)
    else:
        W.ws._store(loc.info, loc.off, "value", n)


def run_command(loc, command):
    """CALL "SYSTEM": runs a shell command, and stores in loc how it ended, as wait() says it (256 times the exit code)."""
    c = _text(command).rstrip(" \0")
    if not c:
        _put_end(loc, 1)
        return
    if len(c) > 4096 or "\0" in c:
        raise CobolError("shell command")
    if c.lstrip(" ").partition(" ")[0] not in _NO_FILES or _SHELL & set(c):
        if any(f.mode not in (None, "locked") for f in W.ws._files.values()):
            raise CobolError("shell command while a file is open")
    if not W.whole:
        raise CobolError("shell command in the middle of a long screen line")
    sys.stdout.flush()
    if W.terminal:
        W.terminal.leave()
    _put_end(loc, os.system(c.encode("latin-1")))
    if W.terminal:
        W.terminal.back()


def _routine_path(name):
    """The file named in the CALL of a system routine: the name ends at a zero byte, or at the spaces that end the field."""
    s, cut, _ = _text(name).partition("\0")
    if not cut:
        s = s.rstrip(" ")
    if not s or len(s) > 255 or s[-1] == " " or set(s) & set("\"'\\"):
        raise CobolError("file name of a system routine")
    return _path(s)


def _copy(a, b):
    if a == b or os.path.isdir(a) or os.path.isdir(b):
        raise CobolError("copy of a file to itself, or of a directory")
    try:
        with open(a, "rb") as source, open(b, "wb") as target:
            while block := source.read(1 << 16):
                target.write(block)
    except OSError:
        return -1
    return 0


def _change(change, *names):
    try:
        change(*names)
    except OSError:
        return 128
    return 0


def system_routine(loc, name, a, b):
    """CBL_RENAME_FILE and the like: stores in loc how the routine ended."""
    if name == "C$GETPID":
        _put_end(loc, os.getpid())
        return
    if any(f.mode not in (None, "locked") for f in W.ws._files.values()):
        raise CobolError("system routine while a file is open")
    a = _routine_path(a)
    if name == "CBL_RENAME_FILE":
        end = _change(os.replace, a, _routine_path(b))
    elif name == "CBL_COPY_FILE":
        end = _copy(a, _routine_path(b))
    else:
        end = _change({"CBL_DELETE_FILE": os.unlink, "CBL_CREATE_DIR": os.mkdir, "CBL_DELETE_DIR": os.rmdir, "DELETE FILE": os.unlink}[name], a)
        if name == "DELETE FILE" and end and os.path.exists(a):
            raise CobolError("file that cannot be deleted")
    _put_end(loc, end)


def bind(name, loc):
    W.ws._bind(name, loc)


def unbind(name):
    """The CALL has no argument for the LINKAGE item `name`."""
    for i in W.ws._linked[name][0]:
        i.end = None


def current_date():
    if W.date is None:
        W.date = time.strftime("%Y%m%d%H%M%S", _now()) + "00" + time.strftime("%z", _now())
    return W.date


class _Screen:
    """Standard output. As with GnuCOBOL, a line in progress only goes out at its end, or when a terminal waits for an
    answer: a shell command run in the meantime writes before it."""

    @staticmethod
    def write(b):
        _no_terminal()
        b = W.line + b
        end = b.rfind(b"\n") + 1
        W.whole = W.whole or end > 0
        if len(b) - end > 1000:  # the buffer of the C library would soon be full
            W.whole, end = False, len(b)
        sys.stdout.buffer.write(b[:end])
        W.line = b[end:]

    @staticmethod
    def flush():
        sys.stdout.buffer.write(W.line)
        W.line = b""
        sys.stdout.flush()


def _print(s):
    _Screen.write(s.encode("latin-1"))


def _no_terminal():
    if W.terminal and W.terminal.window:
        raise CobolError("a statement for lines while a screen is shown")


def _question():
    """Before the program waits for a line: a person must see the question."""
    _no_terminal()
    if W.line and sys.stdout.isatty():
        _Screen.flush()


def display(*v):
    try:
        s = "".join(v)
    except TypeError:  # a figurative constant
        s = "".join(map(_text, v))
    if W.terminal:
        _no_terminal()
    sys.stdout.buffer.write(W.line + (s + "\n").encode("latin-1"))  # the line is finished: all of it goes out
    W.line, W.whole = b"", True


def display_error(*v):
    _no_terminal()
    sys.stdout.flush()
    sys.stderr.buffer.write(("".join(map(_text, v)) + "\n").encode("latin-1"))
    sys.stderr.flush()


def display_no_advancing(*v):
    _print("".join(map(_text, v)))


def _typed_zero(k, s, whole):
    """The bytes of a zero typed with a minus sign, which it keeps in a field that can hold it; None for another text."""
    negative, text = _split_sign(s)
    if not negative or _fill(text, whole, k.scale):
        return None
    zero = _minus_zero(k) if k.signed else None
    if zero and not _is_plain(text):
        raise CobolError("negative zero")
    return (zero or _put_num(k, 0)).decode("latin-1")


def _put_text(loc, s):
    """MOVE of characters to any elementary field or group."""
    info, k = loc.info, loc.info.kind
    if type(s) is str and info.end is not None and (k is None or type(k) is Text and not k.right):
        W.ws._mem[loc.off : loc.off + info.size] = s[: info.size].ljust(info.size).encode("latin-1")
    elif k is None or isinstance(k, Text):
        W.ws._store(loc.info, loc.off, "raw" if k is None else "value", s or " ")
    elif isinstance(k, Num):
        i = k.digits - k.scale if k.usage in _ZONED else 38 - k.scale
        empty = "0" if W.ws._ibm and k.usage in _ZONED else " "
        zero = None if W.ws._ibm else _typed_zero(k, _pointed(s or empty), i)
        W.ws._store(loc.info, loc.off, "raw" if zero else "value", zero or text_to_num(s or empty, i, k.scale))
    elif isinstance(k, Edited) and not W.ws._ibm:
        W.ws._store(loc.info, loc.off, "value", _number_to_edit(_pointed(s)))
    else:
        raise CobolError("text into an edited field" if isinstance(k, Edited) else "text into a floating-point field")


def _put_int(loc, n):
    """A counter or a position. GnuCOBOL and IBM do not say, or not alike, what is left of one that is too large."""
    if not _fits(loc.info.kind, n * 10**loc.info.kind.scale):
        raise CobolError("counter over its PICTURE")
    _ways(loc.info)[1](None, n, loc.off)


def _put_place(loc, n):
    """The place that STRING and UNSTRING reached, or the length of a piece. GnuCOBOL cuts it to the digits of the field."""
    (_put_int if W.ws._ibm else _put_end)(loc, n)


def _ways(info):
    """load(off) and store(_, v, off) for the value of an item."""
    if info.ways is None:
        info.ways = W.ws._access(info, "value")
    return info.ways


def _get_int(loc):
    try:
        v = _ways(loc.info)[0](loc.off)
    except CobolError:
        v = W.ws._load(loc.info, loc.off, "value")
    if type(v) is not int:
        raise CobolError("integer expected")
    if abs(v) >= 2**31:
        raise CobolError("counter over 2^31")
    return v


def _typed():
    """The next line of the input. On Windows a line ends with \\r\\n, and the C library gives \\n to a COBOL program."""
    _question()
    line = sys.stdin.buffer.readline()
    return line[:-2] + b"\n" if os.linesep == "\r\n" and line.endswith(b"\r\n") else line


def accept(loc):
    """False if the input ends before the end of the line."""
    line = _typed().decode("latin-1")
    whole = line.endswith("\n")
    line = line[:-1] if line.endswith("\n") else line or " "
    k = loc.info.kind
    if isinstance(k, Num) and k.usage in _ZONED:
        line = line[: k.size]
    _put_text(loc, line)
    return whole


def accept_raw(loc):
    """IBM: the characters of an 80-byte record, not converted."""
    if loc.info.size > 80:
        raise CobolError("ACCEPT of more than 80 characters")
    line = _typed().rstrip(b"\n")
    W.ws._mem[loc.off : loc.off + loc.info.size] = line[: loc.info.size].ljust(loc.info.size)


def accept_omitted():
    """ACCEPT OMITTED: waits for the end of a line."""
    _question()
    sys.stdin.buffer.readline()


class Passed:
    """An argument of a command: its bytes, and the field they come from (None for a literal or an expression)."""

    def __init__(self, data, info=None):
        self.data, self.info = data, info


class _FileDetails:
    """CBL_CHECK_FILE_EXIST: how it ended, then the size of the file and when it was changed, in binary."""

    @staticmethod
    def ask(_, given, __):
        name = given[0].data.decode("latin-1")
        if not name.partition("\0")[0].rstrip(" "):
            return False, [b"000000035", None]
        path = _routine_path(name)
        if any(f.mode not in (None, "locked") and f.path == path for f in W.ws._files.values()):
            raise CobolError("details of an open file")
        try:
            found = os.stat(path)
        except OSError:
            return False, [b"000000035", None]
        t = time.localtime(found.st_mtime)
        details = found.st_size.to_bytes(8, "big") + bytes([t.tm_mday, t.tm_mon]) + t.tm_year.to_bytes(2, "big")
        return False, [b"000000000", details + bytes([t.tm_hour, t.tm_min, t.tm_sec, 0])]


def exchange(command, n, *args):
    """EXEC SQL, EXEC CICS, full-screen statements: sends a command with its `n` first arguments to `W.outside`, and fills the others with the
    answer. Returns True if the program ends there. `W.outside.ask(command, arguments, areas)` returns
    (ends, [bytes or None for each area]). It is made by the
    `module:function` named in the environment variable COBOLEAN_OUTSIDE, unless the caller has set it."""
    given = []
    for a in args[:n]:
        if isinstance(a, Loc):
            given.append(Passed(bytes(W.ws._mem[a.off : a.off + a.info.size]), a.info))
        elif isinstance(a, str):
            given.append(Passed(a.encode("latin-1")))
        elif type(a) is int:
            given.append(Passed(b"%d" % a))
        else:
            raise CobolError("argument of a command")
    if command.startswith("SCREEN "):
        try:
            W.terminal = W.terminal or importlib.import_module("terminal").Terminal()
        except ImportError as e:  # not beside the program, or no curses, as on Windows
            raise CobolError(f"no terminal for a full screen ({e})") from None
    elif W.outside is None and command != "FILE DETAILS":
        name = os.environ.get("COBOLEAN_OUTSIDE")
        if not name:
            raise CobolError("no answer to a command")
        module, _, factory = name.partition(":")
        W.outside = getattr(importlib.import_module(module), factory)()
    world: Any = W.terminal if command.startswith("SCREEN ") else _FileDetails if command == "FILE DETAILS" else W.outside
    ends, areas = world.ask(command, given, [a.info for a in args[n:]])
    if len(areas) != len(args) - n:
        raise CobolError("answer to a command")
    for a, b in zip(args[n:], areas, strict=False):
        if b is not None:
            if len(b) > a.info.size:
                raise CobolError("answer longer than the field")
            W.ws._mem[a.off : a.off + len(b)] = b
    return ends


def past_end():
    """IBM: a main program that runs past its last statement is terminated (IGZ0037S)."""
    raise FatalError("the program ran past its last statement")


def call_unknown():
    """CALL of a name that is not among the literals of the source."""
    raise CobolError("CALL of a program whose name is not in the source")


def call_external(name):
    """CALL of a program that was not translated: GnuCOBOL stops when it does not find it.
    To run the program for real, replace this call by the Python function that does the work."""
    raise FatalError(f"program {name!r} not found")


def reset(*names):
    """The initial values again (CANCEL, INITIAL, LOCAL-STORAGE)."""
    for n in names:
        W.ws._init(W.ws._tops[n], W.ws._items[n].off, True)


def initialize(loc):
    """INITIALIZE gives the same bytes each time: they are kept, by places from the start of the item."""
    st, info, base = W.ws, loc.info, loc.off
    if info.spans is None:
        info.spans = _initialized(st, info, base)
        return
    for at, b in info.spans:
        st._mem[base + at : base + at + len(b)] = b


def _initialized(st, info, base):
    """Does INITIALIZE, and tells what it wrote."""
    spans = []

    def go(info, off):
        k = info.kind
        if k is None:
            o = off
            for c in info.children:
                if c.redefines:
                    continue
                ci = st._items[c.name]
                for _ in range(max(1, c.occurs)):
                    go(ci, o)
                    o += ci.size
        elif info.name[:7] == "filler_":
            pass
        else:
            if isinstance(k, Text):
                st._mem[off : off + k.size] = b" " * k.size
            else:
                st._put(k, off, 0, "value")
            if spans and spans[-1][1] == off - base:
                spans[-1][1] += k.size
            else:
                spans.append([off - base, off - base + k.size])

    go(info, base)
    return [(a, bytes(st._mem[base + a : base + b])) for a, b in spans]


# STRING / UNSTRING / INSPECT ------------------------------------------------------------------------
def string_into(dst, ptr, *parts):
    return _string(dst.off, dst.info.size, ptr, parts)


def string_into_part(dst, start, length, ptr, *parts):
    """STRING ... INTO field(start:length)."""
    if not part(W.ws._load(dst.info, dst.off, "text"), start, length):
        raise CobolError("STRING into no character")
    return _string(dst.off + start - 1, length, ptr, parts)


def _string(at, size, ptr, parts):
    first = off = 0 if ptr is None else _get_int(ptr) - 1
    if not 0 <= off < size:
        return False
    ok, taken = True, []
    for s, d in zip(parts[::2], parts[1::2], strict=False):
        s = _text(s)
        if d is not None:
            i = s.find(_text(d))
            s = s if i < 0 else s[:i]
        t = s[: size - off]
        taken.append(t)
        off += len(t)
        if len(t) < len(s):
            ok = False
            break
    W.ws._mem[at + first : at + off] = "".join(taken).encode("latin-1")
    if ptr is not None:
        _put_place(ptr, off + 1)
    return ok


def _delimiter(s):
    if not (s := _text(s)):
        raise CobolError("empty delimiter")
    return s


def unstring(src, ptr, tally, ndelims, *rest):
    src = _text(src)
    dl = [(rest[2 * i], _delimiter(rest[2 * i + 1])) for i in range(ndelims)]
    into = rest[2 * ndelims :]
    off = 0 if ptr is None else _get_int(ptr) - 1
    if not 0 <= off < len(src):
        return False
    n = 0
    for k in range(0, len(into), 3):
        dst, dlm, cnt = into[k : k + 3]
        if off >= len(src):
            break
        if not dl:
            kd = dst.info.kind
            w = min(kd.digits if isinstance(kd, Num) and kd.usage in ("sepT", "sepL") else dst.info.size, len(src) - off)
            piece, found = src[off : off + w], None
            off += w
        else:
            found, end = None, len(src)
            for al, d in dl:
                p = src.find(d, off, end + len(d) - 1)  # only before the delimiter already found: at the same place, the first one wins
                if p >= 0:
                    found, every, end = d, al, p
            piece, off = src[off:end], end
            if found is not None:
                off += len(found)
                while every and src.startswith(found, off):
                    off += len(found)
        _put_text(dst, piece)
        n += 1
        if dlm is not None:
            if found is not None:
                _put_text(dlm, found)
            elif isinstance(dlm.info.kind, Num):
                _put_int(dlm, 0)
            else:
                W.ws._store(dlm.info, dlm.off, "raw", " ")
        if cnt is not None:
            _put_place(cnt, len(piece))
    if tally is not None:
        _put_int(tally, _get_int(tally) + n)
    if ptr is not None:
        _put_place(ptr, off + 1)
    return off >= len(src)


def _bounds(s, before, after):
    a, b = 0, len(s)
    if before is not None:
        i = s.find(_text(before))
        b = b if i < 0 else i
    if after is not None:
        i = s.find(_text(after), a, b)
        a = b if i < 0 else i + len(_text(after))
    return a, b


def trailing(s: str, taken: list[bool], pattern: str, start: int, end: int) -> list[int]:
    """Where `pattern` stands, repeated, at the end of s[start:end].

    Positions marked in `taken` belong to an earlier clause: an occurrence there is passed over,
    one character at a time, without being kept. The positions kept are marked in turn.

    Measured: when the repeated pattern reaches the beginning of the area, the compiled program
    compares once more, before the area, unless exactly one character is missing there. What it
    finds depends on the neighbouring memory, so a comparison that could succeed stops here.
    """
    size = len(pattern)
    if end - start < size:
        return []
    kept, at = [], end - size
    while at >= start and s[at : at + size] == pattern:
        if any(taken[at : at + size]):
            at -= 1
        else:
            kept.append(at)
            at -= size
    if at < start - 1 and _may_match(s, pattern, at):
        raise CobolError("INSPECT TRAILING whose pattern fills the area")
    for i in kept:
        taken[i : i + size] = [True] * size
    return kept


def _may_match(s: str, pattern: str, at: int) -> bool:
    """Could `pattern` stand at `at`, the characters before the text being unknown?"""
    return all(i < 0 or s[i] == c for i, c in enumerate(pattern, at))


def _matches(s, mark, mode, pat, a, b):
    """Positions where `pat` is found and not yet marked (marks them)."""
    n, out = len(pat), []
    if n > b - a:
        return out
    if mode == "characters":
        out = [i for i in range(a, b) if not mark[i]]
        mark[a:b] = [True] * (b - a)
        return out
    if not pat:
        raise CobolError("INSPECT of an empty pattern")  # GnuCOBOL does not end
    if mode == "trailing":
        return trailing(s, mark, pat, a, b)
    i = a
    while i + n <= b:
        if s[i : i + n] == pat:
            if not any(mark[i : i + n]):
                mark[i : i + n] = [True] * n
                out.append(i)
                i += n - 1
                if mode == "first":
                    break
        elif mode == "leading":
            break
        i += 1
    return out


def inspect_tally(what, *args):
    """`what`: a field, or a text (reference modification, function)."""
    s = what if isinstance(what, str) else W.ws._load(what.info, what.off, "text")
    mark = [False] * len(s)
    for k in range(0, len(args), 5):
        cnt, mode, pat, before, after = args[k : k + 5]
        a, b = _bounds(s, before, after)
        n = len(_matches(s, mark, mode, "" if pat is None else _text(pat), a, b))
        if n:
            _put_int(cnt, _get_int(cnt) + n)


def _replace(s, args):
    mark, out = [False] * len(s), list(s)
    for k in range(0, len(args), 5):
        mode, pat, by, before, after = args[k : k + 5]
        a, b = _bounds(s, before, after)
        pat = "" if pat is None else _text(pat)
        if mode == "characters":
            for i in _matches(s, mark, mode, "", a, b):
                out[i] = _text(by)[0]
            continue
        if isinstance(by, ALL):
            by = _fit(by, len(pat)).decode("latin-1")
        if len(by) != len(pat):
            raise CobolError("INSPECT REPLACING sizes")
        for i in _matches(s, mark, mode, pat, a, b):
            out[i : i + len(pat)] = by
    return "".join(out).encode("latin-1")


def inspect_replace(loc, *args):
    s = W.ws._load(loc.info, loc.off, "text")
    W.ws._mem[loc.off : loc.off + len(s)] = _replace(s, args)


def inspect_replace_part(loc, start, length, *args):
    """INSPECT of field(start:length)."""
    s = part(W.ws._load(loc.info, loc.off, "text"), start, length)
    a = loc.off + start - 1
    W.ws._mem[a : a + length] = _replace(s, args)


def _convert(s, frm, to, before, after):
    frm = _text(frm)
    to = _fit(to, len(frm)).decode("latin-1") if isinstance(to, ALL) else to
    if len(frm) != len(to):
        raise CobolError("INSPECT CONVERTING sizes")
    a, b = _bounds(s, before, after)
    table: dict[str, str] = {}
    for x, y in zip(frm, to, strict=False):
        table.setdefault(x, y)
    return (s[:a] + "".join(table.get(c, c) for c in s[a:b]) + s[b:]).encode("latin-1")


def inspect_convert(loc, frm, to, before, after):
    s = W.ws._load(loc.info, loc.off, "text")
    W.ws._mem[loc.off : loc.off + len(s)] = _convert(s, frm, to, before, after)


def inspect_convert_part(loc, start, length, frm, to, before, after):
    """INSPECT of field(start:length)."""
    s = part(W.ws._load(loc.info, loc.off, "text"), start, length)
    a = loc.off + start - 1
    W.ws._mem[a : a + length] = _convert(s, frm, to, before, after)


def sort_table(first, n, *keys):
    """SORT of a table; `first`: its first element. The sort is stable, as the qsort of the GNU C library."""
    z, a, mem = first.info.size, first.off, W.ws._mem
    rows = [bytes(mem[a + i * z : a + i * z + z]) for i in range(n)]
    for i in range(len(keys) - 2, -1, -2):
        rows.sort(key=_key_of(keys[i + 1], a), reverse=keys[i] == "desc")
    mem[a : a + n * z] = b"".join(rows)


# files ----------------------------------------------------------------------------------------------
class FatalError(CobolError):
    """An I/O error that nobody handles: GnuCOBOL stops the program."""


def _status(f, code, handled=""):
    """`handled`: the class of errors that the statement handles (1: AT END, 2: INVALID KEY)."""
    f.code = code
    if f.status:
        info = W.ws._items[f.status]
        if info.size == 2 and info.end is not None:
            W.ws._mem[info.off : info.off + 2] = code.encode()
        else:
            W.ws._store(info, info.off, "raw", code)
    elif code[0] not in "0" + handled and not f.declared:
        if W.ws._ibm and f.org == "indexed" and (f.mode in (None, "locked") or code == "41"):
            raise CobolError("error on a closed VSAM file")  # IBM does not always stop there
        raise FatalError("file status " + code)
    return code[0] == "0"


def at_end(name):
    return _file(name).code[0] == "1"


def invalid_key(name):
    return _file(name).code[0] == "2"


def failed(name):
    return _file(name).code[0] != "0"


def opened_as(name, mode):
    return _file(name).opened == mode


def several_files():
    """An error on the last file of OPEN or CLOSE a b c, with USE procedures: GnuCOBOL runs one procedure per file."""
    raise CobolError("error on a statement about several files")


def file_error(name):
    """No USE procedure for this error: it stops the program, unless the file has a FILE STATUS."""
    f = _file(name)
    if not f.status and f.code[0] != "0":
        raise FatalError("file status " + f.code)


def _file(name):
    return W.ws._files[name]


def _area(f):
    return W.ws._items[f.record]


def _path(s):
    """File named by ASSIGN. It stops if GnuCOBOL would find the name of the file in an environment variable.

    Two spellings of one path give the same text. A path that the model cannot place stops."""
    if any(not " " <= c <= "~" for c in s):
        raise CobolError("file name with a character outside printable ASCII")
    parts = s.replace("\\", "/").split("/")
    root = "/" if parts[0] == "" else ""
    if parts[-1] in ("", ".", ".."):
        raise CobolError("path without a file name")
    first = "" if parts[0] in (".", "..") else parts[0].replace(".", "_")
    for v in ("DD_" + first, "dd_" + first, first, "COB_FILE_PATH"):
        if parts[0] and (first or v == "COB_FILE_PATH") and os.environ.get(v):
            raise CobolError("the environment variable " + v + " changes the name of the file " + s)
    parts = [p for p in parts if p not in ("", ".")]
    if any(p.startswith("$") for p in parts):
        raise CobolError("path that an environment variable can change")
    climbs = 0
    while parts[climbs] == "..":
        climbs += 1
    if ".." in parts[climbs:] or root and climbs:
        raise CobolError("path with .. after its start")
    if root and parts[0] == "dev":
        raise CobolError("device")
    return root + "/".join(parts)


def _check_place(path, mode):
    if os.path.isdir(path):
        raise CobolError("open a directory")
    folder = os.path.dirname(path)
    while folder and folder != "/" and not os.path.exists(folder):
        folder = os.path.dirname(folder)
    if mode != "output" and folder and not os.path.isdir(folder):
        raise CobolError("path through a file")


def _make_empty(f, path):
    if f.org == "indexed" and os.path.exists(path):
        _Indexed(f, path, "input")  # it stops rather than destroy a file of another kind
    open(path, "wb").close()


def _open(name, mode, check):
    f = _file(name)
    handled = "" if check else "123456789"
    if f.mode:
        _status(f, "38" if f.mode == "locked" else "41", handled)
        return
    f.eof = f.bof = f.done = f.absent = f.newline = f.lost = False
    f.first, f.last_key, f.opened = 2, None, mode
    if f.assign in ("<stdin>", "<stdout>"):
        if (mode == "input") != (f.assign == "<stdin>") or mode not in ("input", "output"):
            _status(f, "30", handled)
            return
        f.handle, f.mode = sys.stdin.buffer if mode == "input" else _Screen, mode
        _status(f, "00", handled)
        return
    if f.assign_to:
        info = W.ws._items[f.assign_to]
        path = W.ws._load(info, info.off, "text").rstrip(" \0")
    else:
        path = f.assign
    if not path:
        _status(f, "31", handled)
        return
    path = os.fsdecode(_path(path).encode("latin-1"))
    _check_place(path, mode)
    f.path, code = path, "00"
    if mode == "output" and f.optional and f.org == "line" and not W.ws._ibm and not os.path.exists(path):
        code = "05"
    if not os.path.exists(path) and mode != "output":
        if not f.optional:
            _status(f, "35", handled)
            return
        code = "05"
        if mode == "input":
            f.handle, f.mode, f.absent = None, mode, True
            _status(f, code, handled)
            return
    if mode == "io" and f.org == "line":
        _status(f, "37", handled)
        return
    if not os.path.isdir(os.path.dirname(path) or "."):
        if mode == "io" and (f.org != "indexed" or W.ws._ibm):
            raise CobolError("OPEN I-O of an optional file in a missing directory")
        _status(f, "30", handled)
        return
    if any(
        g is not f and g.mode not in (None, "locked") and not g.absent and g.path == path and (mode, g.mode) != ("input", "input") for g in W.ws._files.values()
    ):
        raise CobolError("two files open on the same path")
    try:
        if mode == "io" and code == "05" or f.org == "indexed" and (mode == "output" or code == "05"):
            _make_empty(f, path)
        if f.org == "indexed":
            open(path, "rb" if mode == "input" else "r+b").close()  # the right to do so
            f.handle = None
            f.index = _Indexed(f, path, mode)
        else:
            f.handle = open(path, {"input": "rb", "output": "wb", "extend": "ab", "io": "r+b"}[mode])
    except PermissionError:
        _status(f, "30" if f.org == "indexed" else "37", handled)
        return
    except OSError:
        raise CobolError("cannot open")
    f.mode = mode
    _status(f, code, handled)


def open_input(name, check):
    _open(name, "input", check)


def open_output(name, check):
    _open(name, "output", check)


def open_extend(name, check):
    _open(name, "extend", check)


def open_io(name, check):
    _open(name, "io", check)


def _finish(f):
    if f.org == "indexed":
        if not f.absent and f.index.changed:
            f.index.save()
    elif f.handle:
        if f.newline and f.assign != "<stdout>":  # the screen gets no end of line
            f.handle.write(b"\n")
        if f.assign[:1] != "<":
            f.handle.close()
    f.mode = None


def _close(name, check, code="00", locked=False, stays=False):
    f = _file(name)
    f.done = False
    if f.mode == "locked":
        raise CobolError("CLOSE of a locked file")
    if not f.mode:
        _status(f, "42", "" if check else _ALL)
        return
    special = f.assign[:1] == "<"
    if special or f.absent:
        code = "00"
    if not stays or special or f.absent:
        _finish(f)
        if locked and not special:
            f.mode = "locked"
    _status(f, code)


def close(name, check=1):
    _close(name, check)


def close_lock(name, check=1):
    """CLOSE ... LOCK: the program cannot open the file again."""
    _close(name, check, locked=True)


def close_no_rewind(name, check=1):
    if _file(name).org == "indexed" and W.ws._ibm:
        raise CobolError("CLOSE WITH NO REWIND of an indexed file")
    _close(name, check, code="00" if _file(name).org == "indexed" else "07")


def close_unit(name, check=1):
    """CLOSE ... UNIT: nothing to change on a disk, the file stays open."""
    _close(name, check, code="07", stays=True)


def _depending(f, size):
    if f.depending:
        info = W.ws._items[f.depending]
        W.ws._store(info, info.off, "value", size)


def _header(f):
    """The length before a record of variable size counts its own 4 bytes on IBM."""
    return 4 if W.ws._ibm else 0


def _read_next(f):
    """The next record -> (status, record bytes, length)."""
    size = _area(f).size
    if f.org == "line":
        if f.assign == "<stdin>":
            _question()
        line = f.handle.readline()
        if not line.strip(b"\r"):  # carriage returns alone at the end of the file are no line
            return "10", b"", 0
        line = line.rstrip(b"\n").replace(b"\r", b"")[:size]
        return "00", line.ljust(size), len(line)
    if f.varying:
        h = f.handle.read(4)
        if len(h) not in (0, 4):
            raise CobolError("short record")
        if not h:
            return "10", b"", 0
        size = h[0] * 256 + h[1] - _header(f)
        if size < 0:
            raise CobolError("record descriptor")
        if size > _area(f).size:
            raise CobolError("record longer than its description")
    b = f.handle.read(size)
    if len(b) < size:
        if b and not f.varying and not W.ws._ibm:
            return "04", b, len(b)  # the end of the record area keeps what it had
        if b or f.varying:
            raise CobolError("short record")
        return "10", b"", 0
    return "00", b.translate(_OF_EBCDIC) if W.ws._ibm else b, size


def _read_common(f, back, handled):
    f.done = False
    if f.mode not in ("input", "io"):
        return _status(f, "47", handled)
    if f.absent:
        if f.first == 0:
            return _status(f, "46", handled)
        f.first = 0
        return _status(f, "10", handled)
    if f.bof if back else f.eof:
        return _status(f, "46", handled)
    if f.lost:
        raise CobolError("READ NEXT after a START or a READ that did not find its key")
    if f.org == "indexed":
        if f.first == 2 and f.index.changed and (back or f.bof):
            raise CobolError("READ PREVIOUS and an update just after OPEN")
        code, b, n = f.index.next(f, back)
    else:
        code, b, n = _read_next(f)
    if code in ("00", "04"):
        info = _area(f)
        W.ws._mem[info.off : info.off + len(b)] = b
        f.first, f.done, f.eof, f.bof, f.length = 0, code == "00", False, False, n
        _depending(f, n)
    elif code == "10":
        if back:
            f.bof = True
        else:
            f.eof = True
    return _status(f, code, handled)


def read(name):
    return _read_common(_file(name), False, "")


def read_at_end(name):
    return _read_common(_file(name), False, "1")


def read_previous(name, handled):
    return _read_common(_file(name), True, "1" if handled else "")


def read_key(name, k, handled):
    """READ ... KEY IS the k-th key (0: RECORD KEY) of an indexed file."""
    f = _file(name)
    handled = "2" if handled else ""
    f.done = False
    if f.mode not in ("input", "io"):
        return _status(f, "47", handled)
    if f.absent:
        code = "23" if f.first == 0 else "10"
        f.first = 0
        return _status(f, code, handled)
    if k == len(f.index.keys):  # KEY IS a field that is not a key
        return _status(f, "23", handled)
    code, b = f.index.find(f, "eq", k, f.index.keys[k][1])
    if code == "00":
        info = _area(f)
        W.ws._mem[info.off : info.off + info.size] = b
        f.first, f.done, f.eof, f.bof = 0, True, False, False
    f.lost = code != "00"
    return _status(f, code, handled)


def start(name, op, k, size, handled):
    f = _file(name)
    handled = "2" if handled else ""
    f.done, f.first = False, 0
    if f.mode not in ("input", "io") or f.access == "random":
        return _status(f, "47", handled)
    if f.absent:
        return _status(f, "23", handled)
    code, _ = f.index.find(f, op, k, size)
    f.lost = code != "00"
    f.eof, f.bof, f.first = f.lost and (f.eof or W.ws._ibm), False, 1
    return _status(f, code, handled)


def _writable(f):
    return f.mode == "output" or f.mode == ("extend" if f.access == "sequential" else "io")


def _write(f, rec, before=b"", after=b"\n", handled=""):
    f.done = False
    if f.mode != "output" and not _writable(f):
        return _status(f, "48", handled)
    b = rec.encode("latin-1")
    if f.depending:
        info = W.ws._items[f.depending]
        n = W.ws._load(info, info.off, "value")
        if n < 0:
            raise CobolError("negative record size")
        b = b[:n]
        if f.org != "line" and n < f.varying:
            return _status(f, "44", handled)
    if f.org == "indexed":
        return _status(f, f.index.write(f, b), handled)
    if W.ws._ibm and f.org == "sequential" and not before and not after:
        b = b.translate(_TO_EBCDIC)  # a printed line stays readable
    if f.org == "line":
        f.handle.write(before + b.rstrip(b" ") + after)
    elif f.varying:
        f.handle.write(before + (len(b) + _header(f)).to_bytes(2, "big") + b"\0\0" + b + after)
    else:
        f.handle.write(before + b + after)
    return _status(f, "00", handled)


def write(name, rec):
    f = _file(name)
    if f.org == "line":
        f.newline = f.newline and not _writable(f)
    return _write(f, rec, after=b"\n" if f.org == "line" else b"")


def write_or(name, rec):
    """WRITE ... INVALID KEY"""
    return _write(_file(name), rec, handled="2", after=b"")


def _feed(n):
    if n == "PAGE":
        return b"\f"
    if type(n) is not int or not 0 <= n < 65536:
        raise CobolError("ADVANCING")
    return b"\n" * n or b"\r"


def write_after(name, rec, n):
    f = _file(name)
    f.newline = f.newline or _writable(f)
    return _write(f, rec, _feed(n), b"")


def write_before(name, rec, n):
    f = _file(name)
    f.newline = f.newline and not _writable(f)
    return _write(f, rec, b"", _feed(n))


def rewrite(name, rec, handled):
    f = _file(name)
    handled = "2" if handled else ""
    done, f.done = f.done, False
    if f.mode != "io":
        return _status(f, "49", handled)
    if f.access == "sequential" and not done:
        return _status(f, "43", handled)
    b = rec.encode("latin-1")
    if f.org == "indexed":
        return _status(f, f.index.rewrite(f, b), handled)
    info = W.ws._items[f.depending] if f.depending else None
    if f.length != len(b) or info and W.ws._load(info, info.off, "value") != len(b):
        return _status(f, "44", handled)
    f.handle.seek(-len(b), 1)
    f.handle.write(b.translate(_TO_EBCDIC) if W.ws._ibm else b)
    f.handle.seek(0, 1)
    return _status(f, "00", handled)


def delete(name, handled):
    f = _file(name)
    handled = "2" if handled else ""
    done, f.done = f.done, False
    if f.mode != "io":
        return _status(f, "49", handled)
    if f.access == "sequential" and not done:
        return _status(f, "43", handled)
    return _status(f, f.index.delete(f), handled)


def _order(b):
    """Characters as sort keys."""
    return b.translate(_TO_EBCDIC) if W.ws._ibm else b


class _Indexed:
    """An indexed file: a dictionary by record key, and one sorted list per key. On disk: the
    records in the order of their key. If there are alternate keys, the ranks of arrival, which order equal keys, come
    after the last record: 4 bytes per record and key, then the number of alternate keys and `MARK`. A file without them,
    loaded from elsewhere, is ranked in the order of its record key. On IBM the records are in EBCDIC."""

    MARK = b"COBOLEAN"

    def __init__(self, f, path, mode):
        self.path = path
        base = _area(f).off
        self.keys = []  # (offset in the record, size, duplicates allowed)
        for name, dup in [(f.key, False), *f.alt]:
            i = W.ws._items[name]
            self.keys.append((i.off - base, i.size, dup))
        self.recs, self.order, self.count = {}, [[] for _ in self.keys], 0
        size, alts = _area(f).size, len(f.alt)
        if mode != "output":
            with open(path, "rb") as h:
                data = h.read()
            n = int.from_bytes(data[-12:-8], "big") if data[-8:] == self.MARK else 0
            ranked = n > 0
            data = data[:-12] if ranked else data
            if len(data) % (size + 4 * n):
                raise CobolError("not an indexed file of cobolrt")
            if ranked and n != alts and (alts or mode != "input"):
                raise CobolError("indexed file with other alternate keys")
            count = len(data) // (size + 4 * n)
            before = None
            for i in range(count):
                t = count * size + 4 * n * i
                ranks = [int.from_bytes(data[t + 4 * j : t + 4 * j + 4], "big") if ranked else i + 1 for j in range(alts)]
                rec = data[i * size : i * size + size]
                rec = rec.translate(_OF_EBCDIC) if W.ws._ibm else rec
                p, stamps = self.key(rec, 0), [0, *ranks]
                if before is not None and p <= before:
                    raise CobolError("indexed file out of order")
                before = p
                self.recs[p] = rec, stamps
                for k, s in enumerate(stamps):
                    self.order[k].append((self.key(rec, k), s, p))
                self.count = max(self.count, *stamps)
            for x in self.order[1:]:
                x.sort()
        self.changed = False
        self.place = 0  # where `last` was found by the last READ NEXT: often still true
        self.ki, self.last, self.overtaken = 0, self.order[0][0] if self.order[0] else (b"", 0, b""), False

    def key(self, rec, k):
        o, n, _ = self.keys[k]
        return _order(bytes(rec[o : o + n]))

    def _add(self, rec, stamps):
        p = self.key(rec, 0)
        self.changed = True
        self.recs[p] = rec, stamps
        for k, s in enumerate(stamps):
            bisect.insort(self.order[k], (self.key(rec, k), s, p))
        self.count = max(self.count, *stamps)

    def _drop(self, p):
        self.changed = True
        rec, stamps = self.recs.pop(p)
        for k, s in enumerate(stamps):
            x = self.order[k]
            del x[bisect.bisect_left(x, (self.key(rec, k), s, p))]
        return rec, stamps

    def save(self):
        with open(self.path, "wb") as h:
            recs = [self.recs[p] for _, _, p in self.order[0]]
            data = b"".join(rec for rec, _ in recs)
            h.write(data.translate(_TO_EBCDIC) if W.ws._ibm else data)
            if recs and len(self.keys) > 1:
                h.write(b"".join(s.to_bytes(4, "big") for _, stamps in recs for s in stamps[1:]))
                h.write((len(self.keys) - 1).to_bytes(4, "big") + self.MARK)

    def _at(self, e):
        self.last, self.overtaken = e, False
        return "00", self.recs[e[2]][0]

    def next(self, f, back):
        x = self.order[self.ki]
        if self.overtaken:
            raise CobolError("READ NEXT after another record took the key")
        if f.first == 2 and back or not x:
            return "10", b"", 0
        i = self.place
        exact = i < len(x) and x[i] is self.last
        if not exact:
            i = bisect.bisect_left(x, self.last)
            exact = i < len(x) and x[i] == self.last
        if back:
            i = len(x) - 1 if f.eof else i if f.first and exact else i - 1
        else:
            i = 0 if f.bof else i + 1 if exact and not f.first else i
        if not 0 <= i < len(x):
            return "10", b"", 0
        self.place = i
        b = self._at(x[i])[1]
        return "00", b, len(b)

    def find(self, f, op, k, size):
        """START and READ KEY: the key in the record area, on its first `size` bytes."""
        x, self.ki = self.order[k], k
        at, n = _area(f).off + self.keys[k][0], self.keys[k][1]
        v = _order(bytes(W.ws._mem[at : at + n]))[:size]
        if op == "eq" and not k and size >= n:
            return self._at((v, 0, v)) if v in self.recs else ("23", b"")
        i = bisect.bisect_left(x, (v,))
        same = i < len(x) and x[i][0][:size] == v
        if op == "eq":
            i = i if same else -1
        elif op == "lt":
            i -= 1
        elif op == "le":
            if same:
                full = x[i][0]
                while i + 1 < len(x) and x[i + 1][0] == full:
                    i += 1
            else:
                i -= 1
        elif op == "gt":
            while i < len(x) and x[i][0][:size] == v:
                i += 1
        return self._at(x[i]) if 0 <= i < len(x) else ("23", b"")

    def _taken(self, rec, p):
        """Another record has the same value for a key without duplicates."""
        for k in range(1, len(self.keys)):
            if not self.keys[k][2]:
                x, v = self.order[k], self.key(rec, k)
                i = bisect.bisect_left(x, (v,))
                while i < len(x) and x[i][0] == v:  # a file made elsewhere may already hold duplicates
                    if x[i][2] != p:
                        return True
                    i += 1
        return False

    def _stamp(self, rec, k):
        """-> (rank, is it a duplicate?)"""
        if k == 0 or not self.keys[k][2]:
            return 0, False
        x, v = self.order[k], self.key(rec, k)
        i = bisect.bisect_left(x, (v,))
        self.count += 1
        return self.count, i < len(x) and x[i][0] == v

    def _put(self, rec, old=None):
        """`old`: the record that this one replaces, with its ranks."""
        stamps, dup = [], False
        for k in range(len(self.keys)):
            s, d = (old[1][k], False) if old and self.key(old[0], k) == self.key(rec, k) else self._stamp(rec, k)
            stamps.append(s)
            dup = dup or d
        self._add(rec, stamps)
        if self.ki and self.key(rec, self.ki) == self.last[0] and self.last not in self.order[self.ki]:
            self.overtaken = True  # the last record read is gone, and this one has its key
        return "02" if dup else "00"

    def write(self, f, rec):
        p = self.key(rec, 0)
        if f.access == "sequential" and f.last_key is not None and f.last_key > p:
            return "21"
        f.last_key = p
        if p in self.recs or self._taken(rec, None):
            return "21" if f.access == "sequential" and f.mode == "output" else "22"
        return self._put(rec)

    def rewrite(self, f, rec):
        p = self.key(rec, 0)
        if f.access == "sequential" and p != self.last[2]:
            raise CobolError("REWRITE with another key")
        if f.access == "sequential" and not W.ws._ibm and not all(dup for _, _, dup in self.keys[1:]):
            raise CobolError("sequential REWRITE with an alternate key without duplicates")  # GnuCOBOL 3.1.2 always fails
        if self._taken(rec, p):
            return "22"
        if p not in self.recs:
            return "23"
        old, stamps = self.recs[p]
        if not self.ki and all(self.key(old, k) == self.key(rec, k) for k in range(len(self.keys))):  # every list stays
            self.changed, self.recs[p] = True, (rec, stamps)
            return "00"
        return self._put(rec, self._drop(p))

    def delete(self, f):
        info = _area(f)
        p = self.last[2] if f.access == "sequential" else self.key(W.ws._mem[info.off : info.off + info.size], 0)
        if p not in self.recs:
            return "23"
        self._drop(p)
        return "00"


# sort files -----------------------------------------------------------------------------------------
def sort_begin(name):
    f = _file(name)
    f.recs, f.pos, f.eof = [], None, False


def release(name, rec):
    f = _file(name)
    if f.recs is None or f.pos is not None:
        raise CobolError("RELEASE outside SORT")
    size = _area(f).size
    f.recs.append(rec.encode("latin-1").ljust(size)[:size])


def _key_of(loc, base):
    """The function that gives the sort key of a record."""
    k, o = loc.info.kind, loc.off - base
    end = o + loc.info.size
    if isinstance(k, Num):
        value = _value_of(k) or (lambda b: _get_num(k, b))
        if _can_be_raw(k):
            return lambda b: int(x) if (x := b[o:end]).isdigit() else _raw_calculated(x) if _is_raw(k, x) else _get_num(k, x)
        return lambda b: value(b[o:end])
    return lambda b: _order(b[o:end])


def sort_file(name, *keys):
    """keys: "asc" or "desc", field, ... The sort is stable."""
    f = _file(name)
    for i in range(len(keys) - 2, -1, -2):
        f.recs.sort(key=_key_of(keys[i + 1], _area(f).off), reverse=keys[i] == "desc")
    f.pos = 0


def sort_ordered(name, *keys):
    """IBM: MERGE needs files whose records are already in order. The same as `sort_file`, which must change nothing."""
    f = _file(name)
    before = list(f.recs)
    sort_file(name, *keys)
    if f.recs != before:
        raise CobolError("MERGE of a file whose records are not in order")


def return_(name):
    f = _file(name)
    if f.recs is None or f.pos is None or f.eof:
        raise CobolError("RETURN outside SORT")
    if f.pos == len(f.recs):
        f.eof, f.code = True, "10"
        return False
    info = _area(f)
    W.ws._mem[info.off : info.off + info.size] = f.recs[f.pos]
    f.pos += 1
    f.code = "00"
    return True


#: SORT ignores the errors of its USING and GIVING files
_ALL = "123456789"


def _sort_opened(g):
    if W.ws._ibm and _file(g).code[0] != "0":
        raise CobolError("SORT with a file that cannot be opened")


def _status_field(g):
    """GnuCOBOL leaves the FILE STATUS of the USING and GIVING files as it was -> what restores it."""
    f = _file(g)
    if W.ws._ibm or not f.status:
        return lambda: None
    info = W.ws._items[f.status]
    old = W.ws._load(info, info.off, "text")
    return lambda: W.ws._store(info, info.off, "raw", old)


def _sort_area(f, rec):
    """GnuCOBOL leaves the last record in the area of the files and of the sort."""
    if not W.ws._ibm:
        info = _area(f)
        W.ws._mem[info.off : info.off + info.size] = rec.ljust(info.size)[: info.size]


def sort_using(name, *files):
    f = _file(name)
    for g in files:
        restore = _status_field(g)
        _open(g, "input", 0)
        _sort_opened(g)
        while _read_common(_file(g), False, _ALL):
            info = _area(_file(g))
            release(name, W.ws._mem[info.off : info.off + info.size].decode("latin-1"))
            _sort_area(f, f.recs[-1])
        close(g, 0)
        restore()


def sort_giving(name, *files):
    f, paths = _file(name), set()
    for g in files:
        if _file(g).newline and _file(g).mode:
            raise CobolError("SORT GIVING to an open file after WRITE ADVANCING")
        restore = _status_field(g)
        _open(g, "output", 0)
        _sort_opened(g)
        g_file = _file(g)
        if g_file.mode and g_file.path in paths:
            raise CobolError("SORT GIVING twice to the same path")
        if g_file.mode:
            paths.add(g_file.path)
        size = _area(g_file).size
        for b in f.recs:
            _write(g_file, b.ljust(size)[:size].decode("latin-1"), after=b"\n" if g_file.org == "line" else b"", handled=_ALL)
        close(g, 0)
        restore()
        if f.recs:
            _sort_area(g_file, f.recs[-1])
    if f.recs:
        _sort_area(f, f.recs[-1])
    sort_end(name)


def sort_end(name):
    _file(name).recs = None


# control -----------------------------------------------------------------------------------------------
class _Paragraphs(list):
    """The paragraphs of a program, and the rank of each."""

    def __init__(self, paras):
        super().__init__(paras)
        self.place = {f: i for i, f in reversed(list(enumerate(paras)))}


def perform(first, last):
    """Paragraphs from `first` to the end of `last` following GO TO."""
    paras = W.paras
    i = paras.place[first]
    while True:
        if i >= len(paras):
            raise StopRun()
        f = paras[i]
        try:
            f()
        except GoTo as g:
            i = paras.place[g.target]
            continue
        if f is last:
            return
        i += 1


def call(first, last):
    """CALL of a COBOL program: its paragraphs, until the end or GOBACK."""
    try:
        perform(first, last)
    except GoBack:
        pass


def _where(error):
    """The statement that stopped the program: a paragraph has the name of its function."""
    tb, found = error.__traceback__, None
    while tb:
        if tb.tb_frame.f_code.co_filename != __file__:
            found = tb
        tb = tb.tb_next
    if not found:
        return ""
    code = found.tb_frame.f_code
    return f"\n  at {os.path.basename(code.co_filename)}, line {found.tb_lineno}, in {code.co_name}"


def _say_ending(ending):
    """For the script of a job, which needs the whole RETURN-CODE and not the 8 bits that a process returns."""
    place = os.environ.get("COBOLEAN_ENDING")
    if place and ending:
        with open(place, "w", encoding="ascii") as h:
            h.write(ending)


def run(ws, paras, main):
    W.ws, W.paras = ws, _Paragraphs(paras)
    code, ending = 0, ""
    try:
        try:
            main()
        except (StopRun, GoBack):
            if ws._ibm and any(f.recs is not None for f in ws._files.values()):
                raise CobolError("end of the run inside a SORT") from None
        for f in ws._files.values():
            if f.mode and f.mode != "locked":
                _finish(f)
        whole = ws.return_code if "return_code" in ws._items else 0
        code, ending = whole & 255, f"code {whole}"
        if W.terminal:
            W.terminal.finish()
    except FatalError as e:
        if W.terminal:
            W.terminal.finish()
        for f in ws._files.values():
            if f.mode and f.mode != "locked":
                _finish(f)
        _Screen.flush()
        print("runtime error:", e, file=sys.stderr)
        code, ending = 1, "abend"
    except (CobolError, SizeError, RecursionError, MemoryError) as e:
        if W.terminal:
            W.terminal.close()
        _Screen.flush()
        # the line where a recursion stops depends on the version of Python
        print("OUT OF MODEL:", type(e).__name__, f"{e}{'' if isinstance(e, RecursionError) else _where(e)}", file=sys.stderr)
        code, ending = 77, ""
    _Screen.flush()
    _say_ending(ending)
    sys.exit(code)
