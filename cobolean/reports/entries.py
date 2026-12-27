"""Read the REPORT SECTION. A clause whose effect in GnuCOBOL was not established is refused."""

from __future__ import annotations

from cobolean.reports.description import Group, Line, Report, refused
from cobolean.reports.items import Item
from cobolean.source import Tok, Unsupported

KINDS = {
    "RH": "RH", "PH": "PH", "CH": "CH", "DE": "DE", "DETAIL": "DE", "CF": "CF", "PF": "PF", "RF": "RF",
    "REPORT HEADING": "RH", "PAGE HEADING": "PH", "CONTROL HEADING": "CH", "CONTROL FOOTING": "CF", "PAGE FOOTING": "PF", "REPORT FOOTING": "RF",
}  # fmt: skip
CLAUSES = "TYPE NEXT LINE COLUMN COL PIC PICTURE SOURCE SUM VALUE GROUP BLANK JUST JUSTIFIED SIGN USAGE DISPLAY RESET UPON".split()


class Entries:
    """Reads the tokens from left to right."""

    clauses = CLAUSES

    def __init__(self, toks: list[Tok], constants: dict[str, Tok]) -> None:
        self.toks, self.i = toks, 0
        self.constants = constants  # name of a level 78 -> its text

    # -- the tokens ------------------------------------------------------------------------
    def at(self, *words: str) -> bool:
        """Are these the next words?"""
        found = self.toks[self.i : self.i + len(words)]
        return len(found) == len(words) and all(t.text == w and t.kind != "str" for t, w in zip(found, words, strict=True))

    def skip(self, *words: str) -> bool:
        """Go past any of these words; was there one?"""
        start = self.i
        while any(self.at(w) for w in words):
            self.i += 1
        return self.i > start

    def next(self) -> Tok:
        """The next token."""
        if self.i >= len(self.toks):
            raise refused("entry without an end", self.toks[-1].line)
        self.i += 1
        return self.toks[self.i - 1]

    def bad(self) -> Unsupported:
        """The refusal of the next token."""
        t = self.toks[min(self.i, len(self.toks) - 1)]
        return refused("clause", t.line, t.raw or t.text)

    def number(self) -> int:
        """A whole number written in the source."""
        if self.i >= len(self.toks) or not (self.toks[self.i].kind == "num" and self.toks[self.i].text.isdigit()):
            raise self.bad()
        return int(self.next().text)

    def end(self) -> None:
        """The point at the end of an entry."""
        if not self.at("."):
            raise self.bad()
        self.i += 1

    def operand(self) -> list[Tok]:
        """A name, with its qualifiers, subscripts and reference modification."""
        t = self.next()
        if t.kind != "word" or t.text in ("FUNCTION", "ALL", *CLAUSES):
            self.i -= 1
            raise self.bad()
        found = [t]
        while self.at("OF") or self.at("IN"):
            found += [self.next(), self.next()]
        while self.at("("):
            depth = 0
            while True:
                t = self.next()
                found.append(t)
                depth += (t.text == "(") - (t.text == ")")
                if not depth:
                    break
        return found

    # -- RD --------------------------------------------------------------------------------
    def reports(self) -> list[Report]:
        """All the RD entries."""
        found = []
        while self.i < len(self.toks):
            if not self.at("RD"):
                raise self.bad()
            line = self.next().line
            r = Report(self.next().text, line)
            self.report_clauses(r)
            while self.i < len(self.toks) and not self.at("RD"):
                r.groups.append(self.group(r))
            found.append(r)
        return found

    def report_clauses(self, r: Report) -> None:
        """CONTROL and PAGE."""
        self.skip("IS")
        while not self.at("."):
            if self.skip("CONTROL", "CONTROLS"):
                self.skip("IS", "ARE")
                r.final = self.skip("FINAL")
                while not self.at(".") and not self.at("PAGE"):
                    r.controls.append(self.operand())
            elif self.skip("PAGE"):
                self.page(r)
            else:
                raise self.bad()
        self.end()
        if not r.limit or not r.first:
            raise refused("no PAGE LIMIT, or no FIRST DETAIL", r.line)

    def page(self, r: Report) -> None:
        """PAGE LIMIT, HEADING, FIRST DETAIL, LAST DETAIL and FOOTING."""
        self.skip("LIMIT", "LIMITS")
        self.skip("IS", "ARE")
        r.limit, heading, footing = self.number(), 1, 0
        self.skip("LINE", "LINES")
        if self.i < len(self.toks) and self.toks[self.i].kind == "num":
            r.width = self.number()
            if not self.skip("COL", "COLS", "COLUMN", "COLUMNS", "CHARACTERS"):
                raise self.bad()
        while True:
            if self.skip("HEADING"):
                self.skip("IS")
                heading = self.number()
            elif self.at("FIRST") or self.at("LAST"):
                first = self.next().text == "FIRST"
                self.skip("DETAIL", "DE", "IS")
                if first:
                    r.first = self.number()
                else:
                    r.last = self.number()
            elif self.skip("FOOTING"):
                self.skip("IS")
                footing = self.number()
            else:
                break
        r.heading = heading
        r.last = r.last or footing or r.limit
        if not 1 <= heading <= r.first <= r.last <= (footing or r.last) <= r.limit:
            raise refused("numbers of the PAGE clause", r.line)

    # -- the groups ------------------------------------------------------------------------
    def group(self, r: Report) -> Group:
        """A 01 entry and those under it."""
        start = self.next()
        if start.text not in ("1", "01"):
            raise refused("entry without a group", start.line, start.text)
        g = Group("", "", start.line)
        if self.toks[self.i].kind == "word" and self.toks[self.i].text not in CLAUSES:
            g.name = self.next().text
        own = None
        while not self.at("."):
            if self.skip("TYPE"):
                self.kind(g, r)
            elif self.skip("NEXT"):
                self.next_group(g)
            elif self.skip("LINE"):
                own = self.line(start.line)
            elif self.at("COLUMN") or self.at("COL"):
                raise refused("COLUMN in a 01 entry", start.line)
            else:
                raise self.bad()
        self.end()
        if not g.kind:
            raise refused("group without TYPE", g.line)
        if own:
            g.lines.append(own)
        below = 0
        while self.i < len(self.toks) and self.toks[self.i].kind == "num" and self.toks[self.i].text not in ("1", "01"):
            level = self.number()
            has_line = self.entry(g, level, below, own is not None)
            below = below or (level if has_line else 0)
        if not g.lines:
            raise refused("group without a line", g.line)
        for i in (i for x in g.lines for i in x.items):
            i.widen()
        return g

    def kind(self, g: Group, r: Report) -> None:
        """TYPE, and the control of a heading or of a footing."""
        self.skip("IS")
        word = self.next().text
        if self.at("HEADING") or self.at("FOOTING"):
            word += " " + self.next().text
        if word not in KINDS:
            raise refused("TYPE", g.line, word)
        g.kind = KINDS[word]
        if g.kind in ("CH", "CF"):
            self.skip("FOR", "ON")
            if self.skip("FINAL"):
                g.level = 0
                if not r.final:
                    raise refused("FINAL is not a control", g.line)
                return
            named = [t.text for t in self.operand()] if not self.at(".") else [t.text for t in r.controls[0]] if len(r.controls) == 1 else []
            known = [[t.text for t in c] for c in r.controls]
            if named not in known:
                raise refused("group of a name that is not a control", g.line, " ".join(named))
            g.level = known.index(named) + 1

    def next_group(self, g: Group) -> None:
        """NEXT GROUP PLUS n."""
        self.skip("GROUP")
        self.skip("IS")
        if not (self.skip("PLUS") or self.skip("+")):
            raise refused("NEXT GROUP with a line number or NEXT PAGE", g.line)
        g.after = self.number()

    def line(self, source: int) -> Line:
        """LINE n, or LINE PLUS n."""
        self.skip("NUMBER", "IS")
        relative = self.skip("PLUS", "+")
        n = self.number()
        if not n:
            raise refused("LINE PLUS 0", source)
        if self.at("ON") or self.at("NEXT"):
            raise refused("LINE NEXT PAGE", source)
        return Line(n, relative, source)

    def entry(self, g: Group, level: int, below: int, own: bool) -> bool:
        """An entry under a 01: a line, an item, or a line with its first item. Is there a LINE clause?"""
        source = self.toks[self.i - 1].line
        name = ""
        if self.toks[self.i].kind == "word" and self.toks[self.i].text not in CLAUSES:
            name = self.next().text
        line, item = None, Item(self, source, "" if name == "FILLER" else name)
        while not self.at("."):
            if self.skip("LINE"):
                line = self.line(source)
            else:
                item.clause()
        self.end()
        if line and (own or below and level != below):  # GnuCOBOL forgets these lines
            raise refused("LINE under an entry that has one", source)
        if line:
            g.lines.append(line)
        elif not item.column or below and level <= below:
            raise refused("item without COLUMN, or not under its line", source)
        if not g.lines:
            raise refused("item without a line", source)
        if item.column:
            items = g.lines[-1].items
            new = item.printed(items[-1].end if items else 1)
            items.append(new)
        return line is not None
