"""Full-screen DISPLAY and ACCEPT -> commands sent to the terminal, which is outside the program (runtimes/python/terminal.py).

A command is one call of `exchange`, as for EXEC SQL: the theorem holds for any answer of the terminal. Its text lists the
fields: `<k` stands for the k-th value sent, `>k` for the k-th area that the answer fills."""

from __future__ import annotations

from dataclasses import dataclass, field

from cobolean.embedded import Command
from cobolean.parser.model import ENDS, VERBS
from cobolean.parser.state import ParserState
from cobolean.source import Unsupported

COLUMN = ("COLUMN", "COL", "POSITION")
#: clause -> its name in a command
SHOWS = {
    "HIGHLIGHT": "HIGHLIGHT",
    "LOWLIGHT": "LOWLIGHT",
    "REVERSE-VIDEO": "REVERSE",
    "REVERSED": "REVERSE",
    "REVERSE": "REVERSE",
    "UNDERLINE": "UNDERLINE",
    "BLINK": "BLINK",
}
CLEARS = {
    "ERASE-EOS": "ERASE-SCREEN",
    "ERASE-SCREEN": "ERASE-SCREEN",
    "ERASE-EOL": "ERASE-LINE",
    "ERASE-LINE": "ERASE-LINE",
    "BLANK-SCREEN": "BLANK-SCREEN",
    "BLANK-LINE": "BLANK-LINE",
}
KEYBOARD = {
    "UPDATE": "UPDATE",
    "AUTO": "AUTO",
    "AUTO-SKIP": "AUTO",
    "SECURE": "SECURE",
    "NO-ECHO": "NOECHO",
    "UPPER": "UPPER",
    "LOWER": "LOWER",
    "REQUIRED": "REQUIRED",
    "FULL": "FULL",
}
COLOURS = {"FOREGROUND-COLOR": "FG", "FOREGROUND-COLOUR": "FG", "BACKGROUND-COLOR": "BG", "BACKGROUND-COLOUR": "BG"}
CLAUSES = {"AT", "LINE", *COLUMN, "WITH", "ERASE", "BLANK", "PROMPT", "COLOR", *SHOWS, *KEYBOARD, *COLOURS}
#: number fields that a terminal shows and reads as their digits
DIGITS = ("disp", "lead", "sepT", "sepL")


@dataclass
class Clauses:
    """The screen clauses of one operand, as words of a command."""

    place: list[str] = field(default_factory=list)
    clear: str = ""
    look: dict[str, str] = field(default_factory=dict)
    keyboard: list[str] = field(default_factory=list)

    def words(self) -> str:
        return " ".join([*self.place, *[self.clear][: bool(self.clear)], *self.look.values(), *self.keyboard])


class TerminalParser(ParserState):
    """DISPLAY and ACCEPT with a position or an attribute."""

    def is_clause(self) -> bool:
        t = self.peek()
        return t is not None and t.kind == "word" and t.text in CLAUSES and t.text not in self.p.by and not (t.text == "WITH" and self.up(1) == "NO")

    def uses_terminal(self, ln: int) -> None:
        """All the DISPLAY and ACCEPT of an application change once one of them needs the terminal: it is read again."""
        if self.ibm:
            raise Unsupported("screen statement (IBM)", ln)
        self.app.asks_terminal = True

    # clauses ------------------------------------------------------------------------------------
    def coordinate(self, c: Command, ln: int) -> str:
        """A line or a column: a literal, or a field."""
        v = self.value()
        if v[0] == "num" and not v[2] and 0 < v[1] < 1000:
            return str(v[1])
        if v[0] == "ref" and self.is_num(v[1]) and not v[1][0].kind[2]:
            return c.send(self.load(v[1]))
        raise Unsupported("screen position", ln)

    def screen_position(self, c: Command, ln: int) -> list[str]:
        """AT nnnn, or LINE and COLUMN in any order."""
        out: dict[str, str] = {}
        at = self.opt("AT")
        while self.at("LINE", *COLUMN) and self.up() not in self.p.by:
            word = "LINE" if self.next().text == "LINE" else "COL"
            if word in out:
                raise Unsupported("screen position", ln)
            self.opt("NUMBER")
            self.opt("IS")
            if self.at("PLUS", "MINUS", "+", "-"):
                raise Unsupported("relative screen position", ln)
            out[word] = self.coordinate(c, ln)
            at = at and self.opt("AT") and False
        if out or not at:
            return [x for k in ("LINE", "COL") if k in out for x in (k, out[k])]
        t = self.token()
        if t.kind == "num" and t.text.isdigit() and len(t.text) in (4, 6):
            text, half = self.next().text, len(t.text) // 2
            if not int(text[:half]):
                raise Unsupported("screen position", ln)
            return ["LINE", str(int(text[:half])), "COL", str(int(text[half:]))]
        v = self.value()
        if v[0] == "ref" and self.is_num(v[1]) and v[1][0].kind[1:3] in ((4, 0), (6, 0)):
            return [f"AT{v[1][0].kind[1]}", c.send(self.load(v[1]))]
        raise Unsupported("screen position", ln)

    def attribute(self, x: Clauses, ln: int) -> None:
        """One clause that says how a field looks, or how it is typed."""
        word = self.next().text
        if word in SHOWS:
            x.look[SHOWS[word]] = SHOWS[word]
        elif word in COLOURS:
            self.opt("IS")
            t = self.next()
            if t.kind != "num" or not t.text.isdigit() or int(t.text) > 15:
                raise Unsupported("screen colour", ln)
            usual = "7" if COLOURS[word] == "FG" else "0"  # GnuCOBOL has no colours from 8 to 15
            x.look[COLOURS[word]] = f"{COLOURS[word]}={int(t.text) if int(t.text) < 8 else usual}"
        elif word == "COLOR" and self.token().kind == "num":
            self.next()  # GnuCOBOL reads it and does nothing
        elif word in KEYBOARD:
            x.keyboard.append(KEYBOARD[word])
        elif word in ("ERASE", "BLANK"):
            clear = f"{word}-{self.need('EOS', 'EOL', 'SCREEN', 'LINE').text}"
            if clear not in CLEARS or x.clear not in ("", CLEARS[clear]):  # GnuCOBOL does both, and also for the operands that follow
                raise Unsupported("screen clause " + word, ln)
            x.clear = CLEARS[clear]
        elif word == "PROMPT":
            self.opt("CHARACTER")
            self.opt("IS")
            mark = self.next().text if self.token().kind == "str" else "_"
            if len(mark) != 1 or not " " <= mark <= "~" or mark in "<>;":
                raise Unsupported("screen prompt", ln)
            x.keyboard.append(f"PROMPT={mark if mark != ' ' else 'SPACE'}")
        else:
            raise Unsupported("screen clause " + word, ln)

    def clauses(self, x: Clauses, c: Command, ln: int) -> bool:
        """Read the screen clauses that come next, after those of the operands before."""
        some = False
        while self.is_clause():
            some = True
            if self.at("AT", "LINE", *COLUMN):
                if x.place:
                    raise Unsupported("screen position", ln)
                x.place = self.screen_position(c, ln)
            elif not self.opt("WITH"):
                self.attribute(x, ln)
        return some

    def corner(self, c: Command, ln: int) -> list[str]:
        """The form of Micro Focus: a position in parentheses before the operand."""
        if not self.at("("):
            return []
        self.next()
        line = self.coordinate(c, ln)
        self.opt(",")
        col = self.coordinate(c, ln)
        self.need(")")
        return ["LINE", line, "COL", col]

    # DISPLAY ------------------------------------------------------------------------------------
    def raw(self, v: tuple, ln: int) -> tuple | None:
        """What a terminal shows of an operand: the characters that the field holds. None: bytes that are no characters."""
        if v[0] == "num":
            return ("str", v[3].replace(".", "").replace(",", "").lstrip("+"))
        if v[0] == "fill":
            return ("str", v[1]) if v[1].isprintable() else None
        if v[0] == "ref":
            if self.is_num(v[1]):
                return ("load", "ref", v[1][0].name, tuple(v[1][1])) if v[1][0].kind[4] in DIGITS else None
            return self.load(v[1], "text")
        return None if v[0] == "expr" else self.as_text(v, ln)

    def screen_display(self, out: list[tuple], ln: int) -> bool:
        """DISPLAY with a position, an attribute or UPON CRT. False, and nothing read, for another DISPLAY."""
        save, c, words, checks = self.i, Command(), [], []
        corner, some, x = self.corner(c, ln), False, Clauses()
        some, known = bool(corner), True
        while (t := self.peek()) is not None and t.kind != "dot":
            if t.kind == "word" and t.text == "UPON" and self.mnem.get(self.up(1), self.up(1)) == "CRT":
                self.i, some = self.i + 2, True
                break
            if t.kind == "word" and (t.text in VERBS or t.text in ENDS or t.text in ("UPON", "NO", "ON", "NOT", "EXCEPTION") or self.up(1) == "NO"):
                break
            x = Clauses([], x.clear, dict(x.look))  # GnuCOBOL: the attributes stay for the operands that follow
            if self.at("ERASE") and "ERASE" not in self.p.by and self.up(1) not in ("EOS", "EOL", "SCREEN", "LINE"):
                self.next()  # alone, it is a figurative constant
                v, some = ("str", " "), True
            elif self.is_clause():
                raise Unsupported("syntax", ln)
            else:
                v = self.trimmed_number(checks) or self.value()
            shown = self.raw(v, ln)
            given = self.clauses(x, c, ln)
            some, known = some or given, known and shown is not None
            words.append(f"{c.send(shown or ('str', ''))} {x.words() if given else ''}".strip())  # an operand without clauses takes none
        if not some:
            self.i = save
            return False
        if not known:
            raise Unsupported("screen DISPLAY of this operand", ln)
        if not words or corner and x.place or self.at("UPON", "NO", "WITH"):
            raise Unsupported("screen DISPLAY form", ln)
        if corner:  # GnuCOBOL gives it to the last operand
            words[-1] += " " + " ".join(corner)
        self.uses_terminal(ln)
        _, after = self.overflow("END-DISPLAY", ("EXCEPTION",))
        out += [*checks, c.effect("SCREEN DISPLAY " + "; ".join(words))]
        out += after or []
        return True

    def on_screen(self, there: list[tuple], elsewhere: tuple) -> tuple:
        """A statement that does something else once the terminal shows a screen."""
        if not self.app.terminal:
            return elsewhere
        return ("effif", "exchange", (("str", "SCREEN ACTIVE"), ("num", 0, 0)), there, [elsewhere])

    def plain_display(self, raws: list[tuple | None], effect: tuple) -> tuple:
        c = Command()
        if effect[1] == "display_error" or None in raws:
            return self.on_screen([c.effect("SCREEN UNKNOWN")], effect)
        words = " ".join(c.send(x) for x in raws if x is not None)
        advancing = "NEXT-LINE" if effect[1] == "display" else "SAME-LINE"
        return self.on_screen([c.effect(f"SCREEN PLAIN {advancing} {words}")], effect)

    # ACCEPT -------------------------------------------------------------------------------------
    def typed(self, r: tuple, x: Clauses, c: Command, ln: int) -> tuple[str, list[tuple]]:
        """The area that receives what is typed, and the MOVE that follows for a number."""
        it, k = r[0], r[0].kind
        if r[2] is not None or k[0] == "textj" or it.mask or k[0] == "num" and k[4] != "disp" or self.extent(it) is not None:
            raise Unsupported("screen ACCEPT of this field", ln)
        area, moves = self.loc(r), []
        if "UPDATE" in x.keyboard and (k[0] == "edited" or k[0] == "num" and k[3]):
            raise Unsupported("screen ACCEPT of this field", ln)
        words = f"UPDATE={c.send(area)}" if "UPDATE" in x.keyboard else "EDITED" if k[0] == "edited" else ""
        x.keyboard = [w for w in x.keyboard if w != "UPDATE"]
        if k[0] == "edited" or k[0] == "num" and (k[2] or k[3]):
            typed = self.hidden(f"typed {it.cob}", ("num", it.size or k[1], 0, False, "disp"), ("num", 0, 0))
            area = ("load", "ref", typed.name, ())
            moves.append(self.move(("ref", (typed, (), None)), r, ln))
        return f"{c.fill(area)} {words}".strip(), moves

    def crt_status(self, c: Command) -> str:
        name = self.p.crt_status
        if not name:
            return ""
        it = self.resolve(name, [], self.line)
        if it.kind != ("num", 4, 0, False, "disp"):
            raise self.bad("SPECIAL-NAMES CRT")
        return f"; STATUS {c.fill(('load', 'ref', it.name, ()))}"

    def screen_answer(self, out: list[tuple], c: Command, text: str, moves: list[tuple]) -> None:
        """The command, then ON EXCEPTION if the field was left with a function key."""
        on, no = self.overflow("END-ACCEPT", ("EXCEPTION",))
        if any("SCREEN ACTIVE" not in str(s) and "'SCREEN " in str(s) for s in (on or []) + (no or [])):
            raise self.bad("screen statement in ON EXCEPTION")  # GnuCOBOL gives its position to the ACCEPT
        command = c.effect("SCREEN " + text + self.crt_status(c))
        if on or no:
            out.append(("effif", *command[1:], moves + (on or []), moves + (no or [])))
        else:
            out += [command, *moves]

    def screen_accept(self, out: list[tuple], ln: int) -> bool:
        """ACCEPT with a position or an attribute. False, and nothing read, for another ACCEPT."""
        save, c, x = self.i, Command(), Clauses()
        x.place = self.corner(c, ln)
        omitted = self.opt("OMITTED")
        r = None if omitted else self.ref()
        some = bool(x.place)
        if not (self.clauses(x, c, ln) or some):
            self.i = save
            return False
        self.uses_terminal(ln)
        area, moves = ("PAUSE", []) if r is None else self.typed(r, x, c, ln)
        self.screen_answer(out, c, f"{'' if omitted else 'ACCEPT '}{area} {x.words()}".strip(), moves)
        return True

    def plain_accept(self, r: tuple | None, effect: tuple, ln: int) -> list[tuple]:
        """ACCEPT without a clause: once a screen is shown, it asks at the first line. With a SCREEN SECTION, it opens the screen."""
        if self.screens:
            self.uses_terminal(ln)
        if not self.app.terminal:
            return [effect]
        c = Command()
        try:
            area, moves = ("PAUSE", []) if r is None else self.typed(r, Clauses(), c, ln)
            prompt = "SPACE" if self.screens else "_"
            text = "SCREEN PAUSE" if r is None else f"SCREEN ACCEPT {area} LINE 1 COL 1 PROMPT={prompt}"
            there = [c.effect(text + self.crt_status(c)), *moves]
        except Unsupported:
            there = [Command().effect("SCREEN UNKNOWN")]
        return there if self.screens else [self.on_screen(there, effect)]
