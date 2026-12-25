"""DISPLAY, ACCEPT and system statements."""

from __future__ import annotations

from collections.abc import Callable

from cobolean.embedded import Command
from cobolean.parser.model import ENDS, VERBS, Item
from cobolean.parser.state import ParserState
from cobolean.source import Unsupported


class ConsoleParser(ParserState):
    """DISPLAY, ACCEPT and system statements."""

    # display / accept -------------------------------------------------------------------------------
    def shown(self, v: tuple, ln: int) -> tuple:
        if v[0] == "num":
            return ("str", v[3])
        if v[0] == "fill":
            return ("str", v[1])
        if v[0] == "ref":
            return self.load(v[1], "show" if self.is_num(v[1]) else "text")
        if v[0] == "expr":
            if v[1][0] == "num" and v[1][2] == 0 and not self.ibm:
                return ("str", str(v[1][1]))
            raise Unsupported("DISPLAY of a numeric function", ln)
        return self.as_text(v, ln)

    def s_initialise(self, out: list[tuple], ln: int) -> None:
        self.s_initialize(out, ln)

    def s_ready(self, out: list[tuple], ln: int) -> None:
        self.need("TRACE")  # without effect unless compiled with -ftrace

    s_reset = s_ready

    def s_cancel(self, out: list[tuple], ln: int) -> None:
        n = 0
        while self.peek() is not None and self.token().kind == "str":
            out.append(("cancelref", self.next().text, ln))
            n += 1
        if not n or self.is_data():
            raise Unsupported("CANCEL variable", ln)

    def trimmed_number(self) -> tuple | None:
        """FUNCTION TRIM of a number: GnuCOBOL still shows it as the number."""
        save = self.i
        if self.at("FUNCTION") and self.up(1) == "TRIM" and self.up(2) == "(" and not self.ibm:
            self.i += 3
            if self.is_data():
                v = self.value()
                self.opt("LEADING", "TRAILING")
                if v[0] == "ref" and self.is_num(v[1]) and self.opt(")") and not self.at("("):
                    return v
        self.i = save
        return None

    def s_display(self, out: list[tuple], ln: int) -> None:
        if self.display_screen(out, ln) or self.screen_display(out, ln):
            return
        args, number, nl, err, raws = [], [], True, False, []
        while (t := self.peek()) is not None and t.kind != "dot":
            if t.kind == "word":
                if t.text == "UPON":
                    self.next()
                    d = self.next().text
                    d = self.mnem.get(d, d)
                    if d in ("SYSERR", "STDERR", "STANDARD-ERROR"):
                        err = True
                        continue
                    if d in ("SYSERR", "STDERR", "ERROR", "SYSOUT-ERR"):
                        raise Unsupported("DISPLAY UPON SYSERR", ln)
                    if d == "ARGUMENT-NUMBER" and len(args) == 1:
                        self.opt("END-DISPLAY")
                        out.append(("eff", "argument_position", (number[0],)))
                        return
                    if d not in ("CONSOLE", "SYSOUT", "STDOUT", "TERMINAL") and (d != "PRINTER" or self.ibm):
                        raise Unsupported("DISPLAY UPON " + d, ln)
                    continue
                if t.text in ("WITH", "NO") and (self.up(1) == "NO" or t.text == "NO"):
                    self.opt("WITH")
                    self.next()
                    self.opt("ADVANCING")
                    nl = False
                    continue
                if self.is_clause():
                    raise Unsupported("DISPLAY AT (screen)", ln)
                if t.text in VERBS or t.text in ENDS:
                    break
            if not nl:
                if err or self.ibm:
                    raise Unsupported("DISPLAY of something after NO ADVANCING", ln)
                out.append(self.plain_display(raws, ("eff", "display_no_advancing", tuple(args))))  # GnuCOBOL: another DISPLAY starts here
                args, number, nl, raws = [], [], True, []
            if self.ibm and self.at("LENGTH") and self.up(1) == "OF" and "LENGTH" not in self.p.by:
                v = ("str", str(self.operand()[1]).rjust(9, "0"))  # a special register, PIC 9(9)
            else:
                v = self.trimmed_number() or self.value()
            number.append(self.as_num(v, ln) if self.numeric_value(v) else None)
            args.append(self.shown(v, ln))
            raws.append(self.raw(v, ln) if self.app.terminal else None)
        # these clauses belong to DISPLAY, even inside a CALL ... ON EXCEPTION; no display fails here
        _, after = self.overflow("END-DISPLAY", ("EXCEPTION",))
        if not args:
            raise Unsupported("syntax", ln)
        if err and not nl:
            raise Unsupported("DISPLAY UPON SYSERR NO ADVANCING", ln)
        out.append(self.plain_display(raws, ("eff", "display_error" if err else "display" if nl else "display_no_advancing", tuple(args))))
        out += after or []

    def loc(self, r: tuple, whole: bool = False) -> tuple:
        if r[2] is not None:
            raise self.bad("refmod as receiving field")
        if r[0].mask and not whole:
            raise Unsupported("statement into an alphanumeric-edited field", self.line)
        return ("load", "ref", r[0].name, tuple(r[1]))

    def s_accept(self, out: list, ln: int) -> None:
        if self.accept_screen(out, ln) or self.screen_accept(out, ln):
            return
        if self.at("OMITTED"):
            self.next()
            self.no_exception(ln)
            self.opt("END-ACCEPT")
            out += self.plain_accept(None, ("eff", "accept_omitted", ()), ln)
            return
        r = self.ref()
        if self.opt("FROM"):
            u = self.next().text
            u = self.mnem.get(u, u)
            if u == "ARGUMENT-VALUE":
                self.no_exception(ln)
                out.append(("eff", "accept_argument", (self.loc(r),)))
                self.opt("END-ACCEPT")
                return
            if u in ("COMMAND-LINE", "ENVIRONMENT", "ARGUMENT-NUMBER"):
                if u == "ENVIRONMENT":
                    v = self.value()
                    e = ("text", ("prim", "environment", (self.as_text(v, ln),)))
                elif u == "COMMAND-LINE":
                    e = ("text", ("prim", "command_line", ()))
                else:
                    e = ("expr", ("prim", "argument_count", ()))
                if r[2] is not None or r[0].kind[0] == "edited" or u == "ARGUMENT-NUMBER" and r[0].kind[0] != "num":
                    raise Unsupported("ACCEPT FROM " + u + " target", ln)
                self.no_exception(ln)
                out.append(self.move(e, r, ln))
                self.opt("END-ACCEPT")
                return
            if u == "ESCAPE" and not self.ibm:
                out += self.escape_key(r, ln)
                self.opt("END-ACCEPT")
                return
            if u == "DATE":
                u = "DATE8" if self.opt("YYYYMMDD") else "DATE6"
            elif u == "DAY":
                u = "DAY7" if self.opt("YYYYDDD") else "DAY5"
            elif u not in ("TIME", "DAY-OF-WEEK"):
                if u in ("CONSOLE", "SYSIN", "STDIN", "SYSIPT"):
                    u = ""
                else:
                    raise Unsupported(
                        "ACCEPT FROM " + (u if u in ("COMMAND-LINE", "ENVIRONMENT", "ARGUMENT-VALUE", "ESCAPE", "ENVIRONMENT-VALUE") else "…"), ln
                    )
            if u:
                e = ("prim", "clock", (("str", u),))
                k = r[0].kind[0]
                if r[2] is not None:
                    raise self.bad("refmod as receiving field")
                if k in ("num", "edited"):
                    e = ("prim", "text_to_num", (e, ("num", 38, 0), ("num", 0, 0)))
                out.append(self.move(("text", e), r, ln) if r[0].mask else ("assign", "raw" if k == "group" else "move", r[0].name, tuple(r[1]), e))
                self.opt("END-ACCEPT")
                return
        self.no_exception(ln)
        self.opt("END-ACCEPT")
        out += self.plain_accept(r, ("eff", "accept", (self.loc(r),)), ln)

    def no_exception(self, ln: int) -> None:
        if self.at("ON", "EXCEPTION") or self.at("NOT") and self.up(1) in ("ON", "EXCEPTION"):
            raise Unsupported("ACCEPT ON EXCEPTION", ln)

    def aside(self, at: int, read: Callable) -> tuple:
        """Read again the operand of a clause of the SCREEN SECTION, now that all the data is known."""
        here, self.i = self.i, at
        try:
            return read()
        finally:
            self.i = here

    def escape_key(self, r: tuple, ln: int) -> list[tuple]:
        """ACCEPT ... FROM ESCAPE KEY: the number of the key that ended the last ACCEPT."""
        self.opt("KEY")
        self.uses_terminal(ln)
        if r[2] is not None or r[0].kind[0] != "num" or r[0].kind[2:] != (0, False, "disp"):
            raise Unsupported("ACCEPT FROM ESCAPE KEY target", ln)
        key: Item = self.hidden("escape key", ("num", 4, 0, False, "disp"), ("num", 0, 0))
        c = Command()
        return [c.effect(f"SCREEN KEY {c.fill(('load', 'ref', key.name, ()))}"), self.move(("ref", (key, (), None)), r, ln)]
