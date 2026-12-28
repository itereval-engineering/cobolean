"""Numbers with P on the right of their PICTURE: 999PP holds the hundreds of the number, on three digits.

For the translation the field is a whole number of three digits. What reads it multiplies by 100, what writes it divides by 100."""

from __future__ import annotations

from collections.abc import Mapping

from cobolean.parser.model import Item, Program, expand_pic
from cobolean.parser.raw_numbers import digits_only
from cobolean.source import Unsupported

#: goes out of the model: 10 has more than one digit
IMPOSSIBLE = ("prim", "within", (("num", 10, 0), ("num", 1, 0)))


def refusal(line: int = 0) -> Unsupported:
    return Unsupported("PIC P in this statement", line)


def tens_of(picture: str, kind: tuple, ibm: bool, line: int) -> int:
    """The number of P on the right of this PICTURE."""
    if kind[0] != "num" or "P" not in picture:
        return 0
    if ibm:
        raise Unsupported("PIC P (IBM)", line)
    e = expand_pic(picture, line).rstrip("V")
    return len(e) - len(e.rstrip("P"))


def first_value(value: tuple | None, tens: int, line: int) -> tuple | None:
    if not tens or value in (None, ("fill", "0")):
        return value
    if value[0] == "num" and value[2] and value[1] % 10 ** value[2] == 0:
        value = ("num", value[1] // 10 ** value[2], 0)
    if value[0] != "num" or value[2] or value[1] % 10**tens:
        raise Unsupported("VALUE of a PIC P", line)
    return ("num", value[1] // 10**tens, *value[2:])


def check_addition(it: Item, e: tuple, plain: bool, line: int) -> None:
    """`plain`: an ADD or a SUBTRACT without a phrase; GnuCOBOL then adds a whole number without its last digits."""
    if it.tens and plain and e[0] in ("add", "sub"):
        raise refusal(line)


def same_digits(source: Item, target: Item, line: int) -> bool:
    """A MOVE between these numbers may copy the bytes."""
    if source.tens and target.kind[-1] == "comp3":
        raise refusal(line)  # GnuCOBOL writes bytes that are no digits
    return source.kind == target.kind and source.tens == target.tens


def digits_or_stop(it: Item, move: tuple) -> tuple:
    """MOVE of a text to a number. With P in the PICTURE, GnuCOBOL sees the other characters than digits only when they do not stand
    under a P: the program stops on them, and on a point if P is on the left (one point is right, two are not)."""
    left = it.kind[0] == "num" and it.kind[2] > it.kind[1]
    if not left and not it.tens:
        return move
    text, known = move[4][2][0], "0123456789 ," if left else "0123456789 .,"
    return ("if", ("test", ("prim", "is_class", (text, ("str", known)))), [move], [(*move[:4], IMPOSSIBLE)])


def stored(value: tuple, tens: int, items: Mapping[str, Item]) -> tuple:
    """What the field holds for this number."""
    if value[0] == "num":
        return ("num", value[1], value[2] + tens) if value[1] else value
    return ("mul", digits_only(value, items), ("num", 1, tens))


def scaled(tree, items: Mapping[str, Item]):
    """`tree` where the assignments to the fields with P store the number without its last zeros. Refused: what would show a field
    without them."""
    if not isinstance(tree, tuple | list) or not tree:
        return tree
    if tree[:2] == ("eff", "initialize"):
        return tree  # zero is zero
    if tree[0] == "mul" and tree[1][:2] == ("load", "value") and items[tree[1][2]].tens:
        return ("mul", digits_only(("load", "value", tree[1][2], scaled(tree[1][3], items)), items), tree[2])
    if tree[0] == "load" and items[tree[2]].tens:
        raise refusal()
    if tree[0] in ("assign", "try") and items[tree[2]].tens:
        value, n = tree[4], items[tree[2]].tens
        if tree[1] == "raw":
            if value[:2] != ("load", "text") or items[value[2]].tens != n:
                raise refusal()
            return (*tree[:3], scaled(tree[3], items), ("load", "text", value[2], scaled(value[3], items)), *tree[5:])
        return (*tree[:3], scaled(tree[3], items), stored(scaled(value, items), n, items), *(scaled(x, items) for x in tree[5:]))
    return type(tree)(scaled(x, items) for x in tree)


def write_scaled(p: Program) -> None:
    """Once the whole program is read."""
    items = {x.name: x for x in p.all}
    if any(x.tens for x in p.all):
        try:
            p.paras = [(name, cob, scaled(body, items)) for name, cob, body in p.paras]
        except Unsupported as e:
            p.issue(e)
