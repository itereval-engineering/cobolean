"""Parser state and token helpers."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import replace
from functools import wraps
from typing import TYPE_CHECKING, Any

from cobolean.embedded import Outside
from cobolean.parser.application import App
from cobolean.parser.model import PYRES, Item, Program, ksize
from cobolean.source import Tok, Unsupported


def reads_constants(computing: bool) -> Callable:
    """Does `method` read constants that GnuCOBOL computes as it computes fields?"""

    def decorator(method: Callable) -> Callable:
        @wraps(method)
        def call(self, *args):
            outer, self.computing = self.computing, computing
            try:
                return method(self, *args)
            finally:
                self.computing = outer

        return call

    return decorator


outside_compute, like_compute = reads_constants(False), reads_constants(True)


class ParserState(Outside):
    """Parser state and token helpers."""

    if TYPE_CHECKING:
        # The parser is cut into mixins that call each other: only the class `Parser` has them all.
        def __getattr__(self, name: str) -> Any: ...

    def __init__(self, toks: list[Tok], app: App | None = None, prefix: str = "") -> None:
        self.t = list(toks)
        self.i = 0
        self.p = Program()
        self.app = app or App(None)
        self.ibm = self.app.ibm
        if self.ibm:
            self.t = [replace(t, text=self.ibm.hexadecimal(t.text)) if t.hex else t for t in self.t]
            for t in self.t:
                if t.kind == "str" and t.raw:
                    self.p.issue(Unsupported("empty literal (IBM)", t.line))
        self.by_zero = False  # the statement has, in the argument of a function, a division that may be by zero
        self.names = self.app.names
        self.pool = self.app.pool
        self.prefix = prefix  # "" for the main program
        self.mnem: dict[str, str] = {}
        self.classes: dict[str, str] = {}  # SPECIAL-NAMES CLASS: name -> characters
        self.programs: dict[str, str] = {}  # REPOSITORY PROGRAM: name -> module
        self.rc_item: Item | None = None
        self.falses: dict[str, tuple] = {}
        self.same: list[tuple[list[str], int]] = []  # SAME RECORD AREA: files, line
        self.usual_alphabets: set[str] = set()  # ALPHABET names for the native order
        self.unusual: set = set()  # 88 levels with a number that is not in its plain form
        self.returns: set[int] = set()
        self.cursors: dict[str, str] = {}  # EXEC SQL DECLARE CURSOR: name -> its SELECT
        self.screens: dict[str, list] = {}  # SCREEN SECTION: name -> its entries
        self.whenever: dict[str, str | None] = {}  # EXEC SQL WHENEVER: event -> paragraph
        self.map_name = ""
        self.sent_area: Item | None = None  # the COMMAREA or FROM of the EXEC CICS command being read
        self.handlers: list[str] = []
        self.next_label: Item | None = None
        self.in_cics = False
        self.exchanges = False  # the program has EXEC SQL or EXEC CICS
        self.addressed, self.starts = 0, 0  # line of the first statement that takes an address; the START statements read so far
        self.no_way_out = self.empty_end = -1  # the token after the last EXIT or GO TO DEPENDING; after an EVALUATE that ends with an empty WHEN
        self.last_verb = ""  # the verb that ends the last list
        self.nulls: list[Item] = []  # the items with VALUE NULL
        self.zeros: list[Item] = []  # the numbers with SIGN SEPARATE that redefine an item
        if self.ibm:
            self.start_cics()

    # -- token helpers ---------------------------------------------------------------------
    def peek(self, k: int = 0) -> Tok | None:
        return self.t[self.i + k] if self.i + k < len(self.t) else None

    def token(self, k: int = 0) -> Tok:
        """The token ahead, where the grammar needs one: a source cut short is refused."""
        t = self.peek(k)
        if t is None:
            raise Unsupported("unexpected end")
        return t

    def up(self, k: int = 0) -> str:
        p = self.peek(k)
        return p.text if p is not None and p.kind in ("word", "op", "dot") else ""

    def at(self, *w: str) -> bool:
        return self.up() in w

    def next(self) -> Tok:
        if self.i >= len(self.t):
            raise Unsupported("unexpected end")
        self.i += 1
        return self.t[self.i - 1]

    def opt(self, *w: str) -> bool:
        if self.at(*w):
            self.i += 1
            return True
        return False

    def need(self, *w: str) -> Tok:
        t = self.next()
        if t.kind == "str" or t.text not in w:
            raise Unsupported("syntax", t.line, f"expected {'/'.join(w)}, found {t.text!r}")
        return t

    @property
    def line(self) -> int:
        p = self.peek() or (self.t[-1] if self.t else None)
        return p.line if p else 0

    def signed(self, sign: str, v: int) -> int:
        """The value of a literal after its sign; GnuCOBOL keeps the sign of -0 in some fields only."""
        if sign == "-" and v == 0:
            raise self.bad("negative zero")
        return -v if sign == "-" else v

    def bad(self, tag: str, msg: str = "") -> Unsupported:
        return Unsupported(tag, self.line, msg)

    def skip_to_dot(self) -> None:
        while self.i < len(self.t) and self.t[self.i].kind != "dot":
            self.i += 1
        self.i += 1

    def pyname(self, cob: str, pool: set[str]) -> str:
        n = re.sub(r"[^a-z0-9_]", "_", cob.lower())
        n = self.prefix + n
        if not re.match(r"[a-z]", n) or n in PYRES:
            n = "f_" + n
        base, k = n, 2
        while n in pool:
            n = f"{base}_{k}"
            k += 1
        pool.add(n)
        return n

    def filler_name(self, start: str = "filler") -> str:
        """A name for a field that has none. The program may have a FILLER-2 of its own."""
        self.app.filler += 1
        while f"{start}_{self.app.filler}" in self.names:
            self.app.filler += 1
        self.names.add(f"{start}_{self.app.filler}")
        return f"{start}_{self.app.filler}"

    def hidden(self, cob: str, kind: tuple, value: tuple | None = None) -> Item:
        """A field that the program does not declare."""
        it = Item(77, cob, self.pyname(cob, self.names), kind, section="INDEX")
        it.size, it.value = ksize(kind), value
        self.p.items.append(it)
        self.p.all.append(it)
        return it

    def after_periods(self) -> str:
        """The next word. GnuCOBOL ignores a second period after an entry."""
        while not self.ibm and self.up() == "." and self.i + 1 < len(self.t):
            self.i += 1
        return self.up()

    def sort_return(self) -> None:
        """SORT-RETURN stays 0: the errors that give 16 stop the model."""
        if "SORT-RETURN" not in self.p.by:
            self.p.by["SORT-RETURN"] = [self.hidden("SORT-RETURN", ("num", 4, 0, True, "zcomp") if self.ibm else ("num", 9, 0, True, "index"), ("num", 0, 0))]

    def tally(self, ln: int) -> None:
        """The special register TALLY. Contained programs share it: they are refused."""
        if "TALLY" not in self.p.by:
            if self.ibm:
                raise Unsupported("special register TALLY", ln)
            self.p.by["TALLY"] = [self.hidden("TALLY", ("num", 5, 0, False, "comp"), ("num", 0, 0))]

    def rc(self) -> Item:
        """RETURN-CODE (contained programs share it)."""
        if self.rc_item is None:
            kind = ("num", 4, 0, True, "zcomp") if self.ibm else ("num", 9, 0, True, "index")
            if not self.prefix:
                self.names.add("return_code")
                it = Item(77, "RETURN-CODE", "return_code", kind, section="INDEX")
                it.size, it.value = ksize(kind), ("num", 0, 0)
                self.p.items.append(it)
                self.p.all.append(it)
            else:
                it = self.hidden("RETURN-CODE", kind, ("num", 0, 0))
            self.rc_item = it
            self.p.by["RETURN-CODE"] = [it]
        return self.rc_item
