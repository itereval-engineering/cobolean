"""Calculations between constants, that GnuCOBOL makes at compile time in 64 bits."""

from __future__ import annotations

from fractions import Fraction

FUNCTION_SCALE = 36  # the decimals of PI and E, that are functions and not constants
LONGEST = 19  # digits in 64 bits


def computed_like_fields(op: str, a: tuple, b: tuple) -> bool:
    """In COMPUTE, GnuCOBOL gives to these constants the result that two fields would have; not so in a condition."""
    if op == "pow":
        return a[0] == b[0] == "num" and b[2] == 0 and 0 < b[1] < 20 and 0 < a[1] ** b[1] < 10**17
    return op != "div" or b[0] == "num" and b[1] != 0


def folded(e: tuple) -> tuple[int, int] | None:
    """The digits and the scale of a constant that GnuCOBOL may compute at compile time; None when it leaves it for later."""
    if e[0] == "num":
        return None if e[2] == FUNCTION_SCALE else (e[1], e[2])
    if e[0] == "neg":
        return folded(("sub", ("num", 0, 0), e[1]))
    a, b = folded(e[1]), folded(e[2])
    if a is None or b is None:
        return None
    if e[0] in ("add", "sub"):
        x, y, scale = *aligned(a, b), max(a[1], b[1])
        return (x + y if e[0] == "add" else x - y), scale
    if e[0] == "mul":
        return a[0] * b[0], a[1] + b[1]
    if e[0] == "pow":
        return a[0] ** b[0], a[1] * b[0]
    exact = Fraction(a[0] * 10 ** b[1], b[0] * 10 ** a[1])
    scale = next((k for k in range(LONGEST) if 10**k % exact.denominator == 0), None)
    return None if scale is None else (int(exact * 10**scale), scale)


def aligned(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
    return a[0] * 10 ** max(0, b[1] - a[1]), b[0] * 10 ** max(0, a[1] - b[1])


def past_64_bits(op: str, a: tuple, b: tuple) -> bool:
    """Would GnuCOBOL lose digits when it computes these constants at compile time?"""
    x, y = folded(a), folded(b)
    if x is None or y is None:
        return False
    result = folded((op, a, b)) or (0, 0)
    return max(map(abs, (*aligned(x, y), result[0]))) >= 10**17
