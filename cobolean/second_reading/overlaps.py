"""STRING and UNSTRING on fields that they write themselves. GnuCOBOL reads each source once the ones before it are written.

The library reads them all first. So the first reading keeps a source in a field of its own, after a STRING of the sources before it."""

from __future__ import annotations

from fractions import Fraction

from cobolean.second_reading.actions import Actions, own
from cobolean.second_reading.meaning import equal
from cobolean.second_reading.operands import Names
from cobolean.second_reading.records import Field
from cobolean.second_reading.runs import NONE, Run
from cobolean.second_reading.tree import Tree

WHOLE = (("number", Fraction(1)), ("number", Fraction(1)))


class Overlaps:
    """`run`: the operation of the second reading."""

    def __init__(self, tree: Tree, names: Names, run: Run) -> None:
        self.tree, self.names, self.run = tree, names, run

    def differ(self, made: list[tuple], theirs: Actions) -> str:
        """After it, `theirs` has the last operation only, with the sources in place of their copies."""
        if self.run.names == ("unstring",):
            return self.unstring_differs(made)
        first = 2 + 2 * (self.run.names == ("string_into_part",))
        target, pointer, parts = self.target(first), self.run.given[first - 1], self.run.given[first:]
        copies: dict[str, tuple[tuple, int]] = {}  # the field of the first reading -> what it holds, and the sources written before
        written, given = 0, ()
        for s in own(made):
            if s[0] == "assign" and self.names.is_added(self.tree.keys.get(s[2], s[2])):
                copies[s[2]] = s[4], written
            elif s[0] in ("eff", "effif") and s[1] in self.run.names:
                if written and pointer != NONE:  # it would move twice
                    return "POINTER"
                start, given = tuple(map(self.tree.operand, s[2][:first])), s[2][first:]
                if not all(map(equal, self.run.given[:first], start)) or len(given) > len(parts):
                    return "the field that it writes"
                again = written or len(given) < len(parts)
                for k in range(0, len(given), 2):
                    if not self.is_read(parts[k], given[k], copies, k // 2, target, bool(again)) or not equal(parts[k + 1], self.tree.operand(given[k + 1])):
                        return "a source"
                    if self.shares(parts[k + 1], target):
                        return "a delimiter"
                written = len(given) // 2
        if len(given) != len(parts):
            return "the number of sources"
        theirs.runs = [(self.run.names[0], self.run.given)]
        return ""

    def target(self, first: int) -> tuple:
        a = self.run.given[0]
        return (*a[:3], self.run.given[1:3]) if first == 4 else a

    def is_read(self, mine: tuple, theirs: tuple, copies: dict, rank: int, target: tuple, again: bool) -> bool:
        """`rank`: of the source; `again`: an operation that writes the sources again comes before or after."""
        kept = theirs[2][0] if theirs[:2] == ("prim", "part") else theirs
        if kept[0] != "load" or kept[2] not in copies:
            return equal(mine, self.tree.operand(theirs)) and not (self.shares(mine, target) and (rank or again))
        value, before = copies[kept[2]]
        if kept is theirs or theirs[2][1] != ("num", 1, 0) or theirs[2][2][0] != "load":
            return False
        size = copies.get(theirs[2][2][2])  # the characters that the source had then
        return size == (("prim", "length", (value,)), before) and before == rank and equal(mine, self.tree.operand(value))

    def unstring_differs(self, made: list[tuple]) -> str:
        """The source may be written by the last field only, once it is kept elsewhere. After ALL, GnuCOBOL reads it again."""
        source, _, _, count, *rest = self.run.given
        limits, into = rest[: 2 * int(count[1])], rest[2 * int(count[1]) :]
        shared = [k for k, x in enumerate(into) if self.shares(source, x)]
        if not shared:
            return ""
        kept = any(s[0] == "assign" and self.names.is_added(self.tree.keys.get(s[2], s[2])) and equal(source, self.tree.operand(s[4])) for s in own(made))
        return "" if kept and shared == [len(into) - 3] and not any(x[1] for x in limits[::2]) else "the source"

    # -- places ----------------------------------------------------------------------------------
    def shares(self, a: tuple, b: tuple) -> bool:
        """Whether two operands are sure to have bytes in common."""
        if a[0] in ("call", "part"):
            return any(self.shares(x, b) for x in a[1:] if isinstance(x, tuple))
        if a[0] != "field" or b[0] != "field" or a[2] or b[2]:
            return a[0] == "field" and a == b
        x, y = self.bytes(a), self.bytes(b)
        return x is not None and y is not None and x[0] is y[0] and x[1] < y[2] and y[1] < x[2]

    def bytes(self, a: tuple) -> tuple[Field, int, int] | None:
        """The record of a field, and the bytes that it takes there; None if they depend on the run."""
        f = next((x for x in self.names.data.fields if x.place == a[1]), None)
        if f is None or f.any_length or f.dimensions():
            return None
        start, size = a[3] or (WHOLE[0], ("number", Fraction(f.size)))
        if start[0] != "number" or size[0] != "number":
            return None
        at = f.offset + int(start[1]) - 1
        record = (f, *f.above())[-1]
        while record.redefines:
            record = record.redefines
        return record, at, at + int(size[1])
