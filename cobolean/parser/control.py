"""IF and EVALUATE."""

from __future__ import annotations

from functools import reduce

from cobolean.parser.state import ParserState
from cobolean.source import Unsupported


class ControlParser(ParserState):
    """IF and EVALUATE."""

    # control ----------------------------------------------------------------------------------------
    def s_if(self, out: list[tuple], ln: int) -> None:
        c = self.full_cond()
        self.opt("THEN")
        a = self.stmts({"ELSE"})
        b = []
        if self.opt("ELSE"):
            b = self.stmts(set())
        self.opt("END-IF")
        out.append(("if", c, a, b))

    def s_next(self, out: list[tuple], ln: int) -> None:
        self.need("SENTENCE")
        out.append(("nextsent", ln))

    def s_continue(self, out: list, ln: int) -> None:
        if self.at("AFTER"):
            raise self.bad("CONTINUE AFTER")

    def s_evaluate(self, out: list[tuple], ln: int) -> None:
        subjects = [self.subject()]
        while self.opt("ALSO"):
            subjects.append(self.subject())
        arms, other = [], []
        nothing = False  # the last WHEN has no statement, not even CONTINUE
        while self.at("WHEN"):
            condition = self.when_phrases(subjects)
            start = self.i
            body = self.stmts({"WHEN"})
            nothing = self.i == start
            if self.i == self.empty_end and self.at("WHEN") and not self.ibm:  # GnuCOBOL then runs the wrong WHEN
                raise Unsupported("EVALUATE that ends with an empty WHEN, inside another one", ln)
            goes_on = self.goes_on()
            if condition is None:
                other = body
                if self.at("WHEN"):
                    raise self.bad("WHEN after OTHER")
                break
            arms.append((condition, body, goes_on))
        if self.opt("END-EVALUATE") and (nothing or self.empty_end == self.i - 1):
            self.empty_end = self.i
        for condition, body, goes_on in reversed(arms):
            other = [("if", condition, body, []), *other] if goes_on else [("if", condition, body, other)]
        out.extend(other)

    def goes_on(self) -> bool:
        """After a WHEN that ends with one of these statements, GnuCOBOL tries the next WHEN instead of leaving the EVALUATE.
        Inside an IF without END-IF, the same statement does leave it."""
        return self.at("WHEN") and self.i == self.no_way_out and not self.ibm and self.last_verb in ("EXIT", "GO")

    def left(self, ln: int) -> None:
        """GnuCOBOL forgets to leave the EVALUATE or the SEARCH after a WHEN or an AT END that ends with one of these."""
        if self.i == self.no_way_out and not self.ibm:
            raise Unsupported("EXIT or GO TO DEPENDING at the end of a WHEN", ln)

    def subject(self) -> tuple:
        """What EVALUATE compares: TRUE, FALSE, a value or a condition."""
        if self.at("TRUE", "FALSE"):
            return ("bool", self.next().text == "TRUE")
        save = self.i
        try:
            v = self.cvalue()
            if self.at("ALSO", "WHEN"):
                return v
        except Unsupported:
            pass
        self.i = save
        return ("holds", self.full_cond())

    def when_phrases(self, subjects: list[tuple]) -> tuple | None:
        """The condition of the WHEN phrases that share the same statements; None if one of them always holds."""
        conditions, always = [], False
        while self.opt("WHEN"):
            c = None if self.opt("OTHER") else self.when_objects(subjects)
            if c is None:
                always = True
            else:
                conditions.append(c)
        return None if always else reduce(lambda a, b: ("or", a, b), conditions)

    def when_objects(self, subjects: list[tuple]) -> tuple | None:
        """One object per subject; None if all of them are ANY."""
        parts = []
        for k, s in enumerate(subjects):
            if k:
                self.need("ALSO")
            c = self.when_object(s)
            if c is not None:
                parts.append(c)
        return reduce(lambda a, b: ("and", a, b), parts) if parts else None

    def at_a_test(self) -> bool:
        """At a class or a sign, that an object of EVALUATE may be. ZERO is a value there."""
        k = 1 if self.at("NOT") else 0
        return (
            self.up(k) in ("NUMERIC", "ALPHABETIC", "ALPHABETIC-UPPER", "ALPHABETIC-LOWER", "POSITIVE", "NEGATIVE")
            or self.up(k) in self.classes
            and self.up(k) not in self.p.by
        )

    def when_object(self, s: tuple) -> tuple | None:
        ln = self.line
        if self.opt("ANY"):
            return None
        if s[0] == "bool":
            if self.at("TRUE", "FALSE"):
                return None if s[1] == (self.next().text == "TRUE") else ("cmp", "eq", ("num", 0, 0), ("num", 1, 0))
            c = self.full_cond()
            return c if s[1] else ("not", c)
        if s[0] == "holds":
            c = s[1]
            return c if self.need("TRUE", "FALSE").text == "TRUE" else ("not", c)
        if not self.ibm and self.at_a_test() and (c := self.class_or_sign(s, ln)) is not None:
            return c
        neg = self.opt("NOT")
        self.subj, self.lastop = s, "eq"
        op = self.relop()
        a = self.cvalue()
        if op:
            c = self.compare(s, op, a, ln)
            self.lastop = op
            while self.at("OR", "AND") and not neg and not self.ibm:  # abbreviated: the subject of EVALUATE again
                if self.at("AND"):
                    raise self.bad("AND in a WHEN")
                self.next()
                c = ("or", c, self.cond_and())
        elif self.opt("THRU", "THROUGH"):
            c = self.between(s, a, self.cvalue(), ln)
        else:
            c = self.compare(s, "eq", a, ln)
        return ("not", c) if neg else c
