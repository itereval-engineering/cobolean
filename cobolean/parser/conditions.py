"""Conditions, abbreviated or not."""

from __future__ import annotations

from typing import TYPE_CHECKING

from cobolean.ibm_floating import Floating, alone, is_floating
from cobolean.parser import floats
from cobolean.parser.distributed import related
from cobolean.parser.model import ZEROW, ZONED
from cobolean.parser.raw_numbers import calculated, digits_only
from cobolean.parser.state import ParserState
from cobolean.parser.trees import lit_as_value, literal, made_of, native
from cobolean.source import Unsupported

if TYPE_CHECKING:
    from cobolean.source import Tok


def signed(e: tuple) -> tuple:
    """The 8 bytes of `e` read as a number with a sign."""
    half = ("num", 2**63, 0)
    return ("sub", ("prim", "fmod", (("add", e, half), ("num", 2**64, 0))), half)


class ConditionParser(ParserState):
    """Conditions, abbreviated or not."""

    def relop(self) -> str | None:
        """Relational operator, or None (position unchanged)."""
        save = self.i
        self.opt("IS", "ARE")
        neg = self.opt("NOT")
        if (u := self.up()) not in self.RELS:
            self.i = save
            return None
        self.next()
        op = self.RELS[u]
        self.opt("THAN", "TO")
        if op in ("gt", "lt") and self.at("OR") and self.up(1) in ("EQUAL", "="):
            self.i += 2
            self.opt("TO", "THAN")
            op = {"gt": "ge", "lt": "le"}[op]
        elif op in ("gt", "lt") and self.at("="):
            self.next()
            op = {"gt": "ge", "lt": "le"}[op]
        return self.NEG[op] if neg else op

    def cond(self) -> tuple:
        c = self.cond_and()
        while self.opt("OR"):
            c = ("or", c, self.cond_and())
        return c

    def cond_and(self) -> tuple:
        c = self.cond_not()
        while self.opt("AND"):
            c = ("and", c, self.cond_not())
        return c

    def cond_not(self) -> tuple:
        if self.at("NOT") and self.up(1) not in self.RELS:
            self.next()
            return ("not", self.cond_not())
        return self.cond_atom()

    def cond_atom(self) -> tuple:
        ln = self.line
        if self.at("("):
            save = self.i
            try:
                self.next()
                c = self.cond()
                self.need(")")
                if not self.at("+", "-", "*", "/", "**", "=", ">", "<", ">=", "<=", "<>") and not (
                    self.at("IS", "NOT", "EQUAL", "GREATER", "LESS") and self.relop_ahead()
                ):
                    return c
            except Unsupported as e:
                self.cond_err = e
            self.i = save
        # abbreviated: a bare relational operator reuses the last subject
        op = self.relop()
        if op is not None:
            if self.subj is None:
                raise self.bad("abbreviated condition")
            self.lastop = op
            return related(self, self.subj, op, ln)
        t = self.peek()
        if t is not None and t.kind == "word" and t.text in self.p.conds:
            return self.cond_name()
        a, op = self.cvalue(), self.relop()
        if op is None:
            c = self.class_or_sign(a, ln)
            if c is not None:
                return c
            if self.subj is not None and self.lastop:
                return self.compare(self.subj, self.lastop, a, ln)
            raise Unsupported("condition", ln, f"relation expected near {self.up()!r}")
        self.subj, self.lastop = a, op
        return related(self, a, op, ln)

    def class_or_sign(self, a: tuple, ln: int) -> tuple | None:
        """[IS] [NOT] and a class or a sign, about `a`; None (position unchanged) if it is something else."""
        save = self.i
        self.opt("IS", "ARE")
        neg = self.opt("NOT")
        if neg and not self.ibm:
            self.opt("IS")
        u = self.up()
        if u in ("NUMERIC", "ALPHABETIC", "ALPHABETIC-UPPER", "ALPHABETIC-LOWER"):
            self.next()
            if a[0] != "ref" and (self.ibm and u != "NUMERIC" or a[0] not in ("text", "prim")):
                raise Unsupported("class condition", ln)
            it, subs, rm = a[1] if a[0] == "ref" else (None, (), None)
            if u == "NUMERIC" and a[0] == "ref" and self.is_num(a[1]):
                c = ("test", ("prim", "is_numeric_field", (("load", "ref", it.name, tuple(subs)),)))  # ty: ignore[missing-union-attribute]
            else:
                f = {"NUMERIC": "is_numeric", "ALPHABETIC": "is_alpha", "ALPHABETIC-UPPER": "is_upper", "ALPHABETIC-LOWER": "is_lower"}[u]
                c = ("test", ("prim", f, (self.load(a[1], "text") if a[0] == "ref" else self.as_text(a, ln),)))
            return ("not", c) if neg else c
        if u in self.classes and u not in self.p.by and a[0] in ("ref", "text"):
            self.next()
            c = ("test", ("prim", "is_class", (self.as_bytes(a, ln), ("str", self.classes[u]))))
            return ("not", c) if neg else c
        if u in ("POSITIVE", "NEGATIVE") or (u in ZEROW and save != self.i):
            self.next()
            c = self.sign_test(a, u, ln)
            return ("not", c) if neg else c
        self.i = save
        return None

    def sign_test(self, a: tuple, word: str, ln: int) -> tuple:
        """`a` IS POSITIVE, NEGATIVE or ZERO."""
        op = {"POSITIVE": "gt", "NEGATIVE": "lt"}.get(word, "eq")
        if op == "eq" and not self.ibm and not self.numeric_value(a):
            return self.compare(a, "eq", ("fill", "0"), ln)
        return ("cmp", op, self.as_num(a, ln), ("num", 0, 0))

    named: dict = {}
    draws = None
    subj = None
    lastop = None
    all_literal = None  # the last ALL "literal"
    initial = False
    word = ""

    def relop_ahead(self) -> bool:
        s = self.i
        r = self.relop()
        self.i = s
        return r is not None

    def cvalue(self) -> tuple:
        """Operand of a condition: a value, or an arithmetic expression."""
        save = self.i
        if self.at("("):
            return self.text_in_parentheses() or ("expr", self.expr())
        v = self.value()
        if self.at("+", "-", "*", "/", "**"):
            self.i = save
            return ("expr", self.expr())
        return v

    def text_in_parentheses(self) -> tuple | None:
        """`(text)`, that GnuCOBOL compares like the text alone; None (position unchanged) if it is a number."""
        save = self.i
        if not self.ibm and self.up(1) != "(":
            self.next()
            try:
                v = self.value()
            except Unsupported:
                v = ("num",)
            if v[0] in ("ref", "str", "text") and not self.numeric_value(v) and self.opt(")") and not self.at("+", "-", "*", "/", "**"):
                return v
        self.i = save
        return None

    def as_num(self, v: tuple, ln: int) -> tuple:
        if v[0] == "expr":
            return v[1]
        if v[0] == "num":
            return ("num", v[1], v[2])
        if v == ("fill", "0"):
            return ("num", 0, 0)
        if v[0] == "ref" and self.is_num(v[1]):
            return self.load(v[1])
        raise Unsupported("text used as number", ln)

    def numeric_value(self, v: tuple) -> bool:
        return v[0] in ("expr", "num") or v[0] == "ref" and self.is_num(v[1])

    def compare(self, a: tuple, op: str, b: tuple, ln: int) -> tuple:
        na, nb = self.numeric_value(a), self.numeric_value(b)
        for x, y in ((a, b), (b, a)):
            if x[0] == y[0] == "ref" and self.is_num(x[1]) and x[1][0].kind[3] and not self.is_num(y[1]):
                self.apart([self.load(x[1], "text")], [self.load(y[1], "text")], ln)
        if (na or a == ("fill", "0")) and (nb or b == ("fill", "0")) and (na or nb):
            for x, y in ((a, b), (b, a)):
                if x[0] == "ref" and y[0] == "num" and not self.ibm:
                    k = x[1][0].kind
                    if y[1] < 0 and abs(y[1]) >= 10 ** (k[1] - k[2] + y[2]) and k[4] in ZONED and op not in ("eq", "ne"):
                        # GnuCOBOL 3.1.2 forgets the sign of the literal (measured: checks/literal_comparisons.py)
                        raise Unsupported("literal that does not fit the compared field", ln)
            x, y = self.as_num(a, ln), self.as_num(b, ln)
            if literal(x) and literal(y) and not (x[0] == y[0] == "num" and x[2] == y[2] == 0):
                raise Unsupported("condition without any field", ln)
            if self.ibm:
                if is_floating((x, y), self.by_name()) and not alone(x, y):
                    return ("cmp", op, *Floating(self.ibm.arith, self.by_name(), ln).compared(x, y))
                x, y = self.ibm.compared(x, y, self.by_name(), ln)
            return floats.compared(self, x, op, y, ln) or ("cmp", op, *self.as_compared(a, b, x, y, ln))
        if a[0] == "expr" or b[0] == "expr":
            raise Unsupported("number compared with text", ln)
        if any(x[0] == "text" and made_of(x[1], "digits") for x in (a, b)):
            raise Unsupported("FUNCTION of a number compared", ln)  # GnuCOBOL compares the number
        for x, y in ((a, b), (b, a)):
            if self.numeric_value(x) and x[0] == "ref":
                k = x[1][0].kind
                if k[4] in ("sepT", "sepL"):
                    raise Unsupported("SIGN SEPARATE compared with text", ln)
                if k[1] == k[2] and not self.ibm:
                    raise Unsupported("number without integer part compared with text", ln)
                if k[4] not in ZONED and y[0] == "fill" and (not k[4].endswith("comp3") or len(y[1]) > 1 or y[1].isdigit() or op not in ("eq", "ne")):
                    raise Unsupported("binary or packed number compared with a figurative constant", ln)
                if not self.ibm and y[0] == "str" and y[1].isdigit() and len(y[1]) > k[1]:
                    raise Unsupported("number compared with a longer literal", ln)
        x, y = self.as_text(a, ln), self.as_text(b, ln)
        if self.ibm and literal(x) and literal(y):
            raise Unsupported("condition without any field", ln)
        return ("cmp", op, ("prim", "compare", (x, y)), ("num", 0, 0))

    def as_compared(self, a: tuple, b: tuple, x: tuple, y: tuple, ln: int) -> tuple:
        """The numbers `x` and `y`, from the operands `a` and `b`, as GnuCOBOL 3.1.2 compares them: it forgets the sign of
        a whole number on the right of an unsigned native field of 8 bytes, and takes such a field on the right for signed."""
        if self.ibm:
            return x, y
        x, y = calculated(x, y, self.by_name())
        x, y = (("prim", "within", (e, ("num", 18, 0))) if native(v, "compx") else e for v, e in ((a, x), (b, y)))  # GnuCOBOL mixes them up from 2 ** 63
        if native(a) == native(b):
            return x, y
        other, e = (a, x) if native(b) else (b, y)
        if other[0] == "expr" and e[0] == "load" or other[0] == "ref" and other[1][0].kind[4:] == ("index",):
            raise Unsupported("unsigned native field of 8 bytes compared with an index or with parentheses", ln)
        if native(a):
            y = digits_only(y, self.by_name())
        if native(b):
            return x, y if x[0] in ("add", "sub", "mul", "div", "pow", "neg") else signed(y)
        if b[0] == "num":
            return x, ("num", b[1] % 2**64, 0) if b[2] == 0 and b[1] < 0 else y
        k = b[1][0].kind if b[0] == "ref" else (0, 0, 0, False, "")
        return x, ("prim", "fmod", (y, ("num", 2**64, 0))) if k[3] and k[2] == 0 and k[1] + (k[4] in ("sepT", "sepL")) <= 18 else y

    def between(self, a: tuple, low: tuple, high: tuple, ln: int) -> tuple:
        """`a` is in a THRU of EVALUATE. GnuCOBOL has the first value on the left of its comparison."""
        if not self.ibm and a[0] == "ref" and a[1][0].kind[4:] == ("index",) and (low[0] != "num" or low[1] < 0):
            raise Unsupported("index compared with a range", ln)
        if not self.ibm and (native(low) or native(high)):
            raise Unsupported("range with an unsigned native field of 8 bytes", ln)
        first = self.compare(low, "le", a, ln) if not self.ibm and (native(a) or floats.in_operand(self, a, low)) else self.compare(a, "ge", low, ln)
        return ("and", first, self.compare(a, "le", high, ln))

    def cond_name(self) -> tuple:
        t = self.next()
        owner, vals, subs = self.cond_owner(t)
        v = ("ref", (owner, subs, None))
        c = None
        for a, b in vals:
            a = lit_as_value(a)
            if b is None:
                x = self.compare(v, "eq", a, t.line)
            else:
                x = ("and", self.compare(v, "ge", a, t.line), self.compare(v, "le", lit_as_value(b), t.line))
            c = x if c is None else ("or", c, x)
        return c  # ty: ignore[invalid-explicit-return]

    def cond_owner(self, t: Tok) -> tuple:
        c = self.p.conds[t.text]
        while self.at("OF", "IN"):
            self.next()
            q = self.next().text
            c = [x for x in c if x[0].cob == q or any(a.cob == q for a in x[0].chain())]
        if len(c) != 1:
            raise Unsupported("ambiguous name", t.line, t.text)
        owner, vals = c[0]
        if owner.kind[0] == "edited" and any(x is not None and (x[0] == "num" or x == ("fill", "0")) for y in vals for x in y):
            raise Unsupported("88 with a number on an edited field", t.line)
        if owner.kind[0] != "num" and t.text in self.unusual:
            raise Unsupported("88 with a number that has a sign or leading zeros, on a text", t.line)
        subs, rm = self.subscripts(owner, t.line)
        if rm:
            raise Unsupported("88 refmod", t.line)
        return owner, vals, subs

    def full_cond(self) -> tuple:
        self.subj = self.lastop = None
        self.cond_err = None
        return self.cond()
