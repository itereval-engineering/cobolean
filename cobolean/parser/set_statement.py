"""SET."""

from __future__ import annotations

from cobolean.parser.addresses import AddressParser
from cobolean.parser.model import FIG, NATIVE
from cobolean.parser.raw_numbers import short
from cobolean.parser.trees import lit_as_value, loads
from cobolean.source import Unsupported


class SetParser(AddressParser):
    """SET of indexes, counters, condition names and addresses."""

    def s_set(self, out: list[tuple], ln: int) -> None:
        if self.at("ENVIRONMENT") and not self.ibm:
            self.set_environment(out, ln)
            return
        if self.at("ADDRESS", "ENVIRONMENT"):
            raise self.bad("SET " + self.up())
        if self.token().text in self.p.conds:
            self.set_conditions(out, ln)
            return
        rs = []
        while self.is_data():
            rs.append(self.ref())
        if not rs:
            self.ref()
        if rs and all(getattr(r[0], "pointer", False) for r in rs):
            self.set_pointers(out, rs, ln)
            return
        for r in rs:
            if not self.is_num(r):
                raise Unsupported("SET of text", ln)
        self.set_numbers(out, rs)

    def set_conditions(self, out: list[tuple], ln: int) -> None:
        """SET condition-name... TO TRUE | FALSE."""
        named = []
        while self.token().text in self.p.conds:
            t = self.next()
            named.append((t.text, *self.cond_owner(t)))
        self.need("TO")
        false = self.need("TRUE", "FALSE").text == "FALSE"
        for name, owner, values, subscripts in named:
            if false and name not in self.falses:
                raise self.bad("SET TO FALSE")
            v = lit_as_value(self.falses[name] if false else values[0][0])
            if owner.mask and v[0] == "fill" and v[1] not in (*FIG.values(), "\0") and not self.ibm:  # ALL "literal" is not edited
                out.append(("assign", "raw", owner.name, tuple(subscripts), v))
                continue
            if owner.mask and v[0] == "fill" and (v[1] != " " or self.ibm):
                raise Unsupported("SET of an alphanumeric-edited field to ALL", ln)
            out.append(self.move(v, (owner, subscripts, None), ln))

    def set_numbers(self, out: list[tuple], rs: list[tuple]) -> None:
        """SET ... TO value, SET ... UP | DOWN BY value."""
        op = ""
        if self.opt("TO"):
            if self.at("TRUE", "FALSE", "NULL", "ADDRESS", "ENTRY", "ON", "OFF"):
                raise self.bad("SET TO " + self.up())
        else:
            op = "add" if self.need("UP", "DOWN").text == "UP" else "sub"
            self.need("BY")
        e = self.expr()
        self.apart([x for x in map(self.load, rs) if x != e], loads(e), self.line)
        for r in rs:
            wraps = r[0].kind[4] in NATIVE and not r[0].kind[3] and not (op == "add" and e[0] == "num" and e[1] >= 0)
            if op and wraps and not self.ibm:
                raise self.bad("SET DOWN of an unsigned COMP-5 field")  # below zero, GnuCOBOL does not truncate it
            out.append(("assign", "move", r[0].name, tuple(r[1]), self.added(op, r, e) if op else e))

    def added(self, op: str, r: tuple, e: tuple) -> tuple:
        x = (op, self.load(r), e)
        return x if self.ibm else short(x, e, self.by_name())
