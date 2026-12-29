"""The statements that set a field in floating point: some copy its bytes, or leave them as they are.

The tree says it with a mode or a test. This module finds from the source which one there must be."""

from __future__ import annotations

from collections.abc import Iterator

from cobolean.second_reading.actions import Store, own
from cobolean.second_reading.meaning import same_condition
from cobolean.second_reading.nearness import ZERO, storage
from cobolean.second_reading.operands import Names
from cobolean.second_reading.statements import Statement
from cobolean.second_reading.tree import Tree

#: what the first reading reads of a text: digits before the point, and after
TEXT_DIGITS = (("num", 18, 0), ("num", 18, 0))


def way_differs(s: Statement, mine: list[Store], made: list[tuple], tree: Tree, names: Names) -> str:
    """What is not the same in the way a statement sets the fields in floating point."""
    if not names.floats:
        return ""
    for x in own(made):
        if x[0] in ("assign", "try") and not copied_well(s, x, tree, names):
            return "the way that it copies a number"
    found, wanted = list(guards(made, tree, names)), list(kept(s, mine, names))
    if len(found) != len(wanted) or not all(a == b and same_condition(x, y) for (a, x), (b, y) in zip(wanted, found, strict=True)):
        return "the test of a zero"
    return ""


def copied_well(s: Statement, x: tuple, tree: Tree, names: Names) -> bool:
    """MOVE between two fields of the same type copies the bytes, as with a group. Nothing else does."""
    value, target = x[4], tree.keys.get(x[2], x[2])
    source = tree.keys.get(value[2], value[2]) if value[0] == "load" else None
    if target not in names.floats and source not in names.floats:
        return True
    if value[:2] == ("prim", "text_to_num"):
        return x[1] != "raw" and value[2][1:] == TEXT_DIGITS
    bytes_only = s.verb == "MOVE" and source is not None and (names.floats.get(target) == names.floats.get(source) or bool({target, source} & names.groups))
    return (x[1] == "raw", value[:2] == ("load", "text")) == (bytes_only, bytes_only)


def guards(made: list[tuple], tree: Tree, names: Names) -> Iterator[tuple[int | str, tuple]]:
    """(field in floating point, the test that the tree makes before it sets it)"""
    for x in own(made):
        for y in x[2] if x[0] == "if" else ():
            if y[0] in ("assign", "try") and (place := tree.keys.get(y[2], y[2])) in names.floats:
                yield place, tree.condition(x[1])


def kept(s: Statement, mine: list[Store], names: Names) -> Iterator[tuple[int | str, tuple]]:
    """ADD or SUBTRACT of one short whole field: a zero does not touch the bytes of the number in floating point."""
    if s.verb not in ("ADD", "SUBTRACT") or s.branches or "GIVING" in map(str, s.head):
        return
    for x in mine:
        by = x.value[2]
        if storage(names, x.where) and not x.rounded and by[0] == "field" and by[3] is None and names.whole.get(by[1], 99) <= 9:
            yield x.where[1], ("relation", "ne", by, ZERO)
