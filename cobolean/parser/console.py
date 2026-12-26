"""DISPLAY, ACCEPT and system statements."""

from __future__ import annotations

from collections.abc import Callable

from cobolean.embedded import Command
from cobolean.parser.model import ENDS, VERBS, Item
from cobolean.parser.state import ParserState
from cobolean.parser.trees import marked, subterms
from cobolean.source import Unsupported


def environment(name: tuple) -> tuple:
    """The value of an environment variable; one space if it does not exist."""
    return ("text", ("prim", "environment", (name,)))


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
        return self.as_text(v, ln)

    def shown_result(self, out: list, e: tuple, ln: int, signed: bool = False) -> tuple:
        """DISPLAY of a numeric function. GnuCOBOL shows a whole result as a field of nine digits, if they are enough, with a
        sign below zero, or always if `signed`; and FUNCTION ABS of a field like that field."""
        if self.ibm:
            raise Unsupported("DISPLAY of a numeric function", ln)
        if e[0] == "num" and e[2] == 0:
            return ("str", str(e[1]))
        if e[:2] == ("prim", "fabs") and e[2][0][:2] == ("load", "value"):
            copy = self.hidden("shown", self.by_name()[e[2][0][2]].kind)
            out.append(("assign", "move", copy.name, (), e))
            return ("load", "show", copy.name, ())
        name = e[1] if e[0] == "prim" else e[0]
        digits = {"date_of_integer": 8, "integer_of_date": 0, "integer_of_day": 0, "floor": 0, "intpart": 0, "ord_": 0}.get(name)
        if digits is None and not (name in ("fmod", "frem", "add") and self.whole_number(e)):
            raise Unsupported("DISPLAY of a numeric function", ln)
        kind = ("num", digits, 0, False, "disp") if digits else ("num", 9, 0, True, "sepL")
        copy = self.hidden("shown", kind)
        out.append(("assign", "move", copy.name, (), ("prim", "within", (e, ("num", kind[1], 0)))))
        if digits:
            return ("load", "text", copy.name, ())
        if signed:
            return ("load", "text", copy.name, ())
        text, whole = self.hidden("shown", ("text", 10)), ("load", "text", copy.name, ())
        unsigned = ("prim", "part", (whole, ("num", 2, 0), ("num", 9, 0)))
        below = ("cmp", "lt", ("load", "value", copy.name, ()), ("num", 0, 0))
        out.append(("if", below, [("assign", "raw", text.name, (), whole)], [("assign", "raw", text.name, (), unsigned)]))
        return ("prim", "trim_right", (("load", "text", text.name, ()),))

    def whole_number(self, e: tuple) -> bool:
        """No operand has decimals."""
        for x in subterms(e):
            if x[0] == "num" and x[2] or x[0] in ("div", "pow") or x[0] == "load" and self.by_name()[x[2]].kind[2]:
                return False
        return True

    def s_initialise(self, out: list[tuple], ln: int) -> None:
        self.s_initialize(out, ln)

    def s_ready(self, out: list[tuple], ln: int) -> None:
        self.need("TRACE")  # without effect unless compiled with -ftrace

    s_reset = s_ready

    def s_cancel(self, out: list[tuple], ln: int) -> None:
        n = 0
        while self.peek() is not None and (self.token().kind == "str" or self.is_data()):
            if self.token().kind == "str":
                out.append(("cancelref", self.next().text, ln))
            else:
                out.append(("cancelheld", self.simple_name(ln), ln))
            n += 1
        if not n:
            raise Unsupported("CANCEL variable", ln)

    def simple_name(self, ln: int) -> tuple:
        """The whole text field that holds the name of a program."""
        r = self.ref()
        if self.ibm or r[1] or r[2] or r[0].kind[0] != "text" or r[0].mask:
            raise Unsupported("CANCEL variable", ln)
        return self.load(r, "text")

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
                    if len(args) == 1 and self.asked_from_system(out, d, args[0], number[0], ln):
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
            length = self.at("LENGTH") and self.up(1) == "OF" and "LENGTH" not in self.p.by
            if self.ibm and length:
                v = ("str", str(self.operand()[1]).rjust(9, "0"))  # a special register, PIC 9(9)
            else:
                v = self.digits_only(out, self.trimmed_number()) or self.value()
            number.append(self.as_num(v, ln) if self.numeric_value(v) else None)
            args.append(self.shown_result(out, v[1], ln, length) if v[0] == "expr" else self.shown(v, ln))
            raws.append(self.raw(v, ln) if self.app.terminal else None)
        # these clauses belong to DISPLAY, even inside a CALL ... ON EXCEPTION; no display fails here
        _, after = self.overflow("END-DISPLAY", ("EXCEPTION",))
        if not args:
            raise Unsupported("syntax", ln)
        if err and not nl:
            raise Unsupported("DISPLAY UPON SYSERR NO ADVANCING", ln)
        out += [self.plain_display(raws, ("eff", "display_error" if err else "display" if nl else "display_no_advancing", tuple(args))), *(after or [])]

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
                out.append(self.or_exception(("eff", "accept_argument", (self.loc(r),)), [], ln))
                return
            if u in ("COMMAND-LINE", "ENVIRONMENT", "ARGUMENT-NUMBER"):
                if u == "ENVIRONMENT":
                    out += self.accept_environment((self.as_text(self.value(), ln),), r, ln)
                    return
                if u == "COMMAND-LINE":
                    e = ("text", ("prim", "command_line", ()))
                else:
                    e = ("expr", ("prim", "argument_count", ()))
                if u == "ARGUMENT-NUMBER" and r[0].kind[0] != "num":
                    raise Unsupported("ACCEPT FROM " + u + " target", ln)
                self.accepted(out, e, r, "ACCEPT FROM " + u, ln)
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
                    raise self.unknown_source(u, ln)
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
        accept = ("eff", "accept", (self.loc(r),))
        if self.app.terminal or self.screens:
            self.no_exception(ln)
        whole = self.or_exception(accept, [], ln)
        out += self.plain_accept(r, accept, ln) if whole == accept else [whole]

    def unknown_source(self, u: str, ln: int) -> Unsupported:
        """ACCEPT ... FROM something that is not translated."""
        if u == "ENVIRONMENT-VALUE" and not self.ibm:
            return Unsupported("name of an environment variable", ln)
        return Unsupported("ACCEPT FROM " + (u if u in ("COMMAND-LINE", "ENVIRONMENT", "ARGUMENT-VALUE", "ESCAPE", "ENVIRONMENT-VALUE") else "…"), ln)

    def accept_environment(self, name: tuple, r: tuple, ln: int) -> list[tuple]:
        """ACCEPT ... FROM ENVIRONMENT. Without this variable, the field receives spaces before ON EXCEPTION."""
        if r[2] is not None or r[0].kind[0] == "edited":
            raise Unsupported("ACCEPT FROM ENVIRONMENT target", ln)
        move = self.move(environment(name[0]), r, ln)
        whole = self.or_exception(("eff", "has_environment", name), [move], ln)
        return [move] if whole[0] == "eff" else [whole]

    def or_exception(self, effect: tuple, first: list[tuple], ln: int) -> tuple:
        """The end of ACCEPT: the effect, then the statements of ON EXCEPTION if it is false. `first` comes before both."""
        on, no = self.overflow("END-ACCEPT", ("EXCEPTION",))
        if on is None and no is None:
            return effect
        if self.ibm:
            raise Unsupported("ACCEPT ON EXCEPTION", ln)
        return ("effif", *effect[1:], first + (no or []), first + (on or []))

    def accepted(self, out: list[tuple], e: tuple, r: tuple, what: str, ln: int) -> None:
        """The end of an ACCEPT that is a MOVE of a text or of a number."""
        if r[2] is not None or r[0].kind[0] == "edited":
            raise Unsupported(what + " target", ln)
        self.no_exception(ln)
        out.append(self.move(e, r, ln))
        self.opt("END-ACCEPT")

    def asked_from_system(self, out: list[tuple], device: str, text: tuple, number: tuple | None, ln: int) -> bool:
        """DISPLAY UPON ARGUMENT-NUMBER or ENVIRONMENT-NAME shows nothing: it says what the next ACCEPT reads."""
        if device == "ARGUMENT-NUMBER":
            self.opt("END-DISPLAY")
            out.append(("eff", "argument_position", (number,)))
        elif device == "ENVIRONMENT-NAME" and number is None and not self.ibm:
            self.named_variable(out, text, ln)
        else:
            return False
        return True

    def named_variable(self, out: list[tuple], name: tuple, ln: int) -> None:
        """DISPLAY name UPON ENVIRONMENT-NAME, then ACCEPT x FROM ENVIRONMENT-VALUE. GnuCOBOL keeps the name for the statements
        that follow and for the other programs, so it is refused when these two do not follow each other. A period may be
        between them if DISPLAY begins its sentence: it then ends no IF."""
        self.opt("END-DISPLAY")
        start = next(i for i in range(self.i - 1, 0, -1) if self.t[i].text == "DISPLAY")
        if self.at(".") and self.t[start - 1].kind == "dot" and self.up(1) == "ACCEPT":
            self.next()
        accept = self.t[self.i]
        if not self.opt("ACCEPT"):
            raise Unsupported("name of an environment variable", ln)
        r = self.ref()
        if not self.opt("FROM") or self.mnem.get(self.up(), self.up()) != "ENVIRONMENT-VALUE":
            raise Unsupported("name of an environment variable", ln)
        self.next()
        out += [marked(s, accept) for s in self.accept_environment((name,), r, ln)]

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
