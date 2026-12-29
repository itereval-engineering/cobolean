"""Functions inside an expression whose result does not depend on how IBM keeps the intermediate results.

IBM publishes the number of digits of these results for some functions only, and may use floating point for others. An expression
made of whole numbers that all stay below 10 ** 15 is exact in every one of these representations: nothing has to be assumed."""

from __future__ import annotations

from typing import TYPE_CHECKING

from cobolean.source import Unsupported

if TYPE_CHECKING:
    from cobolean.parser.model import Item

EXACT = 10**15  # long hexadecimal floating point holds every whole number up to 2 ** 56
LONGEST = 31  # digits of the longest number
Range = tuple[int, int]
#: numeric functions with an integer result of at most 9 digits
INTEGERS = {"length", "ord_", "integer_of_date", "integer_of_day", "date_of_integer", "test_date", "test_numval", "numval_c_error", "argument_count"}


def of_field(it: Item) -> Range | None:
    """The values of a whole number, from its picture, or from its size when the picture does not limit it."""
    kind, digits, scale, signed, usage = it.kind
    if kind != "num" or scale:
        return None
    top = 2 ** (8 * it.size) if usage in ("zcomp5", "comp5", "index") else 10**digits
    return (-top if signed else 0), top


def of_quotient(e: tuple, items: dict[str, Item]) -> Range | None:
    """The whole part of a positive number divided by a literal: the decimals that IBM drops do not change it."""
    a, b = whole_range(e[1], items), e[2]
    if a is None or a[0] < 0 or b[0] != "num" or b[2] or b[1] <= 0:
        return None
    return 0, a[1]


def digits_of(top: int) -> int:
    return len(str(top - 1)) if top > 1 else 1


def guarded(e: tuple, items: dict[str, Item]) -> tuple:
    """`e`, with a check at the run for what the translator cannot know: NUMVAL gives a whole number, and the number divided
    in INTEGER is not below zero. The program stops when it is not so."""
    if e[0] not in ("neg", "add", "sub", "mul", "div", "prim"):
        return e
    if e[0] != "prim":
        return (e[0], *(guarded(x, items) for x in e[1:]))
    if e[1] in ("numval", "numval_c"):
        return ("prim", "whole_within", (e, ("num", min(length_of(e[2][0], items), 14), 0), ("num", 1, 0)))
    if e[1] not in ("floor", "intpart", "fabs", "fmax", "fmin", "fmod", "frem"):
        return e
    args = [guarded(x, items) for x in e[2]]
    if e[1] in ("floor", "intpart") and args[0][0] == "div":
        a = whole_range(args[0][1], items)
        if a and a[0] < 0 < a[1]:
            args[0] = ("div", ("prim", "whole_within", (args[0][1], ("num", digits_of(a[1]), 0), ("num", 0, 0))), args[0][2])
    return ("prim", e[1], tuple(args))


def length_of(text: tuple, items: dict[str, Item]) -> int:
    """The most characters that this text can have; a large number when it is not known."""
    if text[0] == "str":
        return len(text[1])
    if text[:2] == ("prim", "part"):
        size = text[2][2]
        return size[1] if size[0] == "num" else length_of(text[2][0], items)
    if text[0] == "prim" and text[1].startswith("trim"):
        return length_of(text[2][0], items)
    return items[text[2]].size or 99 if text[0] == "load" and text[2] in items else 99


def of_function(e: tuple, items: dict[str, Item]) -> Range | None:
    name, args = e[1], e[2]
    if name == "whole_within":
        top = 10 ** args[1][1]
        return (-top if args[2][1] else 0), top
    if name in ("floor", "intpart") and args[0][0] == "div":
        return of_quotient(args[0], items)
    if name not in ("floor", "intpart", "fabs", "fmax", "fmin", "fmod", "frem"):
        return None
    ranges = [whole_range(x, items) for x in args]
    known = [r for r in ranges if r is not None]
    if len(known) < len(ranges):
        return None
    if name in ("fmod", "frem"):
        return (0, known[1][1]) if known[0][0] >= 0 and args[1][0] == "num" and known[1][0] > 0 else None
    if name == "fabs":
        return 0, max(abs(known[0][0]), abs(known[0][1]))
    return min(r[0] for r in known), max(r[1] for r in known)


def whole_range(e: tuple, items: dict[str, Item]) -> Range | None:
    """The smallest and largest values of `e`, if it and all that it computes are whole numbers below EXACT; else None."""
    if e[0] == "num":
        found = None if e[2] else (int(e[1]), int(e[1]))
    elif e[0] == "load":
        found = of_field(items[e[2]]) if e[1] == "value" and e[2] in items else None
    elif e[0] == "prim":
        found = of_function(e, items)
    elif e[0] in ("neg", "add", "sub", "mul"):
        a, b = whole_range(e[1], items), (0, 0) if e[0] == "neg" else whole_range(e[2], items)
        if a is None or b is None:
            return None
        if e[0] == "mul":
            ends = [x * y for x in a for y in b]
            found = min(ends), max(ends)
        else:
            found = (a[0] + b[0], a[1] + b[1]) if e[0] == "add" else (a[0] - b[1], a[1] - b[0]) if e[0] == "sub" else (-a[1], -a[0])
    else:
        return None
    return found if found and max(abs(found[0]), abs(found[1])) <= EXACT else None


def is_whole(e: tuple, items: dict[str, Item]) -> bool:
    """A whole number, without a calculation that could drop digits."""
    if e[0] == "num":
        return not e[2]
    if e[0] == "load":
        return e[1] == "value" and items[e[2]].kind[0] == "num" and not items[e[2]].kind[2]
    if e[0] == "prim":
        return e[1] in INTEGERS or whole_range(e, items) is not None
    return e[0] in ("neg", "add", "sub", "mul") and all(is_whole(x, items) for x in e[1:])


def whole_operands(e: tuple, items: dict[str, Item]) -> bool:
    """A calculation on whole numbers and NUMVAL: only the data say whether its result has decimals."""
    if e[0] == "prim" and e[1] in ("numval", "numval_c"):
        return True
    return is_whole(e, items) or e[0] in ("neg", "add", "sub", "mul", "div") and all(whole_operands(x, items) for x in e[1:])


def whole_arguments(name: str, args: list[tuple], items: dict[str, Item], line: int) -> list[tuple]:
    """The arguments of MOD or REM, which IBM wants whole: the program stops when the result of a calculation is not. The result
    of MOD has as many digits as the shorter argument, and loses the others."""
    if not all(whole_operands(x, items) for x in args):
        raise Unsupported(f"FUNCTION {name} of a number that can have decimals (IBM)", line)
    checked = [x if is_whole(x, items) else ("prim", "whole_within", (x, ("num", 14 if x[0] == "prim" else LONGEST, 0), ("num", 1, 0))) for x in args]
    if name == "REM":
        return checked
    first, second = (items[x[2]].kind if x[0] == "load" else None for x in args)
    digits = second[1] if second else len(str(abs(args[1][1]))) if args[1][0] == "num" else 99
    if first and first[3] and first[1] < digits or args[0][0] == "num" and args[0][1] < 0 and len(str(-args[0][1])) < digits:
        raise Unsupported("FUNCTION MOD of a signed number shorter than the divisor (IBM)", line)
    return checked
