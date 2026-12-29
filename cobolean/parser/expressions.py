"""Arithmetic expressions and functions."""

from __future__ import annotations

import os
from datetime import datetime, timezone

from cobolean.ibm_functions import whole_arguments
from cobolean.parser.constants import FUNCTION_SCALE, computed_like_fields, past_64_bits
from cobolean.parser.dates import day_of_integer
from cobolean.parser.floats import as_written
from cobolean.parser.model import FIG, ZONED
from cobolean.parser.quotients import OPERATIONS, REAL_FUNCTIONS, completed, divided, may_be_by_zero
from cobolean.parser.state import ParserState, like_compute, outside_compute
from cobolean.parser.trees import above_zero, largest, literal, made_of, numlit, subterms
from cobolean.source import Unsupported

START = datetime.now().astimezone()  # the same for all the WHEN-COMPILED of a translation


def translation_time() -> str:
    """FUNCTION WHEN-COMPILED: the time of the translation, or the one that SOURCE_DATE_EPOCH sets for a build that can be repeated."""
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    now = datetime.fromtimestamp(int(epoch), timezone.utc) if epoch else START
    return now.strftime("%Y%m%d%H%M%S00%z")


class ExpressionParser(ParserState):
    """Arithmetic expressions and functions."""

    computing = False  # in the expression of a COMPUTE, or in an argument, outside subscripts

    def expr(self) -> tuple:
        e = self.term()
        while self.at("+", "-"):
            if self.argument and self.token().before == ",":
                break  # MAX(A, -3): the sign of another argument
            if self.argument and self.token().before == " ":
                raise self.bad("argument of a function followed by a signed number")
            op = self.next().text
            r = self.term()
            e = self.fold("add" if op == "+" else "sub", e, r)
        return e

    def fold(self, op: str, a: tuple, b: tuple) -> tuple:
        # GnuCOBOL 3.1.2 folds whole constants at compile time in 64 bits
        if literal(a) and literal(b) and not self.ibm:
            whole = a[0] == b[0] == "num" and a[2] == b[2] == 0
            if whole and op == "div" and b[1] and max(abs(a[1]), abs(b[1])) < 10**17:
                return ("num", a[1] // b[1], 0) if a[1] % b[1] == 0 else (op, a, b)
            if whole and op != "div" and op != "pow":
                v = {"add": a[1] + b[1], "sub": a[1] - b[1], "mul": a[1] * b[1]}[op]
                if abs(v) < 10**17:
                    return ("num", v, 0)
            if not self.computing or not computed_like_fields(op, a, b) or past_64_bits(op, a, b):
                raise Unsupported("operation between constants", self.t[self.i - 1].line)
        return (op, a, b)

    def term(self) -> tuple:
        e = self.power()
        while self.at("*", "/"):
            op = self.next().text
            e = self.fold("mul" if op == "*" else "div", e, self.power())
        return e

    def power(self) -> tuple:
        e = self.operand()
        if self.opt("**"):
            e = self.fold("pow", e, self.operand())
            if self.at("**"):  # GnuCOBOL starts from the right; IBM starts from the left
                raise self.bad("powers without parentheses")
        return e

    def value(self) -> tuple[tuple, tuple]:
        """Any operand -> (kind, payload): kinds num (expression), str, fill, ref, textexpr."""
        t = self.peek()
        if t is None:
            raise self.bad("syntax")
        u = self.up()
        if t.kind == "str":
            self.next()
            return ("str", self.concat(t.text)[1])  # ty: ignore[invalid-explicit-return]
        if t.kind == "num" or u in ("+", "-"):
            sg = ""
            if u in ("+", "-"):
                sg = self.next().text
                t = self.peek()
                if t.kind != "num":  # ty: ignore[missing-union-attribute]
                    self.i -= 1
                    return ("expr", self.expr())  # ty: ignore[invalid-explicit-return]
            self.next()
            _, v, s = numlit(t.text)  # ty: ignore[missing-union-attribute]
            return ("num", self.signed(sg, v), s, sg + (t.raw or t.text))  # ty: ignore[invalid-explicit-return, missing-union-attribute]
        if u == "ALL":
            self.next()
            n = self.next()
            if n.kind != "str" and n.text not in FIG:
                raise Unsupported("ALL", n.line)
            v = ("fill", n.text if n.kind == "str" else FIG[n.text])
            if n.kind == "str":
                self.all_literal = v
            return v  # ty: ignore[invalid-explicit-return]
        if u in FIG:
            self.next()
            return ("fill", FIG[u])  # ty: ignore[invalid-explicit-return]
        if self.ibm and u in ("NULL", "NULLS") and u not in self.p.by:
            self.next()
            return ("fill", "\0")  # ty: ignore[invalid-explicit-return]
        if u == "FUNCTION" and self.up(1) == "MODULE-ID" and not self.ibm:
            self.i += 2
            return ("str", self.program_id)  # ty: ignore[invalid-explicit-return]
        if u == "FUNCTION" or self.bare_function():
            e, ty = self.function()
            return ("expr" if ty == "num" else "text", e)  # ty: ignore[invalid-explicit-return]
        if u == "LENGTH" and self.up(1) == "OF" and "LENGTH" not in self.p.by:
            return ("expr", self.operand())  # ty: ignore[invalid-explicit-return]
        return ("ref", self.ref())  # ty: ignore[invalid-explicit-return]

    # value -> tree, as characters / as a number
    def as_text(self, v: tuple, line: int) -> tuple:
        k = v[0]
        if k in ("str", "fill"):
            return (k, v[1])
        if k == "text":
            return v[1]
        if k == "num":
            if v[2] or v[1] < 0 or v[3][:1] == "+":
                raise Unsupported("decimal literal as text", line)
            return ("str", as_written(v, line))
        if k == "ref":
            it, subs, rm = v[1]
            if self.is_num(v[1]):
                return ("load", "digits", it.name, tuple(subs))
            return self.load(v[1], "text")
        raise Unsupported("numeric expression as text", line)

    def as_bytes(self, v: tuple, line: int, raw: bool = False) -> tuple:
        """`raw`: a binary or packed field gives its bytes, as GnuCOBOL does in STRING."""
        if v[0] == "ref" and self.is_num(v[1]):
            if v[1][0].kind[4] not in ZONED and not (raw and not self.ibm):
                raise Unsupported("STRING/INSPECT of COMP", line)
            return self.load(v[1], "text") if v[1][2] else ("load", "text", v[1][0].name, tuple(v[1][1]))
        return self.as_text(v, line)

    @staticmethod
    def constant_length(v) -> tuple:
        """In STRING, the LENGTH of a field of a fixed size is a numeric literal."""
        return ("str", str(v[1][1])) if v[0] == "expr" and v[1][0] == "num" and not v[1][2] and v[1][1] >= 0 else v

    FUNCS = {
        "UPPER-CASE": ("upper", 1, "text"),
        "LOWER-CASE": ("lower", 1, "text"),
        "REVERSE": ("reverse", 1, "text"),
        "TRIM": ("trim", 1, "text"),
        "NUMVAL": ("numval", 1, "num"),
        "NUMVAL-C": ("numval_c", 1, "num"),
        "TEST-NUMVAL-C": ("numval_c_error", 1, "num"),
        "MOD": ("fmod", 2, "num"),
        "INTEGER": ("floor", 1, "num"),
        "INTEGER-PART": ("intpart", 1, "num"),
        "CHAR": ("char", 1, "text"),
        "INTEGER-OF-DATE": ("integer_of_date", 1, "num"),
        "INTEGER-OF-DAY": ("integer_of_day", 1, "num"),
        "SQRT": ("sqrt", 1, "num"),
        "DATE-OF-INTEGER": ("date_of_integer", 1, "num"),
        "DAY-OF-INTEGER": ("day_of_integer", 1, "num"),
        "TEST-DATE-YYYYMMDD": ("test_date", 1, "num"),
        "TEST-NUMVAL": ("test_numval", 1, "num"),
        "CONCATENATE": ("concatenate", 0, "text"),
        "CONCAT": ("concatenate", 0, "text"),
        "STORED-CHAR-LENGTH": ("length", 1, "num"),
        "ABS": ("fabs", 1, "num"),
        "REM": ("frem", 2, "num"),
        "ORD": ("ord_", 1, "num"),
        "CURRENT-DATE": ("current_date", 0, "text"),
        "WHEN-COMPILED": ("", 0, "text"),
        **dict.fromkeys(REAL_FUNCTIONS, ("real_function", 1, "num")),
    }
    CONSTANTS = {"PI": 3141592653589793238462643383279502884, "E": 2718281828459045235360287471352662497}

    def bare_function(self) -> bool:
        u = self.up()
        return self.p.intrinsic and u not in self.p.by and (u in self.FUNCS or u in ("LENGTH", "BYTE-LENGTH", "MAX", "MIN") and self.up(1) == "(")

    def sum_function(self, ln: int) -> tuple:
        self.need("(")
        total = self.number_argument(ln)
        while not self.opt(")"):
            total = self.fold("add", total, self.number_argument(ln))
        if literal(total):
            raise Unsupported("FUNCTION SUM of constants", ln)  # shown as a field of nine digits, not as a number
        return total

    def extreme(self, name: str, ln: int) -> tuple:
        """MAX, MIN, RANGE (their difference) and MIDRANGE (half of their sum)."""
        args = []
        self.need("(")
        while not self.opt(")"):
            args.append(self.number_argument(ln))
        largest, smallest = ("prim", "fmax", tuple(args)), ("prim", "fmin", tuple(args))
        if name == "MIDRANGE":
            return ("mul", ("add", largest, smallest), ("num", 5, 1))
        return {"MAX": largest, "MIN": smallest, "RANGE": ("sub", largest, smallest)}[name]

    @like_compute
    def number_argument(self, ln: int, name: str = "") -> tuple:
        """An arithmetic expression, argument of a function."""
        e = self.inside(True)
        if not self.ibm:
            e = divided(e, ln)
            self.by_zero |= any(map(may_be_by_zero, subterms(e)))
            if name == "CHAR" and e[0] != "num" and largest(e, lambda x: self.by_name()[x].kind) > 2**32:
                return ("prim", "within", (e, ("num", 9, 0)))  # GnuCOBOL drops the bits above 32: the program stops before
        return e

    @outside_compute
    def text_argument(self, ln: int, name: str) -> tuple:
        v = self.value()
        if v[0] == "fill" and v[1] != " " and not self.ibm:  # still a figurative constant in GnuCOBOL
            raise Unsupported("FUNCTION of a figurative constant", ln)
        if self.FUNCS[name][0] == "concatenate" and not self.ibm:
            return self.as_bytes(v, ln, raw=True)
        if v[0] == "ref" and self.is_num(v[1]) and (v[1][0].kind[2] or v[1][0].kind[3] or v[1][0].kind[4] != "disp"):
            raise Unsupported("FUNCTION " + name + " of a number", ln)  # the result is still a number, with its sign
        return self.as_text(v, ln)

    def function(self) -> tuple[tuple, str]:
        e, ty = self.function_called()
        if e[0] in OPERATIONS:
            self.p.from_functions.add(e)
        return e, ty

    def function_called(self) -> tuple[tuple, str]:
        ln = self.line
        before = self.t[self.i - 1].text
        self.opt("FUNCTION")  # left out after FUNCTION ALL INTRINSIC
        name = self.next().text
        if name in ("LENGTH", "BYTE-LENGTH"):
            self.need("(")
            v = self.value()
            self.need(")")
            if v[0] == "str":
                return ("num", len(v[1]), 0), "num"
            if v[0] == "ref" and v[1][2] is None:
                return self.present_size(v[1][0], ln), "num"
            return ("prim", "length", (self.as_text(v, ln),)), "num"
        if name in ("MAX", "MIN") or name in ("RANGE", "MIDRANGE") and not self.ibm:
            return self.extreme(name, ln), "num"
        if name in self.CONSTANTS and not self.ibm:
            return ("num", self.CONSTANTS[name], FUNCTION_SCALE), "num"
        if name == "SUM" and not self.ibm:
            return self.sum_function(ln), "num"
        if name == "RANDOM":
            return self.random(ln), "num"
        if name not in self.FUNCS or name in ("DAY-OF-INTEGER", *REAL_FUNCTIONS) and self.ibm:
            raise Unsupported("FUNCTION " + name, ln)
        fn, n, ty = self.FUNCS[name] if name != "SQRT" or not self.ibm else ("positive_root", 1, "num")
        args = []
        if n or fn == "concatenate":
            self.need("(")
            while not self.at(")"):
                if name == "TRIM" and self.at("LEADING", "TRAILING"):
                    fn = "trim_left" if self.next().text == "LEADING" else "trim_right"
                    continue
                if ty == "text" and name != "CHAR" or name in ("NUMVAL", "NUMVAL-C", "ORD", "TEST-NUMVAL", "TEST-NUMVAL-C", "STORED-CHAR-LENGTH"):
                    args.append(self.text_argument(ln, name))
                else:
                    args.append(self.number_argument(ln, name))
            self.next()
            if n and len(args) != n:
                raise Unsupported("FUNCTION " + name + " arguments", ln)
        if name in ("MOD", "REM") and self.ibm:
            args = whole_arguments(name, args, self.by_name(), ln)
        args = completed(name, args)
        if name == "TEST-NUMVAL-C" or self.ibm and name == "TEST-NUMVAL":  # the position of the error is not modelled
            save = self.i
            zero = self.relop() in ("eq", "ne") and self.next().text in ("0", "ZERO", "ZEROS", "ZEROES")
            if not zero or before not in ("IF", "AND", "OR", "NOT", "(", "WHEN", "UNTIL") or self.at("+", "-", "*", "/", "**"):
                raise Unsupported("FUNCTION " + name, ln)
            self.i = save
        e = ("str", translation_time()) if name == "WHEN-COMPILED" else day_of_integer(args[0]) if name == "DAY-OF-INTEGER" else ("prim", fn, tuple(args))
        if self.at("(") and ty == "text":
            if made_of(e, "digits"):
                raise Unsupported("part of a FUNCTION of a number", ln)
            self.next()
            a = self.expr()
            self.need(":")
            if self.at(")"):
                raise self.bad("function refmod without length")
            b = self.expr()
            self.need(")")
            e = ("prim", "part", (e, a, b))
        return above_zero(e) if name == "INTEGER-OF-DAY" and self.ibm else e, ty

    # -- conditions ----------------------------------------------------------------------------
    RELS = {"=": "eq", "EQUAL": "eq", "EQUALS": "eq", ">": "gt", "GREATER": "gt", "<": "lt", "LESS": "lt", ">=": "ge", "<=": "le", "<>": "ne", "EXCEEDS": "gt"}
    NEG = {"eq": "ne", "ne": "eq", "lt": "ge", "ge": "lt", "gt": "le", "le": "gt"}
