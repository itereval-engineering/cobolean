"""How GnuCOBOL compares numbers when one is in floating point, COMP-1 or COMP-2: within a ten-millionth, or exactly."""

from __future__ import annotations

from cobolean.second_reading.operands import Names, Written

ZERO = ("number", 0)
CALCULATIONS = {"add", "sub", "mul", "div", "pow", "quotient", "neg"}
#: functions whose result has the type of their arguments
SAME_TYPE = {"ABS", "MAX", "MIN"}


def storage(names: Names, a: tuple) -> str:
    """ "float", "double", or "" for another operand."""
    return names.floats.get(a[1], "") if a[0] == "field" and a[3] is None else ""


def is_float(names: Names, a: tuple) -> bool:
    if a[0] == "call" and a[1] in SAME_TYPE:
        return all(is_float(names, x) for x in a[2:])
    return bool(storage(names, a))


def has_float(names: Names, a: object) -> bool:
    return isinstance(a, tuple) and (a[:1] == ("field",) and a[1] in names.floats or any(has_float(names, x) for x in a))


def is_whole(names: Names, a: tuple) -> bool:
    """A number written without decimals, or a field that has none."""
    if a[0] == "number":
        return a[1].denominator == 1 and not (isinstance(a[1], Written) and a[1].decimals)
    return a == ("fill", "0") or a[0] == "field" and a[3] is None and names.whole.get(a[1], 99) <= 18


def related(names: Names, op: str, a: tuple, b: tuple) -> tuple:
    """The relation `a op b`. In floating point, two numbers are equal within a ten-millionth, but not in a calculation, nor when the one
    on the left meets a whole number."""
    if not names.floats or not has_float(names, (a, b)):
        return ("relation", op, a, b)
    exact = a[0] in CALCULATIONS or b[0] in CALCULATIONS or not is_float(names, a) and not is_float(names, b)
    if exact or is_float(names, a) and is_whole(names, b):
        return ("relation", op, a, b)
    return ("relation", op, ("call", "float_order", a, b), ZERO)


def between(names: Names, a: tuple, low: tuple, high: tuple) -> tuple:
    """low THRU high in EVALUATE. The lower bound is on the left when one of the two is in floating point."""
    turned = bool(names.floats) and has_float(names, (a, low))
    first = related(names, "le", low, a) if turned else related(names, "ge", a, low)
    return ("and", [first, related(names, "le", a, high)])
