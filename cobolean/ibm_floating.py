"""Expressions that IBM computes in floating point: those that hold NUMVAL, SQRT, or a power whose exponent has decimals.

IBM evaluates the whole expression in long precision, extended with ARITH(EXTEND), and rounds the result as it is stored, with or
without ROUNDED (Programming Guide, "Conversions and precision" and "Floating-point data and intermediate results"). It does not
publish the accuracy of each operation. The exact value is therefore computed with a bound of its error, much larger than that of
these formats, and the program stops when the bound reaches the middle of two values of the receiving field: the rounded result
is the same whatever the error of IBM is within the bound."""

from __future__ import annotations

from typing import TYPE_CHECKING

from cobolean.ibm_functions import INTEGERS, guarded, whole_range
from cobolean.source import Unsupported

if TYPE_CHECKING:
    from cobolean.parser.model import Item

#: Digits taken as exact: long precision has 15 at least, extended 32.
DIGITS = {"COMPAT": 13, "EXTEND": 28}
TEXT_TO_NUMBER = ("numval", "numval_c")
LARGEST = 600  # nodes of a tree: beyond, the program would not be readable
Known = tuple[tuple, tuple | None]  # a value, and the bound of its error, None if it is exact


def size(e: object) -> int:
    return 1 + sum(map(size, e)) if isinstance(e, tuple) else 0


def functions(e: object) -> set[str]:
    if not isinstance(e, tuple) or not e:
        return set()
    return ({e[1]} if e[0] == "prim" else set()).union(*map(functions, e))


def decimal_exponent(e: object, items: dict[str, Item]) -> bool:
    """Is there a power whose exponent has decimals in its description?"""
    if not isinstance(e, tuple):
        return False
    if e and e[0] == "pow":
        n = e[2]
        if n[0] == "num" and n[2] or n[0] == "load" and n[2] in items and items[n[2]].kind[2]:
            return True
    return any(decimal_exponent(x, items) for x in e)


def is_floating(e: tuple, items: dict[str, Item]) -> bool:
    return bool(functions(e) & {"positive_root", *TEXT_TO_NUMBER}) or decimal_exponent(e, items)


def alone(x: tuple, y: tuple) -> bool:
    """Two operands without a calculation: IBM compares them as they are."""
    return {x[0], y[0]} <= {"num", "load", "prim"} and "positive_root" not in functions(x) | functions(y)


def plus(*errors: tuple | None) -> tuple | None:
    found = [x for x in errors if x is not None]
    if not found:
        return None
    total = found[0]
    for x in found[1:]:
        total = ("add", total, x)
    return total


def absolute(e: tuple) -> tuple:
    return ("num", abs(e[1]), e[2]) if e[0] == "num" else ("prim", "fabs", (e,))


class Floating:
    def __init__(self, arith: str, items: dict[str, Item], line: int) -> None:
        self.digits, self.items, self.line = DIGITS[arith], items, line

    def refuse(self, what: str) -> Unsupported:
        return Unsupported(what + " (IBM)", self.line)

    def stored(self, e: tuple, scale: int) -> tuple:
        """The result as a field with `scale` decimals receives it."""
        value, error = self.known(e)
        found = ("prim", "settled", (value, error or ("num", 0, 0), ("num", scale, 0)))
        if size(found) > LARGEST:
            raise self.refuse("long calculation in floating point")
        return found

    def own(self, e: tuple) -> tuple | None:
        """The error of the number nearest to `e`."""
        found = whole_range(e, self.items)
        if found and max(map(abs, found)) < 10 ** (self.digits + 2):
            return None
        return ("prim", "float_error", (e, ("num", self.digits, 0)))

    def known(self, e: tuple) -> Known:
        kind = e[0]
        if kind in ("num", "load"):
            return e, self.own(e)
        if kind == "neg":
            value, error = self.known(e[1])
            return ("neg", value), error
        if kind == "prim":
            return self.function(e)
        if kind == "pow":
            return self.power(e)
        if kind not in ("add", "sub", "mul", "div"):
            raise self.refuse("floating point")
        (a, ea), (b, eb) = self.known(e[1]), self.known(e[2])
        if kind == "div" and eb and self.can_be_zero(b):
            b = ("prim", "certain", (b, eb))
        value = (kind, a, b)
        if kind in ("add", "sub"):
            return value, plus(ea, eb, self.own(value))
        if kind == "mul":
            first = ("mul", absolute(a), eb) if eb else None
            second = ("mul", plus(absolute(b), eb), ea) if ea else None
            return value, plus(first, second, self.own(value))
        return value, self.quotient_error(value, ea, eb)

    def quotient_error(self, value: tuple, ea: tuple | None, eb: tuple | None) -> tuple | None:
        _, _, b = value
        found = plus(ea, ("mul", absolute(value), eb) if eb else None)
        if found:
            found = ("div", found, ("sub", absolute(b), eb) if eb else absolute(b))
        return plus(found, self.own(value), ("num", 1, 36))  # the last digit of the quotient itself

    def can_be_zero(self, e: tuple) -> bool:
        """A sum of numbers that are not exact can be zero here and not for IBM, or the reverse."""
        if e[0] in ("num", "load"):
            return False
        return e[0] in ("add", "sub") or any(map(self.can_be_zero, e[2] if e[0] == "prim" else e[1:]))

    def compared(self, x: tuple, y: tuple) -> tuple[tuple, tuple]:
        """What to compare instead of `x` and `y`: their difference, whose sign is sure, and zero."""
        value, error = self.known(("sub", x, y))
        found = ("prim", "certain", (value, error)) if error else value
        if size(found) > LARGEST:
            raise self.refuse("long calculation in floating point")
        return found, ("num", 0, 0)

    def function(self, e: tuple) -> Known:
        name, args = e[1], e[2]
        if name in TEXT_TO_NUMBER:
            return e, self.own(e)
        if name == "positive_root":
            if not functions(args[0]) & {"positive_root", *TEXT_TO_NUMBER} and has_division(args[0]):
                raise self.refuse("division inside FUNCTION SQRT")  # computed apart, in fixed point
            return self.root(*self.known(args[0]))
        if name in ("fabs", "fmax", "fmin"):
            if has_division(e):
                raise self.refuse("function inside an expression")
            found = [self.known(x) for x in args]
            return ("prim", name, tuple(x for x, _ in found)), plus(*(x for _, x in found))
        checked = guarded(("prim", name, tuple(guarded(x, self.items) for x in args)), self.items)
        arguments = [whole_range(x, self.items) for x in checked[2]]
        if whole_range(checked, self.items) is None and (name not in INTEGERS or None in arguments):
            raise self.refuse("function inside an expression")
        return checked, None

    def root(self, a: tuple, error: tuple | None) -> Known:
        value = ("prim", "positive_root", (a,))
        found = ("mul", value, ("num", 1, self.digits))
        if error:
            found = ("add", ("sub", ("prim", "sqrt", (("add", a, error),)), ("prim", "sqrt", (("sub", a, error),))), found)
        return value, found

    def power(self, e: tuple) -> Known:
        (a, ea), n = self.known(e[1]), e[2]
        if n[0] == "num" and n[2]:
            quarters = n[1] * 100 // 10 ** n[2]
            if n[1] * 100 % 10 ** n[2] or quarters % 25 or not 0 < quarters <= 400:
                raise self.refuse("exponentiation")
            return self.quarters(a, ea, quarters // 25)
        found = whole_range(n, self.items)
        if found is None or found[0] < 0 or found[1] > 10**9:
            raise self.refuse("exponentiation")
        value = ("pow", a, n)
        own = self.own(value)
        inherited = ("sub", ("pow", ("add", absolute(a), ea), n), absolute(value)) if ea else None
        return value, plus(inherited, ("mul", own, ("add", n, ("num", 1, 0))) if own else None)

    def quarters(self, a: tuple, ea: tuple | None, n: int) -> Known:
        """`a ** (n / 4)`, as a product of square roots: each one adds its own error, more than one function would."""
        half = self.root(a, ea)
        factors: list[Known] = [(a, ea)] * (n // 4) + ([half] if n % 4 >= 2 else []) + ([self.root(*half)] if n % 2 else [])
        value, error = factors[0]
        for b, eb in factors[1:]:
            product = ("mul", value, b)
            error = plus(("mul", absolute(value), eb) if eb else None, ("mul", plus(absolute(b), eb), error) if error else None, self.own(product))
            value = product
        return value, error


def has_division(e: object) -> bool:
    return isinstance(e, tuple) and bool(e) and (e[0] == "div" or any(map(has_division, e)))
