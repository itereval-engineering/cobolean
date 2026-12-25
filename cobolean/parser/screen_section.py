"""SCREEN SECTION: each screen becomes the list of its fields, with their positions, for the commands of terminal.py."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field

from cobolean.embedded import Command
from cobolean.parser.model import Item, ksize, pic_kind
from cobolean.parser.terminal import CLAUSES, COLUMN, Clauses, TerminalParser
from cobolean.parser.trees import shared
from cobolean.source import Tok, Unsupported


@dataclass
class Place:
    """A line or a column: a number, and the field or the entry before that it is added to."""

    number: int
    relative: bool = False
    token: int | None = None  # where the source names a field

    def after(self, n: int) -> Place:
        return Place(self.number + n, token=self.token)


@dataclass
class ScreenField:
    """An entry of the SCREEN SECTION."""

    level: int
    name: str
    line_number: int  # in the source
    parent: ScreenField | None
    children: list[ScreenField] = field(default_factory=list)
    clauses: Clauses = field(default_factory=Clauses)
    line: Place | None = None
    column: Place | None = None
    text: str | None = None  # VALUE
    repeated: bool = False  # ALL, or a figurative constant
    item: Item | None = None  # what a field with a PICTURE holds
    source: int | None = None  # the token where FROM or USING names its operand
    target: int | None = None
    where: tuple[Place, Place] | None = None

    def fields(self) -> Iterator[ScreenField]:
        """The entries that show something, in the order of the source."""
        yield self
        for x in self.children:
            yield from x.fields()

    def size(self) -> int:
        return ksize(self.item.kind) if self.item else len(self.text or "")

    def look(self) -> dict[str, str]:
        group = self.parent.look() if self.parent else {}
        if {"HIGHLIGHT", "LOWLIGHT"} & {*self.clauses.look}:  # one in place of the other
            group = {k: v for k, v in group.items() if k not in ("HIGHLIGHT", "LOWLIGHT")}
        return {**group, **self.clauses.look}


class ScreenSectionParser(TerminalParser):
    """SCREEN SECTION, and the DISPLAY and ACCEPT of its screens."""

    def screen_section(self) -> None:
        stack: list[ScreenField] = []
        while self.i < len(self.t) and self.up(1) not in ("SECTION", "DIVISION"):
            start, ln = self.i, self.line
            try:
                if self.token().kind != "num" or not self.token().text.isdigit():
                    raise Unsupported("SCREEN SECTION entry", ln)
                level = int(self.next().text)
                if level == 78:
                    self.constant(self.next().text)
                    continue
                x = self.screen_entry(level, stack, ln)
                while stack and (stack[-1].level >= level or level == 1):
                    stack.pop()
                x.parent = stack[-1] if stack else None
                if x.parent:
                    x.parent.children.append(x)
                if x.name:
                    self.screens.setdefault(x.name, []).append(x)
                stack.append(x)
            except Unsupported as e:
                self.p.issue(e)
                self.i = max(self.i, start)
                self.skip_to_dot()
        for xs in self.screens.values():
            for x in xs:
                if x.level == 1:
                    self.place_fields(x)

    def screen_entry(self, level: int, stack: list[ScreenField], ln: int) -> ScreenField:
        t = self.token()
        named = t.kind == "word" and t.text not in CLAUSES | {"VALUE", "PIC", "PICTURE", "FROM", "TO", "USING"}
        x = ScreenField(level, self.next().text if named else "", ln, None)
        if x.name == "FILLER":
            x.name = ""
        elif level == 1 and not x.name:
            raise Unsupported("SCREEN SECTION entry", ln)
        while not self.at("."):
            self.screen_clause(x, ln)
        self.next()
        if x.text is not None and (x.source or x.target) or not x.item and (x.source or x.target):
            raise Unsupported("SCREEN SECTION entry", ln)
        if x.text is not None and x.item:
            if x.item.kind[0] != "text":
                raise Unsupported("VALUE of a screen field", ln)
            n, x.item = x.item.kind[1], None
            x.text = (x.text * n if x.repeated else x.text.ljust(n))[:n]
        return x

    def screen_clause(self, x: ScreenField, ln: int) -> None:
        word = self.up()
        if word in ("LINE", *COLUMN):
            self.screen_place(x, ln)
        elif word == "VALUE":
            self.next()
            self.opt("IS")
            v = self.lit_value()
            if v[0] not in ("str", "fill") or x.text is not None or not all(" " <= k <= "~" for k in v[1]):
                raise Unsupported("VALUE of a screen field", ln)
            x.text, x.repeated = v[1], v[0] == "fill"
        elif word in ("PIC", "PICTURE"):
            self.next()
            self.opt("IS")
            if x.item and x.target:
                raise Unsupported("SCREEN SECTION entry", ln)
            kind = pic_kind(self.next().text, "display", "", False, False, ln, self.p.dpc)
            x.item = self.hidden(x.name or "screen field", kind, ("num", 0, 0) if kind[0] == "num" else None)
        elif word in ("FROM", "TO", "USING"):
            self.next()
            if word != "TO":
                x.source = self.i
            if word != "FROM":
                x.target = self.i
            v = self.value() if word == "FROM" else ("ref", self.ref())
            if word == "FROM" and not x.item:
                self.sized_by(x, v)
        elif self.token().kind == "word" and word in CLAUSES - {"AT", "UPDATE", "UPPER", "LOWER", "NO-ECHO"}:
            if not self.opt("WITH"):
                self.attribute(x.clauses, ln)
        else:
            raise Unsupported("screen clause " + (word or self.token().text), ln)

    def crt_status_clause(self, word: str) -> bool:
        """SPECIAL-NAMES. CRT STATUS IS field. False, and nothing read, for another clause."""
        if word == "CONSOLE" and self.up(1) == "IS" and self.up(2) == "CRT":
            self.p.issue(self.bad("SPECIAL-NAMES CONSOLE IS CRT"))  # GnuCOBOL: every DISPLAY becomes a full-screen one
        if word != "CRT" or self.up(1) != "STATUS":
            return False
        self.i += 2
        self.opt("IS")
        self.p.crt_status = self.next().text
        return True

    def screen_place(self, x: ScreenField, ln: int) -> None:
        """LINE or COLUMN: a literal, a field, or a distance from the field before."""
        name = "line" if self.next().text == "LINE" else "column"
        self.opt("NUMBER")
        self.opt("IS")
        relative = self.opt("PLUS", "+")
        t = self.token()
        if t.kind == "num" and t.text.isdigit() and int(t.text):
            place = Place(int(self.next().text), relative)
        elif self.is_data() and not relative:
            place = Place(0, token=self.i)
            self.ref()
        else:
            raise Unsupported("screen position", ln)
        if getattr(x, name):
            raise Unsupported("screen position", ln)
        setattr(x, name, place)

    def sized_by(self, x: ScreenField, v: tuple) -> None:
        """FROM without PICTURE: that of the field, or the length of the literal."""
        kind = ("text", len(v[1])) if v[0] == "str" else None
        if v[0] == "ref" and v[1][2] is None:
            k = v[1][0].kind
            kind = k if k[0] == "text" or k[0] == "num" and k[2:] == (0, False, "disp") else None
        if kind is None:
            raise Unsupported("SCREEN SECTION entry", x.line_number)
        x.item = self.hidden(x.name or "screen field", kind, ("num", 0, 0) if kind[0] == "num" else None)

    def place_fields(self, screen: ScreenField) -> None:
        """The position of each field: absolute, or after the field before."""
        line, end = Place(1), Place(0)  # of the last character shown
        last: Place | None = Place(0)  # the lowest line that holds a field; None: not known
        first = next(x for x in screen.fields() if not x.children)
        for x in screen.fields():
            if x.children:
                if x.line or x.column or x.item or x.text is not None or x.clauses.keyboard or x.clauses.clear:
                    self.p.issue(Unsupported("SCREEN SECTION group", x.line_number))
                continue
            if x.item is None and x.text is None:
                if x.line or x.column or x.clauses.clear != "BLANK-SCREEN" or last != Place(0):
                    self.p.issue(Unsupported("SCREEN SECTION entry", x.line_number))
                continue
            if x.line:
                line = line.after(x.line.number) if x.line.relative else x.line
            if x.column:
                if x.column.relative and x is first:
                    end = Place(1)  # GnuCOBOL: the first entry of a screen counts from column 1, but not after a BLANK SCREEN alone
                end = end.after(x.column.number - 1) if x.column.relative else x.column.after(-1)
            elif x.line:
                end = Place(0)
            if x.clauses.clear and (last is None or line.token is not None or line.number <= last.number or x.clauses.clear == "BLANK-SCREEN" and last.number):
                self.p.issue(Unsupported("screen clause " + x.clauses.clear.split("-")[0], x.line_number))  # GnuCOBOL keeps some of the fields before
            last = None if last is None or line.token is not None else Place(max(last.number, line.number))
            x.where, end = (line, end.after(1)), end.after(x.size())

    # statements ---------------------------------------------------------------------------------
    def screen_named(self, ln: int) -> ScreenField | None:
        """The screen that DISPLAY or ACCEPT names, alone in the statement."""
        t: Tok | None = self.peek()
        if t is None or t.kind != "word" or t.text not in self.screens or t.text in self.p.by:
            return None
        self.next()
        x = self.screens[t.text]
        if len(x) != 1:
            raise Unsupported("ambiguous name", ln, t.text)
        if self.is_clause() or self.at("UPON", "OF", "IN", "("):
            raise Unsupported("screen statement form", ln)
        self.uses_terminal(ln)
        return x[0]

    def placed(self, place: Place, c: Command, ln: int) -> str:
        if place.token is None:
            return str(place.number)
        r = self.aside(place.token, self.ref)
        if not self.is_num(r) or r[0].kind[2]:
            raise Unsupported("screen position", ln)
        return c.send(self.load(r)) + (f"+{place.number}" if place.number else "")

    def shown_fields(self, out: list[tuple], screen: ScreenField, c: Command, typing: bool, ln: int) -> tuple[str, list[tuple]]:
        """The words of a command for the fields of a screen, and the MOVEs that follow what is typed."""
        words, moves = [], []
        for x in screen.fields():
            show = Clauses([], x.clauses.clear, x.look(), x.clauses.keyboard)
            if typing and x.clauses.clear != "BLANK-SCREEN":
                show.clear = ""  # GnuCOBOL does it for DISPLAY alone
            if x.target is None:
                show.keyboard = [w for w in show.keyboard if w != "SECURE"]
            if x.children or x.item is None and x.text is None:
                if x.clauses.clear:
                    words.append(f"NOTHING {show.words()}")
                continue
            assert x.where  # place_fields gave one to every field
            show.place = ["LINE", self.placed(x.where[0], c, ln), "COL", self.placed(x.where[1], c, ln)]
            if x.item is None:
                words.append(f"{c.send(('str', x.text))} {show.words()}")
                continue
            if x.source is not None:
                out.append(self.move(self.aside(x.source, self.value), (x.item, (), None), ln))
            held = ("load", "ref", x.item.name, ())
            sent = c.send(held)
            if typing and x.target is not None:
                if x.item.kind[0] != "text" and (x.item.kind[0] != "num" or x.item.kind[2:4] != (0, False)):
                    raise Unsupported("screen ACCEPT of this field", x.line_number)
                if x.item.kind[0] == "num" and "FULL" in x.clauses.keyboard:
                    raise Unsupported("screen clause FULL", x.line_number)
                sent = f"{c.fill(held)}={sent}"
                moves.append(self.move(("ref", (x.item, (), None)), self.aside(x.target, self.ref), ln))
            words.append(f"{sent} {show.words()}")
        if not words:
            raise Unsupported("SCREEN SECTION entry", ln)
        return "; ".join(words), moves

    def display_screen(self, out: list[tuple], ln: int) -> bool:
        x = self.screen_named(ln)
        if x is None:
            return False
        c = Command()
        text, _ = self.shown_fields(out, x, c, False, ln)
        _, after = self.overflow("END-DISPLAY", ("EXCEPTION",))
        out.append(c.effect("SCREEN DISPLAY " + text))
        out += after or []
        return True

    def typed_once(self, screen: ScreenField, ln: int) -> None:
        """GnuCOBOL ends at once the ACCEPT of a screen without a field to type, and the order in which two fields go to one place is its own."""
        areas = [self.aside(x.target, self.ref) for x in screen.fields() if x.target is not None]
        if not areas:
            raise Unsupported("ACCEPT of a screen without a field to type", ln)
        typed = [x for x in screen.fields() if x.target is not None]
        if any({"REQUIRED", "FULL"} & {*x.clauses.keyboard} for x in typed) and any(x.look() != typed[0].look() for x in typed):
            raise Unsupported("screen clause REQUIRED", ln)  # after a refused Enter, GnuCOBOL mixes their attributes
        if any(shared(r, o) for n, r in enumerate(areas) for o in areas[:n]):
            raise Unsupported("the same data typed twice in a screen", ln)

    def accept_screen(self, out: list[tuple], ln: int) -> bool:
        x = self.screen_named(ln)
        if x is None:
            return False
        c = Command()
        self.typed_once(x, ln)
        text, moves = self.shown_fields(out, x, c, True, ln)
        self.screen_answer(out, c, "FILL " + text, moves)
        return True
