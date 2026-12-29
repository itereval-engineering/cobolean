"""The tree of the first reading, brought to the forms of the second one.

Each statement of the tree remembers the word it was read from (`trees.Marked`). What the tree adds around it, such as the loop of
a SEARCH or the test after a READ, has no mark: the way through it tells in which phrase an inner statement stands."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field
from fractions import Fraction

from cobolean.parser.model import Item
from cobolean.parser.trees import mark_of
from cobolean.second_reading.dates import named
from cobolean.second_reading.operands import ANY, REAL, Names, combine, in_argument, negated

#: function of the runtime library -> the COBOL function it stands for
FUNCTIONS = {
    "upper": "UPPER-CASE",
    "lower": "LOWER-CASE",
    "reverse": "REVERSE",
    "trim": "TRIM",
    "trim_left": "TRIM LEADING",
    "trim_right": "TRIM TRAILING",
    "numval": "NUMVAL",
    "numval_c": "NUMVAL-C",
    "numval_c_error": "TEST-NUMVAL-C",
    "test_numval": "TEST-NUMVAL",
    "test_date": "TEST-DATE-YYYYMMDD",
    "fmod": "MOD",
    "frem": "REM",
    "floor": "INTEGER",
    "intpart": "INTEGER-PART",
    "char": "CHAR",
    "ord_": "ORD",
    "integer_of_date": "INTEGER-OF-DATE",
    "integer_of_day": "INTEGER-OF-DAY",
    "date_of_integer": "DATE-OF-INTEGER",
    "sqrt": "SQRT",
    "positive_root": "SQRT",
    "concatenate": "CONCATENATE",
    "fabs": "ABS",
    "fmax": "MAX",
    "fmin": "MIN",
    "current_date": "CURRENT-DATE",
}
#: functions of the library that keep the value of their first argument, or that stop the program
TRANSPARENT = {
    *("within", "cut", "as_picture", "as_picture_rounded", "round_to", "text_to_num", "unedit", "unedit_as", "edit_text", "whole_within", "moved"),
    *("settled", "certain"),  # the other argument bounds the error of a calculation in floating point
}
#: a native field keeps its value modulo one of these
WRAPS = [("number", 2**bits) for bits in (8, 16, 32, 64)]
#: what the first reading may say of the decimals of a division inside the argument of a function
PRECISIONS = [("num", n, 0) for n in range(4)]
TESTS = {"is_numeric": "NUMERIC", "is_numeric_field": "NUMERIC", "is_alpha": "ALPHABETIC", "is_upper": "ALPHABETIC-UPPER", "is_lower": "ALPHABETIC-LOWER"}
#: (kind of the statement, rank of a part that holds statements) -> the phrase of that part
ON = {("effif", 4), ("try", 5), ("callref", 6)}
NOT = {("effif", 3), ("try", 6), ("callref", 7)}


@dataclass(frozen=True)
class Step:
    """On the way to an inner statement: the statement passed, the rank of its part, and its own rank among its neighbours."""

    through: tuple
    part: int
    rank: int


@dataclass
class Node:
    """A statement of the source, as the tree has it. `inner`: the statements inside it, each with the way that leads there."""

    place: int
    made: list[tuple] = field(default_factory=list)
    inner: list[tuple[tuple[Step, ...], Node]] = field(default_factory=list)


class Tree:
    """Reads the tree of one program."""

    def __init__(self, places: dict[int, int], items: list[Item], names: Names, tens: dict[int, int]) -> None:
        """`places`: the word of the source, by identity -> its rank. `tens`: field -> the zeros that P adds after its digits."""
        self.places, self.tens, self.names = places, tens, names
        self.keys: dict[str, int | str] = {x.name: places.get(id(x.at), x.cob if names.is_field(x.cob) else x.name) for x in items}

    def nodes(self, body: list[tuple]) -> list[Node]:
        root = Node(-1)
        self.walk(body, root, ())
        return [n for _, n in root.inner]

    def walk(self, body: list[tuple], around: Node, way: tuple[Step, ...]) -> None:
        for rank, s in enumerate(body):
            at = mark_of(s)
            node, path = around, way
            if at is not None and self.places.get(id(at)) != around.place:
                node, path = self.node(around, way, self.places.get(id(at), -2)), ()
            if node is not around or not way:
                node.made.append(s)
            for part, x in enumerate(s):
                if isinstance(x, list):
                    self.walk(x, node, (*path, Step(s, part, rank)))

    @staticmethod
    def node(around: Node, way: tuple[Step, ...], place: int) -> Node:
        """The statement read there, that may have given several statements of the tree in a row."""
        if around.inner and around.inner[-1][1].place == place and same_way(around.inner[-1][0], way):
            return around.inner[-1][1]
        around.inner.append((way, Node(place)))
        return around.inner[-1][1]

    # -- operands --------------------------------------------------------------------------------
    def operand(self, e: tuple) -> tuple:
        k = e[0]
        if k == "none":
            return ("none",)
        if k == "num":
            return ("number", Fraction(e[1], 10 ** e[2]) if e[2] >= 0 else Fraction(e[1] * 10 ** -e[2]))
        if k == "str":
            return ("text", e[1])
        if k == "fill":
            return ("fill", e[1])
        if k == "load":
            key = self.keys.get(e[2], e[2])
            a = ("field", key, tuple(map(self.operand, e[3])), None)
            return ("digits", a) if key in self.tens and e[1] == "value" else a
        if k in ("add", "sub", "mul", "div", "pow"):
            return self.wrapped(e) or named(self.scaled(combine(k, self.operand(e[1]), self.operand(e[2]))))
        if k == "neg":
            return negated(self.operand(e[1]))
        return self.function(e[1], e[2]) if k == "prim" else ANY

    def scaled(self, a: tuple) -> tuple:
        """The digits of a field with P in its picture, times the power of ten of these P."""
        if a[0] == "mul" and a[1][0] == "digits" and a[2] == ("number", 10 ** self.tens[a[1][1][1]]):
            return a[1][1]
        return a

    def wrapped(self, e: tuple) -> tuple | None:
        """`x` in ((x + 2^63) mod 2^64) - 2^63: a native field read with a sign."""
        half = ("num", 2**63, 0)
        if e[0] == "sub" and e[2] == half and e[1][:2] == ("prim", "fmod") and e[1][2][0][0] == "add" and e[1][2][0][2] == half:
            return self.operand(e[1][2][0][1])
        return None

    def function(self, name: str, arguments: tuple) -> tuple:
        if name in TRANSPARENT:
            return self.operand(arguments[0])
        if name == "overlay" and arguments[0] == arguments[3] and arguments[1] == ("num", 1, 0):  # the program stops if it is too short
            return self.operand(arguments[0])
        given = tuple(map(self.operand, arguments))
        if name == "fmod" and given[1] in WRAPS:
            return ("wrap", *given)
        if name == "real_function" and len(given) == 2 and given[1][0] == "text" and given[1][1] in REAL:
            return ("call", given[1][1], given[0])
        if name == "drawn":
            return ("call", "RANDOM")
        if name == "quotient":
            return combine("div", given[0], given[1])
        if name == "argument_quotient" and arguments[2] in PRECISIONS:
            return in_argument(combine("div", given[0], given[1]))
        if name == "length" and given[0][0] == "part":  # of a part of an item of ANY LENGTH
            return given[0][3]
        if name == "part":
            if given[0][0] == "field" and given[0][3] is None:
                return (*given[0][:3], given[1:])
            return ("part", *given)
        return ("call", FUNCTIONS.get(name, name), *given)

    # -- conditions ------------------------------------------------------------------------------
    def condition(self, c: tuple) -> tuple:
        k = c[0]
        if k == "not":
            return ("not", self.condition(c[1]))
        if k in ("and", "or"):
            return (k, [self.condition(c[1]), self.condition(c[2])])
        if k == "cmp" and c[2][:2] == ("prim", "compare") and c[3] == ("num", 0, 0):
            return ("relation", c[1], *map(self.operand, c[2][2]))
        if k == "cmp":
            return ("relation", c[1], self.operand(c[2]), self.operand(c[3]))
        if k == "test" and c[1][0] == "prim" and c[1][1] in TESTS:
            return ("class", TESTS[c[1][1]], self.operand(c[1][2][0]))
        if k == "test" and c[1][:2] == ("prim", "is_class"):
            return ("class", "", self.operand(c[1][2][0]))
        return ANY

    def assignments(self, made: list[tuple]) -> Iterator[tuple[int | str, tuple, str, tuple, tuple]]:
        """(field, subscripts, how, value, the expression of the tree) for each field that the statement sets."""
        for s in made:
            if s[0] in ("assign", "try"):
                yield self.keys.get(s[2], s[2]), tuple(map(self.operand, s[3])), s[1], self.operand(s[4]), s[4]
            for x in s:
                if isinstance(x, list):
                    yield from self.assignments([y for y in x if mark_of(y) is None])


def same_way(a: tuple[Step, ...], b: tuple[Step, ...]) -> bool:
    return len(a) == len(b) and all(x.through is y.through and x.part == y.part for x, y in zip(a, b, strict=True))


def phrase_of(way: tuple[Step, ...]) -> str:
    """ON or NOT: the phrase of a statement that the way enters."""
    for step in way:
        if (step.through[0], step.part) in ON:
            return "ON"
        if (step.through[0], step.part) in NOT:
            return "NOT"
    last = [s for s in way if s.through[0] == "if"]
    return "" if not last else "ON" if last[0].part == 2 else "NOT"
