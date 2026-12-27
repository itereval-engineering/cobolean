"""Read an item of a line of the REPORT SECTION."""

from __future__ import annotations

from typing import TYPE_CHECKING

from cobolean.parser.model import counted_digits, expand_pic
from cobolean.reports.description import Printed, refused
from cobolean.source import Tok

if TYPE_CHECKING:
    from cobolean.reports.entries import Entries


class Item:
    """The clauses of an item that is printed."""

    def __init__(self, entries: Entries, line: int, name: str) -> None:
        self.e, self.line, self.name = entries, line, name
        self.column = 0
        self.relative = self.once = False
        self.picture: Tok | None = None
        self.clauses: list[Tok] = []
        self.kind = ""
        self.given: list[list[Tok]] = []

    def clause(self) -> None:
        """One clause."""
        e = self.e
        if e.skip("COLUMN", "COL"):
            e.skip("NUMBER", "IS")
            self.relative = e.skip("PLUS", "+")
            self.column = e.number()
        elif e.at("PIC") or e.at("PICTURE"):
            word = e.next()
            e.skip("IS")
            self.picture = e.next()
            self.clauses += [word, self.picture]
        elif e.at("SOURCE") or e.at("SUM") or e.at("VALUE"):
            self.content(e.next().text)
        elif e.skip("GROUP"):
            self.once = e.skip("INDICATE")
        elif e.at("BLANK"):
            self.clauses.append(e.next())
            e.skip("WHEN")
            if not (e.at("ZERO") or e.at("ZEROS") or e.at("ZEROES")):
                raise e.bad()
            self.clauses.append(e.next())
        elif e.at("JUST") or e.at("JUSTIFIED"):
            self.clauses.append(e.next())
            e.skip("RIGHT")
        else:
            raise e.bad()

    def content(self, kind: str) -> None:
        """What the item shows."""
        e = self.e
        if self.kind:
            raise refused("item with two contents", self.line)
        self.kind = kind
        e.skip("IS")
        if kind == "SUM":
            while not self.given or e.toks[e.i].kind == "word" and e.toks[e.i].text not in e.clauses:
                self.given.append(e.operand())
            if e.at("RESET") or e.at("UPON"):
                raise refused("SUM with " + e.next().text, self.line)
            return
        if kind == "SOURCE":
            self.given = [e.operand()]
            if e.toks[e.i].kind in ("op", "num"):
                raise refused("SOURCE of an expression", self.line)
            return
        found = [e.next()]
        if found[0].text == "ALL" and found[0].kind == "word":
            found.append(e.next())
            if found[1].kind != "str" or len(found[1].text) != 1:  # GnuCOBOL repeats the first character only
                raise refused("VALUE ALL of several characters", self.line)
        if found[0].kind == "word":
            found[0] = e.constants.get(found[0].text, found[0])
        if found[-1].kind != "str":  # GnuCOBOL leaves what the line had there before for SPACES
            raise refused("VALUE that is not a text", self.line, found[-1].text)
        self.given = [found]

    def printed(self, after: int) -> Printed:
        """The item, `after` the column where the one before ends."""
        if not self.kind:
            raise refused("item without SOURCE, SUM or VALUE", self.line)
        shown = self.given[0][-1]
        if self.picture is None:
            if self.kind != "VALUE" or shown.kind != "str" or len(self.given[0]) > 1:
                raise refused("item without PICTURE", self.line)
            size = len(shown.text)
            self.clauses = [Tok("PIC", self.line, "word", raw="PIC"), Tok(f"X({size})", self.line, "pic"), *self.clauses]
            decimals = 0
        else:
            size, decimals = shape(self.picture)
            if self.kind == "VALUE" and set(expand_pic(self.picture.text, self.line)) - {"A", "X"}:
                raise refused("VALUE of an item that is not PIC X", self.line)
        column = after + self.column - 1 if self.relative else self.column
        if column < after:
            raise refused("items that overlap, or not in the order of their columns", self.line)
        return Printed(column, size, self.clauses, self.kind, self.given, self.once, self.name, decimals)


def shape(picture: Tok) -> tuple[int, int]:
    """The width of a picture, and its decimals."""
    text = expand_pic(picture.text, picture.line)
    if "P" in text or "N" in text:
        raise refused("PICTURE with P or N", picture.line, picture.text)
    return sum(c not in "SV" for c in text), counted_digits(text)[1]
