"""PERFORM: a paragraph, or the statements up to END-PERFORM, once or in a loop."""

from __future__ import annotations

from dataclasses import dataclass, field

from cobolean.parser.model import NATIVE, VERBS
from cobolean.parser.raw_numbers import short
from cobolean.parser.state import ParserState
from cobolean.parser.trees import before_break, before_continue, direct, uses
from cobolean.source import Unsupported

LOOP_WORDS = ("UNTIL", "VARYING", "WITH", "TEST", "FOREVER", "END-PERFORM")


def passes_64_bits(kind: tuple) -> bool:
    """Whether a number may be larger than what GnuCOBOL counts with in PERFORM n TIMES: 64 bits, with a sign."""
    if kind[0] != "num":
        return False
    return kind[1] > 18 or kind[1] > 9 and not kind[3] and kind[4] in ("comp", *NATIVE)


@dataclass
class Counter:
    """One VARYING or AFTER phrase."""

    ref: tuple
    start: tuple
    step: tuple
    until: tuple
    #: the statement that moves the counter, and the one that gives its first value
    advance: tuple = field(default=())
    init: tuple = field(default=())


def leave_if(condition: tuple) -> tuple:
    return ("if", condition, [("break",)], [])


class LoopParser(ParserState):
    """PERFORM in all its forms."""

    def para_ref(self) -> tuple:
        t = self.next()
        if t.kind not in ("word", "num") and (t.kind != "str" or self.ibm):
            raise Unsupported("syntax", t.line, "paragraph name expected")
        sec = None
        if self.at("OF", "IN"):
            self.next()
            sec = self.next().text
        return ("para", t.text.upper(), sec, t.line)

    def s_perform(self, out: list[tuple], ln: int) -> None:
        body = None
        if not self.performs_statements():
            if self.inline_times(out):
                return
            body = self.performed_paragraphs()
        if self.opt("FOREVER"):
            out.append(("while", False, None, self.loop_body(body)))
            return
        after = self.tested_after()
        if self.opt("UNTIL"):
            c = None if self.opt("EXIT") else self.full_cond()
            out.append(self.loop(after, c, self.loop_body(body)))
        elif self.opt("VARYING"):
            self.varying(out, body, after, ln)
        elif body is not None:
            if not self.paragraph_times(out, body):
                out.extend(body)
        else:
            body = self.loop_body(None)
            if direct(body, "break") or direct(body, "continue"):
                raise Unsupported("EXIT PERFORM in a plain PERFORM", ln)
            out.extend(body)

    def performs_statements(self) -> bool:
        """The word after PERFORM starts a statement or a loop phrase."""
        t = self.token()
        return t.kind == "word" and (t.text in VERBS or t.text in LOOP_WORDS)

    def performed_paragraphs(self) -> list[tuple]:
        first = self.para_ref()
        last = self.para_ref() if self.opt("THRU", "THROUGH") else first
        return [("performref", first, last)]

    def loop_body(self, paragraphs: list[tuple] | None) -> list[tuple]:
        """The paragraphs already named, or the statements up to END-PERFORM."""
        if paragraphs is not None:
            return paragraphs
        body = self.stmts(set())
        self.need("END-PERFORM")
        return body

    def tested_after(self) -> bool:
        if not self.at("WITH", "TEST"):
            return False
        self.opt("WITH")
        self.need("TEST")
        return self.need("BEFORE", "AFTER").text == "AFTER"

    def loop(self, after: bool, c: tuple | None, body: list[tuple]) -> tuple:
        if not after or c is None:
            return ("while", False, c, body)
        return ("while", False, None, before_continue(body, [leave_if(c)]) + [leave_if(c)])

    # n TIMES -----------------------------------------------------------------------------------------
    def inline_times(self, out: list[tuple]) -> bool:
        """PERFORM n TIMES ... END-PERFORM. The same word may be the name of a paragraph: then nothing is read."""
        t = self.token()
        if t.kind != "num" and t.text not in self.p.by and t.text not in ("FUNCTION", "LENGTH"):
            return False
        save = self.i
        try:
            n = self.operand()
            if self.at("TIMES") and t.text == "LENGTH" and not self.ibm and self.length_of_a_table(save):
                raise self.bad("TIMES with LENGTH OF a table")  # GnuCOBOL counts all its elements here, and only here
            if self.opt("TIMES"):
                self.times(out, n, self.loop_body(None))
                return True
        except Unsupported as e:
            if e.tag not in ("syntax", "table without subscript"):
                raise
        self.i = save
        return False

    def length_of_a_table(self, start: int) -> bool:
        """Whether LENGTH OF, that starts there and ends before the next token, names a field with an OCCURS of its own."""
        return any(x.occurs for t in self.t[start : self.i] for x in self.p.by.get(t.text, ()))

    def paragraph_times(self, out: list[tuple], body: list[tuple]) -> bool:
        """PERFORM paragraph n TIMES."""
        save = self.i
        if self.peek() is not None and (self.token().kind == "num" or self.is_data()):
            n = self.operand()
            if self.opt("TIMES"):
                self.times(out, n, body)
                return True
            self.i = save
        return False

    def times(self, out: list[tuple], n: tuple, body: list[tuple]) -> None:
        if n[0] == "num":
            if n[2]:
                raise self.bad("TIMES decimal")
            if n[1] >= 2**63:
                raise self.bad("TIMES over 64 bits")
        elif n[0] == "load":
            it = [x for x in self.p.all + self.p.items if x.name == n[2]][0]
            if it.kind[2]:
                raise self.bad("TIMES decimal")
            if passes_64_bits(it.kind):
                n = ("prim", "within", (n, ("num", 18, 0)))  # GnuCOBOL drops the bits above 64: the program stops before
        else:
            raise self.bad("TIMES expression")
        out.append(("times", n, body))

    # VARYING -----------------------------------------------------------------------------------------
    def varying(self, out: list[tuple], body: list[tuple] | None, after: bool, ln: int) -> None:
        counters = [self.counter(ln)]
        while self.opt("AFTER"):
            counters.append(self.counter(ln))
        left = None
        if body is None:
            body = self.loop_body(None)
            if len(counters) > 1 and direct(body, "break"):
                left, body = self.leaves_all(out, body)
        if self.ibm and any(uses(c.start, other.ref[0].name) for c in counters[2:] for other in counters):
            raise Unsupported("VARYING with a third counter that starts from another (IBM)", ln)
        for c in reversed(counters):
            self.moves_of(c)
        out.extend(self.tested_last(counters, body, left) if after else self.nested(counters, body, left))

    def counter(self, ln: int) -> Counter:
        ref = self.ref()
        if not self.is_num(ref):
            raise Unsupported("VARYING text", ln)
        self.need("FROM")
        start = self.expr()
        step = self.expr() if self.opt("BY") else ("num", 1, 0)
        self.need("UNTIL")
        return Counter(ref, start, step, self.full_cond())

    def leaves_all(self, out: list[tuple], body: list[tuple]) -> tuple[str, list[tuple]]:
        """EXIT PERFORM leaves all the loops: a field says so to the outer ones."""
        left = self.hidden("exit-perform", ("num", 1, 0, False, "disp"), ("num", 0, 0)).name
        out.append(("assign", "move", left, (), ("num", 0, 0)))
        return left, before_break(body, [("assign", "move", left, (), ("num", 1, 0))])

    def moves_of(self, c: Counter) -> None:
        item, subscripts = c.ref[0], tuple(c.ref[1])
        # GnuCOBOL lets a COMP counter grow past its picture here: out of the model
        store = "check" if item.kind[4] == "comp" else "move"  # not "zcomp": TRUNC(STD)
        c.advance = ("assign", store, item.name, subscripts, self.step(c))
        c.init = ("assign", "move", item.name, subscripts, c.start)

    def step(self, c: Counter) -> tuple:
        e = self.kept(self.moved("add", self.load(c.ref), c.step, ("comp", *NATIVE)), c.step)
        return e if self.ibm else short(e, c.step, self.by_name())

    def tested_last(self, counters: list[Counter], body: list[tuple], left: str | None) -> list[tuple]:
        """WITH TEST AFTER: the body, then the condition, then the step. One loop per counter."""
        for k, c in reversed([*enumerate(counters)]):
            end = [leave_if(c.until), c.advance]
            body = [c.init, ("while", False, None, before_continue(body, end) + end)]
            if left and k:
                body.append(leave_if(("cmp", "eq", ("load", "value", left, ()), ("num", 1, 0))))
        return body

    def nested(self, counters: list[Counter], body: list[tuple], left: str | None) -> list[tuple]:
        """One loop per counter. IBM gives all the first values at the start; GnuCOBOL gives each one before its loop."""
        inits = [c.init for c in counters]
        cur = before_continue(body, [counters[-1].advance])
        for k in range(len(counters) - 1, -1, -1):
            # the counter inside starts again as soon as this one has moved, even if this loop then ends
            inside = inits[k + 1 : k + 2]
            loop = ("while", False, counters[k].until, cur + [counters[k].advance] + inside)
            cur = [loop] if self.ibm else inside + [loop]
            if left and k:
                cur.append(leave_if(("cmp", "eq", ("load", "value", left, ()), ("num", 1, 0))))
        return (inits if self.ibm else inits[:1]) + cur
