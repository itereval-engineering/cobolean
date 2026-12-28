"""Unsigned DISPLAY numbers whose bytes may not be digits, such as spaces: GnuCOBOL goes on with them, and the number that it reads
depends on the statement (lean/Cobol/Raw.lean). The tree says so where the operation alone does not tell."""

from __future__ import annotations

from collections.abc import Mapping

from cobolean.parser.model import Item, Program
from cobolean.parser.trees import mark_of, marked

LONGEST = 18  # digits
CALCULATIONS = {"add", "sub", "mul", "div", "pow", "neg"}
DIVISIONS = (("prim", "remainder"), ("prim", "argument_quotient"))
SHORT = 9  # digits, for the short way of ADD


def raw_field(e: tuple, items: Mapping[str, Item]) -> Item | None:
    """The field that `e` reads, if GnuCOBOL may read another number than its digits in it."""
    it = items.get(e[2]) if e[:2] == ("load", "value") else None
    if it is None or it.kind[0] != "num":
        return None
    _, digits, scale, signed, usage = it.kind
    return it if usage == "disp" and not signed and scale <= digits <= LONGEST else None


def read_as(mode: str, e: tuple, items: Mapping[str, Item], longest: int = LONGEST, whole: bool = False) -> tuple:
    """`e`, or `e` read with `mode` when it is a field that can be raw. `whole`: only without decimals."""
    it = raw_field(e, items)
    return e if it is None or it.kind[1] > longest or whole and it.kind[2] else ("load", mode, *e[2:])


def inside_brackets(e: tuple, items: Mapping[str, Item]) -> tuple:
    """A subscript, or the start or the length of a part: in `(A + 1)`, the bytes of A that are not digits count as 0. The program stops
    on `(A)`."""
    if e[0] not in ("add", "sub", "mul"):
        return e
    return (e[0], *(inside_brackets(read_as("filled", x, items), items) for x in e[1:]))


def short(e: tuple, by: tuple, items: Mapping[str, Item]) -> tuple:
    """`e`, that adds `by` to a field or subtracts it, with the way ADD and SUBTRACT read one operand of 9 digits at most."""
    if e[0] == "prim":
        return (*e[:2], (short(e[2][0], by, items), *e[2][1:]))
    return (*e[:2], read_as("filled", by, items, SHORT, whole=True)) if e[2] == by else e


def digits_only(e: tuple, items: Mapping[str, Item]) -> tuple:
    """`e`, where the program stops if the field is raw."""
    it = raw_field(e, items)
    return e if it is None else ("prim", "within", (e, ("num", it.kind[1] - it.kind[2], 0)))


def calculated(x: tuple, y: tuple, items: Mapping[str, Item]) -> tuple[tuple, tuple]:
    """Both sides of a comparison: the field compared with a calculation is part of it."""
    return (
        read_as("calculated", x, items) if y[0] in CALCULATIONS else x,
        read_as("calculated", y, items) if x[0] in CALCULATIONS else y,
    )


def divided(tree, items: Mapping[str, Item]):
    """`tree`, where a division or a power says how it reads a lone field."""
    if not isinstance(tree, tuple | list):
        return tree
    parts = [divided(x, items) for x in tree]
    if tree and (tree[0] in ("div", "pow") or tree[:2] in DIVISIONS):
        parts = [read_operand(x, items) for x in parts]
    if all(x is y for x, y in zip(parts, tree, strict=True)):
        return tree
    return parts if isinstance(tree, list) else marked(tuple(parts), mark_of(tree))


def read_operand(e, items: Mapping[str, Item]):
    """An operand, or the operands of a function."""
    if not isinstance(e, tuple):
        return e
    return read_as("calculated", e, items) if e[:1] == ("load",) else tuple(read_as("calculated", x, items) for x in e) if e and isinstance(e[0], tuple) else e


def write_raw(p: Program) -> None:
    """Once the whole program is read."""
    items = {x.name: x for x in p.all}
    p.paras = [(name, cob, divided(body, items)) for name, cob, body in p.paras]
