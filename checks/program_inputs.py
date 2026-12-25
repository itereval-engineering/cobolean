"""The same made-up keyboard lines and input files for every run of a program, so that two implementations can be compared."""

import random
from pathlib import Path

import scan

from cobolean.parser import Item, Program, ksize

POOL = [
    *["1", "2", "3", "0", "5", "10", "42", "100", "7", "12", "250", "9", "4", "ALICE", "Bob Martin", "Y", "N", "y", "n", "X"],
    *["12345", "001", "1500.50", "2024", "20240115", "abc", "", "99", "6", "8"],
]
TEXTS = ["A", "Y", "Smith", "Paris 12", "X9", "", "REC"]
POSITIVE_ZONES, NEGATIVE_ZONES = b"{ABCDEFGHI", b"}JKLMNOPQR"  # the last digit and the sign, in EBCDIC


def keyboard(variant: int) -> bytes:
    """Type short plausible answers; variant 0 is a fixed sequence that menus often accept."""
    if not variant:
        return b"1\n2\n3\n4\n5\n"
    rnd = random.Random(1000 + variant)
    return "".join(rnd.choice(POOL) + "\n" for _ in range(60)).encode()


def _zoned(digits: bytes, usage: str, signed: bool, negative: bool) -> bytes:
    """Write a DISPLAY number, whose sign is a character of its own or part of a digit."""
    if usage in ("sepT", "sepL"):
        sign = b"-" if negative else b"+"
        return digits + sign if usage == "sepT" else sign + digits
    at = 0 if usage in ("lead", "zlead") else len(digits) - 1
    result = bytearray(digits)
    if usage in ("zdisp", "zlead") and signed:
        result[at] = (NEGATIVE_ZONES if negative else POSITIVE_ZONES)[int(digits[at : at + 1])]
    elif negative:
        result[at] += 0x40
    return bytes(result)


def _number(kind: tuple, rnd: random.Random) -> bytes:
    _, digits, _, signed, usage = kind[:5]
    n = rnd.choice([0, 1, rnd.randrange(10 ** min(digits, 4)), rnd.randrange(10**digits)]) % 10**digits
    negative = bool(signed and rnd.random() < 0.3 and n)
    if usage in ("disp", "lead", "zdisp", "zlead", "sepT", "sepL"):
        return _zoned(str(n).rjust(digits, "0").encode(), usage, signed, negative)
    size = ksize(kind)
    if usage in ("comp3", "zcomp3"):
        return bytes.fromhex(str(n).rjust(size * 2 - 1, "0") + ("d" if negative else "c" if signed else "f"))
    return (-n if negative else n).to_bytes(size, "big" if usage in ("comp", "zcomp", "zcomp5") else "little", signed=signed)


def field_bytes(kind: tuple, rnd: random.Random) -> bytes:
    """Fill a field with content that is valid for its PICTURE, because invalid content stops most programs at once."""
    if kind[0] == "num":
        return _number(kind, rnd)
    if kind[0] == "edited":
        size = kind[2]
        return str(rnd.randrange(10 ** min(size, 3))).rjust(size).encode()[:size]
    size = kind[1]
    return rnd.choice([*TEXTS, str(rnd.randrange(1000))]).ljust(size).encode()[:size]


def record(item: Item, rnd: random.Random) -> bytes:
    """Fill a record field by field."""
    if item.kind != ("group",):
        return field_bytes(item.kind, rnd)
    return b"".join(record(child, rnd) for child in item.children if not child.redefines for _ in range(max(1, child.occurs)))


def _input_name(file: dict) -> str:
    """Give the name on disk of a file that can be prepared, or an empty text."""
    if not file.get("used") or file["org"] == "indexed" or file.get("sd") or file["assign"][1].startswith("<"):
        return ""
    name = file["assign"][1]
    if item := file.get("to_item"):
        name = item.value[1].rstrip() if item.value and item.value[0] == "str" else ""
    return "" if name.startswith("/") else name


def _file_bytes(file: dict, records: list[bytes]) -> bytes:
    if file["org"] == "line":
        return b"".join(r.rstrip(b" ") + b"\n" for r in records)
    if file["varying"]:
        header = 4 if scan.IBM else 0  # the length on z/OS counts its own four bytes
        return b"".join((len(r) + header).to_bytes(2, "big") + b"\0\0" + r for r in records)
    return b"".join(records)


def make_files(program: Program, folder: Path, variant: int) -> None:
    """Prepare the input files; variant 0 has none, to see how the program handles their absence."""
    rnd = random.Random(variant)
    if not variant:
        return
    for file in program.files.values():
        if not (name := _input_name(file)):
            continue
        path = folder / name
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
        except OSError:
            continue
        path.write_bytes(_file_bytes(file, [record(file["rec"], rnd) for _ in range(rnd.randrange(1, 7))]))
