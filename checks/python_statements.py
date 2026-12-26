"""The statements of the functions of runtimes/python/cobolrt.py, rewritten in Lean for python_library.py.

What is not known here stops the reader: nothing is guessed."""

import ast

from python_bytes import ARRAY, Bytes
from python_expressions import INT, PAIR, Unknown, lean_name

#: faster ways left out of the Lean text, exactly as they are written: Correct.lean has a theorem about each (see `div_shortcut`)
LEFT_OUT = {
    "div": """if type(a) is Decimal and type(b) is int and a and b and (a.adjusted() < 60) and ((s := (-a.as_tuple()[2])) < 60):
    q = _CUT.quantize(_CUT.divide(a, b), _UNIT.scaleb(-s) if s > 0 else _UNIT)
    return q or q.copy_abs()""",
    "fmod": """if type(a) is type(b) is int and b:
    return a % b""",
}


class Reader(Bytes):
    """The statements of one function."""

    # -- statements

    def block(self, body: list[ast.stmt], known: dict[str, str], margin: str) -> list[str]:
        """The statements up to a `return`; what follows an `if` is written in both branches."""
        if not body:
            raise Unknown(f"{self.name}: the end of the function without return")
        first, rest = body[0], body[1:]
        steps: list[str] = []
        lines: list[str]
        match first:
            case ast.Expr(value=ast.Constant(value=str())):
                return self.block(rest, known, margin)
            case ast.If() if ast.unparse(first) == LEFT_OUT.get(self.name):
                return [f"{margin}-- a faster way is left out here: see `{self.name}_shortcut` in Correct.lean", *self.block(rest, known, margin)]
            case ast.Return(value=ast.expr() as value):
                text = self.as_type(value, self.result, known, steps)
                lines = [f"pure {text}"]
            case ast.Raise(exc=ast.Call(func=ast.Name(id="SizeError"), args=[])):
                lines = ["throw .size"]
            case ast.Raise(exc=ast.Call(func=ast.Name(id="CobolError"), args=[ast.Constant()])):
                lines = ["throw .cobol"]
            case ast.Assign(targets=[ast.Name() | ast.Tuple() as target], value=value):
                known = self.assign(target, value, known, steps)
                lines = []
            case ast.AugAssign(target=ast.Name() as target, op=op, value=value):
                known = self.assign(target, ast.copy_location(ast.BinOp(ast.Name(target.id), op, value), first), known, steps)
                lines = []
            case ast.If(test=test, body=then, orelse=other):
                condition = self.truth(test, known, steps)
                a = self.block([*then, *([] if self.leaves(then) else rest)], dict(known), margin + "  ")
                b = self.block([*other, *([] if other and self.leaves(other) else rest)], dict(known), margin + "  ")
                return [margin + s for s in steps] + [f"{margin}if {condition} then", *a, f"{margin}else", *b]
            case ast.While(test=test, body=inside, orelse=[]):
                return self.loop(test, inside, rest, known, margin)
            case _:
                self.other_statement(first, known, steps)
                lines = []
        done = [margin + s for s in steps + lines]
        return done if lines else done + self.block(rest, known, margin)

    def other_statement(self, node: ast.stmt, known: dict[str, str], steps: list[str]) -> None:
        """`x[at] = value` and `x[at] += value` in a bytearray"""
        match node:
            case ast.Assign(targets=[ast.Subscript(value=ast.Name(id=x), slice=at)], value=value) if known.get(x) == ARRAY:
                self.set_byte(x, at, value, known, steps)
            case ast.AugAssign(target=ast.Subscript(value=ast.Name(id=x), slice=at) as target, op=op, value=value) if known.get(x) == ARRAY:
                self.set_byte(x, at, ast.copy_location(ast.BinOp(ast.Subscript(target.value, at), op, value), node), known, steps)
            case _:
                self.stop(node, "statement")

    def set_byte(self, x: str, at: ast.expr, value: ast.expr, known: dict[str, str], steps: list[str]) -> None:
        """`x[at] = value` in a bytearray: Python calculates the value first."""
        if isinstance(at, ast.Slice):
            self.stop(at, "assignment")
        new = self.integer(value, known, steps)
        steps.append(f"let {x} ← setByte {x} {self.integer(at, known, steps)} {new}")

    def leaves(self, body: list[ast.stmt]) -> bool:
        return isinstance(body[-1], ast.Return | ast.Raise)

    def assign(self, target: ast.expr, value: ast.expr, known: dict[str, str], steps: list[str]) -> dict[str, str]:
        match target, value:
            case ast.Name(id=x), ast.Call(func=ast.Attribute(value=ast.Name(id=b), attr="pop"), args=[at], keywords=[]) if known.get(b) == ARRAY and x != b:
                popped = self.step(f"popByte {b} {self.integer(at, known, steps)}", steps)
                steps.extend([f"let {x} := {popped}.1", f"let {b} := {popped}.2"])
                return known | {x: INT}
            case ast.Name(id=x), _:
                text, kind = self.value(value, known, steps)
                if kind == ARRAY and not isinstance(value, ast.Call):
                    self.stop(value, "two names for the same bytes")
                steps.append(f"let {x} := {text}")
                return known | {x: kind}
            case ast.Tuple(elts=targets), ast.Tuple(elts=values) if len(targets) == len(values):
                # all the values first, then the names
                fresh = []
                for v in values:
                    self.count += 1
                    text, kind = self.value(v, known, steps)
                    fresh.append((f"v{self.count}", kind))
                    steps.append(f"let v{self.count} := {text}")
                for t, (name, kind) in zip(targets, fresh, strict=True):
                    known = self.bound(t, name, kind, known, steps)
                return known
            case ast.Tuple(), _:
                text, kind = self.value(value, known, steps)
                return self.bound(target, text, kind, known, steps)
        self.stop(target, "assignment")

    def bound(self, target: ast.expr, text: str, kind: str, known: dict[str, str], steps: list[str]) -> dict[str, str]:
        match target:
            case ast.Name(id=x):
                steps.append(f"let {x} := {text}")
                return known | {x: kind}
            case ast.Tuple(elts=[ast.Name(id=x), ast.Name(id=y)]) if kind == PAIR and x not in text and x != y:
                steps.append(f"let {x} := {text}.1")
                steps.append(f"let {y} := {text}.2")
                return known | {x: INT, y: INT}
        self.count += 1
        if isinstance(target, ast.Tuple) and kind == PAIR:
            steps.append(f"let v{self.count} := {text}")
            return self.bound(target, f"v{self.count}", kind, known, steps)
        self.stop(target, "assignment")

    def loop(self, test: ast.expr, inside: list[ast.stmt], rest: list[ast.stmt], known: dict[str, str], margin: str) -> list[str]:
        """`while` on two whole numbers, the only ones that the loop changes."""
        changed = sorted({n.id for s in inside for n in ast.walk(s) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)})
        if len(changed) != 2 or any(known.get(x) != INT for x in changed):
            self.stop(test, "loop")
        x, y = changed
        opening = [f"let {x} := z.1", f"let {y} := z.2"]
        steps: list[str] = []
        condition = self.truth(test, known, steps)
        lines = [f"{margin}let z ← loop fuel (fun z => do", *(f"{margin}    {s}" for s in [*opening, *steps, f"pure {condition})"])]
        steps = []
        for s in inside:
            if not isinstance(s, ast.Assign | ast.AugAssign):
                self.stop(s, "statement of a loop")
            value = s.value if isinstance(s, ast.Assign) else ast.copy_location(ast.BinOp(ast.Name(s.target.id), s.op, s.value), s)
            known = self.assign(s.targets[0] if isinstance(s, ast.Assign) else s.target, value, known, steps)
        lines += [f"{margin}  (fun z => do", *(f"{margin}    {s}" for s in [*opening, *steps, f"pure ({x}, {y}))"]), f"{margin}  ({x}, {y})"]
        return lines + [margin + s for s in opening] + self.block(rest, known, margin)

    def lean(self) -> str:
        parameters = " ".join(f"({x} : {kind})" for x, kind in self.parameters.items())
        result = self.result if " " not in self.result else f"({self.result})"
        body = "\n".join(self.block(self.node.body, dict(self.parameters), "  "))
        return f"/-- `{self.name}` -/\ndef {lean_name(self.name)} (fuel : Nat) {parameters} : R {result} := do\n{body}\n"
