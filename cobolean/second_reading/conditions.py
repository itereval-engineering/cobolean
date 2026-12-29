"""Conditions, with the subjects and the operators that the source leaves out.

    ("relation", op, a, b)  ("class", name, a)  ("named", name, field)  ("not", c)  ("and" | "or", [c...])

The first reading tries one form after the other and comes back. This one looks for the closing parenthesis first: what stands
between tells whether it is a condition or a calculation."""

from __future__ import annotations

from fractions import Fraction

from cobolean.second_reading.nearness import between, related
from cobolean.second_reading.operands import Names, Operands
from cobolean.second_reading.records import FIGURATIVE
from cobolean.second_reading.words import CannotRead, Cursor, Word

SYMBOLS = {"=": "eq", ">": "gt", "<": "lt", ">=": "ge", "<=": "le", "<>": "ne"}
SPELLED = {"EQUAL": "eq", "EQUALS": "eq", "GREATER": "gt", "LESS": "lt", "EXCEEDS": "gt", "UNEQUAL": "ne"}
OPPOSITE = {"eq": "ne", "ne": "eq", "lt": "ge", "ge": "lt", "gt": "le", "le": "gt"}
SIGNS = {"POSITIVE": "gt", "NEGATIVE": "lt", "ZERO": "eq", "ZEROS": "eq", "ZEROES": "eq"}
CLASSES = {"NUMERIC", "ALPHABETIC", "ALPHABETIC-UPPER", "ALPHABETIC-LOWER"}
#: words that only a condition can hold
LOGICAL = {*SYMBOLS, *SPELLED, *CLASSES, "AND", "OR", "NOT", "IS", "POSITIVE", "NEGATIVE"}


class Conditions(Operands):
    """Reads one condition. `subject` and `operator` are those that an abbreviated relation takes again."""

    def __init__(self, words: list[Word], names: Names, classes: set[str]) -> None:
        super().__init__(Cursor(words), names)
        self.classes = classes
        self.subject: tuple | None = None
        self.operator = ""

    def whole(self) -> tuple:
        found = self.alternatives()
        if not self.c.done:
            raise CannotRead(self.c.line, f"{self.c.take().text} after a condition")
        return found

    def alternatives(self) -> tuple:
        parts = [self.together()]
        while self.c.skip("OR"):
            parts.append(self.together())
        return parts[0] if len(parts) == 1 else ("or", parts)

    def together(self) -> tuple:
        parts = [self.simple()]
        while self.c.skip("AND"):
            parts.append(self.simple())
        return parts[0] if len(parts) == 1 else ("and", parts)

    def comparison(self) -> str:
        """A relational operator with its IS, NOT, THAN and OR EQUAL; "" without moving if there is none."""
        c, k = self.c, 0
        k += c.see(k) in ("IS", "ARE")
        negative = c.see(k) == "NOT"
        k += negative
        op = SYMBOLS.get(c.see(k)) or SPELLED.get(c.see(k))
        if not op:
            return ""
        k += 1
        k += c.see(k) in ("THAN", "TO")
        if op in ("gt", "lt"):
            joined = c.see(k) == "OR" and c.see(k + 1) in ("EQUAL", "=")
            if joined or c.see(k) == "=":
                k += 1 + joined
                k += c.see(k) in ("TO", "THAN")
                op = {"gt": "ge", "lt": "le"}[op]
        c.i += k
        return OPPOSITE[op] if negative else op

    def holds_condition(self) -> bool:
        """Whether the parentheses that open here hold a condition, and not a calculation or an operand."""
        depth, k = 0, 0
        while self.c.kind(k):
            u = self.c.see(k)
            depth += {"(": 1, ")": -1}.get(u, 0)
            if not depth:
                return False
            if u in LOGICAL or u in self.names.data.conditions and u not in self.names.declared:
                return True
            k += 1
        raise CannotRead(self.c.line, "a parenthesis is not closed")

    def simple(self) -> tuple:
        """What AND and OR join."""
        c = self.c
        if op := self.comparison():
            if self.subject is None:
                raise CannotRead(c.line, "a relation without a subject")
            return self.relation(self.subject, op)
        if c.skip("NOT"):
            return ("not", self.simple())
        if c.see() == "(" and self.holds_condition():
            c.i += 1
            found = self.alternatives()
            c.expect(")")
            return found
        if c.see() in self.names.data.conditions and c.see() not in self.names.declared:
            return self.named()
        a = self.expression()
        if op := self.comparison():
            return self.relation(a, op)
        return self.after(a)

    def relation(self, a: tuple, op: str) -> tuple:
        self.subject, self.operator = a, op
        if self.c.see() == "(" and self.holds_condition():  # the operator holds for each object inside
            self.c.i += 1
            found = self.alternatives()
            self.c.expect(")")
            return found
        return related(self.names, op, a, self.expression())

    def after(self, a: tuple) -> tuple:
        """A class or a sign condition; else `a` is the object of the relation before."""
        c, k = self.c, 0
        said = c.see() in ("IS", "ARE")
        k += said
        negative = c.see(k) == "NOT"
        k += negative
        k += negative and not self.names.ibm and c.see(k) == "IS"
        u = c.see(k)
        if u in CLASSES or u in self.classes:
            found: tuple = ("class", u, a)
        elif u in SIGNS and (u not in FIGURATIVE or said or negative):
            found = related(self.names, SIGNS[u], a, ("number", Fraction(0)))
        elif self.subject is not None and not said:
            return related(self.names, self.operator, self.subject, a)
        else:
            raise CannotRead(c.line, "an operand without a relation")
        c.i += k + 1
        return ("not", found) if negative else found

    def named(self) -> tuple:
        """A condition name of level 88."""
        a, ranges, _ = self.condition_field()
        return any_of([self.within(a, low, high) for low, high in ranges])

    def condition_field(self) -> tuple[tuple, list, list[Word]]:
        """The field of a condition name, with the subscripts, its ranges, and its value for FALSE."""
        c = self.c
        word, around = c.take(), []
        while c.see() in ("OF", "IN"):
            c.i += 1
            around.append(c.take().text)
        f, ranges, false = condition_name(self.names, word.text, around, word.line)
        subscripts = []
        if c.see() == "(" and f.dimensions():
            c.i += 1
            while c.see() != ")":
                subscripts.append(self.expression(listed=True))
            c.i += 1
        return ("field", f.place, tuple(subscripts), None), ranges, false

    def within(self, a: tuple, low: list[Word], high: list[Word]) -> tuple:
        x = literal(low, self.names)
        if not high:
            return related(self.names, "eq", a, x)
        return ("and", [related(self.names, "ge", a, x), related(self.names, "le", a, literal(high, self.names))])


def condition_name(names: Names, name: str, around: list[str], line: int) -> tuple:
    """The field of a level 88, its ranges, and its value for FALSE."""
    found = names.data.conditions[name]
    for q in around:
        found = [x for x in found if q in [y.name for y in (x[0], *x[0].above())] or (x[0], *x[0].above())[-1].file == q]
    if len(found) != 1:
        raise CannotRead(line, f"{len(found)} conditions are named {name}")
    return found[0]


def literal(words: list[Word], names: Names) -> tuple:
    return Operands(Cursor(words), names).operand()


def any_of(conditions: list[tuple]) -> tuple:
    return conditions[0] if len(conditions) == 1 else ("or", conditions)


def evaluated(head: list[Word], whens: list[list[Word]], names: Names, classes: set[str]) -> tuple | None:
    """The condition of the WHEN phrases that share the same statements; None if one of them always holds."""
    subjects = split_also(head)
    found = []
    for words in whens:
        if [str(w) for w in words] == ["OTHER"]:
            return None
        objects = split_also(words)
        if len(objects) != len(subjects):
            raise CannotRead(words[0].line if words else head[0].line, "WHEN with another number of objects")
        parts = [x for s, o in zip(subjects, objects, strict=True) if (x := selected(s, o, names, classes)) is not None]
        if not parts:
            return None
        found.append(parts[0] if len(parts) == 1 else ("and", parts))
    return any_of(found)


def split_also(words: list[Word]) -> list[list[Word]]:
    parts: list[list[Word]] = [[]]
    for w in words:
        if str(w) == "ALSO":
            parts.append([])
        else:
            parts[-1].append(w)
    return parts


def truth_of(condition: tuple, chosen: list[Word]) -> tuple:
    """A condition as the subject of EVALUATE, with TRUE or FALSE as the object."""
    if [str(w) for w in chosen] not in (["TRUE"], ["FALSE"]):
        raise CannotRead(chosen[0].line, "an object of WHEN for a condition")
    return condition if str(chosen[0]) == "TRUE" else ("not", condition)


def selected(subject: list[Word], chosen: list[Word], names: Names, classes: set[str]) -> tuple | None:
    """The condition for one subject of EVALUATE and one object of WHEN; None for ANY."""
    texts = [str(w) for w in chosen]
    if texts == ["ANY"]:
        return None
    truth = [str(w) for w in subject]
    if truth in (["TRUE"], ["FALSE"]):
        if texts in (["TRUE"], ["FALSE"]):
            return None if texts == truth else ("relation", "eq", ("number", Fraction(0)), ("number", Fraction(1)))
        c = Conditions(chosen, names, classes).whole()
        return c if truth == ["TRUE"] else ("not", c)
    reader = Conditions(subject, names, classes)
    if len(subject) and str(subject[0]) in names.data.conditions and str(subject[0]) not in names.declared:
        return truth_of(reader.whole(), chosen)
    a = reader.expression()
    if not reader.c.done:
        return truth_of(Conditions(subject, names, classes).whole(), chosen)
    c = Conditions(chosen, names, classes)
    c.subject, c.operator = a, "eq"
    k = int(texts[0] == "NOT")
    if texts[k] in SYMBOLS or texts[k] in SPELLED or texts[k] == "IS":  # GnuCOBOL: only the end of a relation
        return c.whole()
    if texts[k] in CLASSES or texts[k] in classes or texts[k] in ("POSITIVE", "NEGATIVE"):
        return c.after(a)
    c.c.i += k
    low = c.expression()
    found: tuple = related(names, "eq", a, low)
    if c.c.skip("THRU", "THROUGH"):
        found = between(names, a, low, c.expression())
    if not c.c.done:
        raise CannotRead(chosen[0].line, "an object of WHEN")
    return ("not", found) if k else found
