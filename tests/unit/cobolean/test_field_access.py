"""The fast field accesses of the runtime must give what its reference accesses give, whatever the format and the bytes."""

import random
import sys
from collections.abc import Callable
from decimal import Decimal

import pytest

from cobolean.paths import PYTHON_RUNTIME

sys.path.insert(0, str(PYTHON_RUNTIME))
from cobolrt import ALL, CobolError, Item, Num, Raw, SizeError, Storage, Text

USAGES = ("disp", "lead", "sepT", "sepL", "comp3", "comp", "comp5", "index", "zdisp", "zlead", "zcomp3", "zcomp", "zcomp5")
READ_ONLY = ("text", "digits", "show", "zoned", "ref")
WRITE_ONLY = ("raw", "rounded", "checked", "checked_rounded")
MODES = ("value", *READ_ONLY, *WRITE_ONLY)
FORMATS = 3000
ACCESSES = 60
OUT_OF_RANGE = ("CobolError", "subscript out of range")


def attempt(access: Callable, *arguments: object) -> object:
    """Turn a result or an error into something that two accesses can be compared by."""
    try:
        result = access(*arguments)
    except (CobolError, SizeError) as error:
        return type(error).__name__, str(error)
    if isinstance(result, Raw):
        return result.scale, result.b
    return repr(result) if isinstance(result, int | str | Decimal | None) else (result.info.name, result.off)


def random_kind(rnd: random.Random) -> Num | Text:
    """Draw a number most of the time, since numbers have the most formats."""
    digits = rnd.randint(1, 18)
    if rnd.random() < 0.9:
        return Num(digits, rnd.choice((0, 0, rnd.randint(0, digits))), rnd.random() < 0.6, rnd.choice(USAGES))
    return Text(digits, rnd.random() < 0.3)


def random_storage(kind: Num | Text) -> Storage:
    """Place the kind alone and in a table."""
    items = [Item("head", Num(3)), Item("n", kind), Item("group", children=[Item("t", kind, occurs=3)])]
    return Storage(items, ibm=isinstance(kind, Num) and kind.usage[0] == "z")


def random_value(rnd: random.Random, kind: Num | Text) -> object:
    """Draw values around the limits of the field, and a few of the wrong type."""
    if isinstance(kind, Text):
        return rnd.choice(("", "abc", "é" * 20, "x" * kind.size, ALL("ab"), 7))
    largest = 10**kind.digits
    n = rnd.choice((0, 1, 5, largest - 1, largest, rnd.randrange(largest * 100))) * rnd.choice((1, 1, -1))
    scale = rnd.choice((0, 0, kind.scale, kind.scale + 1, kind.scale + 3, rnd.randrange(12)))
    if rnd.random() < 0.03:
        return rnd.choice(("text", Decimal("-0.00"), Decimal(5).scaleb(3)))
    return Decimal(n).scaleb(-scale) if scale else n


def random_bytes(rnd: random.Random, before: bytes) -> bytes:
    """Keep what a write has left, spoil one byte, or replace everything."""
    if rnd.random() < 0.6:
        return before
    if rnd.random() < 0.5:
        spoiled = bytearray(before)
        spoiled[rnd.randrange(len(spoiled))] = rnd.choice(b" 0129{}AJRp\0\x0c\x0d\x0f\x9f\xff")
        return bytes(spoiled)
    return bytes(rnd.choice(b"0123456789 {}AJ\0\x12\x0c\xff") for _ in before)


def read_both(ws: Storage, name: str, index: int | None, mode: str) -> tuple[object, object]:
    """Read a field by the reference access and by the fast one."""
    info, view = ws._items[name], ws if mode == "value" else getattr(ws, mode)
    if index is None:
        return attempt(ws._load, info, info.off, mode), attempt(getattr, view, name)
    offset = info.off + (index - 1) * info.size
    expected = attempt(ws._load, info, offset, mode) if 1 <= index <= 3 else OUT_OF_RANGE
    return expected, attempt(lambda: getattr(view, name)[index])


def write_both(ws: Storage, name: str, index: int | None, mode: str, value: object) -> tuple[object, object]:
    """Write a field by the reference access and by the fast one, from the same memory, and keep the memory each one leaves."""
    info, view, before = ws._items[name], ws if mode == "value" else getattr(ws, mode), bytes(ws._mem)
    offset = info.off if index is None else info.off + (index - 1) * info.size
    in_range = index is None or 1 <= index <= 3
    expected = attempt(ws._store, info, offset, mode, value) if in_range else OUT_OF_RANGE
    expected_memory, ws._mem[:] = bytes(ws._mem), before
    if index is None:
        obtained = attempt(setattr, view, name, value)
    else:
        obtained = attempt(lambda: getattr(view, name).__setitem__(index, value))
    return (expected, expected_memory), (obtained, bytes(ws._mem))


def compare_one_access(rnd: random.Random, ws: Storage, kind: Num | Text) -> bool:
    """Make one random access in both ways; False if the draw asks to write through a view that only reads."""
    name, index = rnd.choice((("n", None), ("t", rnd.randint(0, 4))))
    mode = rnd.choice(MODES)
    offset = ws._items[name].off + ((index or 1) - 1) * kind.size
    if rnd.random() < 0.5 and index in (None, 1, 2, 3):
        ws._mem[offset : offset + kind.size] = random_bytes(rnd, bytes(ws._mem[offset : offset + kind.size]))
    before, value = bytes(ws._mem), random_value(rnd, kind)
    if rnd.random() < 0.5 and mode not in WRITE_ONLY:
        expected, obtained = read_both(ws, name, index, mode)
    elif mode in READ_ONLY:
        return False
    else:
        expected, obtained = write_both(ws, name, index, mode, value)
    assert expected == obtained, (vars(kind), mode, name, index, value, before)
    return True


def test_fast_accesses_agree_with_the_reference_accesses() -> None:
    """The model in Lean describes the reference accesses, so a faster one that differs would void the proof."""
    # GIVEN random formats, alone and in a table
    rnd = random.Random(7)
    compared = 0
    for _ in range(FORMATS):
        kind = random_kind(rnd)
        ws = random_storage(kind)
        # WHEN random bytes are read and random values written, in and out of the table
        # THEN both accesses give the same value, scale, bytes or error
        compared += sum(compare_one_access(rnd, ws, kind) for _ in range(ACCESSES))
    assert compared > FORMATS * ACCESSES / 2


def test_unknown_field_is_refused() -> None:
    """A misspelt name that created an attribute would lose the value silently."""
    # GIVEN a working storage
    ws = random_storage(Num(3))
    # WHEN a name that it does not have is assigned
    # THEN Python refuses it
    with pytest.raises(AttributeError):
        ws.unknown = 1
