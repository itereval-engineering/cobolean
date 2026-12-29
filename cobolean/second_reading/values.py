"""The VALUE of the fields, and the pictures of the edited ones: what each field holds, or shows, by itself."""

from __future__ import annotations

from fractions import Fraction

from cobolean.parser.model import Item
from cobolean.second_reading.meaning import equal
from cobolean.second_reading.operands import Names, Operands
from cobolean.second_reading.pictures import characters
from cobolean.second_reading.records import Data, Field
from cobolean.second_reading.words import Cursor

LITERALS = {"str": "text", "fill": "fill"}


def value_differs(f: Field, it: Item) -> bool:
    """`declared` is the VALUE as the first reading found it, before it looks for the characters that the field holds."""
    mine = Operands(Cursor(f.value), Names(Data())).operand(moved=True) if f.value else None
    theirs = it.declared
    if mine is None or theirs is None:
        return mine is not theirs
    if theirs[0] == "num":
        return not equal(mine, ("number", Fraction(theirs[1] * 10**it.tens, 10 ** theirs[2])))
    return not equal(mine, (LITERALS[theirs[0]], theirs[1]))


def edition_differs(f: Field, it: Item) -> bool:
    """`kind`: ("edited", picture, size, digits, scale, BLANK WHEN ZERO, ...)."""
    if not f.picture or it.kind[0] != "edited":
        return False
    return characters(f.picture.text, f.line) != characters(it.kind[1], f.line) or f.blank != bool(it.kind[5])
