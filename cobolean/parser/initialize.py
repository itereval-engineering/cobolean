"""INITIALIZE."""

from __future__ import annotations

from cobolean.parser.model import Item, descendants, has_address, has_marks
from cobolean.parser.state import ParserState
from cobolean.source import Unsupported

CATEGORIES = ("ALPHABETIC", "ALPHANUMERIC", "NUMERIC", "ALPHANUMERIC-EDITED", "NUMERIC-EDITED")


def category_of(it: Item) -> str:
    """The category of an elementary item, as REPLACING names it."""
    if it.kind[0] in ("num", "edited"):
        return "NUMERIC" if it.kind[0] == "num" else "NUMERIC-EDITED"
    return "ALPHANUMERIC-EDITED" if it.mask else "ALPHABETIC" if getattr(it, "alphabetic", False) else "ALPHANUMERIC"


def fields_before(g: Item, table: Item) -> list[Item] | None:
    """The fields of a group before the table that ends it. None for a group that INITIALIZE may not set field by field."""
    if g.children == [table]:
        return []
    if any(
        x.redefines or x.cob == "FILLER" or x.just or x.mask or has_marks(x) or x.occurs and x is not table and table not in x.chain() for x in descendants(g)
    ):
        return None
    return [x for x in descendants(g) if x is not table and x not in table.chain() and x.parent in (g, *table.chain())]


class InitializeParser(ParserState):
    """INITIALIZE."""

    def s_initialize(self, out: list[tuple], ln: int) -> None:
        rs = []
        while self.is_data():
            rs.append(self.ref())
        if not rs:
            self.ref()
        if self.at("WITH", "FILLER", "ALL", "TO", "THEN") and not self.ibm:
            self.initialize_values(out, rs, ln)
        elif self.opt("REPLACING"):
            self.initialize_replacing(out, rs, ln)
        else:
            for r in rs:
                if self.ibm and has_address(r[0]):
                    self.initialize_around_pointers(out, r, ln)
                else:
                    self.initialize_plain(out, r, ln)
        if self.at("WITH", "ALL", "TO", "THEN"):
            raise self.bad("INITIALIZE TO VALUE")

    def initialize_plain(self, out: list[tuple], r: tuple, ln: int) -> None:
        """Without any phrase: zeros and spaces."""
        if not self.ibm and r[2] is None and self.initialize_present(out, r[0], ln):
            return
        if r[2] is not None and not self.ibm:  # GnuCOBOL: always a text
            out.append(self.move(("fill", " "), r, ln))
            return
        out.append(("eff", "initialize", (self.loc(r, True),)))
        if r[2] is None and has_marks(r[0]):  # spaces moved to such a field are edited
            edited = [(it, subs, None) for it, subs in self.elementary(r[0], list(r[1]), ln) if has_marks(it)]
            out.extend(self.move(("fill", " "), x, ln) for x in edited)
        if r[2] is None:
            self.repeat_first(out, r, None, ln)

    def initialize_around_pointers(self, out: list[tuple], r: tuple, ln: int) -> None:
        """IBM leaves the addresses of a group alone: each other field is set by itself."""
        if r[2] is not None:
            raise Unsupported("INITIALIZE of a pointer", ln)
        for it, subs in self.elementary(r[0], list(r[1]), ln):
            v = ("fill", " ") if it.kind[0] in ("text", "textj") else ("num", 0, 0, "0")
            out.append(self.move(v, (it, subs, None), ln))

    def initialize_replacing(self, out: list[tuple], rs: list[tuple], ln: int) -> None:
        """INITIALIZE ... REPLACING category DATA BY value."""
        by = {}
        while self.at(*CATEGORIES):
            category = self.next().text
            self.opt("DATA")
            self.need("BY")
            by[category] = self.value()
        if not by:
            raise self.bad("INITIALIZE REPLACING")
        for r in rs:
            if r[2] is not None or not r[0].children and "ALPHANUMERIC-EDITED" in by:
                raise Unsupported("INITIALIZE REPLACING", ln)
            changed = set()
            an_index = not self.ibm and r[0].kind[0] == "num" and r[0].kind[4] == "index"  # GnuCOBOL: NUMERIC
            for it, subs in [(r[0], list(r[1]))] if an_index else self.elementary(r[0], list(r[1]), ln):
                if (category := category_of(it)) in by:
                    out.append(self.move(by[category], (it, subs, None), ln))
                    changed.add(it.name)
            self.repeat_first(out, r, changed, ln)

    def initialize_present(self, out: list[tuple], g: Item, ln: int) -> bool:
        """INITIALIZE of a group that ends with a table OCCURS DEPENDING ON: GnuCOBOL sets the present occurrences, and the
        first one in any case when its bytes are not all the same."""
        t = self.last_table(g)
        if t is None or t.occurs < 2 or g.dims() or has_address(g):
            return False
        first = fields_before(g, t)
        if first is None:
            return False
        n = self.resolve(t.odo, t.odo_in, ln)
        leaves = []

        def go(x):
            if x.children:
                for c in x.children:
                    go(c)
            leaves.append(x)

        go(t)
        plain = all(x.kind[0] in ("text", "group") and not x.redefines and x.cob != "FILLER" and (x is t or not x.occurs) for x in leaves)
        if n.kind[0] != "num" or n.kind[2] or n.dims() or not plain and t.kind != ("group",) and t.kind[-1] != "disp":
            return False
        if t.parent is not g or first:
            if plain or t.kind != ("group",):  # GnuCOBOL can set such a table together with the fields before it
                return False
            out += [("eff", "initialize", (("load", "ref", x.name, ()),)) for x in first]
        k = self.hidden("OCCURRENCE", ("num", 9, 0, True, "index"), ("num", 0, 0)).name
        at = ("load", "value", k, ())
        one = ("eff", "initialize", (("load", "ref", t.name, (at,)),))
        step = [("assign", "move", k, (), ("add", at, ("num", 1, 0))), one]
        out.append(("assign", "move", k, (), ("num", 0, 0)))
        if t.kind == ("group",) and not plain:
            out += step
        out.append(self.loop(False, ("cmp", "ge", at, ("load", "value", n.name, ())), step))
        if t.kind == ("group",) and not plain:  # GnuCOBOL writes two occurrences when one is present
            out.append(("if", ("cmp", "eq", ("load", "value", n.name, ()), ("num", 1, 0)), step, []))
        return True

    def initialize_values(self, out: list[tuple], rs: list[tuple], ln: int) -> None:
        """INITIALIZE ... [WITH FILLER] [ALL TO VALUE] [THEN TO DEFAULT]"""
        self.opt("WITH")
        filler = self.opt("FILLER")
        values = self.at("ALL") and "VALUE" in (self.up(1), self.up(2))
        if values:
            self.next()
            self.opt("TO")
            self.next()
        save = self.i
        self.opt("THEN")
        self.opt("TO")
        default = self.opt("DEFAULT")
        if not default:
            self.i = save
        if not (filler or values or default) or self.at("THEN", "REPLACING", "NUMERIC", "ALPHANUMERIC"):
            raise self.bad("INITIALIZE TO VALUE")

        def grouped(it):
            return it.kind == ("group",) and it.value is not None or it.just or getattr(it, "external", False) or any(map(grouped, it.children))

        for r in rs:
            if r[2] is not None or grouped(r[0]) or has_marks(r[0]):
                raise Unsupported("INITIALIZE TO VALUE", ln)
            changed = set()
            for it, subs in self.elementary(r[0], list(r[1]), ln, filler):
                v = it.value if values else None
                if v is not None or default or not values:
                    changed.add(it.name)
                if v is not None and it.kind[0] == "edited" and v[0] in ("str", "fill"):
                    out.append(("assign", "raw", it.name, tuple(subs), v))
                elif v is not None:
                    out.append(self.move((*v, str(v[1])) if v[0] == "num" else v, (it, subs, None), ln))
                elif default or not values:
                    out.append(self.move(("fill", " ") if it.kind[0] == "text" else ("num", 0, 0, "0"), (it, subs, None), ln))
            self.repeat_first(out, r, changed, ln)

    def repeat_first(self, out: list[tuple], r: tuple, changed: set | None, ln: int) -> None:
        """GnuCOBOL prepares the first occurrence of a table and copies it whole over the others, with the fields that INITIALIZE
        leaves alone. `changed` names the elementary items that were set; None: all but FILLER."""
        if self.ibm:
            return

        def covered(it: Item) -> int:
            if not it.children:
                return it.size if has_address(it) or (it.cob != "FILLER" if changed is None else it.name in changed) else 0
            return sum(covered(c) * max(1, c.occurs) for c in it.children if not c.redefines)

        def go(it: Item, subs: list):
            for c in it.children:
                if c.redefines:
                    continue
                apart = not c.children and c.name not in (changed or ()) and {"sepT", "sepL"} & {getattr(x, "gsign", "") for x in (c, *c.chain())}
                if apart and (c.cob == "FILLER" or changed is not None and (c.occurs or subs)):
                    raise Unsupported("INITIALIZE that leaves a SIGN SEPARATE field alone", ln)  # GnuCOBOL sets it
                go(c, [*subs, ("num", 1, 0)] if c.occurs else subs)
                if c.occurs < 2 or covered(c) in (0, c.size):
                    continue
                if has_address(c):
                    raise Unsupported("INITIALIZE of a table that has addresses, with a field left alone", ln)
                if c.odo:
                    raise Unsupported("INITIALIZE of a table OCCURS DEPENDING ON with a field left alone", ln)
                k = self.hidden("OCCURRENCE", ("num", 9, 0, True, "index"), ("num", 0, 0)).name
                at = ("load", "value", k, ())
                step = [
                    ("assign", "move", k, (), ("add", at, ("num", 1, 0))),
                    self.move(("ref", (c, [*subs, ("num", 1, 0)], None)), (c, [*subs, at], None), ln),
                ]
                out.append(("assign", "move", k, (), ("num", 1, 0)))
                out.append(self.loop(False, ("cmp", "ge", at, ("num", c.occurs, 0)), step))

        go(r[0], list(r[1]))

    def elementary(self, it: Item, subs: list, ln: int, filler: bool = False) -> list:
        """The elementary items that INITIALIZE may change, with their subscripts."""
        if it.slack or it.odo:
            raise Unsupported("INITIALIZE REPLACING", ln)
        if has_address(it) and not it.children:
            if not self.ibm:
                raise Unsupported("INITIALIZE REPLACING", ln)
            return []
        if it.kind != ("group",):
            return [(it, subs)] if filler or it.cob != "FILLER" else []
        found = []
        for c in it.children:
            if not c.redefines:
                for k in range(1, c.occurs + 1) if c.occurs else (None,):
                    found += self.elementary(c, subs if k is None else [*subs, ("num", k, 0)], ln, filler)
                    if len(found) > 200:
                        raise Unsupported("INITIALIZE REPLACING of a long table", ln)
        return found
