"""The DATA DIVISION: its sections, its files, and the place of each entry in its record."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field

from cobolean.second_reading.operands import constant
from cobolean.second_reading.records import CLAUSES, SECTIONS, Data, Field, clause, finish, put_constants
from cobolean.second_reading.words import CannotRead, Cursor, Word


@dataclass
class DataReader:
    """Reads the entries one after the other, up to the PROCEDURE DIVISION."""

    words: list[Word]
    ibm: bool
    data: Data = field(default_factory=Data)
    section: str = ""
    file: str = ""
    open: list[Field] = field(default_factory=list)

    def read(self) -> Data:
        rest = self.words
        while rest:
            if len(rest) > 1 and str(rest[1]) == "SECTION":
                self.section, self.file, self.open = str(rest[0]), "", []
                rest = rest[2:]
                continue
            if str(rest[0]) == "EXEC":
                end = next((k for k, w in enumerate(rest) if str(w) == "END-EXEC"), len(rest))
                rest = rest[end + 1 :]
                continue
            end = next((k for k, w in enumerate(rest) if w.kind == "dot"), len(rest))
            entry, rest = rest[:end], rest[end + 1 :]
            known = len(self.data.constants)
            if entry and self.section != "SCREEN":
                self.entry(Cursor(entry))
            if len(self.data.constants) > known:
                name = list(self.data.constants)[-1]
                rest = put_constants(rest, {name: self.data.constants[name]})
        for f in self.data.fields:
            if not f.renames:
                finish(f, self.ibm)
        return self.data

    def entry(self, c: Cursor) -> None:
        if c.see() in ("FD", "SD"):
            self.file = c.see(1)
            self.data.files[self.file] = []
            self.data.described[self.file] = c.words[c.i + 2 :]
            return
        first = c.take()
        if first.kind != "num" or self.section not in SECTIONS:
            raise CannotRead(first.line, f"{first.text} in the {self.section or 'DATA'} SECTION")
        level = int(first.text)
        name = c.take().text if c.kind() == "word" and c.see() not in CLAUSES else "FILLER"
        if level == 78 or c.see() == "CONSTANT":
            self.constant(c, name)
        elif level == 88:
            self.condition(c, name)
        else:
            self.field(c, level, name, first)

    def constant(self, c: Cursor, name: str) -> None:
        if c.skip("CONSTANT"):
            for word in ("IS", "GLOBAL", "AS"):
                c.skip(word)
        else:
            c.expect("VALUE", "VALUES")
            c.skip("IS")
        self.data.constants[name] = constant(c.words[c.i :], c.line)

    def condition(self, c: Cursor, name: str) -> None:
        if not self.open:
            raise CannotRead(c.line, "level 88 without a field")
        c.expect("VALUE", "VALUES")
        c.skip("IS", "ARE")
        ranges: list[tuple[list[Word], list[Word]]] = []
        false: list[Word] = []
        while not c.done:
            if c.see() in ("WHEN", "FALSE"):
                for word in ("WHEN", "SET", "TO", "FALSE", "IS"):
                    c.skip(word)
                false = self.literal(c)
                continue
            low = self.literal(c)
            ranges.append((low, self.literal(c) if c.skip("THRU", "THROUGH") else []))
        self.data.conditions.setdefault(name, []).append((self.open[-1], ranges, false))

    @staticmethod
    def literal(c: Cursor) -> list[Word]:
        found = [c.take()]
        if str(found[0]) in ("ALL", "+", "-"):
            found.append(c.take())
        return found

    def field(self, c: Cursor, level: int, name: str, first: Word) -> None:
        f = Field(level, name, first.line, first.place, self.section)
        if level == 66:
            self.renames(c, f)
            return
        while self.open and (level in (1, 77) or self.open[-1].level >= level):
            self.open.pop()
        f.parent = self.open[-1] if self.open else None
        among = f.parent.children if f.parent else [x for x in self.data.fields if not x.parent]
        while not c.done:
            if c.skip("REDEFINES"):
                same = [x for x in among if x.name == c.see()]
                if not same:
                    raise CannotRead(f.line, f"REDEFINES {c.see()}")
                f.redefines = same[-1]
                c.i += 1
            else:
                clause(c, f)
        if f.parent:
            f.parent.children.append(f)
        elif self.section == "FILE":
            f.file = self.file
            self.data.files[self.file].append(f)
        self.data.fields.append(f)
        self.open.append(f)

    def renames(self, c: Cursor, f: Field) -> None:
        c.expect("RENAMES")
        record = next(x for x in reversed(self.data.fields) if not x.parent and not x.renames)
        ends = []
        while not c.done:
            name, around = c.take().text, []
            while c.skip("OF", "IN"):
                around.append(c.take().text)
            found = [x for x in self.data.named(name, around) if record in x.above()]
            if len(found) != 1:
                raise CannotRead(f.line, f"RENAMES {name}")
            ends.append(found[0])
            c.skip("THRU", "THROUGH")
        f.renames = ends[0], ends[-1]
        self.data.fields.append(f)


def lay_out(data: Data, ibm: bool) -> None:
    """The size of each field and its place in its record."""
    for f in data.fields:
        if not f.parent and not f.renames:
            place(f, 0, ibm)
    for f in data.fields:
        if f.renames:
            first, last = f.renames
            f.offset, f.size = first.offset, last.offset + last.size - first.offset
            f.shape = first.shape


def place(f: Field, at: int, ibm: bool) -> int:
    """Lay out `f` at `at`; returns the bytes that all its occurrences take."""
    f.offset = at
    if not f.children:
        f.size = f.shape.size
        return f.size * max(1, f.occurs)
    end, taken = at, {}
    for x in f.children:
        base = first_of(x)
        start = end if base is x else base.offset
        pad = -start % unit(x, ibm)
        if pad and ibm:
            raise CannotRead(x.line, "SYNCHRONIZED with slack bytes (IBM)")
        start += pad if base is x else 0
        taken[x] = place(x, start, ibm)
        end = max(end, start + taken[x])
    f.size = end - at
    if f.occurs > 1 and any(f.size % unit(x, ibm) for x in inside(f)):  # GnuCOBOL makes each occurrence longer
        raise CannotRead(f.line, "SYNCHRONIZED in a table")
    return f.size * max(1, f.occurs)


def unit(f: Field, ibm: bool) -> int:
    """SYNCHRONIZED: the place of the field is a multiple of this. IBM: at level 01, the clause holds for each field below."""
    if f.children or not (f.synchronized or ibm and (f, *f.above())[-1].synchronized):
        return 1
    if f.shape.category == "pointer":
        return 4
    return f.shape.size if f.shape.storage in ("binary", "native", "exact", "index") else 1


def inside(f: Field) -> Iterator[Field]:
    for x in f.children:
        yield x
        yield from inside(x)


def first_of(f: Field) -> Field:
    """The field that a chain of REDEFINES starts from."""
    while f.redefines:
        f = f.redefines
    return f
