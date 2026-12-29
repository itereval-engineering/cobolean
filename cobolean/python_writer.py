"""Resolved COBOL tree -> readable Python. NOT trusted: Lean checks the result (see Check)."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

from cobolean.parser.model import FLOATS

if TYPE_CHECKING:
    from cobolean.parser.model import Item, Program

FIGN = {" ": "SPACES", "0": "ZEROS", "\xff": "HIGH_VALUES", "\x9f": "EBCDIC_HIGH_VALUES", "\0": "LOW_VALUES", '"': "QUOTES"}
OPS = {"eq": "==", "ne": "!=", "lt": "<", "le": "<=", "gt": ">", "ge": ">="}
NEG = {"eq": "ne", "ne": "eq", "lt": "ge", "ge": "lt", "gt": "le", "le": "gt"}
MODES = {"move": "", "raw": "raw.", "round": "rounded.", "check": "checked.", "checkround": "checked_rounded."}
LOADS = {"value": "", "text": "text.", "show": "show.", "zoned": "zoned.", "digits": "digits.", "filled": "filled.", "calculated": "calculated.", "ref": "ref."}


def pstr(s: str) -> str:
    out = []
    for c in s:
        o = ord(c)
        out.append("\\\\" if c == "\\" else '\\"' if c == '"' else c if 32 <= o < 127 else f"\\x{o:02x}")
    return '"' + "".join(out) + '"'


def num(v: int, s: int) -> str:
    if s == 0:
        return str(v)
    d = str(abs(v)).rjust(s + 1, "0")
    return f'Decimal("{"-" if v < 0 else ""}{d[:-s]}.{d[-s:]}")'


def subs(xs: tuple) -> str:
    return "[" + ", ".join(expr(x) for x in xs) + "]" if xs else ""


PREC = {"add": 1, "sub": 1, "mul": 2, "neg": 3}


def expr(e: tuple, p: int = 0) -> str:
    k = e[0]
    if k == "num":
        t = num(e[1], e[2])
        return f"({t})" if e[1] < 0 and e[2] == 0 and p else t
    if k == "str":
        return pstr(e[1])
    if k == "fill":
        return FIGN.get(e[1]) or f"ALL({pstr(e[1])})"
    if k == "none":
        return "None"
    if k == "load":
        return f"ws.{LOADS[e[1]]}{e[2]}{subs(e[3])}"
    if k == "prim":
        return f"{e[1]}({', '.join(expr(x) for x in e[2])})"
    if k == "div":
        return f"div({expr(e[1])}, {expr(e[2])})"
    if k == "pow":
        return f"power({expr(e[1])}, {expr(e[2])})"
    q = PREC[k]
    if k == "neg":
        t = f"-{expr(e[1], 4)}"
    else:
        t = f"{expr(e[1], q)} {dict(add='+', sub='-', mul='*')[k]} {expr(e[2], q + 1)}"
    return f"({t})" if p > q else t


def neg(c: tuple) -> tuple:
    """Must be the same function as `Cond.negate` in Lean."""
    k = c[0]
    if k == "cmp":
        return ("cmp", NEG[c[1]], c[2], c[3])
    if k == "not":
        return simp(c[1])
    if k == "and":
        return ("or", neg(c[1]), neg(c[2]))
    if k == "or":
        return ("and", neg(c[1]), neg(c[2]))
    return ("not", c)


def simp(c: tuple) -> tuple:
    if c[0] == "not":
        return neg(c[1])
    if c[0] in ("and", "or"):
        return (c[0], simp(c[1]), simp(c[2]))
    return c


def cond(c: tuple, p: int = 0) -> str:
    k = c[0]
    if k == "cmp":
        t, q = f"{expr(c[2], 1)} {OPS[c[1]]} {expr(c[3], 1)}", 4
    elif k == "test":
        t, q = expr(c[1]), 9
    elif k == "not":
        t, q = f"not {cond(c[1], 3)}", 3
    elif k == "and":
        t, q = f"{cond(c[1], 2)} and {cond(c[2], 3)}", 2
    else:
        t, q = f"{cond(c[1], 1)} or {cond(c[2], 2)}", 1
    return f"({t})" if q < p else t


class Gen:
    def __init__(self, prog: Program) -> None:
        self.p = prog
        self.order = [n for n, _, _ in prog.paras]
        self.goto = {n: has_goto(b) for n, _, b in prog.paras}

    def block(self, body: list[tuple], ind: int) -> list[str]:
        pad = "    " * ind
        out = []
        for s in body:
            out += self.stmt(s, ind)
        return out or [pad + "pass"]

    def assign(self, s: tuple) -> str:
        return f"ws.{MODES[s[1]]}{s[2]}{subs(s[3])} = {expr(s[4])}"

    def stmt(self, s: tuple, ind: int) -> list[str]:
        pad = "    " * ind
        k = s[0]
        if k == "assign":
            return [pad + self.assign(s)]
        if k == "try":
            r = [pad + "try:", pad + "    " + self.assign(s), pad + "except ArithmeticError:"] + self.block(s[5], ind + 1)
            return r + ([pad + "else:"] + self.block(s[6], ind + 1) if s[6] else [])
        if k in ("if", "effif"):
            if k == "if":
                c, a, b = cond(simp(s[1])), s[2], s[3]
            else:
                c, a, b = f"{s[1]}({', '.join(expr(x) for x in s[2])})", s[3], s[4]
            r = [f"{pad}if {c}:"] + self.block(a, ind + 1)
            if len(b) == 1 and b[0][0] in ("if", "effif"):
                n = self.stmt(b[0], ind)
                n[0] = pad + "el" + n[0].strip()
                return r + n
            return r + ([pad + "else:"] + self.block(b, ind + 1) if b else [])
        if k == "while":
            return [f"{pad}while {'True' if s[2] is None else cond(neg(s[2]))}:"] + self.block(s[3], ind + 1)
        if k == "times":
            return [f"{pad}for _ in range({expr(s[1])}):"] + self.block(s[2], ind + 1)
        if k == "eff":
            return [f"{pad}{s[1]}({', '.join(expr(x) for x in s[2])})"]
        if k == "perform":
            i, j = self.order.index(s[1]), self.order.index(s[2])
            names = self.order[i : j + 1]
            if any(self.goto[n] for n in names):
                return [f"{pad}perform({s[1]}, {s[2]})"]
            return [f"{pad}{n}()" for n in names]
        if k == "call":
            return [f"{pad}call({s[1]}, {s[2]})"]
        if k == "goto":
            return [f"{pad}raise GoTo({s[1]})"]
        return [pad + {"stop": "raise StopRun", "goback": "raise GoBack", "break": "break", "continue": "continue", "return": "return"}[k]]

    def item(self, it: Item, ind: int) -> list[str]:
        pad = "    " * ind
        k = it.kind
        a = [f'"{it.name}"']
        if k[-1] in FLOATS:
            a.append(f"Float(long={k[-1] == 'double'})")
        elif k[0] == "num":
            x = [str(k[1])] + ([str(k[2])] if k[2] else []) + (["signed=True"] if k[3] else []) + ([f'usage="{k[4]}"'] if k[4] != "disp" else [])
            a.append(f"Num({', '.join(x)})")
        elif k[0] == "text":
            a.append(f"Text({k[1]})")
        elif k[0] == "textj":
            a.append(f"Text({k[1]}, right=True)")
        elif k[0] == "edited":
            a.append(f'Edited("{k[1]}"' + (", blank_when_zero=True" if k[5] else "") + (", comma=True)" if k[6] else ")"))
        opt = (
            ([f"occurs={it.occurs}"] if it.occurs else [])
            + ([f'redefines="{it.redefines}"'] if it.redefines else [])
            + ([f"value={expr(it.value)}"] if it.value is not None else [])
        )
        if k[0] == "group":
            r = [f"{pad}Item({a[0]}, children=["]
            for c in it.children:
                r += self.item(c, ind + 1)
            return r + [f"{pad}]" + "".join(", " + o for o in opt) + "),"]
        return [f"{pad}Item({', '.join(a + opt)}),"]

    def file(self, f: dict[str, Any]) -> str:
        o = [f'"{f["name"]}"', pstr(f["assign"][1] if f["assign"] else ""), f'"{f["rec"].name}"', f'org="{f["org"]}"']
        if f["access"] != "sequential":
            o.append(f'access="{f["access"]}"')
        if f.get("keys"):
            o.append(f'key="{f["keys"][0].name}"')
            if len(f["keys"]) > 1:
                o.append("alt=[" + ", ".join(f'("{k.name}", {d})' for k, (_, d) in zip(f["keys"][1:], f["alt"], strict=False)) + "]")
        if f["varying"]:
            o.append(f"varying={f['varying']}")
        for k, n in (("depending", "depending_name"), ("status", "status_name"), ("assign_to", "to")):
            if f[n]:
                o.append(f'{k}="{f[n]}"')
        if f.get("optional"):
            o.append("optional=True")
        if f.get("declared"):
            o.append("declared=True")
        return f"    File({', '.join(o)}),"

    def program(self, title: str = "") -> str:
        p = self.p
        title = re.sub(r"[^\w .()+-]", "_", title)  # a file name must not be able to close the docstring
        out = [f'"""{title}"""', "from cobolrt import *", "", "ws = Storage(["]
        for it in p.items:
            out += self.item(it, 1)
        if p.linkage:
            out.append("], linkage=[")
            for it in p.linkage:
                out += self.item(it, 1)
        fs = [self.file(f) for f in p.files.values() if f.get("used")]
        out += ["], files=["] + fs if fs else []
        out.append("]" + ", comma=True" * p.dpc + ", ibm=True" * bool(p.ibm) + ")")
        for n, _c, b in p.paras:
            out += ["", "", f"def {n}():"] + self.block(b, 1)
        out += ["", "", "def main():"] + self.stmt(("perform", self.order[0], self.order[p.nmain - 1]), 1)
        out += ["", "", 'if __name__ == "__main__":', f"    run(ws, [{', '.join(self.order)}], main)", ""]
        return "\n".join(out)


def has_goto(body: list[tuple]) -> bool:
    for s in body:
        if s[0] == "goto":
            return True
        for x in s:
            if isinstance(x, list) and has_goto(x):
                return True
    return False


def generate(prog: Program, title: str = "") -> str:
    return Gen(prog).program(title)
