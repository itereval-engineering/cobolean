"""COMP-1 and COMP-2 of GnuCOBOL 3.1.2: which statements may use them, and how a comparison takes them (lean/Cobol/Floats.lean).

A calculation with them is exact, as with the decimal numbers: only the store cuts the result. What was not compared with
GnuCOBOL is refused, once the whole program is read."""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING

from cobolean.parser.model import FLOATS, NATIVE, Item, Program
from cobolean.parser.raw_numbers import CALCULATIONS, SHORT, digits_only
from cobolean.parser.trees import mark_of, marked, subterms
from cobolean.source import Tok, Unsupported

if TYPE_CHECKING:
    from cobolean.parser.conditions import ConditionParser

#: USAGE -> the kind of field
FLOATING = {"COMP-1": "float", "COMPUTATIONAL-1": "float", "FLOAT-SHORT": "float", "COMP-2": "double", "COMPUTATIONAL-2": "double", "FLOAT-LONG": "double"}
#: the functions that were compared with GnuCOBOL on floating-point arguments
FUNCTIONS = {"fabs", "floor", "intpart", "sqrt", "real_function", "float_order", "argument_quotient"}
EXTREMES = {"fmax": "float_max", "fmin": "float_min"}
ABSOLUTE_OR_EXTREME = [("prim", name) for name in ("fabs", *EXTREMES)]
LONGEST = 18  # digits of a number that a comparison with a floating-point field takes as it is


def refusal(what: str, line: int = 0) -> Unsupported:
    return Unsupported("COMP-1/COMP-2", line, what)


def floating(usage: str, ibm: bool, line: int) -> tuple:
    """The kind of such a field."""
    if ibm:
        raise Unsupported("COMP-1/COMP-2 in IBM mode", line)
    return ("num", 38, 19, True, usage)


def with_exponent(t: Tok) -> bool:
    """A literal like 1.5E3, that the lexer gives as 1500."""
    return t.kind == "num" and "E" in t.raw.upper()


def as_written(v: tuple, line: int) -> str:
    """A numeric literal, as text."""
    if "E" in v[3].upper():
        raise refusal("floating-point literal as text", line)
    return v[3]


def check_binary_move(v: tuple, it: Item, line: int) -> None:
    """GnuCOBOL never ends `MOVE 9.5E-2 TO B` when B is binary and has room for no digit of the number."""
    binary = it.kind[0] == "num" and it.kind[4] in ("comp", *NATIVE)
    if "E" in "".join(map(str, v[3:])).upper() and binary and v[2] - it.kind[2] + it.tens > len(str(abs(v[1]))):
        raise refusal("a small floating-point literal in a binary field", line)


def text_moved(v: tuple, line: int) -> tuple[int, int]:
    """MOVE of a text to a floating-point field: the digits that are read before the point, and after."""
    if v[0] != "ref" or v[1][2] is not None or v[1][0].kind[0] != "text" or v[1][0].size > LONGEST:
        raise refusal("MOVE of this text", line)
    return LONGEST, LONGEST


def is_float(e, items: Mapping[str, Item]) -> bool:
    """A floating-point field, or a function that has the type of such arguments."""
    if e[:2] in ABSOLUTE_OR_EXTREME:
        return all(is_float(x, items) for x in e[2])
    return e[:2] == ("load", "value") and items[e[2]].kind[-1] in FLOATS


def has_float(tree, items: Mapping[str, Item]) -> bool:
    return any(x[0] == "load" and x[2] in items and items[x[2]].kind[-1] in FLOATS for x in subterms(tree))


def in_operand(p: ConditionParser, *operands: tuple) -> bool:
    """One of these operands of a condition is or has a floating-point field."""
    return any(v[0] == "ref" and v[1][0].kind[-1] in FLOATS or v[0] == "expr" and has_float(v[1], p.by_name()) for v in operands)


def whole_number(e: tuple, items: Mapping[str, Item]) -> bool:
    """A literal or a field without decimals: GnuCOBOL compares it exactly with the floating-point field on its left."""
    if e[0] == "num":
        return e[2] == 0
    kind = items[e[2]].kind if e[:2] == ("load", "value") else ("",)
    return kind[0] == "num" and kind[2] == 0 and kind[1] <= LONGEST and kind[4] != "index"


def unless_zero(by: tuple, add: tuple, items: Mapping[str, Item]) -> tuple:
    """ADD or SUBTRACT of one number, without ROUNDED or ON SIZE ERROR. A zero in a field of nine digits at most, without decimals,
    leaves the bytes of the floating-point field as they are."""
    if not by or add[2] not in items or items[add[2]].kind[-1] not in FLOATS or add[1] != "move":
        return add
    if by[0] == "prim" or by[0] == "num" and not by[1]:
        raise refusal("ADD or SUBTRACT of zero or of a function")
    kind = items[by[2]].kind if by[:2] == ("load", "value") else ("",)
    if kind[0] != "num" or kind[-1] in FLOATS or kind[2] or kind[1] > SHORT:
        return add
    return ("if", ("cmp", "ne", digits_only(by, items), ("num", 0, 0)), [add], [])


def compared(p: ConditionParser, x: tuple, op: str, y: tuple, line: int) -> tuple | None:
    """The comparison of two numbers when one is in floating point; None if none is. Two such operands are equal within a
    ten-millionth, except when the one on the left meets a whole number, or when one of them is a calculation."""
    items = p.by_name()
    if not has_float((x, y), items):
        return None
    for e in (x, y):
        if e in p.p.from_functions or e[:2] in ABSOLUTE_OR_EXTREME[1:] and has_float(e, items) and not is_float(e, items):
            raise refusal("comparison with this function", line)
        if e[0] == "num" and len(str(abs(e[1]))) > LONGEST:
            raise refusal("comparison with a long literal", line)
        if any(n[0] == "load" and n[2] in items and items[n[2]].tens for n in subterms(e)):  # an index is not in `items`
            raise refusal("comparison with a PIC P", line)
    exact = x[0] in CALCULATIONS or y[0] in CALCULATIONS or not is_float(x, items) and not is_float(y, items)
    if exact or is_float(x, items) and whole_number(y, items):
        return ("cmp", op, x, y)
    return ("cmp", op, ("prim", "float_order", (x, y)), ("num", 0, 0))


class Floats:
    """The statements of a program that has floating-point fields, checked one by one."""

    def __init__(self, items: Mapping[str, Item]) -> None:
        self.items = items

    def float_field(self, name: str) -> bool:
        return self.items[name].kind[-1] in FLOATS

    def number(self, e: tuple) -> tuple:
        """A calculation where every operation was compared; the program stops on a field whose bytes are not digits."""
        if e[0] == "load":
            self.none_in(e[3])
            return digits_only(("load", "value", *e[2:]), self.items) if e[1] in ("filled", "calculated") else digits_only(e, self.items)
        if e[0] in CALCULATIONS:
            return (e[0], *(self.number(x) for x in e[1:]))
        if e[0] == "prim" and e[1] in FUNCTIONS:
            return (*e[:2], tuple(self.number(x) for x in e[2]))
        if e[0] == "prim" and e[1] in EXTREMES and has_float(e, self.items):
            return self.extreme(EXTREMES[e[1]], e)
        self.none_in(e)
        return e

    def extreme(self, name: str, e: tuple) -> tuple:
        """MAX or MIN: the arguments are compared from the left, and the first one stays when they are equal within a ten-millionth."""
        kept, *others = e[2]
        found, types = self.number(kept), {is_float(kept, self.items)}
        for x in others:
            here = is_float(x, self.items)
            if not here and len(types) > 1:
                raise refusal("FUNCTION MAX or MIN of these numbers")
            found = ("prim", name if here or True in types else e[1], (found, self.number(x)))
            types.add(here)
        return found

    def none_in(self, tree) -> None:
        if has_float(tree, self.items):
            raise refusal("in this statement")

    def stored(self, s: tuple) -> tuple:
        """assign or try."""
        _, mode, name, subs, e = s[:5]
        to_float = self.float_field(name)
        self.none_in(subs)
        if mode == "raw" and e[:2] == ("load", "text"):
            self.none_in(e[3])  # the bytes, as they are
        elif to_float or has_float(e, self.items):
            if mode == "raw" or self.items[name].kind[0] not in ("num", "edited") or e[:2] == ("prim", "round_to"):
                raise refusal("in this statement")
            e = self.number(e)
        return (*s[:4], e, *(self.checked(x) for x in s[5:]))

    def checked(self, tree):
        """`tree`, or a refusal."""
        if isinstance(tree, list):
            return [self.checked(x) for x in tree]
        if not isinstance(tree, tuple) or not tree:
            return tree
        if tree[0] in ("assign", "try"):
            return marked(self.stored(tree), mark_of(tree))
        if tree[0] == "cmp" and has_float(tree[2:], self.items):
            return (*tree[:2], self.number(tree[2]), self.number(tree[3]))
        if tree[0] == "callref":
            for x in tree[2]:
                self.none_in(x[3] if x[0] == "load" and x[1] == "ref" else x)
            return marked((*tree[:3], *(self.checked(x) for x in tree[3:])), mark_of(tree))
        if tree[0] == "load" and self.float_field(tree[2]):
            raise refusal("in this statement")
        if tree[:2] in (("eff", "display"), ("eff", "display_no_advancing"), ("eff", "initialize"), ("eff", "bind"), ("eff", "reset")):
            for x in tree[2]:
                allowed = x[0] == "load" and x[1] in ("show", "ref")
                self.none_in(x[3] if allowed else x)
            return tree
        return marked(tuple(self.checked(x) for x in tree), mark_of(tree))


def check_floats(p: Program) -> None:
    """Once the whole program is read."""
    items = {x.name: x for x in [*p.items, *p.all]}
    if not any(x.kind[-1] in FLOATS for x in items.values()):
        return
    floats = Floats(items)
    try:
        for f in p.files.values():
            floats.none_in(tuple(("load", "ref", k.name, ()) for k in f.get("keys") or ()))
        p.paras = [(name, cob, floats.checked(body)) for name, cob, body in p.paras]
    except Unsupported as e:
        p.issue(e)
