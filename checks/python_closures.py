"""The functions of runtimes/python/cobolrt.py that prepare a faster access to a field, rewritten in Lean for python_library.py.

Each one calculates what the PICTURE says once, then returns a function, or None. The function returned reads and changes the
memory of the program and `last`, as Semantics.lean describes. What is not known here stops the reader: nothing is guessed."""

import ast

from python_bytes import BYTES, NOTHING, SHOW, VALUE
from python_expressions import FORMAT, INT, RESERVED, STR, Typed, lean_name
from python_statements import Reader

#: parameters that the Lean functions do not have: the memory is in the monad `W`, and the address is always given
MEMORY, LAST, HOME = "the memory", "the last number", "the address of the field"
READ, LOAD, STORE = "Octets → R Value", "Int → W Value", "Value → Int → W Unit"
READS, LOADS, STORES = (f"Option ({kind})" for kind in (READ, LOAD, STORE))
#: the functions, in order, with the types of their parameters and of their result
FACTORIES: dict[str, tuple[list[str], str]] = {
    "_value_of": ([FORMAT], READS),
    "_reader": ([FORMAT, MEMORY, LAST], LOADS),
    "_binary_writer": ([FORMAT, MEMORY, LAST, STORE, HOME], STORES),
    "_writer": ([FORMAT, MEMORY, LAST, STR, STORE, HOME], STORES),
}
#: the parameters of the functions that they return
INSIDE = {READ: [BYTES], LOAD: [INT], STORE: [None, VALUE, INT]}


class Closures(Reader):
    """`self.kind` is the type of the inner function being read, or empty in the outer one."""

    kind = ""

    def signature(self, name: str) -> tuple[list[str], str]:
        return FACTORIES[name]

    def step(self, text: str, steps: list[str], touches: bool = False) -> str:
        """A calculation of an inner function that `touches` the memory, or one that has to be lifted among those."""
        stateful = self.kind in (LOAD, STORE) and not self.within
        if touches and not stateful:
            self.stop(self.node, "the memory is used where it cannot be")
        return super().step(text if touches or not stateful else f"lift ({text})", steps)

    # -- statements

    def block(self, body: list[ast.stmt], known: dict[str, str], margin: str) -> list[str]:
        if not body and self.kind == STORE:
            return [f"{margin}pure ()"]
        match body:
            case [ast.FunctionDef() as inner, *rest] if not self.kind:
                kind = self.result.removeprefix("Option (").removesuffix(")")
                later = {n.id for s in rest for n in ast.walk(s) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
                if later & {n.id for n in ast.walk(inner) if isinstance(n, ast.Name)}:
                    self.stop(inner, "a variable changes after the function that uses it")
                lines = self.inner_function(inner, kind, known, margin)
                return lines + self.block(rest, known | {inner.name: kind}, margin)
            case [ast.Return(value=ast.Call(func=ast.Name(id=f)) as call), *_] if self.kind == STORE and known.get(f) == STORE:
                steps: list[str] = []
                text = self.stored(call, known, steps)
                return [margin + s for s in [*steps, text]]
        return super().block(body, known, margin)

    def inner_function(self, node: ast.FunctionDef, kind: str, known: dict[str, str], margin: str) -> list[str]:
        """`def f(...)` inside the function."""
        names, kinds = [a.arg for a in node.args.args], INSIDE[kind]
        defaults = [ast.unparse(d) for d in node.args.defaults]
        known_default = not defaults or defaults == ["home"] and kind == STORE and known.get("home") == HOME
        if node.name in RESERVED or len(names) != len(kinds) or not known_default or node.decorator_list or node.args.vararg or node.args.kwonlyargs:
            self.stop(node, "function")
        inside = known | {x: t for x, t in zip(names, kinds, strict=True) if t}
        if any((x == "_") != (t is None) for x, t in zip(names, kinds, strict=True)):
            self.stop(node, "parameters")
        outer, self.kind, self.result = self.result, kind, VALUE
        parameters = " ".join(x for x in names if x != "_")
        lines = [f"{margin}let {node.name} : {kind} := fun {parameters} => do", *self.block(node.body, inside, margin + "    ")]
        self.kind, self.result = "", outer
        return lines

    def assign(self, target: ast.expr, value: ast.expr, known: dict[str, str], steps: list[str]) -> dict[str, str]:
        match target, value:
            case ast.Name(id=x), ast.Call(func=ast.Attribute(value=ast.Name(id="functools"), attr="partial"), args=[ast.Attribute() as f], keywords=named):
                given = {k.arg: k.value for k in named}
                if ast.unparse(f) != "int.from_bytes" or set(given) != {"byteorder", "signed"} or self.result != READS or self.kind:
                    self.stop(value, "partial")
                order, sign = self.as_type(given["byteorder"], STR, known, steps), self.truth(given["signed"], known, steps)
                steps.append(f"let {x} : {READ} := fun b => do pure (Value.int (← fromBytes b {order} {sign}))")
                return known | {x: READ}
            case ast.Name(id=x), ast.IfExp(test=test, body=ast.Name(id="str"), orelse=other) if ast.unparse(other) == "'{:f}'.format" and "str" not in known:
                steps.append(f"let {x} : {SHOW} := if {self.truth(test, known, steps)} then strValue else fixed")
                return known | {x: SHOW}
        return super().assign(target, value, known, steps)

    def keep(self, target: ast.expr, at: ast.expr, place: str, new: Typed, known: dict[str, str], steps: list[str]) -> None:
        """`mem[i:j] = new`, `last[0] = new`, `last[1] = new`"""
        text, kind = new
        if self.kind not in (LOAD, STORE):
            self.stop(target, "memory")
        match place, at:
            case "the memory", ast.Slice(lower=ast.expr() as low, upper=ast.expr() as high, step=None):
                ends = f"{self.integer(low, known, steps)} {self.integer(high, known, steps)}"
                steps.append(f"let _ ← setMemory {ends} {self.converted(target, text, kind, BYTES, steps)}")
            case "the last number", ast.Constant(value=0):
                steps.append(f"let _ ← setLastBytes {self.converted(target, text, kind, BYTES, steps)}")
            case "the last number", ast.Constant(value=1):
                steps.append(f"let _ ← setLastValue {self.converted(target, text, kind, VALUE, steps)}")
            case _:
                self.stop(target, "memory")

    def other_statement(self, node: ast.stmt, known: dict[str, str], steps: list[str]) -> None:
        match node:
            case ast.Assign(targets=[ast.Subscript(value=ast.Name(id=x), slice=at) as t], value=value) if known.get(x) in (MEMORY, LAST):
                self.keep(t, at, known[x], self.value(value, known, steps), known, steps)
            case ast.Assign(targets=[ast.Subscript(), ast.Subscript()] as targets, value=value):
                text, kind = self.value(value, known, steps)
                for t in targets:  # from the left to the right
                    if not isinstance(t.value, ast.Name) or known.get(t.value.id) not in (MEMORY, LAST):
                        self.stop(node, "assignment")
                    self.keep(t, t.slice, known[t.value.id], (text, kind), known, steps)
            case ast.Expr(value=ast.Call(func=ast.Name(id=f)) as call) if self.kind == STORE and known.get(f) == STORE:
                steps.append(f"let _ ← {self.stored(call, known, steps)}")
            case _:
                super().other_statement(node, known, steps)

    def stored(self, node: ast.Call, known: dict[str, str], steps: list[str]) -> str:
        """`slow(None, v, off)`"""
        match node:
            case ast.Call(func=ast.Name(id=f), args=[ast.Constant(value=None), v, off], keywords=[]):
                return f"{f} {self.as_type(v, VALUE, known, steps)} {self.integer(off, known, steps)}"
        self.stop(node, "call")

    # -- expressions

    def part(self, node: ast.expr, x: ast.expr, at: ast.expr, known: dict[str, str], steps: list[str]) -> Typed:
        place = known.get(x.id) if isinstance(x, ast.Name) else None
        match place, at:
            case "the memory", ast.Slice(lower=ast.expr() as low, upper=ast.expr() as high, step=None):
                return self.step(f"memory {self.integer(low, known, steps)} {self.integer(high, known, steps)}", steps, True), BYTES
            case "the last number", ast.Constant(value=0):
                return self.step("lastBytes", steps, True), BYTES
            case "the last number", ast.Constant(value=1):
                return self.step("lastValue", steps, True), VALUE
            case (("the memory" | "the last number"), _):
                self.stop(node, "memory")
        return super().part(node, x, at, known, steps)

    def call(self, node: ast.expr, f: str, args: list[ast.expr], known: dict[str, str], steps: list[str]) -> Typed:
        if known.get(f) in (READ, READS) and len(args) == 1:
            f = f if known[f] == READ else self.step(f"held {f}", steps)
            return self.step(f"{f} {self.as_type(args[0], BYTES, known, steps)}", steps), VALUE
        if f in FACTORIES and f not in known and list(FACTORIES).index(f) < list(FACTORIES).index(self.name) and not self.kind:
            kinds, result = FACTORIES[f]
            if len(args) != len(kinds) or any(not isinstance(a, ast.Name) or known.get(a.id) != kind for a, kind in zip(args, kinds, strict=False)):
                self.stop(node, "call")
            given = [a.id for a, kind in zip(args, kinds, strict=True) if kind not in (MEMORY, LAST, HOME)]
            return self.step(f"{lean_name(f)} fuel {' '.join(given)}", steps), result
        return super().call(node, f, args, known, steps)

    def as_type(self, node: ast.expr, wanted: str, known: dict[str, str], steps: list[str]) -> str:
        if wanted in (READS, LOADS, STORES):
            text, kind = self.value(node, known, steps)
            if kind in (wanted, NOTHING):
                return text
            if f"Option ({kind})" == wanted:
                return f"(some {text})"
            self.stop(node, f"{wanted} is expected, not {kind}")
        return super().as_type(node, wanted, known, steps)

    def lean(self) -> str:
        parameters = " ".join(f"({x} : {kind})" for x, kind in self.parameters.items() if kind not in (MEMORY, LAST, HOME))
        body = "\n".join(self.block(self.node.body, dict(self.parameters), "  "))
        return f"/-- `{self.name}` -/\ndef {lean_name(self.name)} (fuel : Nat) {parameters} : R ({self.result}) := do\n{body}\n"
