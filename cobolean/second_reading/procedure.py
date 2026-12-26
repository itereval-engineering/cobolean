"""The sections and paragraphs of the PROCEDURE DIVISION, and what PERFORM and GO TO reach."""

from __future__ import annotations

from dataclasses import dataclass, field

from cobolean.second_reading.grammar import VERBS
from cobolean.second_reading.statements import SentenceReader, Statement
from cobolean.second_reading.words import CannotRead, Cursor, Word

#: parameters that the translator of CICS puts first; without CALL, their fields are those of the program itself
GIVEN = {"DFHEIBLK", "DFHCOMMAREA"}


@dataclass
class Paragraph:
    """`name` is "" for the statements before the first name; the head of a section has the name of the section."""

    name: str
    section: str
    declarative: bool = False
    body: list[Statement] = field(default_factory=list)


@dataclass
class Procedure:
    paragraphs: list[Paragraph] = field(default_factory=list)
    using: list[str] = field(default_factory=list)

    def reach(self, name: str, section: str, line: int, here: str = "") -> tuple[int, int]:
        """The first and the last paragraph that a name stands for. `here`: the section of the statement."""
        members = [k for k, p in enumerate(self.paragraphs) if p.section == name and not section]
        if members:
            return members[0], members[-1]
        found = [k for k, p in enumerate(self.paragraphs) if p.name == name and p.name != p.section and (not section or p.section == section)]
        if len(found) > 1 and not section:
            found = [k for k in found if self.paragraphs[k].section == here]
        if len(found) != 1:
            raise CannotRead(line, f"{len(found)} paragraphs are named {name}")
        return found[0], found[0]


def read_procedure(words: list[Word]) -> Procedure:
    """`words`: those that follow PROCEDURE DIVISION, up to the end of the program."""
    c, p, inside = Cursor(words), Procedure(), False
    while c.kind() != "dot":
        p.using.append(c.take().text)
    c.i += 1
    now = Paragraph("", "")
    p.paragraphs.append(now)
    if c.see() == "DECLARATIVES":
        inside, c.i, now.declarative = True, c.i + 2, True
    while not c.done:
        heading = c.kind() in ("word", "num") and c.see() not in VERBS
        if c.kind() == "dot":
            c.i += 1
        elif c.see() == "END" and c.see(1) == "DECLARATIVES":
            inside, now = False, Paragraph("", "")
            c.i += 3
            p.paragraphs.append(now)
        elif heading and c.see(1) == "SECTION":
            now = Paragraph(c.see(), c.see(), inside)
            p.paragraphs.append(now)
            while c.take().kind != "dot":  # a number of segment may follow
                pass
        elif heading and c.kind(1) == "dot":
            now = Paragraph(c.see(), now.section, inside)
            p.paragraphs.append(now)
            c.i += 2
        else:
            now.body += SentenceReader(c).read()
    p.paragraphs = [x for x in p.paragraphs if x.name or x.body]
    return p
