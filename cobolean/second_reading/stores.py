"""The fields that a statement sets, as the source says it: MOVE, SET and the arithmetic statements."""

from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction

from cobolean.second_reading.actions import Store
from cobolean.second_reading.conditions import Conditions, literal
from cobolean.second_reading.operands import ANY, Names, combine
from cobolean.second_reading.records import Field
from cobolean.second_reading.words import CannotRead, Word

ONE = ("number", Fraction(1))
CORRESPONDING = ("CORRESPONDING", "CORR")


class Stores(Conditions):
    """Reads one statement."""

    def targets(self, *ends: str) -> list[tuple[tuple, bool]]:
        """Fields, each with whether ROUNDED follows it."""
        found = []
        while not self.c.done and self.c.see() not in ends:
            a = self.field()
            rounded = self.c.skip("ROUNDED")
            if rounded and self.c.skip("MODE"):
                self.c.skip("IS")
                rounded = self.c.take().text != "TRUNCATION"
            found.append((a, rounded))
        return found

    def listed(self, *ends: str) -> list[tuple]:
        found = []
        while not self.c.done and self.c.see() not in ends:
            found.append(self.operand())
        return found

    def pairs(self) -> tuple[list[tuple[tuple, tuple]], bool]:
        """CORRESPONDING a TO b: (the field of a, that of b) for each common name."""
        (a, first, _), _ = self.reference(), self.c.expect("TO", "FROM")
        b, second, _ = self.reference()
        if not isinstance(a, Field) or not isinstance(b, Field):
            raise CannotRead(self.c.line, "CORRESPONDING without a group")
        return [(("field", x.place, first, None), ("field", y.place, second, None)) for x, y in common(a, b)], self.c.skip("ROUNDED")

    # -- statements ------------------------------------------------------------------------------
    def move(self) -> list[Store]:
        if self.c.skip(*CORRESPONDING):
            return [Store(b, a) for a, b in self.pairs()[0]]
        a = self.operand(moved=True)
        self.c.expect("TO")
        return [Store(b, self.characters(a, b)) for b, _ in self.targets()]

    def characters(self, a: tuple, b: tuple) -> tuple:
        """GnuCOBOL copies a literal that is no number into the digits of a whole number: on the right, after zeros."""
        f = next((x for x in self.names.data.fields if x.place == b[1]), None)
        if a[0] != "text" or a[1].isdigit() or self.names.ibm or not f or b[3] or f.shape.category != "number":
            return a
        if f.shape.storage != "display" or f.shape.decimals or f.shape.sign == "separate":
            return a
        return ("text", a[1].rjust(f.size, "0")[-f.size :])

    def add(self) -> list[Store]:
        return self.sums("add", "TO")

    def subtract(self) -> list[Store]:
        return self.sums("sub", "FROM")

    def sums(self, op: str, link: str) -> list[Store]:
        if self.c.skip(*CORRESPONDING):
            pairs, rounded = self.pairs()
            return [Store(b, combine(op, b, a), rounded) for a, b in pairs]
        total, *others = self.listed(link, "GIVING")
        for x in others:
            total = combine("add", total, x)
        if self.c.expect(link, "GIVING") == "GIVING":
            return [Store(b, total, r) for b, r in self.targets()]
        mark = self.c.i
        if "GIVING" not in map(str, self.c.words):
            return [Store(b, combine(op, b, total), r) for b, r in self.targets()]
        self.c.i = mark
        start = self.operand()
        self.c.expect("GIVING")
        return [Store(b, combine(op, start, total), r) for b, r in self.targets()]

    def multiply(self) -> list[Store]:
        a = self.operand()
        self.c.expect("BY")
        if "GIVING" not in map(str, self.c.words):
            return [Store(b, combine("mul", b, a), r) for b, r in self.targets()]
        b = self.operand()
        self.c.expect("GIVING")
        return [Store(x, combine("mul", a, b), r) for x, r in self.targets()]

    def divide(self) -> list[Store]:
        a = self.operand()
        into = self.c.expect("INTO", "BY") == "INTO"
        if "GIVING" not in map(str, self.c.words):
            return [Store(b, combine("div", b, a), r) for b, r in self.targets()]
        b = self.operand()
        dividend, divisor = (b, a) if into else (a, b)
        self.c.expect("GIVING")
        found = [Store(x, combine("div", dividend, divisor), r) for x, r in self.targets("REMAINDER")]
        if self.c.skip("REMAINDER"):
            found.append(Store(self.field(), ("call", "remainder", dividend, divisor, ANY)))
        return found

    def compute(self) -> list[Store]:
        targets = self.targets("=", "EQUAL")
        self.c.expect("=", "EQUAL")
        a = self.expression()
        return [Store(b, a, r) for b, r in targets]

    def set(self) -> list[Store] | None:
        """None for the forms that set no field of the program alone: ADDRESS OF, the switches."""
        found: list[Store] = []
        while not self.c.done:
            if self.c.see() in self.names.data.conditions and self.c.see() not in self.names.declared:
                found += self.truths()
                continue
            if not self.names.is_field(self.c.see()):
                return None
            targets = [a for a, _ in self.targets("TO", "UP", "DOWN")]
            how = self.c.expect("TO", "UP", "DOWN")
            if how != "TO":
                self.c.expect("BY")
            if self.c.see() == "ADDRESS" or self.c.see() in ("ON", "OFF", "ENTRY"):
                return None
            a = self.expression()
            found += [Store(b, a if how == "TO" else combine({"UP": "add", "DOWN": "sub"}[how], b, a)) for b in targets]
        return found

    def truths(self) -> list[Store]:
        named = []
        while self.c.see() != "TO":
            named.append(self.condition_field())
        self.c.expect("TO")
        true = self.c.expect("TRUE", "FALSE") == "TRUE"
        return [Store(a, literal(ranges[0][0] if true else false, self.names)) for a, ranges, false in named]


def common(a: Field, b: Field) -> list[tuple[Field, Field]]:
    """The pairs of CORRESPONDING: the same names, at least one of the two being elementary."""

    def fields(group: Field) -> list[Field]:
        return [x for x in group.children if x.name != "FILLER" and not x.redefines and not x.occurs and not x.renames and x.usage not in ("INDEX", "POINTER")]

    found = []
    for x in fields(a):
        for y in fields(b):
            if x.name == y.name:
                found += common(x, y) if x.children and y.children else [(x, y)]
    return found


READERS: dict[str, Callable[[Stores], list[Store] | None]] = {
    "MOVE": Stores.move,
    "SET": Stores.set,
    "ADD": Stores.add,
    "SUBTRACT": Stores.subtract,
    "MULTIPLY": Stores.multiply,
    "DIVIDE": Stores.divide,
    "COMPUTE": Stores.compute,
}


def said(verb: str, head: list[Word], names: Names) -> list[Store] | None:
    """What the statement sets, in the order of the source; None when the second reading cannot tell."""
    reader = Stores(head, names, set())
    found = READERS[verb](reader)
    if found is not None and not reader.c.done:
        raise CannotRead(reader.c.line, f"{reader.c.take().text} in {verb}")
    return found
