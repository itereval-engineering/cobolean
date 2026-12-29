"""The short ways of the Python runtime must do what its general ways do."""

import random
import re
import sys
from collections.abc import Callable
from decimal import Decimal
from functools import partial

import pytest

from cobolean.paths import PYTHON_RUNTIME

sys.path.insert(0, str(PYTHON_RUNTIME))
import cobolrt
from cobolrt import CobolError, Edited, Item, Loc, Num, Storage, Text, W

PICTURES = ("ZZ,ZZ9.99", "$$,$$9.99-", "-(6)9.99", "+(5)9", "Z(5)", "***,**9.99CR", "ZZ9.99DB", "99/99/9999", "$ZZ,ZZZ.ZZ", "9(3)V99", "ZZZVPP", "B9B9.9")
VALUES = 4000
NEVER = re.compile("(?!)")


def expanded(picture: str) -> str:
    """Write each repeated character in full, as the translator gives a PICTURE to the runtime."""
    return re.sub(r"(.)\((\d+)\)", lambda m: m[1] * int(m[2]), picture)


def random_value(rnd: random.Random) -> int | Decimal:
    """Draw small and large values, with more decimals than a field keeps, so that some leave nothing but a sign."""
    value = rnd.choice((1, -1)) * rnd.choice((0, 1, 9, 99, rnd.randrange(10**4), rnd.randrange(10**11)))
    scale = rnd.randrange(6)
    return Decimal(value).scaleb(-scale) if scale else value


def outcome(ws: Storage, store: Callable[[], object]) -> tuple[bytes, str]:
    """Give the memory that a store leaves, and the error that it raises."""
    ws._mem[:] = b"?" * len(ws._mem)
    try:
        store()
    except CobolError as error:
        return bytes(ws._mem), str(error)
    return bytes(ws._mem), ""


@pytest.mark.parametrize("ibm", [False, True])
@pytest.mark.parametrize("picture", PICTURES)
def test_edited_field_takes_the_bytes_of_the_general_store(picture: str, ibm: bool) -> None:
    """A number goes straight to the bytes of the field; the general way passes by its digits."""
    # GIVEN fields with the PICTURE, one of them BLANK WHEN ZERO
    rnd = random.Random(picture)
    kinds = [Edited(expanded(picture), blank) for blank in ((False,) if "*" in picture else (False, True))]
    for kind in kinds:
        ws = Storage([Item("e", kind)], ibm=ibm)
        info = ws._items["e"]
        for _ in range(VALUES):
            value = random_value(rnd)
            # WHEN the same value is stored in both ways
            expected = outcome(ws, partial(ws._store, info, info.off, "value", value))
            obtained = outcome(ws, partial(setattr, ws, "e", value))
            # THEN the bytes are the same, or the refusal is
            assert obtained == expected, (picture, kind.bwz, value)


def test_a_usual_number_is_read_as_by_the_general_reader(monkeypatch: pytest.MonkeyPatch) -> None:
    """NUMVAL reads a sign, digits and a point at once; the general reader goes one character at a time."""
    # GIVEN random texts made of the characters of a number
    rnd = random.Random(3)
    texts = ["".join(rnd.choice("  0123456789+-.") for _ in range(rnd.randrange(7))) for _ in range(20000)]
    texts += ["9" * 38, "9" * 39, "0" * 40, "+" + "1" * 20 + "." + "2" * 18, "-" + "1" * 20 + "." + "2" * 19]

    def answers() -> list[tuple[int, dict]]:
        return [(fault, vars(read) if not fault else {}) for text in texts for fault, read in [cobolrt._read(text, False)]]

    usual = answers()
    # WHEN only the general reader is left
    monkeypatch.setattr(cobolrt, "_USUAL", NEVER)
    # THEN it finds the same faults and the same numbers
    for text, short, general in zip(texts, usual, answers(), strict=True):
        assert short[0] == general[0], text
        assert {k: short[1].get(k) for k in ("value", "decimals", "negative")} == {k: general[1].get(k) for k in ("value", "decimals", "negative")}, text


def test_initialize_leaves_the_same_bytes_the_second_time(monkeypatch: pytest.MonkeyPatch) -> None:
    """INITIALIZE keeps what it wrote the first time, and writes it again at the place of another occurrence."""
    # GIVEN a table of groups with every sort of field, a FILLER and a REDEFINES
    fields = [
        Item("a", Num(5, 2, True, "comp3")),
        Item("b", Text(4)),
        Item("filler_1", Text(3)),
        Item("c", Edited("ZZ9.99")),
        Item("d", Num(4, 0, True, "comp"), occurs=3),
        Item("e", Text(8), redefines="d"),
        Item("f", Num(3)),
    ]
    ws = Storage([Item("g", children=[Item("t", children=fields, occurs=3)])])
    monkeypatch.setattr(W, "ws", ws)
    info = ws._items["t"]
    ws._mem[:] = b"?" * len(ws._mem)
    # WHEN each occurrence is initialized
    for i in range(3):
        cobolrt.initialize(Loc(info, info.off + i * info.size))
    # THEN all hold the same bytes, and the FILLER is untouched
    rows = [bytes(ws._mem[info.off + i * info.size : info.off + (i + 1) * info.size]) for i in range(3)]
    assert rows[0] == rows[1] == rows[2]
    assert rows[0].count(b"?") == 3


def test_a_table_cannot_be_replaced() -> None:
    """The first access puts the table on the class of the view, where an assignment must still be refused."""
    # GIVEN a table that was already read
    ws = Storage([Item("g", children=[Item("t", Num(3), occurs=2)])])
    table = ws.t
    table[1] = 7
    # WHEN a value is given to the whole table
    # THEN it is refused, and the table keeps its values
    with pytest.raises(CobolError):
        ws.t = 5
    assert table[1] == 7
