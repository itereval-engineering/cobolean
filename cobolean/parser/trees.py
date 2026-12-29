"""Helpers on statement and expression trees."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from math import inf

from cobolean.parser.model import NATIVE, Item, ksize
from cobolean.source import Tok

#: effects of the statements on files, whose errors a USE procedure handles
FILE_STATEMENTS = {
    "close_unit",
    "close_lock",
    "close_no_rewind",
    "open_input",
    "open_output",
    "open_extend",
    "open_io",
    "close",
    "read",
    "read_at_end",
    "read_previous",
    "read_key",
    "start",
    "write",
    "write_or",
    "write_after",
    "write_before",
    "rewrite",
    "delete",
}


class Marked(tuple):
    """A statement that remembers the word it was read from: the second reading finds it again by this word."""

    at: Tok | None = None


def marked(s: tuple, at: Tok | None) -> tuple:
    """`s` with its mark; a statement keeps the one it has."""
    if at is None or isinstance(s, Marked):
        return s
    r = Marked(s)
    r.at = at
    return r


def mark_of(s: tuple) -> Tok | None:
    return s.at if isinstance(s, Marked) else None


def before_break(body: list[tuple], xs: list[tuple]) -> list[tuple]:
    """`xs` before each EXIT PERFORM of this loop."""
    return flat(body, lambda s: xs + [s] if s[0] == "break" else [s] if s[0] in ("while", "times") else None)


def before_continue(body: list[tuple], xs: list[tuple]) -> list[tuple]:
    """`xs` before each EXIT PERFORM CYCLE of this loop."""
    out = []
    for s in body:
        if s[0] == "continue":
            out += [marked(x, mark_of(s)) for x in xs]
        elif s[0] == "callref":
            s = marked((*s[:6], before_continue(s[6], xs), before_continue(s[7], xs), *s[8:]), mark_of(s))
        elif s[0] not in ("while", "times"):
            parts = (before_continue(x, xs) if isinstance(x, list) and (not x or isinstance(x[0], tuple) and s[0] != "callref") else x for x in s)
            s = marked(tuple(parts), mark_of(s))
        out.append(s)
    return out


def it_parent(stack: list[Item], level: int) -> Item | None:
    s = [x for x in stack if x.level < level]
    return s[-1] if s and level not in (1, 77) else None


class Written(int):
    """The value of a literal without its point; `places`: the digits written before the point."""

    places: int

    def __new__(cls, value: int, places: int) -> Written:
        n = super().__new__(cls, value)
        n.places = places
        return n

    def __neg__(self) -> Written:
        return Written(-int(self), self.places)


def numlit(t: str) -> tuple:
    a, _, b = t.partition(".")
    return ("num", Written(int((a or "0") + b), len(a)), len(b))


#: ROUNDED MODE: True, False, or the name that round_to knows
ROUNDINGS = {
    "NEAREST-AWAY-FROM-ZERO": True,
    "TRUNCATION": False,
    "NEAREST-EVEN": "even",
    "NEAREST-TOWARD-ZERO": "near-zero",
    "AWAY-FROM-ZERO": "away",
    "TOWARD-GREATER": "up",
    "TOWARD-LESSER": "down",
}


def shifted(v: int, scale: int, to: int) -> int:
    """The number v / 10^scale with `to` decimals, truncated."""
    return v * 10 ** (to - scale) if to >= scale else (abs(v) // 10 ** (scale - to)) * (-1 if v < 0 else 1)


def lit_as_value(a: tuple) -> tuple:
    if a[0] == "num":
        return ("num", a[1], a[2], str(abs(a[1])))
    return a


def subterms(e: Written | int | str | tuple) -> Iterator:
    """The expression and all those that make it up."""
    if isinstance(e, tuple) and e:
        if isinstance(e[0], str):
            yield e
        for x in e:
            yield from subterms(x)


def has_load(e: tuple) -> bool:
    if e[0] in ("load",):
        return True
    if e[0] == "prim":
        return e[1] in ("current_date", "clock") or any(has_load(x) for x in e[2])
    return any(has_load(x) for x in e[1:] if isinstance(x, tuple))


def literal(e: tuple) -> bool:
    """Made of literals only, without function."""
    return e[0] not in ("load", "prim") and all(literal(x) for x in e[1:] if isinstance(x, tuple))


def loads(e: object) -> list[tuple]:
    """The fields that an expression reads."""
    if not isinstance(e, tuple):
        return []
    return [e] if e[:1] == ("load",) else [x for y in e for x in loads(y)]


def all_loads(e: tuple) -> list[tuple]:
    """The fields that an expression reads, with those of their subscripts."""
    return [x for x in subterms(e) if x[0] == "load"]


def locating(e: tuple) -> list:
    """The fields that decide where an operand is: its subscripts, and the start and length of a part."""
    if e[:1] == ("load",):
        return all_loads(e[3])
    return locating(e[2][0]) + all_loads(e[2][1:]) if e[:2] == ("prim", "part") else []


def uses(e: Written | int | str | tuple, name: str) -> bool:
    if isinstance(e, tuple):
        if e and e[0] == "load" and e[2] == name:
            return True
        return any(uses(x, name) for x in e)
    return False


def may_fail(e: tuple) -> bool:
    """A size error can occur: division by a non-constant, or a power."""
    if not isinstance(e, tuple) or not e:
        return False
    if e[0] == "div" and not (e[2][0] == "num" and e[2][1] != 0):
        return True
    if e[0] == "pow" or e[0] == "prim" and e[1] in ("fmod", "frem") and not (e[2][1][0] == "num" and e[2][1][1]):
        return True
    return any(may_fail(x) for x in e if isinstance(x, tuple))


def contains(s: Written | bool | int | str | tuple | list[tuple] | None, tag: str) -> bool:
    if isinstance(s, tuple) and s and s[0] == tag:
        return True
    return isinstance(s, (tuple, list)) and any(contains(x, tag) for x in s)


def direct(body: list[tuple], tag: str) -> bool:
    """`tag` (break/continue) belongs to this loop body (not to a nested loop)."""
    for s in body:
        if s[0] == tag:
            return True
        if s[0] in ("while", "times"):
            continue
        for x in s:
            if isinstance(x, list) and direct(x, tag):
                return True
    return False


def made_of(e: tuple, view: str, which: Callable[[str], bool] = lambda name: True) -> bool:
    """Is `e` a function of text whose argument is a field read as `view`?"""
    if e[0] != "prim" or e[1] not in ("upper", "lower", "reverse", "trim", "trim_left", "trim_right", "concatenate"):
        return False
    return any(x[:2] == ("load", view) and which(x[2]) or made_of(x, view, which) for x in e[2] if isinstance(x, tuple))


def falls_through(body: list[tuple]) -> bool:
    """Can the end of `body` be reached?"""
    if not body:
        return True
    s = body[-1]
    if s[0] == "if":
        return falls_through(s[2]) or falls_through(s[3])
    return s[0] not in ("goto", "stop", "stoprun", "goback")


def walk_stmts(body: list[tuple]) -> Iterator:
    for s in body:
        yield s
        for x in s:
            if isinstance(x, list):
                yield from walk_stmts(x)


def flat(body: list[tuple], f: Callable) -> list[tuple]:
    """Replaces each statement by the list `f` gives (None: unchanged)."""
    out = []
    for s in body:
        r = f(s)
        if r is not None:
            out += [marked(x, mark_of(s)) for x in r]
        else:
            out.append(marked(tuple(flat(x, f) if isinstance(x, list) else x for x in s), mark_of(s)))
    return out


#: the routines that act on files, or tell the number of the process, with the number of their arguments
ROUTINES = {"CBL_RENAME_FILE": 2, "CBL_COPY_FILE": 2, "CBL_DELETE_FILE": 1, "CBL_CREATE_DIR": 1, "CBL_DELETE_DIR": 1, "C$GETPID": 0}
#: routines of GnuCOBOL that only wait -> units per second
SLEEP = {"C$SLEEP": 1, "CBL_OC_NANOSLEEP": 10**9, "CBL_GC_NANOSLEEP": 10**9}

#: the same in the C library, whose names have a case
C_SLEEP = {"sleep": 1, "usleep": 10**6}


SYSTEM = {"SYSTEM", "SLEEP", "GETENV", "EXIT", "RAND", "SRAND"}


def native(v: tuple, usage: str = "comp5") -> bool:
    """An unsigned whole number in a native field of 8 bytes."""
    return v[0] == "ref" and v[1][0] is not None and v[1][0].kind[2:] == (0, False, usage) and ksize(v[1][0].kind) == 8


def refers(x: object, var: str) -> bool:
    """The address of `var` is an argument."""
    return isinstance(x, tuple) and (x[:2] == ("load", "ref") and x[2] == var or any(refers(y, var) for y in x))


#: ASSIGN to a device: the file has the name of its SELECT; for the second list it is LINE SEQUENTIAL
DEVICES = ("DISK", "DISC", "TAPE", "RANDOM")
UNITS = {"DISPLAY": "<stdout>", "KEYBOARD": "<stdin>", "PRINT": "LPT1", "PRINTER": "PRINTER", "PRINTER-1": "PRINTER-1"}  # and the file of each one alone
LINE_DEVICES = ("CARD-PUNCH", "CARD-READER", "CASSETTE", "INPUT", "INPUT-OUTPUT", "MAGNETIC-TAPE", "OUTPUT")


def shared(a: tuple, b: tuple) -> bool:
    """Two fields of the data that may hold the same bytes. Elements of a table with different numbers do not."""
    x, y = [a[0], *a[0].chain()], [b[0], *b[0].chain()]
    if (x[-1].redefines or x[-1].cob) != (y[-1].redefines or y[-1].cob):
        return False
    if a[0] is b[0]:
        return a[2] is not None or b[2] is not None or a[1] == b[1] or any(i[0] != "num" for i in (*a[1], *b[1]))
    return a[0] in y or b[0] in x or any(i.redefines for i in (*x, *y))


def largest(e: tuple, kinds: Callable[[str], tuple]) -> float:
    """What the absolute value of an expression never passes; infinity if that is not known. `kinds`: the kind of a field."""
    if e[0] == "num":
        return abs(e[1]) / 10 ** e[2]
    if e[0] == "load":
        kind = kinds(e[2])
        if kind[0] != "num" or kind[4] in NATIVE and kind[1] > 9:
            return inf
        return 2 ** ((8 if kind[1] <= 2 else 16 if kind[1] <= 4 else 32) - kind[3]) if kind[4] in NATIVE else 10 ** (kind[1] - kind[2])
    if e[0] in ("add", "sub"):
        return largest(e[1], kinds) + largest(e[2], kinds)
    if e[0] == "mul":
        return largest(e[1], kinds) * largest(e[2], kinds)
    if e[:2] == ("prim", "ord_"):
        return 256
    return largest(e[2][1], kinds) if e[:2] == ("prim", "fmod") else inf


def above_zero(day: tuple) -> tuple:
    """INTEGER-OF-DAY for IBM, that gives no result for a date that does not exist: the program stops."""
    before = ("prim", "whole_within", (("sub", day, ("num", 1, 0)), ("num", 7, 0), ("num", 0, 0)))
    return ("add", before, ("num", 1, 0))
