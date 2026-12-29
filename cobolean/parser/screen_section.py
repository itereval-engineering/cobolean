"""SCREEN SECTION: each screen becomes the list of its fields, with their positions, for the commands of terminal.py."""

from __future__ import annotations

from cobolean.embedded import Command
from cobolean.parser.model import Item, pic_kind
from cobolean.parser.screen_layout import Place, ScreenField, Shift, place_fields
from cobolean.parser.terminal import CLAUSES, COLUMN, Clauses, TerminalParser
from cobolean.parser.trees import shared
from cobolean.source import Tok, Unsupported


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
                    place_fields(x, self.p.issue)

    def screen_entry(self, level: int, stack: list[ScreenField], ln: int) -> ScreenField:
        t = self.token()
        named = t.kind == "word" and t.text not in CLAUSES | {"VALUE", "VALUES", "PIC", "PICTURE", "FROM", "TO", "USING"}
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
        elif word in ("VALUE", "VALUES"):
            self.next()
            self.opt("IS", "ARE")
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
            if word != "TO" and not x.item and not self.at("PIC", "PICTURE"):
                self.sized_by(x, v)
        elif self.token().kind == "word" and word in CLAUSES - {"AT", "UPDATE", "UPPER", "LOWER", "NO-ECHO"}:
            if not self.opt("WITH"):
                self.attribute(x.clauses, None, ln)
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

    # statements ---------------------------------------------------------------------------------
    def screen_named(self, ln: int) -> tuple[ScreenField, Shift] | None:
        """The screen that DISPLAY or ACCEPT names, alone in the statement or with a position, that moves all its fields."""
        t: Tok | None = self.peek()
        if t is None or t.kind != "word" or t.text not in self.screens or t.text in self.p.by:
            return None
        self.next()
        x = self.screens[t.text]
        if len(x) != 1:
            raise Unsupported("ambiguous name", ln, t.text)
        place = dict(zip(*[iter(self.screen_position(Command(), ln))] * 2, strict=True))
        if self.is_clause() or self.at("UPON", "OF", "IN", "(") or not all(k in ("LINE", "COL") and n.isdigit() and int(n) for k, n in place.items()):
            raise Unsupported("screen statement form", ln)
        self.uses_terminal(ln)
        return x[0], (int(place.get("LINE", 1)) - 1, int(place.get("COL", 1)) - 1)

    def placed(self, place: Place, c: Command, ln: int) -> str:
        if place.token is None:
            return str(place.number)
        r = self.aside(place.token, self.ref)
        if not self.is_num(r) or r[0].kind[2]:
            raise Unsupported("screen position", ln)
        return c.send(self.load(r)) + (f"+{place.number}" if place.number else "")

    def now(self, colour: str, c: Command) -> str:
        """The colour that a field holds when the screen is shown."""
        side, _, token = colour.partition("=@")
        return f"{side}={c.send(self.load(self.aside(int(token), self.ref)))}"

    def shown_fields(self, out: list[tuple], shown: tuple[ScreenField, Shift], c: Command, typing: bool, ln: int) -> tuple[str, list[tuple]]:
        """The words of a command for the fields of a screen, and the MOVEs that follow what is typed."""
        words, moves = [], []
        screen, (down, right) = shown
        for x in screen.fields():
            look = {k: self.now(v, c) if "=@" in v else v for k, v in x.look().items()}
            show = Clauses([], x.clauses.clear, look, x.clauses.keyboard)
            if typing and x.clauses.clear != "BLANK-SCREEN":
                show.clear = ""  # GnuCOBOL does it for DISPLAY alone
            if x.target is None:
                show.keyboard = [w for w in show.keyboard if w != "SECURE"]
            if x.children or x.item is None and x.text is None:
                if x.clauses.clear:
                    words.append(f"NOTHING {show.words()}")
                continue
            assert x.where  # place_fields gave one to every field
            show.place = ["LINE", self.placed(x.where[0].after(down), c, ln), "COL", self.placed(x.where[1].after(right), c, ln)]
            if x.item is None:
                words.append(f"{c.send(('str', x.text))} {show.words()}")
                continue
            if x.source is not None:
                out.append(self.move(self.aside(x.source, self.value), (x.item, (), None), ln))
            held = ("load", "ref", x.item.name, ())
            sent = c.send(held)
            if typing and x.target is not None:
                check_typed(x, x.item)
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
        self.typed_once(x[0], ln)
        text, moves = self.shown_fields(out, x, c, True, ln)
        self.screen_answer(out, c, "FILL " + text, moves)
        return True


def check_typed(x: ScreenField, it: Item) -> None:
    """The fields whose keys were compared with GnuCOBOL, one by one."""
    k, keyboard = it.kind, {*x.clauses.keyboard}
    whole = k[0] == "num" and k[2:4] == (0, False)
    scaled = k[0] == "num" and 0 < k[2] and k[1] <= 18 and not k[3] and not it.tens
    edited = k[0] == "edited" and k[3] <= 18 and not k[5] and not {*k[1]} - {*"Z9.,"}
    if k[0] != "text" and not whole and (not (scaled or edited) or keyboard & {"SECURE", "NOECHO", "REQUIRED"}):
        raise Unsupported("screen ACCEPT of this field", x.line_number)
    if k[0] != "text" and "FULL" in keyboard:
        raise Unsupported("screen clause FULL", x.line_number)
