"""SEARCH and SEARCH ALL."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from cobolean.parser.model import Item
from cobolean.parser.state import ParserState
from cobolean.parser.trees import direct
from cobolean.source import Unsupported


@dataclass
class KeyTest:
    """`key = value` in the WHEN of SEARCH ALL."""

    way: str  # ASCENDING or DESCENDING
    key: tuple
    value: tuple
    text: bool

    def compared(self, op: str) -> tuple:
        if self.text:
            return ("cmp", op, ("prim", "compare", (self.key, self.value)), ("num", 0, 0))
        return ("cmp", op, self.key, self.value)


def conjuncts(c: tuple) -> Iterator[tuple]:
    """The conditions joined by AND."""
    if c[0] == "and":
        yield from conjuncts(c[1])
        yield from conjuncts(c[2])
    else:
        yield c


def put(item: Item, value: tuple) -> tuple:
    return ("assign", "move", item.name, (), value)


class SearchParser(ParserState):
    """SEARCH and SEARCH ALL."""

    def table(self) -> tuple:
        t = self.next()
        it = self.resolve(t.text, [], t.line)
        while self.at("OF", "IN"):
            raise Unsupported("SEARCH of a qualified table", t.line)
        if not it.occurs or not hasattr(it, "index"):
            raise Unsupported("SEARCH without index", t.line)
        if len(it.dims()) > 1 and self.at("("):
            raise Unsupported("SEARCH with subscripts", t.line)
        n = ("num", it.occurs, 0)
        if it.odo:
            o = self.resolve(it.odo, it.odo_in, t.line)
            n = ("load", "value", o.name, ())
        return it, n

    def s_search(self, out: list, ln: int) -> None:
        if self.opt("ALL"):
            return self.search_all(out, ln)
        it, n = self.table()
        idx, also = it.index, None
        if self.opt("VARYING"):
            r = self.ref()
            if not self.is_num(r):
                raise Unsupported("VARYING text", ln)
            if r[0] in it.indexes:
                idx = r[0]
            else:
                also = r
        end = self.search_end()
        x = ("load", "value", idx.name, ())
        step = [("assign", "move", idx.name, (), ("add", x, ("num", 1, 0)))]
        if also:
            # GnuCOBOL copies the index; IBM adds one
            step.append(("assign", "move", also[0].name, tuple(also[1]), ("add", self.load(also), ("num", 1, 0)) if self.ibm else x))
        arms = []
        while self.opt("WHEN"):
            c = self.full_cond()
            arms.append((c, self.stmts({"WHEN"})))
            self.left(ln)
        self.opt("END-SEARCH")
        if not arms:
            raise Unsupported("syntax", ln)
        r = []
        for c, b in reversed(arms):
            r = [("if", c, self.leaving(b, ln), r)]
        out.append(("while", False, None, [("if", ("cmp", "gt", x, n), self.leaving(end, ln), [])] + r + step))

    def search_end(self) -> list[tuple]:
        if self.at("AT", "END"):
            self.opt("AT")
            self.need("END")
            end = self.stmts({"WHEN"})
            self.left(self.line)
            return end
        return []

    def leaving(self, b: list[tuple], ln: int) -> list[tuple]:
        """The statements of a WHEN, then out of the loop."""
        if direct(b, "break") or direct(b, "continue"):
            raise Unsupported("EXIT PERFORM in SEARCH", ln)
        return b + [("break",)]

    def search_all(self, out: list[tuple], ln: int) -> None:
        """The binary search of GnuCOBOL (the result matters when the table is not sorted)."""
        it, n = self.table()
        end = self.search_end()
        self.need("WHEN")
        c = self.full_cond()
        body = self.stmts({"WHEN"})
        self.left(ln)
        self.opt("END-SEARCH")
        below = self.further(it, c, ln)
        if self.lo is None or self.hi is None:
            self.lo, self.hi = [self.hidden("search-" + x, ("num", 9, 0, True, "index"), ("num", 0, 0)) for x in ("low", "high")]
        lo, hi, x = [("load", "value", f.name, ()) for f in (self.lo, self.hi, it.index)]
        out += [put(self.lo, ("num", 0, 0)), put(self.hi, ("add", n, ("num", 1, 0)) if n[0] != "num" else ("num", n[1] + 1, 0))]
        turn = [
            ("if", ("cmp", "ge", lo, ("sub", hi, ("num", 1, 0))), self.leaving(end, ln), []),
            put(it.index, ("prim", "intpart", (("div", ("add", lo, hi), ("num", 2, 0)),))),
            ("if", c, self.leaving(body, ln), []),
            ("if", below, [put(self.lo, x)], [put(self.hi, x)]),
        ]
        out.append(("while", False, None, turn))

    lo: Item | None = None
    hi: Item | None = None

    def further(self, it: Item, condition: tuple, ln: int) -> tuple | None:
        """The occurrence sought is after the current one, in the order of the keys."""
        found: dict[int, KeyTest] = {}
        for c in conjuncts(condition):
            k, test = self.key_test(it, c, ln)
            found[k] = test
        below = None
        for k in sorted(found, reverse=True):
            test = found[k]
            before = test.compared("lt" if test.way == "ASCENDING" else "gt")
            below = before if below is None else ("or", before, ("and", test.compared("eq"), below))
        return below

    def key_test(self, it: Item, c: tuple, ln: int) -> tuple[int, KeyTest]:
        """The rank of the key that `c` compares, and the comparison."""
        if c[:2] != ("cmp", "eq"):
            raise Unsupported("SEARCH ALL condition", ln)
        text = c[2][:2] == ("prim", "compare")
        x, y = c[2][2] if text else c[2:]
        for key, value in ((x, y), (y, x)):
            if key[0] == "load":
                for k, (way, name) in enumerate(getattr(it, "keys", [])):
                    if self.resolve(name, [], ln).name == key[2]:
                        return k, KeyTest(way, key, value, text)
        raise Unsupported("SEARCH ALL condition", ln)
