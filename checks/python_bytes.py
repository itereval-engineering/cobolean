"""The expressions on bytes, texts and typed numbers of runtimes/python/cobolrt.py, rewritten in Lean for python_library.py.

The operations are those of lean/Library/Semantics.lean. What is not known here stops the reader: nothing is guessed."""

import ast

from python_expressions import BOOL, COMPARISONS, FORMAT, INT, STR, Expressions, Typed

BYTES, ARRAY, TEXT, VALUE, PLACES = "Octets", "Bytearray", "Text", "Value", "List (Int × (Int × Int))"
SIGNED_DIGIT, NOTHING, SHOW = "Option (Int × Int)", "None", "Value → R Text"
OPTIONS = {BYTES: "Option Octets", TEXT: "Option Text"}
INSIDE = {"Option Octets": BYTES, "Option Text": TEXT, SIGNED_DIGIT: "Int × Int"}
#: the constants that the reader calculates, exactly as they are written in the library
TABLES = {
    "_TO_EBCDIC": ("bytes(range(256)).decode('latin-1').encode('cp037')", BYTES),
    "_OF_EBCDIC": ("bytes(range(256)).decode('cp037').encode('latin-1')", BYTES),
    "_PLUS": ("b'{ABCDEFGHI'", BYTES),
    "_MINUS": ("b'}JKLMNOPQR'", BYTES),
    "_SIGNED_LAST": ("{48 + d: (1, d) for d in range(10)} | {112 + d: (-1, d) for d in range(10)}", PLACES),
    "_ZONE_LAST": (
        "{48 + d: (1, d) for d in range(10)} | {c: (1, d) for d, c in enumerate(_PLUS)} | {c: (-1, d) for d, c in enumerate(_MINUS)}",
        PLACES,
    ),
}


def tables() -> dict[str, object]:
    """Their values: Python calculates the texts above, not those of the file, which are only compared with them."""
    names: dict[str, object] = {}
    for name, (text, _) in TABLES.items():
        names[name] = eval(text, dict(names))  # noqa: S307
    return names


def characters(text: str) -> str:
    return "[" + ", ".join(f"'{c}'" for c in text) + "]"


class Bytes(Expressions):
    """The same reader, which also knows bytes and texts."""

    def value(self, node: ast.expr, known: dict[str, str], steps: list[str]) -> Typed:
        match node:
            case ast.Constant(value=bytes(v)):
                return "(" + str(list(v)) + " : Octets)", BYTES
            case ast.Constant(value=None):
                return "none", NOTHING
            case ast.Name(id=x) if x in TABLES and x not in known:
                return x.lstrip("_"), TABLES[x][1]
            case ast.JoinedStr(values=[ast.Constant(value=str(v)), ast.FormattedValue(value=x, conversion=-1, format_spec=None)]) if v.isalnum() or v == "E-":
                return f"({characters(v)} ++ str {self.integer(x, known, steps)})", TEXT
            case ast.Dict(keys=[], values=[]):
                return f"([] : {PLACES})", PLACES
            case ast.Attribute(value=ast.Name(id="decimal"), attr="ROUND_HALF_UP" | "ROUND_DOWN" as x) if "decimal" not in known:
                return f'"{x}"', STR
            case ast.BinOp(left=x, op=ast.Add(), right=y):
                if (joined := self.joined(x, y, known, steps)) is not None:
                    return joined
            case ast.BoolOp(op=ast.Or(), values=[x, ast.Constant(value=bytes()) as y]):
                text = self.as_type(x, BYTES, known, steps)
                return f"(if {text}.isEmpty then {self.value(y, known, steps)[0]} else {text})", BYTES
            case ast.Subscript(value=ast.Name() | ast.IfExp() | ast.Attribute() | ast.Call() as x, slice=at):
                return self.part(node, x, at, known, steps)
            case ast.Call(func=ast.Attribute(value=x, attr=name)) if not (isinstance(x, ast.Name) and x.id == "functools"):
                if name != "bit_length":
                    return self.method(node, x, name, known, steps)
        return super().value(node, known, steps)

    def joined(self, x: ast.expr, y: ast.expr, known: dict[str, str], steps: list[str]) -> Typed | None:
        """`x + y` for bytes or texts, None for numbers."""
        kinds = self.kind_of(x, known), self.kind_of(y, known)
        for kind, own in ((BYTES, {BYTES, ARRAY}), (TEXT, {TEXT, STR, OPTIONS[TEXT]})):
            if set(kinds) <= own:
                return f"({self.as_type(x, kind, known, steps)} ++ {self.as_type(y, kind, known, steps)})", kind
        return None

    def part(self, node: ast.expr, x: ast.expr, at: ast.expr, known: dict[str, str], steps: list[str]) -> Typed:
        """`x[i]` and `x[i:j]`."""
        text, kind = self.value(x, known, steps)
        if kind == SIGNED_DIGIT and isinstance(at, ast.Constant) and at.value in (0, 1):
            return f"{self.step(f'held {text}', steps)}.{at.value + 1}", INT
        if kind == STR:
            text, kind = f"{text}.toList", TEXT
        if isinstance(at, ast.Slice) and at.step is None and kind in (BYTES, ARRAY, TEXT):
            ends = ["none" if e is None else f"(some {self.integer(e, known, steps)})" for e in (at.lower, at.upper)]
            return f"(slice {text} {ends[0]} {ends[1]})", BYTES if kind == ARRAY else kind
        if kind in (BYTES, ARRAY):
            return self.step(f"byteAt {text} {self.integer(at, known, steps)}", steps), INT
        if kind == TEXT:
            return self.step(f"textAt {text} {self.integer(at, known, steps)}", steps), TEXT
        self.stop(node, "part of a value")

    def method(self, node: ast.Call, x: ast.expr, name: str, known: dict[str, str], steps: list[str]) -> Typed:
        """`x.name(...)`"""
        args, named = node.args, {k.arg: k.value for k in node.keywords}
        if isinstance(x, ast.Name) and x.id not in known and x.id not in TABLES:
            return self.of_a_class(node, x.id, name, args, named, known, steps)
        text, kind = self.value(x, known, steps)
        kind = BYTES if kind == ARRAY else kind
        if (kind, name) == (VALUE, "to_bytes"):
            text, kind = self.step(f"asInt {text}", steps), INT
        match kind, name, args:
            case "Octets", "translate", [table] if not named:
                return self.step(f"translate {text} {self.as_type(table, BYTES, known, steps)}", steps), BYTES
            case "Octets", "hex", [] if not named:
                return f"(hex {text})", TEXT
            case "Octets", "isdigit", [] if not named:
                return f"(byteDigits {text})", BOOL
            case "Octets", "decode", [] if not named:
                return self.step(f"decode {text}", steps), TEXT
            case "Octets", "index", [c] if not named:
                return self.step(f"placeOf {text} {self.integer(c, known, steps)}", steps), INT
            case "Text", "isdigit", [] if not named:
                return f"(textDigits {text})", BOOL
            case "Text", "encode", [] if not named:
                return self.step(f"encode {text}", steps), BYTES
            case "Text", "rjust", [w, ast.Constant(value=str(c))] if not named and len(c) == 1 and c.isalnum():
                return f"(rjust {text} {self.integer(w, known, steps)} '{c}')", TEXT
            case "Text", "zfill", [w] if not named:
                return self.step(f"zfill {text} {self.integer(w, known, steps)}", steps), TEXT
            case "Text", "lstrip", [ast.Constant(value=str(c))] if not named and len(c) == 1 and c.isalnum():
                return f"(lstrip {text} '{c}')", TEXT
            case "Int", "to_bytes", [size, order] if set(named) <= {"signed"}:
                sign = self.truth(named["signed"], known, steps) if named else "false"
                return self.step(f"toBytes {text} {self.integer(size, known, steps)} {self.as_type(order, STR, known, steps)} {sign}", steps), BYTES
            case "Value", "scaleb", [e] if not named:
                return self.step(f"scaleb {text} {self.integer(e, known, steps)}", steps), VALUE
            case "Value", "quantize", [unit, how] if not named:
                return self.step(f"quantize {text} {self.as_type(unit, VALUE, known, steps)} {self.as_type(how, STR, known, steps)}", steps), VALUE
            case "List (Int × (Int × Int))", "get", [key] if not named:
                return f"(get {self.integer(key, known, steps)} {text})", SIGNED_DIGIT
        self.stop(node, f"{name} of {kind}")

    def of_a_class(
        self, node: ast.expr, x: str, name: str, args: list[ast.expr], named: dict[str | None, ast.expr], known: dict[str, str], steps: list[str]
    ) -> Typed:
        if (x, name, len(args), set(named)) == ("int", "from_bytes", 2, {"signed"}):
            texts = [self.as_type(args[0], BYTES, known, steps), self.as_type(args[1], STR, known, steps), self.truth(named["signed"], known, steps)]
            return self.step(f"fromBytes {' '.join(texts)}", steps), INT
        if (x, name, len(args), set(named)) == ("bytes", "fromhex", 1, set()):
            return self.step(f"fromHex {self.as_type(args[0], TEXT, known, steps)}", steps), BYTES
        self.stop(node, "call")

    def call(self, node: ast.expr, f: str, args: list[ast.expr], known: dict[str, str], steps: list[str]) -> Typed:
        if f in known and known[f] == SHOW and len(args) == 1:
            return self.step(f"{f} {self.as_type(args[0], VALUE, known, steps)}", steps), TEXT
        if f in known:
            return super().call(node, f, args, known, steps)
        match f, args:
            case "isinstance", [ast.Name(id=x), ast.Name(id="Num")] if known.get(x) == FORMAT:
                return "true", BOOL  # the type of the parameter says it
            case "bytes", [ast.Tuple(elts=[x])]:
                return self.step(f"oneByte {self.integer(x, known, steps)}", steps), BYTES
            case "bytearray" | "bytes", [x]:
                return self.as_type(x, BYTES, known, steps), ARRAY if f == "bytearray" else BYTES
            case "Decimal" | "str" | "int" | "len", [x]:
                text, kind = self.value(x, known, steps)
                match f, BYTES if kind == ARRAY else kind:
                    case "Decimal", "Int" | "Value":
                        return self.step(f"decimal {self.converted(x, text, kind, VALUE, steps)}", steps), VALUE
                    case "Decimal", "Text":
                        return self.step(f"decimalText {text}", steps), VALUE
                    case "str", "Int":
                        return f"(str {text})", TEXT
                    case "str", "Value":
                        return self.step(f"strValue {text}", steps), TEXT
                    case "int", "Text":
                        return self.step(f"textInt {text}", steps), INT
                    case "int", "Octets":
                        return self.step(f"bytesInt {text}", steps), INT
                    case "len", "Text" | "Octets":
                        return f"({text}.length : Int)", INT
        return super().call(node, f, args, known, steps)

    def truth(self, node: ast.expr, known: dict[str, str], steps: list[str]) -> str:
        text, kind = self.value(node, known, steps)
        if kind in (BYTES, ARRAY, TEXT):
            return f"(!{text}.isEmpty)"
        if kind in OPTIONS.values():
            return f"({text}.any fun x => !x.isEmpty)"
        if kind == SIGNED_DIGIT:
            return f"{text}.isSome"
        if kind == VALUE:
            return f"(truthy {text})"
        if kind == INT:
            return f"(decide ({text} ≠ 0))"
        if kind != BOOL:
            self.stop(node, f"a condition is expected, not {kind}")
        return text

    def comparison(self, node: ast.Compare, known: dict[str, str], steps: list[str]) -> Typed:
        left, right = node.left, node.comparators[-1]
        match node.ops:
            case [ast.LtE(), ast.LtE() | ast.Lt() as second]:
                middle = self.integer(node.comparators[0], known, steps)
                low, more = self.integer(left, known, steps), len(steps)
                high = self.integer(right, known, steps)
                if len(steps) != more:
                    self.stop(node, "Python would not always calculate the last term")
                return f"((decide ({low} ≤ {middle})) && (decide ({middle} {'≤' if isinstance(second, ast.LtE) else '<'} {high})))", BOOL
            case [ast.Is() | ast.IsNot() as op]:
                no = "!" if isinstance(op, ast.IsNot) else ""
                match left, right:
                    case ast.Call(func=ast.Name(id="type"), args=[x], keywords=[]), ast.Name(id="int" | "Decimal" as t):
                        text, kind = self.value(x, known, steps)
                        if kind == VALUE:
                            return f"({no}({'isInt' if t == 'int' else 'isDecimal'} {text}))", BOOL
                    case x, ast.Constant(value=None):
                        text, kind = self.value(x, known, steps)
                        if kind.startswith("Option"):
                            return f"({no}{text}.isNone)", BOOL
            case [ast.In() | ast.NotIn() as op] if not isinstance(right, ast.Tuple):
                no = "!" if isinstance(op, ast.NotIn) else ""
                a, kind = self.value(left, known, steps)
                if kind == INT:
                    return f"({no}{self.step(f'byteIn {a} {self.as_type(right, BYTES, known, steps)}', steps)})", BOOL
                if kind == TEXT:
                    return f"({no}{self.step(f'charIn {a} {self.as_type(right, TEXT, known, steps)}', steps)})", BOOL
            case [ast.Eq() | ast.NotEq() as op] if (kind := self.kind_of(left, known)) in (TEXT, BYTES):
                a = self.value(left, known, steps)[0]
                return f"(decide ({a} {'=' if isinstance(op, ast.Eq) else '≠'} {self.as_type(right, kind, known, steps)}))", BOOL
            case [ast.Lt() | ast.LtE() | ast.Gt() | ast.GtE() as op] if VALUE in (self.kind_of(left, known), self.kind_of(right, known)):
                a = self.integer(left, known, steps)
                return f"(decide ({a} {COMPARISONS[type(op)]} {self.integer(right, known, steps)}))", BOOL
        return super().comparison(node, known, steps)

    # -- types

    def kind_of(self, node: ast.expr, known: dict[str, str]) -> str:
        """The type only: the steps are not kept."""
        count = self.count
        kind = self.value(node, known, [])[1]
        self.count = count
        return kind

    def integer(self, node: ast.expr, known: dict[str, str], steps: list[str]) -> str:
        if self.kind_of(node, known) == VALUE:
            return self.step(f"asInt {self.value(node, known, steps)[0]}", steps)
        return super().integer(node, known, steps)

    def common(self, node: ast.expr, kind: str, other: str) -> str:
        match kind, other:
            case (x, "None") | ("None", x) if x in OPTIONS:
                return OPTIONS[x]
            case ("Int", "Value") | ("Value", "Int"):
                return VALUE
        return super().common(node, kind, other)

    def as_type(self, node: ast.expr, wanted: str, known: dict[str, str], steps: list[str]) -> str:
        if wanted == TEXT and isinstance(node, ast.Constant) and type(node.value) is str and node.value.isalnum():
            return characters(node.value)
        if wanted in (BYTES, TEXT, VALUE, *OPTIONS.values()):
            text, kind = self.value(node, known, steps)
            return self.converted(node, text, kind, wanted, steps)
        return super().as_type(node, wanted, known, steps)

    def converted(self, node: ast.expr, text: str, kind: str, wanted: str, steps: list[str]) -> str:
        kind = BYTES if kind == ARRAY else kind
        if kind == wanted or kind == NOTHING and wanted in OPTIONS.values():
            return text
        if wanted == OPTIONS.get(kind):
            return f"(some {text})"
        if INSIDE.get(kind) == wanted:
            return self.step(f"held {text}", steps)
        if (kind, wanted) == (STR, TEXT):
            return f"{text}.toList"
        if (kind, wanted) == (INT, VALUE):
            return f"(Value.int {text})"
        self.stop(node, f"{wanted} is expected, not {kind}")
