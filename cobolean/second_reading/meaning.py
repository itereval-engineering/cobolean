"""Whether two calculations, or two conditions, give the same result, however each reading writes them.

Both are computed with the same arbitrary numbers in place of the fields: the first reading may join constants, change the order
of the terms or scale the digits, so the forms differ when the results do not."""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from fractions import Fraction

from cobolean.second_reading.agreement import LITERALS, SYNONYMS, same
from cobolean.second_reading.conditions import OPPOSITE

OPERATIONS: dict[str, Callable] = {"add": lambda x, y: x + y, "sub": lambda x, y: x - y, "mul": lambda x, y: x * y}

MIRRORED = {"eq": "eq", "ne": "ne", "lt": "gt", "gt": "lt", "le": "ge", "ge": "le"}


class Unknown(Exception):
    """A part that the second reading does not compute."""


def drawn(*what: object) -> Fraction:
    """An arbitrary number, always the same for the same things."""
    digest = hashlib.blake2b(repr(what).encode(), digest_size=6).digest()
    return Fraction(int.from_bytes(digest, "big") + 1, 97)


def root(x: Fraction) -> Fraction:
    return drawn("root", x)


def power(a: Fraction, n: tuple) -> Fraction:
    """With an exponent in quarters, a product of square roots: A ** 1.5 is A * SQRT(A)."""
    if n[0] != "number" or n[1].denominator not in (2, 4) or not 0 < n[1] <= 4:
        return drawn("pow", a, value(n))
    quarters = int(n[1] * 4)
    return a ** (quarters // 4) * (root(a) if quarters % 4 >= 2 else 1) * (root(root(a)) if quarters % 2 else 1)


def value(e: tuple | None) -> Fraction:
    if e is None or e[0] == "any":
        raise Unknown
    kind = e[0]
    if kind == "number":
        return Fraction(e[1])
    if kind in LITERALS or kind == "none":
        return drawn(e)
    if kind == "field":
        return drawn(kind, e[1], [value(x) for x in e[2]], [value(x) for x in e[3] or ()])
    if kind == "pow":
        return power(value(e[1]), e[2])
    if e[:2] == ("call", "SQRT") and len(e) == 3:
        return root(value(e[2]))
    given = [value(x) if isinstance(x, tuple) else x for x in e[1:]]
    if kind in OPERATIONS:
        return OPERATIONS[kind](*given)
    if kind == "neg":
        return -given[0]
    if kind == "div" and given[1]:
        return given[0] / given[1]
    if kind == "call":
        given[0] = SYNONYMS.get(given[0], given[0])
    return drawn(kind, *given)


def unwrapped(e: tuple | None, keep: bool) -> tuple | None:
    """`keep`: the modulo of a native field is a function of the source."""
    if not isinstance(e, tuple):
        return e
    if e[:1] == ("wrap",):
        return ("call", "MOD", unwrapped(e[1], keep), e[2]) if keep else unwrapped(e[1], keep)
    return tuple(unwrapped(x, keep) for x in e)


def equal(mine: tuple | None, theirs: tuple | None) -> bool:
    if same(mine, theirs):
        return True
    try:
        return value(mine) in (value(unwrapped(theirs, True)), value(unwrapped(theirs, False)))
    except Unknown:
        return False


def normal(c: tuple, positive: bool = True) -> tuple:
    """The condition without NOT, and with one list for the conditions that AND, or OR, joins."""
    k = c[0]
    if k == "not":
        return normal(c[1], not positive)
    if k in ("and", "or"):
        kind = k if positive else {"and": "or", "or": "and"}[k]
        parts = []
        for x in c[1]:
            n = normal(x, positive)
            parts += n[1] if n[0] == kind else [n]
        return kind, parts
    if k == "relation":
        return (k, c[1] if positive else OPPOSITE[c[1]], c[2], c[3])
    return (*c, positive)


def same_condition(mine: tuple, theirs: tuple) -> bool:
    return alike(normal(mine), normal(theirs))


def unsigned(a: tuple) -> tuple:
    """GnuCOBOL forgets the sign of a literal on the right of an unsigned native field of 8 bytes, and the first reading says so."""
    return ("number", a[1] + 2**64) if a[0] == "number" and a[1] < 0 else a


def alike(a: tuple, b: tuple) -> bool:
    if a[0] != b[0]:
        return False
    if a[0] in ("and", "or"):
        return len(a[1]) == len(b[1]) and all(map(alike, a[1], b[1]))
    if a[0] == "relation":
        straight = a[1] == b[1] and equal(a[2], b[2]) and (equal(a[3], b[3]) or equal(unsigned(a[3]), b[3]))
        straight = straight or a[1] == b[1] and b[3] == ("number", 0) and equal(("sub", a[2], a[3]), b[2])  # A > B is A - B > 0
        return straight or a[1] == MIRRORED[b[1]] and equal(a[2], b[3]) and equal(a[3], b[2])
    if a[0] == "class":
        return b[1] in (a[1], "") and a[3] == b[3] and equal(a[2], b[2])
    return a == b
