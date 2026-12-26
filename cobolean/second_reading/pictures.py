"""What a PICTURE says: the category of the field, its digits and its size."""

from __future__ import annotations

import re
from dataclasses import dataclass

from cobolean.second_reading.words import CannotRead

BINARY = {"COMP": "binary", "COMPUTATIONAL": "binary", "BINARY": "binary", "COMP-4": "binary", "COMPUTATIONAL-4": "binary"}
NATIVE = {"COMP-5": "native", "COMPUTATIONAL-5": "native"}
PACKED = {"COMP-3": "packed", "COMPUTATIONAL-3": "packed", "PACKED-DECIMAL": "packed"}
USAGES = {**BINARY, **NATIVE, **PACKED, "DISPLAY": "display", "INDEX": "index", "POINTER": "pointer"}
#: usages that say the size themselves: (digits, bytes)
C_TYPES = {"CHAR": 2, "SHORT": 4, "LONG": 9, "INT": 9, "DOUBLE": 18}


@dataclass(frozen=True)
class Shape:
    """`category`: number, text, edited number, edited text or group. `sign`: "", "inside" or "separate"; `leading` is its place."""

    category: str
    size: int
    digits: int = 0
    decimals: int = 0
    sign: str = ""
    leading: bool = False
    storage: str = "display"


GROUP = Shape("group", 0)


def characters(picture: str, line: int) -> str:
    """The picture without its repetition counts."""
    out: list[str] = []
    i, p = 0, picture.upper()
    while i < len(p):
        if p[i] == "(":
            end = p.find(")", i)
            if end < 0 or not p[i + 1 : end].isdigit() or not out:
                raise CannotRead(line, f"PICTURE {picture}")
            out[-1] *= int(p[i + 1 : end])
            i = end + 1
        else:
            out.append(p[i])
            i += 1
    return "".join(out)


def c_type(usage: str) -> tuple[int, bool] | None:
    """(digits, signed) for BINARY-LONG, UNSIGNED-INT and the like."""
    m = re.fullmatch(r"(BINARY|SIGNED|UNSIGNED)-(CHAR|SHORT|LONG|INT|DOUBLE)", usage)
    if not m:
        return None
    long = m[1] != "BINARY" and m[2] == "LONG"  # that of C, of 8 bytes
    return 18 if long else C_TYPES[m[2]], m[1] != "UNSIGNED"


def bytes_of(storage: str, digits: int, ibm: bool) -> int:
    """The size of a number that is not DISPLAY."""
    if storage == "packed":
        return digits // 2 + 1
    if storage == "binary" and digits <= 2 and not ibm or storage == "native" and digits <= 2 and not ibm:
        return 1
    return 2 if digits <= 4 else 4 if digits <= 9 else 8


def number(p: str, usage: str, sign: str, leading: bool, ibm: bool) -> Shape:
    signed, p = p.startswith("S"), p.lstrip("S")
    left, _, right = p.partition("V")
    digits, scale = p.count("9"), right.count("9")
    if "P" in left:
        scale = -left.count("P") if not left.startswith("P") else left.count("P") + left.count("9")
    if "P" in right:
        scale = right.count("P") + right.count("9")
    if usage != "display":
        return Shape("number", bytes_of(usage, digits, ibm), digits, scale, "inside" if signed else "", False, usage)
    kind = (sign or "inside") if signed else ""
    return Shape("number", digits + (kind == "separate"), digits, scale, kind, leading and signed, usage)


def shape(picture: str, usage: str, sign: str, leading: bool, ibm: bool, line: int) -> Shape:
    p = characters(picture, line)
    if re.fullmatch(r"S?[9VP]+", p):
        return number(p, usage, sign, leading, ibm)
    if set(p) <= set("XA9"):
        return Shape("text", len(p))
    if set(p) <= set("XA9B0/"):
        if set(p) & set("XA"):
            return Shape("edited text", len(p))
    if set(p) <= set("9ZVPB0/.,*+-CRDB$"):
        return Shape("edited number", len(p) - p.count("V"))
    raise CannotRead(line, f"PICTURE {picture}")
