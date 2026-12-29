"""Operands and arithmetic expressions, in a form that both readings can be brought to.

("number", v)  ("text", s)  ("fill", s)      literals, and a figurative constant or ALL
("field", key, subscripts, part)             `key`: the place of its entry, or the name of an index or a register
("add" "sub" "mul" "div" "pow", a, b)  ("quotient", a, b): "div" in the argument of a function  ("neg", a)  ("call", name, *arguments)
("any",)                                     a value that the second reading does not compute"""

from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction

from cobolean.cics_options import RESP
from cobolean.second_reading.linage import COUNTER, page_of
from cobolean.second_reading.pictures import FLOATING
from cobolean.second_reading.records import FIGURATIVE, Data, Field
from cobolean.second_reading.words import CannotRead, Cursor, Word

ANY = ("any",)
#: fields that the compiler declares
REGISTERS = {"RETURN-CODE", "SORT-RETURN", "TALLY", "NUMBER-OF-CALL-PARAMETERS", "WHEN-COMPILED", "COB-CRT-STATUS", "CRT-STATUS"}
OPERATORS = {"+": (1, "add"), "-": (1, "sub"), "*": (2, "mul"), "/": (2, "div"), "**": (3, "pow")}
#: the functions of a real number: one argument, and a result that is almost never exact
REAL = {"EXP", "EXP10", "LOG", "LOG10", "SIN", "COS", "TAN", "ASIN", "ACOS", "ATAN"}
#: functions that a program may call without the word FUNCTION, after FUNCTION ALL INTRINSIC
WITHOUT_WORD = REAL | set(
    """ABS BYTE-LENGTH CHAR CONCAT CONCATENATE CURRENT-DATE DATE-OF-INTEGER INTEGER INTEGER-OF-DATE INTEGER-OF-DAY INTEGER-PART LENGTH LOWER-CASE MAX
    MIN MOD NUMVAL NUMVAL-C ORD REM REVERSE SQRT STORED-CHAR-LENGTH TEST-DATE-YYYYMMDD TEST-NUMVAL TEST-NUMVAL-C TRIM UPPER-CASE""".split()
)
#: functions without arguments
ALONE = {"CURRENT-DATE", "PI", "E", "WHEN-COMPILED", "MODULE-ID", "RANDOM", "MODULE-DATE", "MODULE-TIME", "MODULE-CALLER-ID"}


CONSTANTS = {"PI": "3.141592653589793238462643383279502884", "E": "2.718281828459045235360287471352662497"}


class Written(Fraction):
    """A literal, with the decimals that it is written with: GnuCOBOL does not compare 2.0 as it does 2."""

    decimals = 0

    def __neg__(self) -> Written:
        a = Written(-Fraction(self))
        a.decimals = self.decimals
        return a


def number(text: str) -> tuple:
    a = Written(text if text[:1] != "." else "0" + text)
    a.decimals = len(text.partition(".")[2])
    return ("number", a)


def past_decimals(raw: str) -> bool:
    """1.0E3: the exponent is greater than the number of decimals."""
    before, _, exponent = raw.upper().replace(",", ".").partition("E")
    return bool(exponent) and int(exponent) > len(before.partition(".")[2])


def combine(op: str, a: tuple, b: tuple) -> tuple:
    """An operation; between two numbers, its exact result."""
    a, b = (("number", Fraction(0)) if x == ("fill", "0") else x for x in (a, b))
    if a[0] == b[0] == "number":
        x, y = a[1], b[1]
        if op in ("add", "sub", "mul"):
            return ("number", {"add": x + y, "sub": x - y, "mul": x * y}[op])
        if op == "div" and y:
            return ("number", x / y)
        if op == "pow" and y.denominator == 1 and 0 <= y < 40:
            return ("number", x ** int(y))
    return (op, a, b)


def in_argument(a: tuple) -> tuple:
    """GnuCOBOL gives 0 for a division by zero in the argument of a function, and an error elsewhere: they differ, but by a constant."""
    return ("quotient", *a[1:]) if a[0] == "div" and (a[2][0] != "number" or not a[2][1]) else a


def negated(a: tuple) -> tuple:
    return ("number", -a[1]) if a[0] == "number" else ("neg", a)


def constant(words: list[Word], line: int) -> list[Word]:
    """The value of a level 78: a literal, or the result of a calculation on whole numbers."""
    if len(words) == 1 or len(words) == 2 and words[1].kind == "num" and str(words[0]) in ("+", "-"):
        return words
    e = Operands(Cursor(words), Names(Data())).expression()
    if e[0] != "number" or e[1].denominator != 1:
        raise CannotRead(line, "the value of a constant")
    return [Word(str(e[1]), line, "num", words[0].place)]


class Names:
    """What a name stands for."""

    def __init__(self, data: Data, intrinsic: bool = False, outside: Callable[[str], bool] = lambda name: False) -> None:
        """`outside`: names that CICS or SQL declare, which only the first reading sees."""
        self.data, self.intrinsic, self.outside = data, intrinsic, outside
        self.indexes = {x for f in data.fields for x in f.indexes}
        self.ibm = False
        numbers = [f for f in data.fields if f.shape.category == "number"]
        self.floats: dict[int | str, str] = {f.place: f.shape.storage for f in numbers if f.shape.storage in FLOATING.values()}
        self.groups: set[int | str] = {f.place for f in data.fields if f.shape.category == "group"} if self.floats else set()
        #: the digits of the fields without decimals
        self.whole: dict[int | str, int] = {f.place: f.shape.digits for f in numbers if not f.shape.decimals and f.shape.storage != "index"}
        self.pages = {name: page for name, fd in data.described.items() if (page := page_of(fd))}
        self.program = ""  # its name, as the source writes it
        self.declared = {f.name for f in data.fields if f.name != "FILLER"}

    def is_field(self, name: str) -> bool:
        return name in self.declared or name in self.indexes or name in REGISTERS or self.outside(name) or name == COUNTER and len(self.pages) == 1

    def is_added(self, key: int | str) -> bool:
        """A field that only the tree of the first reading has."""
        return isinstance(key, str) and not self.is_field(key)

    def find(self, name: str, around: list[str], line: int) -> Field | str:
        found = self.data.named(name, around)
        if len(found) == 1:
            return found[0]
        if not found and self.is_field(name):
            return name
        raise CannotRead(line, f"{len(found) or 'no'} fields are named {name}")


class Operands:
    """Reads operands at a cursor."""

    def __init__(self, cursor: Cursor, names: Names) -> None:
        self.c, self.names = cursor, names
        self.arguments = 0  # the functions whose arguments are being read

    # -- fields ----------------------------------------------------------------------------------
    def reference(self) -> tuple[Field | str, tuple, tuple | None]:
        """name [OF group]... [(subscripts)] [(start:length)]"""
        c = self.c
        word, around = c.take(), []
        if word.kind != "word":
            raise CannotRead(word.line, f"a field is expected, not {word.text}")
        while c.see() in ("OF", "IN"):
            c.i += 1
            around.append(c.take().text)
        f = self.names.find(word.text, around, word.line)
        subscripts: list[tuple] = []
        part = None
        while c.see() == "(" and part is None:
            colon = self.has_colon()
            if not colon and (subscripts or not isinstance(f, Field) or not f.dimensions()):
                break
            c.i += 1
            if colon:
                start = self.expression()
                c.expect(":")
                part = start, None if c.see() == ")" else self.expression()
            else:
                while c.see() != ")":
                    subscripts.append(self.expression(listed=True))
            c.expect(")")
        return f, tuple(subscripts), part

    def has_colon(self) -> bool:
        """Whether the parentheses that open here hold a part and not subscripts."""
        depth, k = 0, 0
        while self.c.kind(k):
            depth += {"(": 1, ")": -1}.get(self.c.see(k), 0)
            if not depth:
                return False
            if depth == 1 and self.c.see(k) == ":":
                return True
            k += 1
        return False

    def field(self) -> tuple:
        f, subscripts, part = self.reference()
        if part and part[1] is None:
            size: tuple = ("number", Fraction(f.size + 1)) if isinstance(f, Field) and not f.any_length and not variable(f) else ANY
            part = part[0], combine("sub", size, part[0]) if size != ANY else ANY
        return ("field", f.place if isinstance(f, Field) else f, subscripts, part)

    # -- expressions -----------------------------------------------------------------------------
    def expression(self, least: int = 1, listed: bool = False) -> tuple:
        """`listed`: after a comma, a sign starts the next element of the list."""
        a = self.operand()
        while (op := OPERATORS.get(self.c.see())) and op[0] >= least:
            if listed and op[0] == 1 and self.c.words[self.c.i].spaced:
                break
            self.c.i += 1
            a = combine(op[1], a, self.expression(op[0] + 1, listed))
            a = in_argument(a) if self.arguments and not self.names.ibm else a
        return a

    def operand(self, moved: bool = False) -> tuple:
        """One operand, with its sign and its parentheses. `moved`: of MOVE or VALUE, the only ones where GnuCOBOL always takes 1.0E3
        for 1000, and not for 10. A constant of level 78 brings such a literal anywhere."""
        c = self.c
        kind, u = c.kind(), c.see()
        if kind == "num":
            word = c.take()
            if not moved and past_decimals(word.raw):
                raise CannotRead(word.line, f"{word.raw} outside MOVE and VALUE")
            return number(word.text.replace(",", "."))
        if kind == "str":
            return self.text()
        if u in ("+", "-"):
            c.i += 1
            a = self.operand(moved)
            return a if u == "+" else negated(a)
        if u == "(":
            c.i += 1
            a = self.expression()
            c.expect(")")
            return a
        if u == "ALL":
            c.i += 1
            return ("fill", self.text()[1] if c.kind() == "str" else FIGURATIVE[c.take().text])
        if u in FIGURATIVE and u not in self.names.declared:
            c.i += 1
            return ("fill", FIGURATIVE[u])
        if u in ("LENGTH", "ADDRESS") and c.see(1) == "OF" and u not in self.names.declared:
            c.i += 2
            a = self.operand()
            return self.length(a) if u == "LENGTH" else ("call", "ADDRESS", a)
        if u in ("DFHRESP", "DFHVALUE") and c.see(1) == "(":
            name = c.see(2)
            c.i += 4
            return ("number", Fraction(RESP[name])) if u == "DFHRESP" else ("field", f"DFHVALUE-{name}", (), None)
        if u == "FUNCTION" or self.names.intrinsic and u in WITHOUT_WORD and u not in self.names.declared:
            c.skip("FUNCTION")
            return self.function()
        return self.field()

    def text(self) -> tuple:
        s = self.c.take().text
        while self.c.see() == "&":
            self.c.i += 1
            s += self.c.take().text
        return ("text", s)

    def length(self, a: tuple) -> tuple:
        """The size of an operand, when the source tells it."""
        if a[0] == "text":
            return ("number", Fraction(len(a[1])))
        if a[0] == "call":
            return ("call", "length", a)
        f = next((x for x in self.names.data.fields if a[0] == "field" and x.place == a[1]), None)
        return ("number", Fraction(f.size)) if f and not a[3] and not f.any_length and not variable(f) else ANY

    def function(self) -> tuple:
        c = self.c
        name = c.take().text
        arguments: list[tuple] = []
        if name not in ALONE or name == "RANDOM":
            if c.skip("("):
                self.arguments += 1
                while c.see() != ")":
                    if name == "TRIM" and c.see() in ("LEADING", "TRAILING"):
                        name = f"TRIM {c.take().text}"
                        continue
                    arguments.append(self.expression(listed=True))
                c.expect(")")
                self.arguments -= 1
        if name in REAL and len(arguments) != 1:
            raise CannotRead(c.line, f"FUNCTION {name} with {len(arguments)} arguments")
        if name in ("LENGTH", "BYTE-LENGTH"):
            return self.length(arguments[0])
        if name == "MODULE-ID":
            return ("text", self.names.program)
        if name in CONSTANTS:
            return ("number", Fraction(CONSTANTS[name]))
        if name == "STORED-CHAR-LENGTH":
            return ("call", "length", ("call", "TRIM TRAILING", *arguments))
        e: tuple = combined(name, arguments) or ("call", name, *arguments)
        if name == "WHEN-COMPILED" or name == "RANDOM" and arguments:
            e = ANY
        if c.see() == "(" and self.has_colon():
            c.i += 1
            start = self.expression()
            c.expect(":")
            size = self.expression() if c.see() != ")" else ANY
            e = ("part", e, start, size) if e != ANY else ANY
            c.expect(")")
        return e


def combined(name: str, arguments: list[tuple]) -> tuple | None:
    """The functions that the first reading writes with operators."""
    if name in ("SUM", "MEAN"):
        total = arguments[0]
        for x in arguments[1:]:
            total = combine("add", total, x)
        return total if name == "SUM" else combine("div", total, ("number", Fraction(len(arguments))))
    if name in ("RANGE", "MIDRANGE"):
        high, low = ("call", "MAX", *arguments), ("call", "MIN", *arguments)
        return ("sub", high, low) if name == "RANGE" else ("div", ("add", high, low), ("number", Fraction(2)))
    return None


def variable(f: Field) -> bool:
    """A table OCCURS DEPENDING ON is in it."""
    return any(x.depending or variable(x) for x in f.children)
