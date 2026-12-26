"""Whether two operands are written the same."""

from __future__ import annotations

from fractions import Fraction

LITERALS = {"number", "text", "fill"}
#: names of one function
SYNONYMS = {"CONCAT": "CONCATENATE", "TEST-NUMVAL-F": "TEST-NUMVAL"}


def same(mine: tuple | None, theirs: tuple | None) -> bool:
    """`mine`: an operand of the second reading; `theirs`: that of the tree."""
    if mine is None or theirs is None:
        return mine is theirs
    if "any" in (mine[0], theirs[0]):
        return True
    if theirs[0] == "wrap":  # written in the source, or added for a native field
        return same(mine, ("call", "MOD", *theirs[1:])) or same(mine, theirs[1])
    if mine[0] in LITERALS and theirs[0] in LITERALS:
        return same_literal(mine, theirs)
    if mine[0] != theirs[0]:
        return False
    if mine[0] == "field":
        return mine[1] == theirs[1] and all_same(mine[2], theirs[2]) and same_part(mine[3], theirs[3])
    if mine[0] == "call":
        names = [SYNONYMS.get(x, x) for x in (mine[1], theirs[1])]
        return names[0] == names[1] and all_same(mine[2:], theirs[2:])
    return all_same(mine[1:], theirs[1:])


def all_same(mine: tuple, theirs: tuple) -> bool:
    return len(mine) == len(theirs) and all(map(same, mine, theirs))


def same_part(mine: tuple | None, theirs: tuple | None) -> bool:
    """The tree adds a part to a group whose size varies: from the first character, as many as there are now."""
    if mine is None and theirs is not None:
        return theirs[0] == ("number", 1)
    return mine is theirs or mine is not None and theirs is not None and all_same(mine, theirs)


def same_literal(a: tuple, b: tuple) -> bool:
    """A number may be compared or moved as text, and a figurative constant has the length it needs."""
    if a[0] == b[0]:
        return a[1] == b[1]
    x, y = sorted((a, b), key=lambda e: e[0])  # fill, number, text
    if x[0] == "fill":
        return x[1] == "0" and y[1] == 0 if y[0] == "number" else bool(y[1]) and y[1] == (x[1] * len(y[1]))[: len(y[1])]
    text = y[1].strip()
    return text.replace(".", "", 1).lstrip("+-").isdigit() and Fraction(text if text[0] != "." else "0" + text) == x[1]
