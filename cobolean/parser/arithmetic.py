"""Arithmetic statements."""

from __future__ import annotations

import re
from collections.abc import Callable

from cobolean.parser.model import ENDS, VERBS, counted_digits
from cobolean.parser.short_additions import ShortAdditionParser
from cobolean.parser.trees import ROUNDINGS, has_load, may_fail, uses
from cobolean.source import Unsupported


class ArithmeticParser(ShortAdditionParser):
    """ADD, SUBTRACT, MULTIPLY, DIVIDE and COMPUTE."""

    # arithmetic -----------------------------------------------------------------------------------
    def numtarget(self) -> tuple:
        ln = self.line
        r = self.ref()
        if r[2] is not None or r[0].kind[0] not in ("num", "edited"):
            raise Unsupported("arithmetic into text", ln)
        return r

    def targets(self) -> list:
        ts = []
        while self.is_data():
            r = self.numtarget()
            rnd = False
            if self.opt("ROUNDED"):
                rnd = True
                if self.opt("MODE"):
                    self.opt("IS")
                    if self.ibm or not self.at(*ROUNDINGS):
                        raise self.bad("ROUNDED MODE")
                    rnd = ROUNDINGS[self.next().text]
                    if rnd is False and r[0].kind[-1] == "comp5" and not r[0].kind[3]:
                        raise self.bad("ROUNDED MODE IS TRUNCATION on an unsigned COMP-5 field")  # below zero, not as without it
            ts.append((r, rnd))
        if not ts:
            self.ref()
        return ts

    def size_error(self, end: str) -> tuple | None:
        """[ON SIZE ERROR ...] [NOT ON SIZE ERROR ...] [END-x] -> (on, not) or None."""
        on = no = None
        while True:
            save = self.i
            neg = self.opt("NOT")
            self.opt("ON")
            if self.at("SIZE") and self.up(1) == "ERROR" and (no if neg else on) is None:  # a second one belongs to the statement around
                self.i += 2
                b = self.stmts(set())
                if neg:
                    no = b
                else:
                    on = b
                continue
            self.i = save
            break
        self.opt(end)
        return None if on is None and no is None else (on or [], no or [])

    def store(self, out: list[tuple], ts: list[tuple], mk: Callable, se: tuple | None, ln: int, several: bool = False) -> None:
        """`mk(old value)` gives the expression for each target."""
        if not self.ibm and se is not None and not se[0] and any(it.kind[-1] == "comp5" for (it, _, _), _ in ts):
            raise Unsupported("NOT ON SIZE ERROR alone on COMP-5", ln)
        if se is not None and len(ts) > 1 and not several:
            if self.ibm:
                raise Unsupported("SIZE ERROR with several targets", ln)
            # each target is computed; the phrases run once, after the last one
            flag = self.hidden("SIZE-ERROR", ("num", 9, 0, True, "index"), ("num", 0, 0)).name
            out.append(("assign", "move", flag, (), ("num", 0, 0)))
            self.store(out, ts, mk, ([("assign", "move", flag, (), ("num", 1, 0))], []), ln, several=True)
            out.append(("if", ("cmp", "ne", ("load", "value", flag, ()), ("num", 0, 0)), *se))
            return
        scales = [(it.kind[2] if it.kind[0] == "num" else it.kind[4]) + bool(rnd) for (it, _, _), rnd in ts]
        for k, ((it, subs, _), rnd) in enumerate(ts):
            e = mk(("load", "value", it.name, tuple(subs)) if it.kind[0] == "num" else None)
            given = mk(("num", 0, 0)) if it.kind[0] == "num" else e  # what does not come from the target itself
            for before, _ in ts[:k]:
                self.unread(before, it, (given, *subs), e, ln)
            if it.kind[0] == "edited" and se is not None:
                raise Unsupported("SIZE ERROR on edited", ln)
            signs = it.kind[0] == "edited" and not self.ibm and re.search("[-+$]", it.kind[1])
            if signs:
                digits, decimals = counted_digits(it.kind[1].translate({44: 46, 46: 44}) if it.kind[6] else it.kind[1])
            if isinstance(rnd, str):
                kept = it.kind[2] if it.kind[0] == "num" else decimals if signs else it.kind[4]
                e = ("prim", "round_to", (e, ("num", kept, 0), ("str", rnd)))
                rnd = False
            mode = ("check" if se is not None else "move") if not rnd else ("checkround" if se is not None else "round")
            if signs:
                e = ("prim", "as_picture_rounded" if rnd else "as_picture", (e, ("num", digits, 0), ("num", decimals, 0)))
                mode = "move"
            if self.ibm:
                if self.ibm.spelling_matters(e, scales, self.by_name(), ln):
                    self.p.rules.add(("literal", ln))
                e = self.ibm.arithmetic(e, scales, self.by_name(), ln)
            # without ON SIZE ERROR, IBM documents no result for a division by zero
            if se is None and (self.ibm or not may_fail(e)):
                out.append(("assign", mode, it.name, tuple(subs), e))
            else:
                out.append(("try", mode, it.name, tuple(subs), e, *(se or ([], []))))

    def random(self, ln: int) -> tuple:
        """The next number of the C library of Linux, drawn just before the statement (only COMPUTE and a MOVE to one field)."""
        if self.ibm or self.draws is None:
            raise Unsupported("FUNCTION RANDOM", ln)
        seed = ("none",)
        if self.opt("("):
            if not self.at(")"):
                seed = self.expr()
            self.need(")")
        it = self.hidden("random", ("num", 10, 0, False, "disp"), ("num", 0, 0))
        self.draws.append(("eff", "draw", (("load", "ref", it.name, ()), seed)))
        return ("prim", "drawn", (("load", "value", it.name, ()),))

    def s_compute(self, out: list[tuple], ln: int) -> None:
        ts = self.targets()
        self.need("=", "EQUAL")
        self.draws, self.computing = [], True
        try:
            e = self.expr()
        finally:
            self.computing = False
        out += self.draws
        self.draws = None
        se = self.size_error("END-COMPUTE")
        self.store(out, ts, lambda old: e, se, ln)

    def ops(self, *stop: str) -> list:
        r = []
        while not self.at(*stop):
            p = self.peek()
            if p is None or p.kind == "dot" or p.text in VERBS:
                raise self.bad("syntax")
            r.append(self.operand())
        return r

    def sum(self, xs: list[tuple]) -> tuple:
        e = xs[0]
        for x in xs[1:]:
            e = ("add", e, x) if has_load(e) or has_load(x) else self.fold("add", e, x)
        return e

    def move_all(self, out: list[tuple], ts: list[tuple], op: str, by: tuple, se: tuple | None, ln: int) -> None:
        """ADD ... TO and SUBTRACT ... FROM."""
        exact = {(r[0].name, tuple(r[1])) for r, rnd in ts if rnd or se is not None}  # not the short way of `moved`
        self.store(out, ts, lambda old: (op, self.old(old), by) if old is None or old[2:] in exact else self.kept(self.moved(op, old, by), by), se, ln)

    def s_add(self, out: list[tuple], ln: int) -> None:
        if self.at("CORRESPONDING", "CORR"):
            raise self.bad("ADD CORRESPONDING")
        xs = self.ops("TO", "GIVING")
        if self.opt("TO"):
            save = self.i
            if self.token().kind == "num" or self.giving_ahead():
                ys = self.ops("GIVING")
                self.need("GIVING")
                ts = self.targets()
                e = self.sum(xs + ys)
                self.store(out, ts, lambda old: e, self.size_error("END-ADD"), ln)
                return
            self.i = save
            ts = self.targets()
            s = self.sum(xs)
            self.move_all(out, ts, "add", s, self.size_error("END-ADD"), ln)
            return
        self.next()
        ts = self.targets()
        e = self.sum(xs)
        self.store(out, ts, lambda old: e, self.size_error("END-ADD"), ln)

    def old(self, o: tuple) -> tuple:
        if o is None:
            raise self.bad("arithmetic on edited")
        return o

    def giving_ahead(self) -> bool:
        k = 0
        while (t := self.peek(k)) is not None and t.kind != "dot":
            if t.kind == "word" and t.text == "GIVING":
                return True
            if t.kind == "word" and (t.text in VERBS or t.text in ENDS):
                return False
            k += 1
        return False

    def s_subtract(self, out: list[tuple], ln: int) -> None:
        xs = self.ops("FROM")
        self.next()
        s = self.sum(xs)
        if self.giving_ahead():
            y = self.operand()
            self.need("GIVING")
            ts = self.targets()
            self.store(out, ts, lambda old: ("sub", y, s), self.size_error("END-SUBTRACT"), ln)
        else:
            ts = self.targets()
            self.move_all(out, ts, "sub", s, self.size_error("END-SUBTRACT"), ln)

    def s_multiply(self, out: list[tuple], ln: int) -> None:
        x = self.operand()
        self.need("BY")
        if self.giving_ahead():
            y = self.operand()
            self.need("GIVING")
            ts = self.targets()
            e = self.fold("mul", x, y)
            self.store(out, ts, lambda old: e, self.size_error("END-MULTIPLY"), ln)
        else:
            ts = self.targets()
            self.store(out, ts, lambda old: ("mul", self.old(old), x), self.size_error("END-MULTIPLY"), ln)

    def s_divide(self, out: list[tuple], ln: int) -> None:
        x = self.operand()
        k = self.need("INTO", "BY").text
        if self.giving_ahead():
            y = self.operand()
            a, b = (y, x) if k == "INTO" else (x, y)
            self.need("GIVING")
            ts = self.targets()
            if self.opt("REMAINDER"):
                r = self.numtarget()
                if len(ts) != 1 or ts[0][1] or ts[0][0][0].kind[0] != "num":
                    raise Unsupported("REMAINDER form", ln)
                (qi, qs, _), _ = ts[0]
                se = self.size_error("END-DIVIDE")
                if se is not None and (self.ibm or r[0].kind[0] != "num" or not se[0] and "comp5" in (qi.kind[-1], r[0].kind[-1])):
                    raise Unsupported("REMAINDER with SIZE ERROR", ln)
                e = self.fold("div", a, b)
                if uses(a, qi.name) or uses(b, qi.name):  # the remainder uses the old value
                    old = self.hidden("dividend", qi.kind)
                    out.append(("assign", "move", old.name, (), self.load((qi, qs, None))))
                    a, b = (("load", "value", old.name, ()) if x == self.load((qi, qs, None)) else x for x in (a, b))
                self.unread((qi, qs, None), r[0], (a, b, *r[1]), ("num", 0, 0), ln)
                if se is not None:  # each result is tried; the phrases run once
                    flag = self.hidden("SIZE-ERROR", ("num", 9, 0, True, "index"), ("num", 0, 0)).name
                    failed = [("assign", "move", flag, (), ("num", 1, 0))]
                    out += [
                        ("assign", "move", flag, (), ("num", 0, 0)),
                        ("try", "check", qi.name, tuple(qs), e, failed, []),
                        ("try", "check", r[0].name, tuple(r[1]), ("prim", "remainder", (a, b, ("num", qi.kind[2], 0))), failed, []),
                        ("if", ("cmp", "ne", ("load", "value", flag, ()), ("num", 0, 0)), *se),
                    ]
                    return
                rem = ("assign", "move", r[0].name, tuple(r[1]), ("prim", "remainder", (a, b, ("num", qi.kind[2], 0))))
                if b[0] == "num" and b[1] != 0:
                    out += [("assign", "move", qi.name, tuple(qs), e), rem]
                else:
                    out.append(("try", "move", qi.name, tuple(qs), e, [], [rem]))
                return
            e = self.fold("div", a, b)
            self.store(out, ts, lambda old: e, self.size_error("END-DIVIDE"), ln)
        else:
            if k == "BY":
                raise Unsupported("syntax", ln)
            ts = self.targets()
            self.store(out, ts, lambda old: ("div", self.old(old), x), self.size_error("END-DIVIDE"), ln)
