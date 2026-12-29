"""ADD and SUBTRACT of one operand to a field: GnuCOBOL has a short way for them, with results of its own."""

from __future__ import annotations

from cobolean.parser.model import NATIVE, Item
from cobolean.parser.raw_numbers import read_as, short
from cobolean.parser.state import ParserState


class ShortAdditionParser(ParserState):
    """The effects of the short way of GnuCOBOL 3.1.2."""

    def by_name(self) -> dict:
        """Python name -> item."""
        if len(self.named) != len(self.p.all):
            self.named = {x.name: x for x in self.p.all}
        return self.named

    def moved(self, op: str, old: tuple, by: tuple, native: tuple[str, ...] = NATIVE) -> tuple:
        """`old` op `by`, stored in `old` itself. GnuCOBOL: an unsigned COMP-5 field that a whole number of 9 digits at
        most takes below zero starts again from its largest value, and so does a COMP counter of PERFORM VARYING; every other
        way of computing keeps the absolute value."""
        e = (op, old, by)
        it = self.by_name().get(old[2])
        if self.ibm or it is None or it.kind[4] not in native or it.kind[3] or it.kind[2]:
            return e
        if by[0] == "num":
            whole, below = by[2] == 0 and abs(by[1]) < 2**31, (by[1] > 0) == (op == "sub") and by[1] != 0
        elif by[:2] == ("load", "value"):
            if by[2] not in self.by_name():
                return e
            k = self.by_name()[by[2]].kind
            whole, below = k[1] + (k[4] in ("sepT", "sepL")) <= 9 and k[2] == 0, op == "sub" or k[3]
            if whole and op == "sub" and it.size == 8 and self.by_name()[by[2]].size == 4 and k[4] in ("comp", *NATIVE) and not k[3]:
                raise self.bad("SUBTRACT of an unsigned field of 4 bytes, that may hold 2 ** 31 or more, from an unsigned COMP-5 field")
        else:
            return e
        return ("prim", "fmod", (e, ("num", 256**it.size, 0))) if whole and below else e

    def kept(self, e: tuple, by: tuple) -> tuple:
        """ADD of one whole number to a COMP-3 field with an even number of digits. GnuCOBOL leaves a digit too many in the
        unused half byte, where some statements see it and others do not: the program stops there."""
        e = self.bounded(e, by)
        it = self.by_name().get(e[1][2]) if e[0] == "add" and e[1][:2] == ("load", "value") else None
        if self.ibm or it is None or it.kind[4] != "comp3" or it.kind[1] % 2:
            return e
        whole = by[2] == 0 if by[0] == "num" else by[:2] == ("load", "value") and by[2] in self.by_name() and self.by_name()[by[2]].kind[2] == 0
        return ("prim", "within", (e, ("num", it.kind[1] - it.kind[2], 0))) if whole else e

    def bounded(self, e: tuple, by: tuple) -> tuple:
        """`e`, that adds or subtracts `by`. GnuCOBOL reads an unsigned native field of 4 bytes with a sign: the program stops
        before 2 ** 31, at 10 digits."""
        it = self.by_name().get(by[2]) if by[:2] == ("load", "value") else None
        if self.ibm or it is None or it.kind[3] or it.kind[4] not in NATIVE or it.size != 4:
            return e
        if e[:2] == ("prim", "fmod"):
            return ("prim", "fmod", (self.bounded(e[2][0], by), e[2][1]))
        old = self.by_name().get(e[1][2])
        if old is None or old.size <= 4 and old.kind[4] in ("comp", *NATIVE):
            return e
        return (e[0], e[1], ("prim", "within", (by, ("num", 9 - it.kind[2], 0))))

    def with_raw_numbers(self, e: tuple, by: tuple, it: Item, exact: bool) -> tuple:
        """What `it` receives, with the way the statement reads a number without digits. `by`: the operand of ADD or SUBTRACT."""
        if by and not exact and it.kind[-1] != "comp":
            return short(e, by, self.by_name())
        return read_as("calculated", e, self.by_name())
