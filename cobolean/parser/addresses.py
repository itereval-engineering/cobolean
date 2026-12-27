"""Addresses as opaque values: `SET P TO ADDRESS OF X`, and the CICS options that give an address."""

from __future__ import annotations

from cobolean.parser.model import Item
from cobolean.parser.state import ParserState
from cobolean.parser.trees import walk_stmts
from cobolean.source import Unsupported


class AddressParser(ParserState):
    """A program can keep an address, compare it and forget it: its value is asked of the outside, like the answer to a command.
    What it points to is not modelled, so `SET ADDRESS OF` is refused, and so is a program that could give an address away."""

    def address_of(self, ln: int) -> Item:
        """ADDRESS OF X -> the item X."""
        self.need("ADDRESS")
        self.need("OF")
        item, subs, part = self.ref()
        if not self.exchanges:  # nobody would answer
            raise Unsupported("ADDRESS OF", ln)
        if subs or part or item.section in ("LINKAGE", "FILE", "INDEX"):
            raise Unsupported("ADDRESS OF", ln, item.cob)
        return item

    def set_pointers(self, out: list, receivers: list, ln: int):
        """SET P Q TO NULL, to another pointer, or to ADDRESS OF X."""
        self.need("TO")
        if self.at("ADDRESS") and "ADDRESS" not in self.p.by:
            item = self.address_of(ln)
            asked = receivers.pop(0)
            out.append(("eff", "exchange", (("str", f"ADDRESS OF {item.name}=>0"), ("num", 0, 0), self.loc(asked))))
            self.addressed = self.addressed or ln
            v = ("ref", asked)
        else:
            v = self.value()
        if v != ("fill", "\0") and not (v[0] == "ref" and getattr(v[1][0], "pointer", False)):
            raise Unsupported("SET of a pointer", ln)
        out += [self.move(v, r, ln) for r in receivers]

    def first_value(self, it: Item) -> tuple:
        """The literal of a VALUE clause; NULL is for pointers only."""
        if self.ibm and self.at("NULL", "NULLS"):
            self.nulls.append(it)
            return self.value()
        t = self.token()
        it.digits = t.text if t.text.isdigit() else ""  # ty: ignore[missing-attribute]
        return self.lit_value()

    def keep_addresses(self):
        """Refuses a program that could show or send an address: on z/OS its value changes from one run to the next."""
        for x in self.nulls:
            if not getattr(x, "pointer", False):
                self.p.issue(Unsupported("VALUE NULL of a field that is not a pointer", x.line))
        if self.addressed and (leak := self.leak()):
            self.p.issue(leak)

    def leak(self) -> Unsupported | None:
        """The first way out for an address."""
        pointers = [x for x in self.p.all if getattr(x, "pointer", False)]
        for x in pointers:
            top = [x, *x.chain()][-1]
            if top.section in ("FILE", "LINKAGE") or top.cob == "DFHCOMMAREA" or getattr(top, "external", False):
                return Unsupported("POINTER in a shared area", x.line, x.cob)
        areas = [(*self.area(("load", "ref", x.name, ()))[:2], None, (0, x.size)) for x in pointers]
        for _, _, body in self.p.paras:
            for s in walk_stmts(body):
                if any(self.meets(x, areas) for x in self.read_by(s)):
                    return Unsupported("address given away", self.addressed)
        return None

    def read_by(self, s: tuple) -> list:
        """The operands that a statement reads, other than to compare them or to copy an address into a pointer."""
        if s[0] == "if":
            return []
        if s[0] == "callref":
            return s[2]
        if s[0] == "assign" and s[4][0] == "load":
            named = self.by_name()
            return [] if all(getattr(named.get(n), "pointer", False) for n in (s[2], s[4][2])) else [s[4]]
        if s[:2] == ("eff", "initialize"):
            return []
        if s[0] in ("eff", "effif") and s[1] == "exchange":
            return s[2][2 : 2 + s[2][1][1]]
        return [x for x in s if isinstance(x, tuple)]

    def meets(self, x, areas: list) -> bool:
        """Does an operand read one of the areas?"""
        if not isinstance(x, tuple):
            return False
        a = self.area(x) if x[:1] == ("load",) and len(x) == 4 else None
        return a is not None and any(self.overlap((*a[:2], None, a[3]), b) for b in areas) or any(self.meets(y, areas) for y in x)
