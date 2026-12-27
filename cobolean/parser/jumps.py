"""GO TO, EXIT and STOP."""

from __future__ import annotations

from collections.abc import Callable

from cobolean.parser.model import ENDS, FIG, VERBS
from cobolean.parser.state import ParserState
from cobolean.source import Unsupported


class JumpParser(ParserState):
    """GO TO, EXIT and STOP."""

    def s_go(self, out: list[tuple], ln: int) -> None:
        self.opt("TO")
        if self.at(".") and not self.ibm:
            return  # for ALTER; without it, it does nothing
        a = [self.para_ref()]
        while self.peek() is not None and self.token().kind == "word" and not (self.at("DEPENDING") or self.up() in VERBS or self.up() in ENDS):
            a.append(self.para_ref())
        if self.opt("DEPENDING"):
            self.opt("ON")
            x = self.operand()
            if x[0] == "num" or x[0] == "load" and self.by_name()[x[2]].kind[2]:
                raise Unsupported("GO TO DEPENDING ON a number with decimals", ln)
            wide = not self.ibm and x[0] == "load" and self.by_name()[x[2]].kind[1] > 9
            first = ("prim", "within", (x, ("num", 9, 0))) if wide else x  # GnuCOBOL drops the bits above 32: the program stops before
            r = []
            for k in range(len(a), 0, -1):
                r = [("if", ("cmp", "eq", first if k == 1 else x, ("num", k, 0)), [("gotoref", a[k - 1])], r)]
            out.extend(r)
            self.no_way_out = self.i
            return
        if len(a) != 1:
            raise Unsupported("syntax", ln)
        out.append(("gotoref", a[0]))

    def s_alter(self, out: list[tuple], ln: int) -> None:
        """A hidden field says which GO TO each paragraph holds: 0 for its own, or the number of a target of ALTER."""
        while self.peek() is not None and self.token().kind in ("word", "num") and self.up() not in VERBS and self.up() not in ENDS:
            source = self.para_ref()
            self.need("TO")
            if self.opt("PROCEED"):
                self.need("TO")
            target = self.para_ref()
            if source[1:3] not in self.altered:
                self.altered[source[1:3]] = source, self.hidden(f"GO TO of {source[1]}", ("num", 9, 0, True, "index"), ("num", 0, 0)), []
            _, item, targets = self.altered[source[1:3]]
            if target[1:3] not in [t[1:3] for t in targets]:
                targets.append(target)
            k = [t[1:3] for t in targets].index(target[1:3]) + 1
            out.append(("assign", "move", item.name, (), ("num", k, 0)))

    def switches(self, find: Callable) -> None:
        """Put the choices of ALTER in the paragraphs that it names."""
        done = set()
        for source, item, targets in self.altered.values():
            ln = source[3]
            i = find(source)[0]
            name, cob, body = self.p.paras[i]
            if i in done or [s[0] for s in body] not in ([], ["gotoref"]):
                raise Unsupported("statement ALTER", ln)
            done.add(i)
            for k, target in enumerate(targets, 1):
                body = [("if", ("cmp", "eq", ("load", "value", item.name, ()), ("num", k, 0)), [("gotoref", target)], body)]
            self.p.paras[i] = name, cob, body

    def s_exit(self, out: list, ln: int) -> None:
        u = self.up()
        if u == "PERFORM":
            self.next()
            out.append(("continue",) if self.opt("CYCLE") else ("break",))
        elif u == "PARAGRAPH":
            self.next()
            out.append(("return",))
        elif u == "SECTION":
            self.next()
            out.append(("exitsection", ln))
        elif u == "PROGRAM":
            self.next()
            if self.ibm and self.at("RETURNING", "GIVING"):
                raise Unsupported("EXIT PROGRAM RETURNING (IBM)", ln)
            self.returned(out, ln)
            if self.prefix:
                out.append(("goback",))
            elif self.p.using and all(t.text != "CHAINING" for t in self.t):
                out.append(("stop",))
            elif self.at("WHEN", "END-SEARCH") and not self.ibm:
                # GnuCOBOL forgets to leave the EVALUATE after an EXIT PROGRAM without effect
                raise self.bad("EXIT PROGRAM at the end of a WHEN")
        elif u in ("FUNCTION",):
            raise self.bad("EXIT FUNCTION")
        else:
            self.no_way_out = self.i

    def s_stop(self, out: list[tuple], ln: int) -> None:
        if self.peek().kind in ("num", "str") or self.up() in FIG:  # ty: ignore[missing-union-attribute]
            if self.ibm:
                raise self.bad("STOP literal")
            t = self.next()  # shown, then the program waits for a line
            answer = self.hidden("answer", ("text", 1), ("fill", " "))
            text = self.concat(t.text) if t.kind == "str" else ("str", FIG.get(t.text, t.raw or t.text))
            out.append(self.plain_display([self.raw(text, ln)], ("eff", "display", (text,))))
            out += self.plain_accept(None, ("eff", "accept", (("load", "ref", answer.name, ()),)), ln)
            return
        self.need("RUN")
        if self.at("ERROR", "NORMAL"):
            raise self.bad("STOP RUN ERROR")
        self.opt("RETURNING", "GIVING")
        if self.peek() is not None and self.token().kind == "num" or self.is_data() or self.at("+", "-"):
            out.append(("stoprun", self.code_value(ln)))
        else:
            out.append(("stoprun", None))

    def code_value(self, ln: int) -> tuple:
        e = self.operand()
        if e[0] == "num" and e[2] or e[0] not in ("num", "load"):
            raise Unsupported("STOP RUN code", ln)
        return e

    def returned(self, out: list, ln: int) -> None:
        """RETURNING after EXIT PROGRAM or GOBACK: a value for RETURN-CODE."""
        if self.at("RETURNING") and self.token(1).text == "ADDRESS" or not self.opt("RETURNING", "GIVING"):
            return
        out.append(("assign", "move", self.rc().name, (), self.code_value(ln)))

    def s_entry(self, _: list, ln: int) -> None:
        """A statement without effect for the program that comes to it. A CALL of this name is refused elsewhere."""
        if self.ibm:
            raise Unsupported("statement ENTRY", ln)
        if self.next().kind != "str":
            raise self.bad("syntax")
        if self.opt("USING"):
            self.arguments(ln)

    def s_goback(self, out: list, ln: int) -> None:
        self.returned(out, ln)
        out.append(("goback",) if self.prefix else ("stop",))
