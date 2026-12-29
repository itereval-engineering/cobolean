"""A report without a PAGE clause: GnuCOBOL 3.1.2 writes its lines one after the other, without the blank ones that LINE PLUS asks for."""

from __future__ import annotations

from cobolean.reports.description import Group, Line
from cobolean.reports.verbs import Verbs


class Endless(Verbs):
    """The same statements, without pages. LINE-COUNTER stays 0."""

    def page_logic(self) -> None:
        """No page ever ends."""

    def up_to(self, line: int | str) -> str:
        return ""

    def before_detail(self, needed: int) -> str:
        return " CONTINUE"

    def place(self, g: Group, x: Line, number: int) -> str:
        """Blank lines come before a LINE with a number, and below the first line of the REPORT FOOTING."""
        clear = f" MOVE SPACES TO {self.record}"
        blank = number - 1 if not x.relative or g.kind == "RF" and x is not g.lines[0] else 0
        return (f" PERFORM {blank} TIMES{clear} WRITE {self.record} END-PERFORM" if blank else "") + clear
