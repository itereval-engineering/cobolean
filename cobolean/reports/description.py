"""What the REPORT SECTION of a program says."""

from __future__ import annotations

from dataclasses import dataclass, field

from cobolean.parser.model import expand_pic
from cobolean.source import Tok, Unsupported

COUNTERS = ("LINE-COUNTER", "PAGE-COUNTER")


@dataclass
class Printed:
    """An item of a line: a value, a field of the program, or a total."""

    column: int
    size: int
    clauses: list[Tok]  # PICTURE, BLANK WHEN ZERO, JUSTIFIED, SIGN
    kind: str  # VALUE, SOURCE or SUM
    given: list[list[Tok]]  # what the clause names: one operand, or the fields to add for SUM
    once: bool = False  # GROUP INDICATE
    name: str = ""
    decimals: int = 0
    item: str = ""  # its name in the record of the line
    value: str = ""  # the packed number that it is read into first

    @property
    def number(self) -> str:
        """The picture of a SOURCE that is printed as a number, without its sign."""
        picture = self.clauses[1].text if self.kind == "SOURCE" and len(self.clauses) == 2 else ""
        return picture.upper().removeprefix("S") if set(expand_pic(picture, self.clauses[0].line)) <= set("S9V") else ""

    @property
    def end(self) -> int:
        """The first column after the item."""
        return self.column + self.size

    def widen(self) -> None:
        """GnuCOBOL prints the whole text of a VALUE, even past its picture."""
        shown = self.given[0][-1]
        if self.kind == "VALUE" and shown.kind == "str" and len(self.given[0]) == 1 and len(shown.text) > self.size:
            self.size = len(shown.text)
            self.clauses = [Tok("PIC", shown.line, "word", raw="PIC"), Tok(f"X({self.size})", shown.line, "pic")]


@dataclass
class Line:
    """A line of a group: at a line of the page, or some lines after the last one."""

    number: int
    relative: bool
    line: int  # in the source
    items: list[Printed] = field(default_factory=list)
    joined: bool = False  # LINE and COLUMN are in one entry


@dataclass
class Group:
    """A 01 entry of the REPORT SECTION."""

    name: str
    kind: str  # RH, PH, CH, DE, CF, PF or RF
    line: int
    level: int = 0  # of its control, 1 for the first one; 0 for FINAL
    after: int = 0  # NEXT GROUP PLUS
    lines: list[Line] = field(default_factory=list)

    @property
    def height(self) -> int:
        """The lines that it takes when all are relative."""
        return sum(x.number for x in self.lines)

    @property
    def last(self) -> int:
        """The last line of the page that it writes, when its first line has a number."""
        at = 0
        for x in self.lines:
            at = at + x.number if x.relative else x.number
        return at


@dataclass
class Report:
    """An RD entry and its groups."""

    name: str
    line: int
    controls: list[list[Tok]] = field(default_factory=list)
    final: bool = False
    limit: int = 0
    width: int = 0  # the columns, when the PAGE clause gives them
    heading: int = 1
    first: int = 0  # FIRST DETAIL
    follows: bool = False  # without FIRST DETAIL, the body of the first page starts below its headings
    last: int = 0  # LAST DETAIL
    groups: list[Group] = field(default_factory=list)

    def of(self, kind: str) -> list[Group]:
        """The groups of a type."""
        return [g for g in self.groups if g.kind == kind]

    def one(self, kind: str) -> Group | None:
        """The only group of a type, if there is one."""
        found = self.of(kind)
        if len(found) > 1:
            raise refused(f"several groups of type {kind}", found[1].line)
        return found[0] if found else None

    def start_of_the_body(self) -> None:
        """Without FIRST DETAIL, the body starts below the PAGE HEADING."""
        if self.limit and not self.first:
            heading = self.one("PH")
            self.first, self.follows = (heading.last if heading else 0) + 1, True

    def footing(self, level: int) -> Group | None:
        """The CONTROL FOOTING of a control."""
        return next((g for g in self.of("CF") if g.level == level), None)

    def items(self) -> list[tuple[Group, Printed]]:
        """All the items, with their group."""
        return [(g, i) for g in self.groups for x in g.lines for i in x.items]


def refused(what: str, line: int, found: str = "") -> Unsupported:
    """The refusal of a form of the Report Writer."""
    return Unsupported("report: " + what, line, found)
