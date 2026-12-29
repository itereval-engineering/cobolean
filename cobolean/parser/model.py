"""Constants, pictures and the data model shared by the parser."""

from __future__ import annotations

import keyword
import re
from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any

from cobolean.source import Tok, Unsupported

FIG = {
    "ZERO": "0",
    "ZEROS": "0",
    "ZEROES": "0",
    "SPACE": " ",
    "SPACES": " ",
    "HIGH-VALUE": "\xff",
    "HIGH-VALUES": "\xff",
    "LOW-VALUE": "\0",
    "LOW-VALUES": "\0",
    "QUOTE": '"',
    "QUOTES": '"',
    "APOSTROPHE-QUOTE": "'",
}
ZEROW = {"ZERO", "ZEROS", "ZEROES"}
VERBS = set(
    """ACCEPT ADD ALLOCATE CALL CANCEL CLOSE COMMIT COMPUTE CONTINUE DELETE DISPLAY DIVIDE ENTRY EVALUATE EXIT
FREE GENERATE GO GOBACK IF INITIALIZE INITIATE INSPECT MERGE MOVE MULTIPLY OPEN PERFORM READ RELEASE RETURN
REWRITE ROLLBACK SEARCH SET SORT START STOP STRING SUBTRACT TERMINATE TRANSFORM UNLOCK UNSTRING WRITE EXEC
NEXT USE RAISE READY RESET ALTER JSON XML INITIALISE""".split()
)
ENDS = {
    "ELSE",
    "WHEN",
    "END-IF",
    "END-EVALUATE",
    "END-PERFORM",
    "END-READ",
    "END-WRITE",
    "END-COMPUTE",
    "END-ADD",
    "END-SUBTRACT",
    "END-MULTIPLY",
    "END-DIVIDE",
    "END-STRING",
    "END-UNSTRING",
    "END-CALL",
    "END-SEARCH",
    "END-REWRITE",
    "END-DELETE",
    "END-START",
    "END-RETURN",
    "END-DISPLAY",
    "END-ACCEPT",
    "NOT",
    "ON",
    "AT",
    "INVALID",
    "SIZE",
    "OVERFLOW",
    "EXCEPTION",
    "END",
}
PYRES = set(keyword.kwlist) | set(
    """argument_quotient sort_ordered float_error settled certain positive_root within whole_within moved unbind edit_text is_class round_to past_end close_unit close_lock close_no_rewind several_files call_unknown failed opened_as file_error string_into_part accept_raw as_picture as_picture_rounded char_ebcdic compare_ebcdic cut filled calculated ord_ebcdic quotient zoned inspect_replace_part inspect_convert_part sort_table sleep run_command system_routine has_environment set_environment argument_position accept_omitted call_external calendar char concatenate date_of_integer datetime integer_of_date integer_of_day sqrt real_function draw drawn reset test_date test_numval accept_argument argument_count at_end bind bisect call command_line delete display_error environment invalid_key open_io read_key read_previous release return_ return_code rewrite sort_begin sort_end sort_file sort_giving sort_using start write_after write_before write_or accept checked checked_rounded clock close compare current_date decimal digits display display_no_advancing div fabs float_max float_min float_order floor fmax fmin fmod frem initialize inspect_convert inspect_replace inspect_tally intpart is_alpha is_lower is_numeric is_numeric_field is_upper length lower main numval numval_c numval_c_error open_extend open_input open_output ord_ os overlay part perform power range raw re read read_at_end ref reverse rounded run show string_into sys text text_to_num time trim trim_left trim_right unedit unedit_as unstring upper write ws""".split()
)


@dataclass
class Item:
    level: int
    cob: str
    name: str = ""
    kind: tuple = ("group",)
    occurs: int = 0
    odo: str | None = None
    least: int = 0  # the smallest number of occurrences of a table OCCURS DEPENDING ON
    odo_in: list = field(default_factory=list)  # the names after OF
    redefines: str = ""
    value: tuple | None = None
    declared: tuple | None = None  # VALUE as written
    children: list = field(default_factory=list)
    parent: Item | None = None
    line: int = 0
    at: Tok | None = None  # the level number it was read from
    conds: list = field(default_factory=list)
    section: str = ""
    size: int = 0
    just: bool = False
    mask: str = ""  # PICTURE of an alphanumeric-edited field
    sync: bool = False
    slack: bool = False  # bytes that SYNCHRONIZED adds
    tens: int = 0  # P on the right of the PICTURE: zeros of the number that the field does not hold
    length_field: Item | None = None  # ANY LENGTH: the field that holds the size of the argument received

    def dims(self) -> list[int]:
        d = self.parent.dims() if self.parent else []
        return d + ([self.occurs] if self.occurs else [])

    def chain(self) -> Iterator:
        p = self.parent
        while p:
            yield p
            p = p.parent


def has_pointer(it: Item) -> bool:
    return getattr(it, "pointer", False) or any(has_pointer(c) for c in it.children)


def has_address(it: Item) -> bool:
    """INITIALIZE leaves these alone: pointers and USAGE INDEX."""
    return has_pointer(it) or it.kind[0] == "num" and it.kind[4] == "index" or any(map(has_address, it.children))


def has_marks(it: Item) -> bool:
    """An alphanumeric-edited field whose insertions are not all spaces: INITIALIZE writes them."""
    return bool(set(it.mask) & {"0", "/"}) or any(map(has_marks, it.children))


#: the binary formats that hold more than their PICTURE says
NATIVE = ("comp5", "compx")
#: COMP-X: the digits that a field PIC X(n) shows, and the PICTUREs that take as many bytes as COMP
COMPX_BYTES = {1: 2, 2: 4, 4: 9, 8: 18}
COMPX_DIGITS = (1, 2, 3, 4, 8, 9, 17, 18)
#: COMP-1 and COMP-2 of GnuCOBOL. The digits of their kind say nothing: they only keep them out of what needs a whole number
FLOATS = ("float", "double")
ZONED = ("disp", "lead", "sepT", "sepL", "zdisp", "zlead")


def expand_pic(p: str, line: int) -> str:
    def rep(m):
        n = int(m.group(2))
        if n > 4000000:
            raise Unsupported("PIC too long", line)
        return m.group(1) * n

    q = re.sub(r"(.)\((\d+)\)", rep, p)
    if "(" in q or ")" in q:
        raise Unsupported("PIC with constant", line)
    return q


def counted_digits(pic: str) -> tuple:
    """(digits, decimals) that COMPUTE keeps for a numeric edited PICTURE."""
    pic = pic.replace("CR", "").replace("DB", "")
    point = min((pic.index(c) for c in ".V" if c in pic), default=len(pic))
    signs = [i for i, c in enumerate(pic) if c in "+-"][1:]
    places = [i for i, c in enumerate(pic) if c in "9Z*"] + signs
    decimals = sum(i > point for i in places)
    # A currency string starts at the first "$$"; its first symbol is no digit,
    # and those after the point count as whole digits.
    start = pic.find("$$")
    currency = pic.count("$", start) - 1 if start >= 0 else 0
    return len(places) + currency, decimals


def text_mask(p: str, line: int) -> str:
    """The picture of an alphanumeric-edited field: characters B, 0 and / inserted between those of the text."""
    e = expand_pic(p, line)
    return e if re.fullmatch("[AX9B0/]+", e) and re.search("[AX]", e) and re.search("[B0/]", e) else ""


def pic_kind(p: str, usage: str, sign: str, just: bool, bwz: bool, line: int, comma: bool = False) -> tuple:
    """The kind of an item from its clauses."""
    e = expand_pic(p, line)
    if re.fullmatch(r"[XA9]*[XA][XA9]*", e):
        if usage == "compx" and set(e) == {"X"} and len(e) in COMPX_BYTES:
            return ("num", COMPX_BYTES[len(e)], 0, False, "compx")
        if usage != "display":
            raise Unsupported("USAGE of text", line)
        return ("textj" if just else "text", len(e))
    if (m := re.fullmatch(r"(S?)(9*)(?:V(9*))?", e)) and (m[2] or m[3]) and not bwz:
        return number_kind(bool(m[1]), len(m[2]), len(m[3] or ""), usage, sign, line)
    if (m := re.fullmatch(r"(S?)(?:V?(P+)(9+)|(9+)(P+)V?)", e)) and usage == "display" and not bwz:  # GnuCOBOL gets the others wrong
        k = number_kind(bool(m[1]), 0, len(m[3] or m[4]), usage, sign, line)
        return (*k[:2], len(m[2]) + len(m[3]) if m[2] else 0, *k[3:])
    if "P" in e:
        raise Unsupported("PIC P", line)
    if usage != "display":
        raise Unsupported("USAGE of edited", line)
    if sign in ("sepL", "sepT"):  # GnuCOBOL gives one more byte to the field, or edits its VALUE
        raise Unsupported("SIGN SEPARATE of an edited field", line)
    if not re.fullmatch(r"[9ZV.,*+\-$CRDB0/]+", e):
        raise Unsupported("PIC alphanumeric edited", line)
    return edited_kind(e, bwz, line, comma)


def number_kind(signed: bool, whole: int, scale: int, usage: str, sign: str, line: int) -> tuple:
    digits = whole + scale
    if digits > 38:
        raise Unsupported("PIC over 38 digits", line)
    storage = {"display": sign or "disp", "comp": "comp", "comp3": "comp3", "comp5": "comp5", "compx": "compx"}.get(usage)
    if storage is None:
        raise Unsupported("USAGE " + usage.upper(), line)
    if sign in ("sepL", "sepT") and signed and usage != "display":  # GnuCOBOL shows the sign on this side
        raise Unsupported("SIGN SEPARATE of a binary or packed number", line)
    if storage in ("lead", "sepT", "sepL") and not signed:
        storage = "disp"
    if storage in ("comp", "comp5", "compx") and digits > 18:
        raise Unsupported("COMP over 18 digits", line)
    if storage == "compx" and digits not in COMPX_DIGITS:
        raise Unsupported("COMP-X of 3, 5, 6 or 7 bytes", line)
    return ("num", digits, scale, signed, storage)


def edited_kind(picture: str, bwz: bool, line: int, comma: bool) -> tuple:
    """`comma`: DECIMAL-POINT IS COMMA, where a point and a comma exchange their roles."""
    e = picture.translate({44: 46, 46: 44}) if comma else picture
    if bwz and "V" in e:
        raise Unsupported("BLANK WHEN ZERO with V", line)
    body = e.replace("CR", "").replace("DB", "")
    if e.count(".") + e.count("V") > 1 or any(c in body for c in "RDC"):
        raise Unsupported("PIC edited", line)
    floating = [c for c in "+-$" if e.count(c) > 1]  # the first of them holds no digit
    digits = sum(e.count(c) for c in "9Z*") + sum(e.count(c) - 1 for c in floating)
    decimals = re.split(r"[.V]", body)[1:]
    scale = sum(decimals[0].count(c) for c in ("9", "Z", "*", *floating)) if decimals else 0
    return ("edited", picture, len(e) - e.count("V"), digits, scale, bwz, comma)


def ksize(k: tuple) -> int:
    if k[0] in ("text", "textj"):
        return k[1]
    if k[0] == "edited":
        return k[2]
    if k[0] == "num":
        d, u = k[1], k[4]
        if u in FLOATS:
            return 8 if u == "double" else 4
        if u in ("disp", "lead", "zdisp", "zlead"):
            return d
        if u in ("sepT", "sepL"):
            return d + 1
        if u in ("comp3", "zcomp3"):
            return d // 2 + 1
        if u in ("zcomp", "zcomp5"):
            return 2 if d <= 4 else 4 if d <= 9 else 8
        return 1 if d <= 2 else 2 if d <= 4 else 4 if d <= 9 else 8
    raise AssertionError(k)


def descendants(it: Item) -> Iterator[Item]:
    """Every item under `it`."""
    for c in it.children:
        yield c
        yield from descendants(c)


class Program:
    def __init__(self) -> None:
        self.name = ""
        self.items: list[Item] = []  # 01 levels
        self.all: list[Item] = []
        self.by: dict[str, list[Item]] = {}
        self.conds: dict[str, list] = {}
        self.files: dict[str, dict] = {}
        self.paras: list[tuple[str, str, list]] = []  # (python name, cobol name, body)
        self.issues: list[Unsupported] = []
        self.using: list[str] = []
        self.renames: list[tuple[Item, Item, list[Item]]] = []  # (level 66, its record, the first field and the last)
        self.distinct: set[frozenset[str]] = set()  # LINKAGE records that must not share bytes, for a statement to be right
        self.from_functions: set[tuple] = set()  # the calculations that a function made: FUNCTION SUM is no addition
        self.dpc = False
        self.widened = False  # read with ARITH(EXTEND), because a number has more than 18 digits
        self.intrinsic = False
        self.linkage: list[Item] = []
        self.ndecl = 0  # paragraphs of DECLARATIVES (the last ones)
        self.nmain = 0  # paragraphs of the main program (the first ones)
        self.units = 1
        self.unreached: list[str] = []  # programs of the file that no CALL reaches: they are not translated
        self.stmts = 0
        self.crt_status = ""  # SPECIAL-NAMES CRT STATUS
        self.rules: set[tuple[str, int]] = set()  # rules of the IBM mode in use, with their line (compiler_profile.py)

    external: Any  # items shared between programs, set by `parse`
    ibm: Any  # the dialect, or None for GnuCOBOL

    def issue(self, u: Unsupported) -> None:
        self.issues.append(u)
