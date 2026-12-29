"""Python text -> Lean term `Python.Program`, through CPython's own `ast`. TRUSTED: it says
which Python program the theorem talks about. Anything unexpected is an error, never skipped."""

from __future__ import annotations

import ast
import re
import sys
from collections.abc import Iterator
from typing import TypeVar, cast

from cobolean.python_syntax import NAME, Bad, alone, need, parsed, several

FIG = {"SPACES": " ", "ZEROS": "0", "HIGH_VALUES": "\xff", "EBCDIC_HIGH_VALUES": "\x9f", "LOW_VALUES": "\0", "QUOTES": '"'}
LOADS = {"text", "show", "zoned", "digits", "filled", "calculated", "ref"}
STORES = {"raw": "raw", "rounded": "round", "checked": "check", "checked_rounded": "checkround"}
USAGES = set("disp lead sepT sepL comp3 comp comp5 index compx zdisp zlead zcomp3 zcomp zcomp5".split())
CMP = {ast.Eq: "eq", ast.NotEq: "ne", ast.Lt: "lt", ast.LtE: "le", ast.Gt: "gt", ast.GtE: "ge"}
BIN = {ast.Add: "add", ast.Sub: "sub", ast.Mult: "mul"}
#: functions of cobolrt whose call is a statement (the others are expressions)
EFFECTS = set(
    """exchange unbind display close_unit close_lock close_no_rewind several_files file_error string_into_part call_unknown past_end
display_no_advancing accept accept_raw initialize string_into unstring inspect_tally inspect_replace inspect_convert open_input
open_output open_extend close read read_at_end write open_io read_key read_previous start rewrite delete write_or write_after
write_before display_error accept_argument bind accept_omitted inspect_replace_part inspect_convert_part sort_table sleep
run_command system_routine has_environment set_environment draw argument_position call_external reset sort_begin sort_end sort_using sort_file
sort_ordered sort_giving release return_""".split()
)


def ls(s: str) -> str:
    out = []
    for c in s:
        if ord(c) > 255:
            raise Bad("character beyond Latin-1")
        out.append("\\\\" if c == "\\" else '\\"' if c == '"' else c if 32 <= ord(c) < 127 else f"\\x{ord(c):02x}")
    return '"' + "".join(out) + '"'


def li(n: int) -> str:
    return f"(.ofNat {n})" if n >= 0 else f"(.negSucc {-n - 1})"


def lst(xs: Iterator | list) -> str:
    return "[" + ", ".join(xs) + "]"


def b(x: bool) -> str:
    return "true" if x else "false"


T = TypeVar("T", bool, int, str)


def const(e: ast.expr, ty: type[T]) -> T:
    value = e.value if isinstance(e, ast.Constant) else None
    if type(value) is not ty:
        need(False, e, f"{ty.__name__} expected")
    return cast(T, value)


def integer(e: ast.expr) -> int:
    if isinstance(e, ast.UnaryOp) and isinstance(e.op, ast.USub):
        return -const(e.operand, int)
    return const(e, int)


def decimal(e: ast.Call) -> tuple[int, int]:
    need(len(e.args) == 1 and not e.keywords, e)
    t = const(e.args[0], str)
    need(re.fullmatch(r"-?[0-9]+\.[0-9]+", t) and (t[0] != "-" or t.strip("-0.")), e, "decimal expected")  # Decimal("-0.0") is not 0
    return int(t.replace(".", "")), len(t) - t.index(".") - 1


class Reader:
    def __init__(self, text: str) -> None:
        self.tree = parsed(text)
        self.funcs: dict[str, list] = {}
        self.names: set[str] = set()
        self.files: set[str] = set()

    # ---- expressions
    def ref(self, e: ast.expr, prefixes: dict[str, str] | set[str]) -> tuple:
        """`ws.x`, `ws.prefix.x[...]` -> prefix, name, subscripts"""
        ix = []
        if isinstance(e, ast.Subscript):
            ix = e.slice.elts if isinstance(e.slice, ast.Tuple) else [e.slice]
            need((len(ix) > 1) == isinstance(e.slice, ast.Tuple), e)
            e = e.value
        need(isinstance(e, ast.Attribute), e)
        x, v, p = e.attr, e.value, ""  # ty: ignore[missing-attribute]
        if isinstance(v, ast.Attribute):
            need(v.attr in prefixes, v)
            p, v = v.attr, v.value
        need(isinstance(v, ast.Name) and v.id == "ws", e)
        need(p or x not in LOADS | set(STORES), e)
        return p, x, lst(map(self.expr, ix))

    def args(self, e: ast.Call) -> str:
        need(not e.keywords, e)
        return lst(map(self.expr, e.args))

    def expr(self, e: ast.expr) -> str:
        if isinstance(e, ast.Constant):
            if e.value is None:
                return ".none"
            if e.value is True:
                return ".true_"
            if type(e.value) is int:
                return f"(.int {li(e.value)})"
            return f"(.str {ls(const(e, str))})"
        if isinstance(e, ast.UnaryOp):
            if isinstance(e.op, ast.USub):
                if isinstance(e.operand, ast.Constant):
                    return f"(.int {li(integer(e))})"
                return f"(.neg {self.expr(e.operand)})"
            need(isinstance(e.op, ast.Not), e)
            return f"(.not {self.expr(e.operand)})"
        if isinstance(e, ast.BinOp):
            need(type(e.op) in BIN, e)
            return f"(.{BIN[type(e.op)]} {self.expr(e.left)} {self.expr(e.right)})"  # ty: ignore[invalid-argument-type]
        if isinstance(e, ast.BoolOp):
            op = "and" if isinstance(e.op, ast.And) else "or"
            # a and b and c is (a and b) and c: same value, same evaluation order
            r = self.expr(e.values[0])
            for v in e.values[1:]:
                r = f"(.{op} {r} {self.expr(v)})"
            return r
        if isinstance(e, ast.Compare):
            need(len(e.ops) == 1 and type(e.ops[0]) in CMP, e)
            return f"(.compare .{CMP[type(e.ops[0])]} {self.expr(e.left)} {self.expr(e.comparators[0])})"  # ty: ignore[invalid-argument-type]
        if isinstance(e, ast.Name):
            need(e.id in FIG, e)
            return f"(.all {ls(FIG[e.id])})"
        if isinstance(e, ast.Call):
            need(isinstance(e.func, ast.Name), e)
            f = e.func.id  # ty: ignore[missing-attribute]
            if f == "Decimal":
                c, s = decimal(e)
                return f"(.dec {li(c)} {s})"
            if f == "ALL":
                need(len(e.args) == 1 and not e.keywords, e)
                return f"(.all {ls(const(e.args[0], str))})"
            need(f not in EFFECTS and f not in self.funcs, e, "effect inside an expression")
            return f"(.call {ls(f)} {self.args(e)})"
        p, x, ix = self.ref(e, LOADS)
        return f"(.attr .{p or 'value'} {ls(x)} {ix})"

    # ---- statements
    def block(self, xs: list[ast.stmt]) -> str:
        return lst(self.stmt(s) for s in xs if not isinstance(s, ast.Pass))

    def assign(self, s: ast.Assign) -> str:
        need(isinstance(s, ast.Assign) and len(s.targets) == 1, s)
        p, x, ix = self.ref(s.targets[0], STORES)
        return f".{STORES.get(p, 'move')} {ls(x)} {ix} {self.expr(s.value)}"

    def para(self, e: ast.Name) -> int:
        need(isinstance(e, ast.Name) and e.id in self.index, e, "paragraph expected")
        return self.index[e.id]

    def effect(self, e: ast.expr) -> bool:
        return isinstance(e, ast.Call) and isinstance(e.func, ast.Name) and e.func.id in EFFECTS

    def stmt(self, s: ast.stmt) -> str:
        if isinstance(s, ast.Assign):
            return ".assign " + self.assign(s)
        if isinstance(s, ast.Try):
            need(len(s.body) == 1 and len(s.handlers) == 1 and not s.finalbody, s)
            h = s.handlers[0]
            need(isinstance(h.type, ast.Name) and h.type.id == "ArithmeticError" and h.name is None, h)
            return f".tryAssign {self.assign(s.body[0])} {self.block(h.body)} {self.block(s.orelse)}"  # ty: ignore[invalid-argument-type]
        if isinstance(s, ast.If):
            r = f"{self.block(s.body)} {self.block(s.orelse)}"
            if self.effect(s.test):
                return f".effIf {ls(s.test.func.id)} {self.args(s.test)} {r}"  # ty: ignore[invalid-argument-type, missing-attribute]
            return f".ite {self.expr(s.test)} {r}"
        if isinstance(s, ast.While):
            need(not s.orelse, s)
            return f".while_ {self.expr(s.test)} {self.block(s.body)}"
        if isinstance(s, ast.For):
            r = s.iter
            need(isinstance(s.target, ast.Name) and s.target.id == "_" and not s.orelse, s)
            need(isinstance(r, ast.Call) and isinstance(r.func, ast.Name) and r.func.id == "range" and len(r.args) == 1 and not r.keywords, s)
            return f".forRange {self.expr(r.args[0])} {self.block(s.body)}"  # ty: ignore[missing-attribute]
        if isinstance(s, ast.Raise):
            e = s.exc
            need(s.cause is None and e is not None, s)
            if isinstance(e, ast.Name) and e.id == "StopRun":
                return ".raiseStop"
            if isinstance(e, ast.Name) and e.id == "GoBack":
                return ".raiseBack"
            need(isinstance(e, ast.Call) and isinstance(e.func, ast.Name) and e.func.id == "GoTo" and len(e.args) == 1 and not e.keywords, s)
            return f".raiseGoto {self.para(e.args[0])}"  # ty: ignore[missing-attribute]
        if isinstance(s, ast.Break):
            return ".break_"
        if isinstance(s, ast.Continue):
            return ".continue_"
        if isinstance(s, ast.Return):
            need(s.value is None, s)
            return ".return_"
        need(isinstance(s, ast.Expr) and isinstance(s.value, ast.Call) and isinstance(s.value.func, ast.Name), s)
        c, f = s.value, s.value.func.id  # ty: ignore[missing-attribute]
        if f in self.index:
            need(not c.args and not c.keywords, s)
            return f".callPara {self.index[f]}"
        if f == "perform":
            need(len(c.args) == 2 and not c.keywords, s)
            return f".perform {self.para(c.args[0])} {self.para(c.args[1])}"
        if f == "call":
            need(len(c.args) == 2 and not c.keywords, s)
            return f".callProg {self.para(c.args[0])} {self.para(c.args[1])}"
        need(f in EFFECTS, s, "unknown function")
        return f".eff {ls(f)} {self.args(c)}"

    # ---- storage
    def value(self, e: ast.expr | None) -> str:
        if e is None:
            return ".none"
        if isinstance(e, ast.Name) and e.id in FIG:
            return f"(.fill {ls(FIG[e.id])})"
        if isinstance(e, ast.Call) and isinstance(e.func, ast.Name):
            if e.func.id == "Decimal":
                c, s = decimal(e)
                return f"(.num {li(c)} {s})"
            need(e.func.id == "ALL" and len(e.args) == 1 and not e.keywords, e)
            return f"(.fill {ls(const(e.args[0], str))})"
        if isinstance(e, ast.Constant) and isinstance(e.value, str):
            return f"(.str {ls(e.value)})"
        return f"(.num {li(integer(e))} 0)"

    def call(self, e: ast.Call, name: str, npos: tuple, kws: set[str]) -> tuple:
        need(isinstance(e, ast.Call) and isinstance(e.func, ast.Name) and e.func.id == name, e)
        need(npos[0] <= len(e.args) <= npos[1] and all(k.arg in kws for k in e.keywords), e)
        return e.args, {k.arg: k.value for k in e.keywords}

    def kind(self, e: ast.Call) -> str:
        need(isinstance(e, ast.Call) and isinstance(e.func, ast.Name), e)
        f = e.func.id  # ty: ignore[missing-attribute]
        if f == "Float":
            _, k = self.call(e, f, (0, 0), {"long"})
            return f"(.float {b(const(k['long'], bool))})"
        if f == "Num":
            a, k = self.call(e, f, (1, 2), {"signed", "usage"})
            usage = const(k["usage"], str) if "usage" in k else "disp"
            need(usage in USAGES, e, "unknown usage")
            return f"(.num {integer(a[0])} {integer(a[1]) if len(a) > 1 else 0} {b('signed' in k and const(k['signed'], bool))} .{usage})"
        if f == "Text":
            a, k = self.call(e, f, (1, 1), {"right"})
            return f"(.text {integer(a[0])} {b('right' in k and const(k['right'], bool))})"
        a, k = self.call(e, "Edited", (1, 1), {"blank_when_zero", "comma"})
        return (
            f"(.edited {ls(const(a[0], str))} {b('blank_when_zero' in k and const(k['blank_when_zero'], bool))} {b('comma' in k and const(k['comma'], bool))})"
        )

    def item(self, e: ast.Call) -> str:
        a, k = self.call(e, "Item", (1, 2), {"children", "occurs", "redefines", "value"})
        need((len(a) == 2) != ("children" in k), e)
        kids = several(k["children"]) if "children" in k else []
        name = const(a[0], str)
        need(NAME.fullmatch(name) and name not in self.names, e, "a name that is not free")
        self.names.add(name)
        return (
            f".mk {ls(name)} {self.kind(a[1]) if len(a) == 2 else '.group'} "
            f"{const(k['occurs'], int) if 'occurs' in k else 0} "
            f"{ls(const(k['redefines'], str)) if 'redefines' in k else ls('')} {self.value(k.get('value'))} "
            f"{lst(map(self.item, kids))}"
        )

    def file(self, e: ast.Call) -> str:
        a, k = self.call(e, "File", (3, 3), {"org", "access", "key", "alt", "varying", "depending", "status", "assign_to", "optional", "declared"})
        org, acc = const(k["org"], str), const(k["access"], str) if "access" in k else "sequential"
        need(org in ("line", "sequential", "indexed") and acc in ("sequential", "random", "dynamic"), e, "organization")
        need(const(a[0], str) not in self.files, e, "the same file twice")
        self.files.add(const(a[0], str))

        def opt(n):
            return ls(const(k[n], str)) if n in k else ls("")

        alt = []
        for x in several(k["alt"]) if "alt" in k else []:
            need(isinstance(x, ast.Tuple) and len(x.elts) == 2, x)
            alt.append(f"({ls(const(x.elts[0], str))}, {b(const(x.elts[1], bool))})")
        return (
            f"⟨{', '.join(ls(const(x, str)) for x in a)}, .{org}, .{acc}, {opt('key')}, {lst(alt)}, "
            f"{const(k['varying'], int) if 'varying' in k else 0}, {opt('depending')}, {opt('status')}, "
            f"{opt('assign_to')}, {b('optional' in k and const(k['optional'], bool))}, {b('declared' in k and const(k['declared'], bool))}⟩"
        )

    # ---- program
    def program(self, ns: str) -> str:
        """Definitions `ns.py : Python.Program`, one per function."""
        body = list(self.tree.body)
        need(isinstance(body[0], ast.Expr) and const(body[0].value, str), body[0])
        im, st = body[1], body[2]
        need(isinstance(im, ast.ImportFrom) and alone(im, "cobolrt"), im)
        need(isinstance(st, ast.Assign) and alone(st) and isinstance(st.targets[0], ast.Name) and st.targets[0].id == "ws", st)
        for f in body[3:-1]:
            need(isinstance(f, ast.FunctionDef) and not f.args.args and f.name not in self.funcs, f)
            need(NAME.fullmatch(f.name) and f.name not in ("ws", "run", "range"), f, "a name that is not free")  # ty: ignore[missing-attribute]
            self.funcs[f.name] = f.body  # ty: ignore[missing-attribute]
        main = self.funcs.pop("main")
        last = body[-1]
        need(isinstance(last, ast.If) and ast.unparse(last.test) == "__name__ == '__main__'" and len(last.body) == 1 and not last.orelse, last)
        run = last.body[0].value  # ty: ignore[missing-attribute]
        need(isinstance(run, ast.Call) and run.func.id == "run" and len(run.args) == 3 and not run.keywords, last)
        need(run.args[0].id == "ws" and run.args[2].id == "main", last)
        names = [x.id for x in several(run.args[1])]
        need(sorted(names) == sorted(self.funcs), last, "every function must be listed once")
        self.index = {n: i for i, n in enumerate(names)}
        need(not set(names) & (EFFECTS | {"perform", "call"}), last)
        a, k = self.call(st.value, "Storage", (1, 1), {"files", "linkage", "comma", "ibm"})  # ty: ignore[missing-attribute]
        out = []
        for i, n in enumerate(names):
            out.append(
                f"/-- {n} -/\ndef {ns}.p{i} : List Python.Stmt :=\n  ["
                + ",\n   ".join(self.stmt(s) for s in self.funcs[n] if not isinstance(s, ast.Pass))
                + "]"
            )
        its = ",\n   ".join(map(self.item, several(a[0])))
        fs = ", ".join(map(self.file, several(k["files"]))) if "files" in k else ""
        lk = ",\n   ".join(map(self.item, several(k["linkage"]))) if "linkage" in k else ""
        out.append(
            f"def {ns}.py : Python.Program where\n  data := {{\n  items :=\n  [{its}]\n  linkage := [{lk}]\n  files := [{fs}]\n"
            f"  comma := {b('comma' in k and const(k['comma'], bool))}\n  ibm := {b('ibm' in k and const(k['ibm'], bool))} }}\n"
            f"  funcs := [{', '.join(f'{ns}.p{i}' for i in range(len(names)))}]\n  main := {self.block(main)}"
        )
        return "\n".join(out)


if __name__ == "__main__":
    print(Reader(open(sys.argv[1], encoding="utf-8").read()).program("Prog"))
