"""The paragraphs that print a report: where each line goes in the page, as GnuCOBOL 3.1.2 does.

These rules were found by comparing outputs: `checks/reports.py` runs random reports with GnuCOBOL and with the program
that these paragraphs give. They are not part of the proof, which starts from the program without its REPORT SECTION."""

from __future__ import annotations

from cobolean.reports.description import Group, Line, Report, refused
from cobolean.reports.limits import lost_footing
from cobolean.reports.text import Names, cobol
from cobolean.source import Tok


class Pages:
    """The data and the paragraphs of the pages of one report."""

    def __init__(self, r: Report, names: Names) -> None:
        self.r, self.names = r, names
        self.paragraphs: list[Tok] = []
        self.counters: list[tuple[str, str]] = []  # (name, type)
        self.records: dict[int, str] = {}  # id of a line of the report -> its record
        self.record = names.new(f"{r.name}-LINE")
        self.at = self.counter("LINE-COUNTER")
        self.page = self.counter("PAGE-COUNTER")
        self.until = self.counter("LINES-UNTIL")
        self.plus = self.counter("LINE-PLUS")
        self.fresh = self.flag("PAGE-IS-NEW")  # nothing is printed yet in the body of the page
        self.once = {id(x): self.flag(f"{g.name}-INDICATE") for g in r.groups for x in g.lines if any(i.once for i in x.items)}
        self.top = self.flag("ON-FIRST-LINE")  # the last line printed is the one of FIRST DETAIL
        self.ending = self.flag("FIRST-FOOTING")  # the next line is the first one that TERMINATE prints, after a line on FIRST DETAIL
        self.skipped = self.counter("NEXT-GROUP") if any(g.after for g in r.groups) else ""
        self.blank_line, self.blank_lines = names.new(f"{r.name}-BLANK-LINE"), names.new(f"{r.name}-BLANK-LINES")
        self.new_page, self.overflow = names.new(f"{r.name}-NEW-PAGE"), names.new(f"{r.name}-PAGE-OVERFLOW")
        self.advance = names.new(f"{r.name}-ADVANCE")
        self.groups = {id(g): names.new(f"{r.name}-{g.name or KINDS[g.kind]}") for g in r.groups}

    def counter(self, what: str) -> str:
        """A number that the program without reports did not have."""
        name = self.names.new(f"{self.r.name}-{what}")
        self.counters.append((name, "USAGE BINARY-LONG UNSIGNED"))
        return name

    def flag(self, what: str) -> str:
        """The same, 0 or 1."""
        name = self.names.new(f"{self.r.name}-{what}")
        self.counters.append((name, "PIC 9"))
        return name

    def paragraph(self, name: str, *statements: str | list[Tok]) -> None:
        """One more paragraph."""
        self.paragraphs += cobol(self.r.line, name + ".\n", *statements, ".\n")

    def up_to(self, line: int | str) -> str:
        """Blank lines, until this line of the page is the last one."""
        return f" MOVE {line} TO {self.until} PERFORM {self.blank_lines}"

    # -- the pages -------------------------------------------------------------------------
    def page_logic(self) -> None:
        """The paragraphs that every group uses."""
        r = self.r
        blank = f" MOVE SPACES TO {self.record} WRITE {self.record} ADD 1 TO {self.at}"
        self.paragraph(self.blank_line, blank)
        self.paragraph(self.blank_lines, f" PERFORM {self.blank_line} UNTIL {self.at} >= {self.until}")
        heading = f" PERFORM {self.groups[id(g)]}" if (g := r.one("PH")) else ""
        self.paragraph(self.new_page, f" ADD 1 TO {self.page} MOVE 0 TO {self.at}{heading} MOVE 1 TO {self.fresh}{self.indicate()}")
        self.paragraph(self.overflow, self.end_of_page())
        self.paragraph(self.advance, self.next_line())

    def indicate(self) -> str:
        """After a page or a CONTROL FOOTING, each line prints its items with GROUP INDICATE once."""
        return "".join(f" MOVE 1 TO {flag}" for flag in self.once.values())

    def end_of_page(self) -> str:
        """A line does not fit in the page."""
        r, limit = self.r, self.r.limit
        text = f" IF {self.at} < {r.last} COMPUTE {self.until} = {self.at} + {self.plus} - 1 PERFORM {self.blank_lines} END-IF"
        end = f" IF {self.at} < {limit - 1}{self.up_to(limit)} END-IF PERFORM {self.new_page}"
        if (pf := r.one("PF")) is None:
            return text + end
        if lost_footing(r):
            heading = f" PERFORM {self.groups[id(g)]}" if (g := r.one("PH")) else ""
            text += f" IF {self.at} >= {pf.lines[0].number} IF {self.at} < {limit}{self.up_to(limit)} PERFORM {self.new_page}"
            text += f" ELSE ADD 1 TO {self.page}{heading} END-IF END-IF"
        return text + f" PERFORM {self.groups[id(pf)]}" + end

    def next_line(self) -> str:
        """Go to the line of the body that comes LINE-PLUS lines after the last one."""
        r = self.r
        text = f" IF {self.ending} = 1 MOVE 1 TO {self.plus} MOVE 0 TO {self.ending} END-IF"
        over = f"IF {self.fresh} = 0 AND {self.at} + {self.plus} > {r.last} PERFORM {self.overflow} END-IF"
        if self.skipped:
            text += f" IF {self.skipped} > 0 ADD {self.skipped} TO {self.plus} MOVE 0 TO {self.skipped} END-IF"
        text += f" {over} IF {self.fresh} = 1 {self.first_line()} MOVE 1 TO {self.top}"
        text += f" ELSE COMPUTE {self.until} = {self.at} + {self.plus} - 1 MOVE 0 TO {self.top} END-IF"
        return text + f" PERFORM {self.blank_lines} ADD 1 TO {self.at} MOVE 0 TO {self.fresh} MOVE SPACES TO {self.record}"

    def first_line(self) -> str:
        """The body of a page starts."""
        start = f"MOVE {self.r.first - 1} TO {self.until}"
        if not self.r.follows:
            return start
        return f"IF {self.page} = 1 AND {self.at} > 0 COMPUTE {self.until} = {self.at} + {self.plus} - 1 ELSE {start} END-IF"

    def before_detail(self, needed: int) -> str:
        """A new page when the DETAIL that comes would start too low. This page is one line shorter than the others."""
        pf = self.r.one("PF")
        foot = f" PERFORM {self.groups[id(pf)]}" if pf else ""
        return f" IF {self.fresh} = 0 AND {self.at} + {needed} > {self.r.last}{foot}{self.up_to(self.r.limit - 1)} PERFORM {self.new_page} END-IF"

    # -- the groups ------------------------------------------------------------------------
    def print_group(self, g: Group, sums: dict[int, str]) -> None:
        """The paragraph that prints a group; `sums`: the counters of its totals."""
        parts: list[str | list[Tok]] = []
        at = 0
        low = g.kind == "RF" and (pf := self.r.one("PF")) and pf.last >= self.r.limit - 1
        if g.kind == "PH" and self.r.heading > 1:
            parts.append(self.up_to(self.r.heading - 1))
        for x in g.lines:
            number = 1 if low and at == self.r.first - 1 else x.number
            at += number
            parts.append(self.place(g, x, number))
            parts += self.items(x, sums)
            parts.append(f" WRITE {self.record}")
            if id(x) in self.once:
                parts.append(f" MOVE 0 TO {self.once[id(x)]}")
        self.paragraph(self.groups[id(g)], *parts)

    def place(self, g: Group, x: Line, number: int) -> str:
        """Go to a line, `number` lines after the last one if it is relative."""
        if g.kind in ("CH", "DE", "CF"):
            return f" MOVE {x.number} TO {self.plus} PERFORM {self.advance}"
        before = f" COMPUTE {self.until} = {self.at} + {number - 1} PERFORM {self.blank_lines}" if x.relative else self.up_to(x.number - 1)
        return f"{before} ADD 1 TO {self.at} MOVE SPACES TO {self.record}"

    def items(self, x: Line, sums: dict[int, str]) -> list[str | list[Tok]]:
        """Fill a line."""
        parts: list[str | list[Tok]] = []
        for i in x.items:
            if i.once:
                parts.append(f" IF {self.once[id(x)]} = 1")
            shown = cobol(x.line, sums[id(i)]) if i.kind == "SUM" else self.source(i.given[0])
            if i.value:  # GnuCOBOL reads a number here, and does not copy bytes that are not digits: the program stops on them
                parts += [" MOVE ", shown, f" TO {i.value}"]
                shown = cobol(x.line, i.value)
            parts += [" MOVE ", shown, f" TO {i.item}"]
            if i.once:
                parts.append(" END-IF")
        return parts

    def source(self, given: list[Tok]) -> list[Tok]:
        """A field of the program, or a counter of the report."""
        counters = {"LINE-COUNTER": self.at, "PAGE-COUNTER": self.page}
        if given[0].text not in counters or given[0].kind != "word":
            return given
        if len(given) > 1 and [t.text for t in given[2:]] != [self.r.name]:
            raise refused("counter of another report", given[0].line)
        return cobol(given[0].line, counters[given[0].text])


KINDS = {
    "RH": "REPORT-HEADING", "PH": "PAGE-HEADING", "CH": "CONTROL-HEADING", "DE": "DETAIL", "CF": "CONTROL-FOOTING",
    "PF": "PAGE-FOOTING", "RF": "REPORT-FOOTING",
}  # fmt: skip
