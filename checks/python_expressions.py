"""The expressions of runtimes/python/cobolrt.py, rewritten in Lean for python_library.py.

What is not known here stops the reader: nothing is guessed."""

import ast
from typing import NoReturn

INT, BOOL, STR, NUM, FORMAT, PAIR = "Int", "Bool", "String", "Dec", "Format", "Int × Int"
#: the functions, in order, with the types of their parameters and of their result; all may also stop
FUNCTIONS: dict[str, tuple[list[str], str]] = {
    "_tdiv": ([INT, INT], INT),
    "_chop": ([INT, INT], INT),
    "_tidy": ([INT, INT], PAIR),
    "_near": ([INT, INT], INT),
    "_round": ([INT, INT, INT], PAIR),
    "_fits": ([FORMAT, INT], BOOL),
    "_kept": ([FORMAT, INT, INT, STR], INT),
    "_put_num": ([FORMAT, INT], "Octets"),
    "_get_num": ([FORMAT, "Octets"], INT),
    "div": ([NUM, NUM], NUM),
    "argument_quotient": ([NUM, NUM, INT], NUM),
    "quotient": ([NUM, NUM, INT], NUM),
    "_low_digits": ([INT, INT, INT], NUM),
    "as_picture": ([NUM, INT, INT], NUM),
    "as_picture_rounded": ([NUM, INT, INT], NUM),
    "cut": ([NUM, INT, INT], NUM),
    "remainder": ([NUM, NUM, INT], NUM),
    "power": ([NUM, NUM], NUM),
    "_cmpdec": ([NUM, NUM], INT),
    "floor": ([NUM], NUM),
    "intpart": ([NUM], NUM),
    "round_to": ([NUM, INT, STR], NUM),
    "within": ([NUM, INT], NUM),
    "whole_within": ([NUM, INT, INT], NUM),
    "fabs": ([NUM], NUM),
    "fmod": ([NUM, NUM], NUM),
    "frem": ([NUM, NUM], NUM),
}
CONSTANTS = ("QUOTIENT_DECIMALS", "MAX_EXPONENT")
#: the attributes of a PICTURE that the functions read
ATTRIBUTES = {"digits": INT, "scale": INT, "size": INT, "signed": BOOL, "usage": STR}
OPERATIONS = {ast.FloorDiv: "floordiv", ast.Mod: "mod", ast.Pow: "pow"}  # they can raise
PLAIN = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*"}
COMPARISONS = {ast.Eq: "=", ast.NotEq: "≠", ast.Lt: "<", ast.LtE: "≤", ast.Gt: ">", ast.GtE: "≥"}
#: what Semantics.lean defines: a local name of Python may not hide it
RESERVED = {
    *("num", "dec", "floordiv", "mod", "pow", "divmod", "loop", "lookup", "absolute", "bitLength", "ofBool", "decide", "pure", "max", "fuel", "z"),
    *("item", "byteAt", "textAt", "slice", "setByte", "popByte", "oneByte", "byteIn", "placeOf", "charIn", "translate", "toBytes", "fromBytes"),
    *("textDigits", "byteDigits", "textInt", "bytesInt", "decode", "encode", "str", "rjust", "zfill", "lstrip", "hex", "fromHex", "isInt", "isDecimal"),
    *("truthy", "asInt", "held", "decimal", "scaleb", "decimalText", "quantize", "fixed", "strValue", "get", "lift", "memory", "setMemory"),
    *("lastBytes", "lastValue", "setLastBytes", "setLastValue", "some", "none", "true", "false", "fun", "do", "let"),
}
Typed = tuple[str, str]  # Lean text, type


class Unknown(Exception):
    pass


def lean_name(name: str) -> str:
    return "py_" + name.lstrip("_")


class Expressions:
    """One function. A calculation that can raise becomes a step before the expression that uses it."""

    def __init__(self, name: str, node: ast.FunctionDef) -> None:
        self.name, self.node = name, node
        kinds, self.result = self.signature(name)
        parameters = [a.arg for a in node.args.args]
        if len(parameters) != len(kinds) or node.args.defaults or node.args.vararg or node.args.kwonlyargs:
            self.stop(node, "parameters")
        self.parameters = dict(zip(parameters, kinds, strict=True))
        self.count = 0
        self.within = 0  # more than 0 in an expression that is only evaluated in some cases
        called = {x.func.id for x in ast.walk(node) if isinstance(x, ast.Call) and isinstance(x.func, ast.Name)}
        for x in ast.walk(node):
            if isinstance(x, ast.Name | ast.arg):
                name = x.arg if isinstance(x, ast.arg) else x.id
                stored = isinstance(x, ast.arg) or isinstance(x.ctx, ast.Store)
                if stored and (name in RESERVED or name[:1] in "tv" and name[1:].isdigit() or name.startswith("py_") or name in FUNCTIONS and name in called):
                    self.stop(x, "name")

    def signature(self, name: str) -> tuple[list[str], str]:
        return FUNCTIONS[name]

    def stop(self, node: ast.AST, why: str) -> NoReturn:
        raise Unknown(f"{self.name}, line {getattr(node, 'lineno', '?')}: {why}: {ast.unparse(node)[:80]}")

    # -- expressions

    def step(self, text: str, steps: list[str]) -> str:
        self.count += 1
        steps.append(f"let t{self.count} ← {text}")
        return f"t{self.count}"

    def inner(self, node: ast.expr, known: dict[str, str]) -> tuple[Typed, str]:
        """An expression that is only evaluated in some cases: its value, and the text of its calculation."""
        steps: list[str] = []
        self.within += 1
        text, kind = self.value(node, known, steps)
        self.within -= 1
        return (text, kind), "(do " + "; ".join([*steps, f"pure ({text})"]) + ")"

    def inner_as(self, node: ast.expr, wanted: str, known: dict[str, str]) -> str:
        """The same for a type given in advance."""
        steps: list[str] = []
        self.within += 1
        text = self.as_type(node, wanted, known, steps)
        self.within -= 1
        return "(do " + "; ".join([*steps, f"pure ({text})"]) + ")"

    def common(self, node: ast.expr, kind: str, other: str) -> str:
        """The type of a value that is of one type or of the other."""
        self.stop(node, f"two types, {kind} and {other}")

    def integer(self, node: ast.expr, known: dict[str, str], steps: list[str]) -> str:
        """In Python True is 1."""
        text, kind = self.value(node, known, steps)
        if kind == BOOL:
            return f"(ofBool {text})"
        if kind != INT:
            self.stop(node, f"a whole number is expected, not {kind}")
        return text

    def truth(self, node: ast.expr, known: dict[str, str], steps: list[str]) -> str:
        text, kind = self.value(node, known, steps)
        if kind == INT:
            return f"(decide ({text} ≠ 0))"
        if kind != BOOL:
            self.stop(node, f"a condition is expected, not {kind}")
        return text

    def value(self, node: ast.expr, known: dict[str, str], steps: list[str]) -> Typed:
        match node:
            case ast.Constant(value=bool(v)):
                return str(v).lower(), BOOL
            case ast.Constant(value=int(v)):
                return f"({v} : Int)", INT
            case ast.Constant(value=str(v)) if v.isprintable() and not set(v) & set('"\\'):
                return f'"{v}"', STR
            case ast.Name(id=x) if x in known or x in CONSTANTS:
                return x, known.get(x, INT)
            case ast.Attribute(value=ast.Name(id=x), attr=a) if known.get(x) == FORMAT and a in ATTRIBUTES:
                return f"{x}.{a}", ATTRIBUTES[a]
            case ast.UnaryOp(op=ast.USub(), operand=x):
                return f"(-{self.integer(x, known, steps)})", INT
            case ast.UnaryOp(op=ast.Not(), operand=x):
                return f"(!{self.truth(x, known, steps)})", BOOL
            case ast.BinOp(left=x, op=op, right=y):
                a, b = self.integer(x, known, steps), self.integer(y, known, steps)
                if type(op) in PLAIN:
                    return f"({a} {PLAIN[type(op)]} {b})", INT
                if type(op) in OPERATIONS:
                    return self.step(f"{OPERATIONS[type(op)]} {a} {b}", steps), INT
            case ast.Compare():
                return self.comparison(node, known, steps)
            case ast.BoolOp(op=op, values=values):
                return self.both(op, values, known, steps)
            case ast.IfExp(test=c, body=x, orelse=y):
                condition = self.truth(c, known, steps)
                ((_, kind), a), ((_, other), b) = self.inner(x, known), self.inner(y, known)
                if kind != other:
                    kind = self.common(node, kind, other)
                    a, b = self.inner_as(x, kind, known), self.inner_as(y, kind, known)
                return self.step(f"(if {condition} then {a} else {b} : R {kind if ' ' not in kind else f'({kind})'})", steps), kind
            case ast.Call(func=ast.Attribute(value=x, attr="bit_length"), args=[], keywords=[]):
                return f"(bitLength {self.integer(x, known, steps)})", INT
            case ast.Call(func=ast.Name(id=f), args=args, keywords=[]) if not any(isinstance(a, ast.Starred) for a in args) or f == "_dec":
                return self.call(node, f, args, known, steps)
            case ast.Subscript(value=ast.Dict(keys=keys, values=values), slice=key):
                return self.chosen(key, keys, values, known, steps)
        self.stop(node, "expression")

    def chosen(self, key: ast.expr, keys: list[ast.expr | None], values: list[ast.expr], known: dict[str, str], steps: list[str]) -> Typed:
        """`{...}[key]`: Python calculates every value of the dictionary first."""
        text, kind = self.value(key, known, steps)
        if kind != STR:
            self.stop(key, "key")
        pairs = []
        for k, v in zip(keys, values, strict=True):
            if not isinstance(k, ast.Constant) or type(k.value) is not str:
                self.stop(key, "key")
            pairs.append(f'("{k.value}", {self.truth(v, known, steps)})')
        return self.step(f"lookup {text} [{', '.join(pairs)}]", steps), BOOL

    def comparison(self, node: ast.Compare, known: dict[str, str], steps: list[str]) -> Typed:
        if len(node.ops) != 1:
            self.stop(node, "chain of comparisons")
        op, right = node.ops[0], node.comparators[0]
        if isinstance(op, ast.In | ast.NotIn) and isinstance(right, ast.Tuple):
            text, kind = self.value(node.left, known, steps)
            others = [self.value(e, known, steps) for e in right.elts]
            if any(k != kind for _, k in others):
                self.stop(node, "two types")
            found = " || ".join(f"{text} == {t}" for t, _ in others)
            return f"({'!' if isinstance(op, ast.NotIn) else ''}({found}))", BOOL
        if type(op) not in COMPARISONS:
            self.stop(node, "comparison")
        a, kind = self.value(node.left, known, steps)
        b, other = self.value(right, known, steps)
        if {kind, other} in ({BOOL}, {INT}) or ({kind, other} == {STR} and isinstance(op, ast.Eq | ast.NotEq)):
            return f"(decide ({a} {COMPARISONS[type(op)]} {b}))", BOOL
        self.stop(node, "two types")

    def both(self, op: ast.boolop, values: list[ast.expr], known: dict[str, str], steps: list[str]) -> Typed:
        """`and` and `or` do not calculate what follows when the answer is known."""
        first = self.truth(values[0], known, steps)
        if len(values) == 1:
            return first, BOOL
        rest: list[str] = []
        self.within += 1
        text, _ = self.both(op, values[1:], known, rest)
        self.within -= 1
        stops = isinstance(op, ast.Or)
        if not rest:
            return f"({first} {'||' if stops else '&&'} {text})", BOOL
        inner = "(do " + "; ".join([*rest, f"pure {text}"]) + ")"
        return self.step(f"(if {first} then {'pure true' if stops else inner} else {inner if stops else 'pure false'} : R Bool)", steps), BOOL

    def call(self, node: ast.expr, f: str, args: list[ast.expr], known: dict[str, str], steps: list[str]) -> Typed:
        if f == "abs" and len(args) == 1:
            return f"(absolute {self.integer(args[0], known, steps)})", INT
        if f == "max" and len(args) == 2:
            return f"(max {self.integer(args[0], known, steps)} {self.integer(args[1], known, steps)})", INT
        if f == "divmod" and len(args) == 2:
            return self.step(f"divmod {self.integer(args[0], known, steps)} {self.integer(args[1], known, steps)}", steps), PAIR
        if f == "_num" and len(args) == 1:
            text, kind = self.value(args[0], known, steps)
            if kind != NUM:
                self.stop(node, "number")
            return f"(num {text})", PAIR
        if f == "_dec":
            if len(args) == 1 and isinstance(args[0], ast.Starred):
                text, kind = self.value(args[0].value, known, steps)
                if kind != PAIR:
                    self.stop(node, "pair")
                return f"(dec {text}.1 {text}.2)", NUM
            if len(args) == 2:
                return f"(dec {self.integer(args[0], known, steps)} {self.integer(args[1], known, steps)})", NUM
        if f in known:
            self.stop(node, "call")
        before = list(FUNCTIONS)[: list(FUNCTIONS).index(self.name) if self.name in FUNCTIONS else None]
        if f in before and len(args) == len(FUNCTIONS[f][0]):
            texts = [self.as_type(a, kind, known, steps) for a, kind in zip(args, FUNCTIONS[f][0], strict=True)]
            return self.step(f"{lean_name(f)} fuel {' '.join(texts)}", steps), FUNCTIONS[f][1]
        self.stop(node, "call")

    def as_type(self, node: ast.expr, wanted: str, known: dict[str, str], steps: list[str]) -> str:
        if wanted == PAIR and isinstance(node, ast.Tuple) and len(node.elts) == 2:
            return f"({self.integer(node.elts[0], known, steps)}, {self.integer(node.elts[1], known, steps)})"
        text, kind = self.value(node, known, steps)
        if kind == wanted:
            return text
        if wanted == NUM and kind == INT:
            return f"(whole' {text})"
        self.stop(node, f"{wanted} is expected, not {kind}")
