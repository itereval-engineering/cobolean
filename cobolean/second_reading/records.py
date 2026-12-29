"""The entries of the DATA DIVISION: names, levels, clauses."""

from __future__ import annotations

from dataclasses import dataclass, field, replace

from cobolean.second_reading.pictures import FLOATS, GROUP, USAGES, Shape, c_type, shape
from cobolean.second_reading.words import CannotRead, Cursor, Word

FIGURATIVE = {
    **dict.fromkeys(("ZERO", "ZEROS", "ZEROES"), "0"),
    **dict.fromkeys(("SPACE", "SPACES"), " "),
    **dict.fromkeys(("HIGH-VALUE", "HIGH-VALUES"), "\xff"),
    **dict.fromkeys(("LOW-VALUE", "LOW-VALUES", "NULL", "NULLS"), "\0"),
    **dict.fromkeys(("QUOTE", "QUOTES"), '"'),
    "APOSTROPHE-QUOTE": "'",
}
SECTIONS = ("WORKING-STORAGE", "LOCAL-STORAGE", "LINKAGE", "FILE")
#: words that start a clause of a data entry, so that they are not its name
CLAUSES = {*USAGES, *"PIC PICTURE VALUE VALUES OCCURS REDEFINES USAGE SIGN JUST JUSTIFIED SYNC SYNCHRONIZED BLANK EXTERNAL GLOBAL IS LEADING TRAILING".split()}


@dataclass(eq=False)
class Field:
    """One entry. `place`: that of its level number in the source, which names the field."""

    level: int
    name: str
    line: int
    place: int
    section: str
    parent: Field | None = None
    children: list[Field] = field(default_factory=list)
    picture: Word | None = None
    usage: str = ""
    sign: str = ""
    leading: bool = False
    occurs: int = 0
    depending: tuple[str, ...] = ()
    redefines: Field | None = None
    justified: bool = False
    synchronized: bool = False
    blank: bool = False
    any_length: bool = False
    typed: tuple[int, bool] | None = None
    indexes: list[str] = field(default_factory=list)
    keys: list[tuple[str, str]] = field(default_factory=list)
    renames: tuple[Field, Field] | None = None
    value: list[Word] = field(default_factory=list)
    file: str = ""
    shape: Shape = GROUP
    size: int = 0
    offset: int = 0

    def above(self) -> list[Field]:
        """The groups that contain it, the nearest first."""
        return [self.parent, *self.parent.above()] if self.parent else []

    def dimensions(self) -> int:
        return sum(1 for x in (self, *self.above()) if x.occurs)


@dataclass
class Data:
    """`conditions`: name of a level 88 -> its fields and the ranges of its words; `described`: file -> the words of its FD."""

    fields: list[Field] = field(default_factory=list)
    conditions: dict[str, list[tuple[Field, list[tuple[list[Word], list[Word]]], list[Word]]]] = field(default_factory=dict)
    constants: dict[str, list[Word]] = field(default_factory=dict)
    files: dict[str, list[Field]] = field(default_factory=dict)
    described: dict[str, list[Word]] = field(default_factory=dict)

    def named(self, name: str, qualifiers: list[str]) -> list[Field]:
        found = [f for f in self.fields if f.name == name]
        for q in qualifiers:
            found = [f for f in found if any(x.name == q for x in f.above()) or (f, *f.above())[-1].file == q]
        return found


def put_constants(words: list[Word], constants: dict[str, list[Word]]) -> list[Word]:
    """The words where each constant is replaced by its value; the length of a picture may be one."""
    out: list[Word] = []
    for w in words:
        if w.kind == "word" and w.text in constants:
            out += [Word(x.text, w.line, x.kind, w.place, False, x.raw) for x in constants[w.text]]
        elif w.kind == "pic" and "(" in w.text:
            text = w.text
            for name, value in constants.items():
                text = text.replace(f"({name})", f"({value[0].text})")
            out.append(Word(text, w.line, w.kind, w.place))
        else:
            out.append(w)
    return out


def clause(c: Cursor, f: Field) -> None:
    """One clause of an entry."""
    word = c.take()
    u = str(word)
    if u in ("PIC", "PICTURE"):
        c.skip("IS")
        f.picture = c.take()
    elif u in ("VALUE", "VALUES"):
        c.skip("IS", "ARE")
        f.value = value_words(c)
    elif u in USAGES:
        f.usage = USAGES[u]
    elif c_type(u):
        f.usage, f.typed = "native", c_type(u)
        if c.skip("UNSIGNED"):
            f.typed = f.typed[0], False  # ty: ignore[not-subscriptable]
        c.skip("SIGNED")
    elif u == "OCCURS":
        occurs(c, f)
    elif u in ("LEADING", "TRAILING"):
        f.leading, f.sign = u == "LEADING", "separate" if c.skip("SEPARATE") else "inside"
        c.skip("CHARACTER")
    elif u in ("JUST", "JUSTIFIED"):
        f.justified = True
        c.skip("RIGHT")
    elif u in ("SYNC", "SYNCHRONIZED"):
        f.synchronized = True
        c.skip("LEFT", "RIGHT")
    elif u == "BLANK":
        c.skip("WHEN")
        c.take()
        f.blank = True
    elif u == "ANY":
        c.expect("LENGTH")
        f.any_length = True
    elif u not in ("USAGE", "SIGN", "IS", "EXTERNAL", "GLOBAL"):
        raise CannotRead(word.line, f"the clause {word.text}")


def value_words(c: Cursor) -> list[Word]:
    """One literal, with its sign or ALL."""
    found = [c.take()]
    if str(found[0]) in ("ALL", "+", "-"):
        found.append(c.take())
    while c.see() == "&":
        found += [c.take(), c.take()]
    return found


def occurs(c: Cursor, f: Field) -> None:
    f.occurs = whole(c)
    if c.skip("TO"):
        f.occurs = whole(c)
    c.skip("TIMES")
    while c.see() in ("DEPENDING", "ASCENDING", "DESCENDING", "INDEXED"):
        word = str(c.take())
        c.skip("ON", "KEY", "BY")
        c.skip("IS")
        names = []
        while c.kind() == "word" and not c_type(c.see()) and c.see() not in CLAUSES and c.see() not in ("DEPENDING", "ASCENDING", "DESCENDING", "INDEXED"):
            names.append(c.take().text)
        if word == "DEPENDING":
            f.depending = tuple(x for x in names if x not in ("OF", "IN"))
        elif word == "INDEXED":
            f.indexes += names
        else:
            f.keys += [(word, x) for x in names]


def whole(c: Cursor) -> int:
    word = c.take()
    if word.kind != "num" or not word.text.isdigit():
        raise CannotRead(word.line, "a whole number is expected in OCCURS")
    return int(word.text)


def finish(f: Field, ibm: bool) -> None:
    """The shape of an elementary field, with the USAGE and the SIGN of its groups."""
    around = [f, *f.above()]
    usage = next((x.usage for x in around if x.usage), "display")
    signed = next((x for x in around if x.sign), None)
    sign, leading = (signed.sign, signed.leading) if signed else ("", False)
    if f.typed:
        digits, has_sign = f.typed
        f.shape = Shape("number", {2: 1, 4: 2, 9: 4, 18: 8}[digits], digits, 0, "inside" if has_sign else "", False, "native")
    elif f.children:
        f.shape = GROUP
    elif usage == "index":
        f.shape = Shape("number", 4, 9, 0, "inside", False, "index")
    elif usage == "pointer":
        f.shape = Shape("pointer", 4 if ibm else 8)
    elif usage in FLOATS:
        if ibm or f.picture or f.blank or signed or f.justified or f.synchronized:
            raise CannotRead(f.line, f"another clause with the floating point of {f.name}")
        f.shape = FLOATS[usage]
    elif f.picture:
        f.shape = shape(f.picture.text, usage, sign, leading, ibm, f.line)
        if f.blank and f.shape.category == "number":
            f.shape = replace(f.shape, category="edited number")
    elif f.parent and not (ibm or usage != "display" or signed or f.blank) and f.value and all(w.kind == "str" or w.text == "&" for w in f.value):
        f.shape = Shape("text", max(1, sum(len(w.text) for w in f.value if w.kind == "str")))  # GnuCOBOL gives it the length of its VALUE
    else:
        raise CannotRead(f.line, f"{f.name} has no PICTURE")
