"""Where the operands of a statement are in storage, to refuse those that overlap."""

from __future__ import annotations

from cobolean.parser.model import Item
from cobolean.parser.state import ParserState
from cobolean.parser.trees import all_loads, loads, uses, walk_stmts
from cobolean.source import Unsupported


class OverlapParser(ParserState):
    """Where the operands of a statement are in storage."""

    def offset(self, it: Item) -> int:
        """Position in its level 01 item (first occurrence)."""
        p = it.parent
        if p is None:
            return 0
        o, at = 0, {}
        for c in p.children:
            at[c.name] = at.get(c.redefines, o) if c.redefines else o
            if c is it:
                return self.offset(p) + at[c.name]
            if not c.redefines:
                o += c.size * max(1, c.occurs)
        raise AssertionError

    def apart(self, targets: tuple | list[tuple], sources: tuple | list[tuple], ln: int) -> None:
        """Refuses a statement that would read what it is writing: COBOL leaves its result undefined."""
        pairs = [(a, b) for a in map(self.area, targets) for b in map(self.area, sources) if a and b]
        self.p.distinct |= {frozenset((a[0].cob, b[0].cob)) for a, b in pairs if a[0] is not b[0] and a[0].section == b[0].section == "LINKAGE"}
        if any(self.overlap(a, b) for a, b in pairs):
            raise Unsupported("overlapping fields", ln)

    def unread(self, written: tuple, it: Item, given: tuple, e: tuple, ln: int) -> None:
        """Refuses a statement of several targets that reads `written` again for `it`. `e` may hold the old value of `it`."""
        if uses(given, written[0].name) or written[0] is not it and uses(e, written[0].name):
            raise Unsupported("several targets reusing a target", ln)
        self.apart([self.load(written)], [*all_loads(given), *(x for x in all_loads(e) if written[0] is not it or x[2] != it.name)], ln)

    def shared(self, given: list, using: list[str], distinct: set[frozenset[str]]) -> str:
        """Do two arguments share bytes, when the program called with them reads one after it writes the other?"""
        areas = [(n, self.area(x)) for n, x in zip(using, given, strict=False) if x]
        met = any(a and b and frozenset((m, n)) in distinct and self.overlap(a, b) for k, (m, a) in enumerate(areas) for n, b in areas[:k])
        return "arguments that overlap" if met else ""

    def exchanged(self, body: list[tuple]) -> None:
        """Notes the LINKAGE records that one statement reads and writes: the result may change if they share bytes."""

        def records(e: tuple) -> set[str]:
            return {a[0].cob for a in map(self.area, loads(e)) if a and a[0].section == "LINKAGE"}

        for s in walk_stmts(body):
            if s[0] in ("assign", "try"):
                written, found = records((("load", "ref", s[2], ()),)), records(s[4])
            elif s[0] in ("eff", "effif") and not s[1].startswith("display"):
                written = found = records(s[2])
            else:
                continue
            self.p.distinct |= {frozenset((x, y)) for x in written for y in found if x != y}

    def area(self, e: tuple) -> tuple | None:
        """(level 01 item, item, subscripts, start and length of a part) of what an operand stands for; None if it is a copy."""
        part = e[2] if e[:2] == ("prim", "part") else None
        if part:
            e = part[0]
        it = self.by_name().get(e[2]) if e[0] == "load" else None  # an index is in no other field
        if it is None:
            return None
        root = [it, *it.chain()][-1]
        while root.redefines and root.redefines in self.by_name():
            root = self.by_name()[root.redefines]
        known = part and part[1][0] == part[2][0] == "num"
        return root, it, e[3], (part[1][1] - 1, part[2][1]) if known else (0, it.size)

    def overlap(self, a: tuple, b: tuple) -> bool:
        if a[0] is not b[0] or a[1] is b[1] and a[2] != b[2] and all(x[0] == "num" for x in a[2] + b[2]):
            return False  # the second case: two occurrences of one field
        chains = [(x[1], *x[1].chain()) for x in (a, b)]
        shared = next((x for x in chains[0] if x.occurs and x in chains[1]), None)  # the fields of two occurrences do not meet

        def span(x, chain):
            tables = [t for t in chain[: chain.index(shared) if shared else None] if t.occurs]
            if tables:  # any occurrence
                start = self.offset(tables[-1])
                return start, start + tables[-1].size * tables[-1].occurs
            start = self.offset(x[1]) + x[3][0]
            return start, start + x[3][1]

        (a1, a2), (b1, b2) = span(a, chains[0]), span(b, chains[1])
        return a1 < b2 and b1 < a2
