"""Data references, subscripts and operands."""

from __future__ import annotations

from cobolean.parser.model import ZEROW, Item
from cobolean.parser.raw_numbers import digits_only, inside_brackets
from cobolean.parser.state import ParserState, outside_compute
from cobolean.parser.trees import numlit
from cobolean.source import Unsupported


class ReferenceParser(ParserState):
    """Data references, subscripts and operands."""

    # -- names ---------------------------------------------------------------------------------
    def resolve(self, name: str, quals: list[str], line: int) -> Item:
        c = self.p.by.get(name, [])
        for q in quals:
            c = [x for x in c if any(a.cob == q for a in x.chain()) or (x.section == "FILE" and q in self.p.files and x in self.file_items(q))]
        if not c:
            if name in self.p.conds:
                raise Unsupported("88 used as data", line)
            raise Unsupported("unknown name", line, name)
        if len(c) > 1:
            raise Unsupported("ambiguous name", line, name)
        return c[0]

    def file_items(self, q: str) -> list[Item]:
        out = []

        def walk(x):
            out.append(x)
            for c in x.children:
                walk(c)

        for r in self.p.files[q].get("recs", []):
            walk(r)
        return out

    def is_data(self, k: int = 0) -> bool:
        t = self.peek(k)
        if t is not None and t.text == "RETURN-CODE" and t.kind == "word":
            self.rc()
        if t is not None and t.text == "SORT-RETURN" and t.kind == "word":
            self.sort_return()
        return t is not None and t.kind == "word" and t.text in self.p.by

    def ref(self) -> tuple:
        """Data reference -> (item, subscripts, refmod or None)."""
        t = self.next()
        if t.kind != "word":
            raise Unsupported("syntax", t.line, f"data name expected, found {t.text!r}")
        if t.text == "RETURN-CODE" and t.text not in self.p.by:
            self.rc()
        if t.text == "SORT-RETURN":
            self.sort_return()
        if t.text in ("TALLY", "SORT-RETURN", "NUMBER-OF-CALL-PARAMETERS", "WHEN-COMPILED", "CRT-STATUS", "COB-CRT-STATUS") and t.text not in self.p.by:
            raise Unsupported("special register " + t.text, t.line)
        if t.text not in self.p.by and t.text not in self.p.conds and t.text in ("ADDRESS", "LENGTH"):
            raise Unsupported(t.text + " OF", t.line)
        quals = []
        while self.at("OF", "IN"):
            self.next()
            quals.append(self.next().text)
        it = self.resolve(t.text, quals, t.line)
        subs, rm = self.subscripts(it, t.line)
        return it, subs, self.part_received(it, rm) if it.length_field else rm

    @outside_compute
    def subscripts(self, it: Item, line: int) -> tuple:
        subs, rm = [], None
        n = len(it.dims())
        if n and not self.at("("):
            raise Unsupported("table without subscript", line, it.cob)
        if self.at("(") and n:
            self.next()
            while not self.at(")"):
                if self.at("ALL"):
                    raise self.bad("subscript ALL")
                subs.append(self.subscript())
                if self.at(":"):
                    raise self.bad("reference modification of a table without subscript")
            self.next()
            if len(subs) != n:
                raise Unsupported("subscript count", line, it.cob)
            subs = [self.bracketed(x) for x in subs]
        if self.at("("):
            save = self.i
            self.next()
            depth, k = 1, self.i
            colon = False
            while k < len(self.t) and depth:
                x = self.t[k].text if self.t[k].kind == "op" else ""
                depth += (x == "(") - (x == ")")
                colon |= x == ":" and depth == 1
                k += 1
            if not colon:
                self.i = save
                return subs, None
            a = self.inside(False)
            self.need(":")
            b = None if self.at(")") else self.inside(False)
            self.need(")")
            rm = (self.bracketed(a), b and self.bracketed(b))
        return subs, rm

    def bracketed(self, e: tuple) -> tuple:
        return e if self.ibm else inside_brackets(e, self.by_name())

    def subscript(self) -> tuple:
        """One subscript: literal, name, name + n, name - n (also a full expression)."""
        if self.at("+") and (self.t[self.i - 1].text in ("(", ",") or self.peek().before == ","):  # ty: ignore[missing-union-attribute]
            self.next()
        e = self.subscript_term()
        while self.at("+", "-") and self.peek().before != ",":  # ty: ignore[missing-union-attribute]
            op = self.next().text
            e = ("add" if op == "+" else "sub", e, self.subscript_term())
        return e

    def subscript_term(self) -> tuple:
        """What + and - join: `*` comes before them."""
        e = self.operand()
        while self.at("*", "/") and self.peek().before != ",":  # ty: ignore[missing-union-attribute]
            if self.next().text == "/":
                raise self.bad("division in subscript")
            e = ("mul", e, self.operand())
        return e

    # -- expressions ---------------------------------------------------------------------------
    def load(self, r: tuple, mode: str = "value") -> tuple:
        it, subs, rm = r
        if rm is not None:
            base = ("load", "text", it.name, tuple(subs))
            a, b = rm
            return ("prim", "part", (base, a, b if b is not None else self.rest(self.present_size(it, self.line), a)))
        if mode == "value" and it.kind[0] != "num":
            mode = "text"
        n = self.extent(it) if mode == "text" and it.kind[0] == "group" else None
        if n is not None:
            return ("prim", "part", (("load", mode, it.name, tuple(subs)), ("num", 1, 0), n))
        value = ("load", mode, it.name, tuple(subs))
        return ("mul", value, ("num", 10**it.tens, 0)) if it.tens and mode == "value" else value

    def last_table(self, it: Item) -> Item | None:
        """The table OCCURS DEPENDING ON that ends a group."""
        kids = [c for c in it.children if not c.redefines]
        return None if not kids else kids[-1] if kids[-1].odo else self.last_table(kids[-1]) if not kids[-1].occurs else None

    def extent(self, it: Item, receiving: bool = False) -> tuple | None:
        """Present size of a group that ends with a table OCCURS DEPENDING ON; None if its size is fixed. As a
        receiving field, a group that contains the object of DEPENDING ON has its full size."""

        t = self.last_table(it)
        if t is None or t.odo is None:
            return None
        o = self.resolve(t.odo, t.odo_in, it.line)
        if o.kind[0] != "num" or o.kind[2] or o.dims():
            raise Unsupported("OCCURS DEPENDING ON group", it.line)
        if receiving and it in o.chain():
            return None
        return ("add", ("num", self.offset(t) - self.offset(it), 0), ("mul", self.present(o), ("num", t.size, 0)))

    def present(self, o: Item) -> tuple:
        """The value of the field after DEPENDING ON."""
        n = ("load", "value", o.name, ())
        return n if self.ibm else digits_only(n, {o.name: o})

    def present_size(self, it: Item, line: int, receiving: bool = False) -> tuple:
        """The size of a field when the statement runs: a constant, unless a table OCCURS DEPENDING ON is in it."""
        if it.length_field:
            return ("load", "value", it.length_field.name, ())
        if not any(it in x.chain() for x in self.p.all if x.odo):
            return ("num", it.size, 0)
        n = self.extent(it, receiving)
        if n is None:  # the table is not at the end, or a receiving field contains the object
            raise Unsupported("OCCURS DEPENDING ON group", line)
        return n

    def rest(self, size: tuple, start: tuple) -> tuple:
        """The number of characters from `start` to the end of a field."""
        return ("sub", ("num", size[1] + 1, 0) if size[0] == "num" else ("add", size, ("num", 1, 0)), start)

    def is_num(self, r: tuple) -> bool:
        return r[2] is None and r[0].kind[0] == "num"

    def operand(self) -> tuple:
        """Numeric operand of an arithmetic expression."""
        t = self.peek()
        if t is None:
            raise self.bad("syntax")
        if t.kind == "num":
            self.next()
            return numlit(t.text)
        u = self.up()
        if u == "(":
            self.next()
            e = self.inside(False)
            self.need(")")
            return e
        if u == "-":
            self.next()
            e = self.operand()
            return ("num", -e[1], e[2]) if e[0] == "num" else ("neg", e)
        if u == "+":
            self.next()
            return self.operand()
        if u in ZEROW:
            self.next()
            return ("num", 0, 0)
        if u == "FUNCTION" or self.bare_function():
            e, ty = self.function()
            if ty != "num":
                raise Unsupported("text function in arithmetic", t.line)
            return e
        if u == "LENGTH" and self.up(1) == "OF" and "LENGTH" not in self.p.by:
            self.i += 2
            if (self.at("FUNCTION") or self.bare_function()) and not self.ibm:
                e, ty = self.function()
                if ty != "text":
                    raise Unsupported("LENGTH OF a number", t.line)
                return ("prim", "length", (e,))
            it, subs, rm = self.ref_nosub()  # ty: ignore[not-iterable]
            size = self.present_size(it, t.line)
            if self.ibm and size[0] != "num":
                raise Unsupported("LENGTH OF a group OCCURS DEPENDING ON (IBM)", t.line)
            return size
        r = self.ref()
        if not self.is_num(r):
            if r[2] is not None or r[0].kind[0] in ("text", "textj", "group"):
                raise Unsupported("text in arithmetic", t.line)
            raise Unsupported("edited in arithmetic", t.line)
        return self.load(r)

    def ref_nosub(self) -> tuple | None:
        t = self.next()
        quals = []
        while self.at("OF", "IN"):
            self.next()
            quals.append(self.next().text)
        it = self.resolve(t.text, quals, t.line)
        if self.at("("):
            subs, rm = self.subscripts(it, t.line)
            if rm:
                raise self.bad("LENGTH of refmod")
        return it, [], None

    argument = False  # in the list of arguments of a function

    def inside(self, argument: bool) -> tuple:
        """An expression between the parentheses of a function, or between others."""
        outer, self.argument = self.argument, argument
        try:
            return self.expr()
        finally:
            self.argument = outer
