"""INITIALIZE, in both readings."""

from __future__ import annotations

from cobolean.second_reading.actions import Actions
from cobolean.second_reading.conditions import Conditions
from cobolean.second_reading.meaning import equal
from cobolean.second_reading.operands import Names
from cobolean.second_reading.records import Field
from cobolean.second_reading.runs import Run
from cobolean.second_reading.statements import Statement
from cobolean.second_reading.words import CannotRead

#: words of INITIALIZE ... WITH FILLER, ALL TO VALUE, THEN TO DEFAULT: which fields they set is not compared
OTHERS = {"WITH", "FILLER", "ALL", "TO", "THEN", "VALUE", "DEFAULT"}


class Initializing:
    """The fields that INITIALIZE sets, one by one in the tree when the library cannot do it at once."""

    names: Names

    def runs_differ(self, mine: list[Run], theirs: Actions) -> str:
        raise NotImplementedError

    def initialise_differs(self, s: Statement, theirs: Actions) -> str:
        return self.initialize_differs(s, theirs)

    def initialize_differs(self, s: Statement, theirs: Actions) -> str:
        c = Conditions(s.head, self.names, set())
        fields: list[tuple] = []
        while self.names.is_field(c.c.see()):
            fields.append(c.field())
        if c.c.skip("REPLACING"):
            return self.replacing_differs(c, fields, theirs)
        if not c.c.done and c.c.see() not in OTHERS:
            raise CannotRead(s.word.line, f"{c.c.see()} in INITIALIZE")
        if c.c.done and not self.runs_differ([Run(("initialize",), (a,)) for a in fields], theirs):
            return ""
        inside = {a[1] for a in fields} | {f.place for f in self.names.data.fields for x in f.above() for a in fields if x.place == a[1]}
        found = [given[0] for _, given in theirs.runs] + [x.where for x in theirs.stores]
        starts = [a[2] for a in fields]
        good = [a[1] in inside and any(all(map(equal, x, a[2])) for x in starts) for a in found]
        return "" if good and all(good) else "a field"

    def replacing_differs(self, c: Conditions, fields: list[tuple], theirs: Actions) -> str:
        """The fields of each category that REPLACING names, and their new value."""
        by = {}
        while not c.c.done:
            category = c.c.take().text
            c.c.skip("DATA")
            c.c.expect("BY")
            by[category] = c.operand()
        wanted = {f.place: by[category_of(f)] for a in fields for f in self.inside(a[1]) if category_of(f) in by}
        wanted |= {a[1]: by["NUMERIC"] for a in fields if a[1] in self.names.indexes and "NUMERIC" in by}
        found = {
            x.where[1]: x.value for x in theirs.stores if not (x.value[0] == "field" and x.value[1] == x.where[1])
        }  # not the copies of the first occurrence
        if wanted.keys() != found.keys():
            return "a field that it sets"
        return "" if all(equal(wanted[k], found[k]) for k in wanted) else "a value that it stores"

    def inside(self, place: int) -> list[Field]:
        """The fields that INITIALIZE may set in this one: neither FILLER nor what redefines another one."""

        def go(f: Field) -> list[Field]:
            if not f.children:
                return [f] if f.name != "FILLER" else []
            return [y for x in f.children if not x.redefines for y in go(x)]

        return [y for f in self.names.data.fields if f.place == place for y in go(f)]


def category_of(f: Field) -> str:
    """As REPLACING names it."""
    if f.renames and f.renames[0] is f.renames[1]:
        return category_of(f.renames[0])
    if f.shape.category == "text" and f.picture and "A" in f.picture.text.upper() and not set(f.picture.text.upper()) & set("X9"):
        return "ALPHABETIC"
    return {"number": "NUMERIC", "text": "ALPHANUMERIC", "edited text": "ALPHANUMERIC-EDITED", "edited number": "NUMERIC-EDITED"}.get(f.shape.category, "")
