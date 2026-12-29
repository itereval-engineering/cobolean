"""Resolved COBOL tree (cobparse) -> Lean term `Cobol.Program`. TRUSTED: it says which program
the theorem talks about."""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING, Any

from cobolean.parser.model import FLOATS

if TYPE_CHECKING:
    from cobolean.dialect import Ibm
    from cobolean.parser.model import Item, Program


def ls(s: str) -> str:
    return '"' + "".join("\\\\" if c == "\\" else '\\"' if c == '"' else c if 32 <= ord(c) < 127 else f"\\x{ord(c):02x}" for c in s) + '"'


def li(n: int) -> str:
    return f"(.ofNat {n})" if n >= 0 else f"(.negSucc {-n - 1})"


def lst(xs: Iterator) -> str:
    return "[" + ", ".join(xs) + "]"


def b(x: Ibm | bool | None) -> str:
    return "true" if x else "false"


def expr(e: tuple) -> str:
    k = e[0]
    if k == "num":
        return f"(.num {li(e[1])} {e[2]})"
    if k == "str":
        return f"(.str {ls(e[1])})"
    if k == "fill":
        return f"(.fill {ls(e[1])})"
    if k == "none":
        return ".none"
    if k == "load":
        return f"(.load .{e[1]} {ls(e[2])} {lst(map(expr, e[3]))})"
    if k == "prim":
        return f"(.prim {ls(e[1])} {lst(map(expr, e[2]))})"
    if k == "neg":
        return f"(.neg {expr(e[1])})"
    return f"(.{k} {expr(e[1])} {expr(e[2])})"


def cond(c: tuple) -> str:
    k = c[0]
    if k == "cmp":
        return f"(.cmp .{c[1]} {expr(c[2])} {expr(c[3])})"
    if k == "test":
        return f"(.test {expr(c[1])})"
    if k == "not":
        return f"(.not {cond(c[1])})"
    return f"(.{k} {cond(c[1])} {cond(c[2])})"


class Emit:
    def __init__(self, prog: Program) -> None:
        self.p = prog
        self.i = {n: i for i, (n, _, _) in enumerate(prog.paras)}

    def block(self, xs: list[tuple]) -> str:
        return lst(map(self.stmt, xs))

    def stmt(self, s: tuple) -> str:
        k = s[0]
        if k in ("assign", "try"):
            t = f"{'.assign' if k == 'assign' else '.tryAssign'} .{s[1]} {ls(s[2])} {lst(map(expr, s[3]))} {expr(s[4])}"
            return t if k == "assign" else f"{t} {self.block(s[5])} {self.block(s[6])}"
        if k == "if":
            return f".ite {cond(s[1])} {self.block(s[2])} {self.block(s[3])}"
        if k == "while":
            return f".loop {'none' if s[2] is None else f'(some {cond(s[2])})'} {self.block(s[3])}"
        if k == "times":
            return f".times {expr(s[1])} {self.block(s[2])}"
        if k == "eff":
            return f".eff {ls(s[1])} {lst(map(expr, s[2]))}"
        if k == "effif":
            return f".effIf {ls(s[1])} {lst(map(expr, s[2]))} {self.block(s[3])} {self.block(s[4])}"
        if k == "perform":
            return f".perform {self.i[s[1]]} {self.i[s[2]]}"
        if k == "call":
            return f".call {self.i[s[1]]} {self.i[s[2]]}"
        if k == "goto":
            return f".goto {self.i[s[1]]}"
        return {"stop": ".stop", "goback": ".goback", "break": ".exitPerform", "continue": ".exitCycle", "return": ".exitPara"}[k]

    def item(self, it: Item) -> str:
        k = it.kind
        kd = {
            "group": lambda: ".group",
            "num": lambda: f"(.float {b(k[4] == 'double')})" if k[4] in FLOATS else f"(.num {k[1]} {k[2]} {b(k[3])} .{k[4]})",
            "text": lambda: f"(.text {k[1]} false)",
            "textj": lambda: f"(.text {k[1]} true)",
            "edited": lambda: f"(.edited {ls(k[1])} {b(k[5])} {b(k[6])})",
        }[k[0]]()
        v = ".none" if it.value is None else expr(it.value)
        return f".mk {ls(it.name)} {kd} {it.occurs or 0} {ls(it.redefines or '')} {v} {lst(self.item(c) for c in it.children)}"

    def file(self, f: dict[str, Any]) -> str:
        ks = f.get("keys") or []
        alt = lst(f"({ls(k.name)}, {b(d)})" for k, (_, d) in zip(ks[1:], f["alt"], strict=False))
        return (
            f"⟨{ls(f['name'])}, {ls(f['assign'][1] if f['assign'] else '')}, {ls(f['rec'].name)}, .{f['org']}, .{f['access']}, "
            f"{ls(ks[0].name if ks else '')}, {alt}, {f['varying']}, {ls(f['depending_name'])}, {ls(f['status_name'])}, "
            f"{ls(f['to'])}, {b(f.get('optional'))}, {b(f.get('declared'))}⟩"
        )

    def program(self, ns: str) -> str:
        """Definitions `ns.cob : Cobol.Program`, one per paragraph."""
        out = []
        for i, (_n, c, body) in enumerate(self.p.paras):
            out.append(f"/-- {c or 'start'} -/\ndef {ns}.c{i} : List Cobol.Stmt :=\n  [" + ",\n   ".join(map(self.stmt, body)) + "]")
        its = ",\n   ".join(map(self.item, self.p.items))
        lk = ",\n   ".join(map(self.item, self.p.linkage))
        fs = ", ".join(self.file(f) for f in self.p.files.values() if f.get("used"))
        out.append(
            f"def {ns}.cob : Cobol.Program where\n  data := {{\n  items :=\n  [{its}]\n  linkage := [{lk}]\n  files := [{fs}]\n"
            f"  comma := {b(self.p.dpc)}\n  ibm := {b(self.p.ibm)} }}\n"
            f"  paras := [{', '.join(f'{ns}.c{i}' for i in range(len(self.p.paras)))}]\n  last := {self.p.nmain - 1}"
        )
        return "\n".join(out)
