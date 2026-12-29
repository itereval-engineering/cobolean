"""Resolved COBOL tree -> readable Rust, as in runtimes/rust/INTERFACE.md. NOT trusted: Lean checks the result (see RustProof/Check.lean)."""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING, Any

from cobolean.python_writer import FIGN, OPS, has_goto, neg, simp

if TYPE_CHECKING:
    from cobolean.parser.model import Item, Program

LOADS = {"value": "get", "text": "text", "show": "show", "zoned": "zoned", "digits": "digits", "filled": "filled", "calculated": "calculated", "ref": "loc"}
STORES = {"move": "set", "raw": "set_raw", "round": "set_rounded", "check": "set_checked", "checkround": "set_checked_rounded"}
# Functions that read the program or its machine: methods of `ws`, like all the effects.
METHODS = set(
    """text_to_num unedit unedit_as numval numval_c numval_c_error test_numval is_numeric is_numeric_field moved clock environment
command_line argument_count current_date at_end invalid_key failed opened_as""".split()
)
# Functions with any number of arguments: how many come before the array.
FIXED = {
    **dict.fromkeys("display display_no_advancing display_error concatenate fmax fmin reset".split(), 0),
    **dict.fromkeys("inspect_tally inspect_replace sort_file sort_ordered sort_using sort_giving".split(), 1),
    **dict.fromkeys("string_into sort_table exchange".split(), 2),
    **dict.fromkeys("inspect_replace_part".split(), 3),
    **dict.fromkeys("string_into_part unstring".split(), 4),
}
CLOSES = ("close", "close_lock", "close_no_rewind", "close_unit")
FILE_FIRST = set(
    """at_end invalid_key failed opened_as file_error open_input open_output open_extend open_io read read_at_end
read_previous read_key start write write_or write_after write_before rewrite delete sort_begin release sort_file sort_ordered sort_end return_
sort_using sort_giving""".split()
) | set(CLOSES)
USAGES = {
    "lead": "Lead",
    "sepT": "SepT",
    "sepL": "SepL",
    "comp3": "Comp3",
    "comp": "Comp",
    "comp5": "Comp5",
    "compx": "Compx",
    "index": "Index",
    "zdisp": "Zdisp",
    "zlead": "Zlead",
    "zcomp3": "Zcomp3",
    "zcomp": "Zcomp",
    "zcomp5": "Zcomp5",
}
KEYWORDS = set(
    """as async await break const continue crate dyn else enum extern false fn for if impl in let loop match mod move
mut pub ref return self static struct super trait true type unsafe use where while abstract become box do final macro override
priv typeof unsized virtual yield try gen union""".split()
)
# Names of the library that a paragraph or a field must not hide.
OURS = set(
    """program main run times data float double float_max float_min float_order file group num text text_right edited div argument_quotient power compare compare_ebcdic quotient cut
ord_ebcdic char_ebcdic part overlay remainder upper lower reverse trim trim_left trim_right length ord_ fmax fmin floor intpart
fabs fmod frem is_alpha is_upper is_lower concatenate char integer_of_date integer_of_day date_of_integer test_date drawn sqrt real_function
as_picture as_picture_rounded round_to is_class edit_text within whole_within float_error settled certain positive_root
para ws run_with parse_small outside""".split()
)
CONSTS = {"ITEMS", "LINKAGE", "FILES", "DATA", "SPACES", "ZEROS", "HIGH_VALUES", "LOW_VALUES", "QUOTES", "EBCDIC_HIGH_VALUES", "ALL", "NONE"}


def bstr(s: str, text: bool = False) -> str:  # text: the inside of a `&str`, where `\\x` is for ASCII only
    codes = {"\\": "\\\\", '"': '\\"'} | {chr(n): f"\\u{{{n:x}}}" if text and n > 127 else f"\\x{n:02x}" for n in (*range(32), *range(127, 256))}
    return 'b"' + "".join(codes.get(c, c) for c in s) + '"'


def digits(v: int, s: int) -> str:
    d = str(abs(v)).rjust(s + 1, "0")
    return ("-" if v < 0 else "") + (f"{d[:-s]}.{d[-s:]}" if s else d)


def ends(s: tuple) -> bool:
    """Must be the same function as `ends` in RustProof/Compile.lean."""
    k = s[0]
    if k in ("goto", "goback", "stop", "break", "continue", "return"):
        return True
    if k in ("if", "effif", "try"):
        a, b = {"if": (2, 3), "effif": (3, 4), "try": (5, 6)}[k]
        return any(map(ends, s[a])) and any(map(ends, s[b]))
    return False


class Gen:
    def __init__(self, prog: Program) -> None:
        self.p = prog
        self.order = [n for n, _, _ in prog.paras]
        self.goto = {n: has_goto(b) for n, _, b in prog.paras}
        self.items = [i.name for i in self.walk(prog.items)] + [i.name for i in self.walk(prog.linkage)]
        self.files = [f for f in prog.files.values() if f.get("used")]
        taken = set(CONSTS)
        self.const = {n: self.free(n.upper(), taken) for n in self.items}
        self.file_const = {f["name"]: self.free(f["name"].upper(), taken) for f in self.files}
        taken = KEYWORDS | OURS
        self.fn = {n: self.free(n, taken) for n in self.order}  # ty: ignore[invalid-argument-type]
        self.targets: set[str] = set()

    @staticmethod
    def free(n: str, taken: set[str]) -> str:
        while n in taken:
            n += "_"
        taken.add(n)
        return n

    def walk(self, xs: list[Item]) -> Iterator:
        for x in xs:
            yield x
            yield from self.walk(x.children)

    # ---- expressions
    def num(self, e: tuple, native: bool) -> str:
        """`native`: a plain integer can stand here."""
        return str(e[1]) if native and e[2] == 0 and -(2**63) <= e[1] < 2**63 else f"dec!({digits(e[1], e[2])})"

    def expr(self, e: tuple, native: bool = False, p: int = 0) -> str:
        k = e[0]
        if k == "num":
            return self.num(e, native)
        if k == "str":
            return bstr(e[1])
        if k == "fill":
            return FIGN.get(e[1]) or f"ALL({bstr(e[1])})"
        if k == "none":
            return "NONE"
        if k == "load":
            return f"ws.{LOADS[e[1]]}{'_at' if e[3] else ''}({self.const[e[2]]}{self.subs(e[3])})?"
        if k == "prim":
            return self.call(e[1], e[2])
        if k in ("div", "pow"):
            return self.call({"div": "div", "pow": "power"}[k], e[1:3])
        if k == "neg":
            t, q = "-" + self.expr(e[1], False, 3), 3
        else:
            q = {"add": 1, "sub": 1, "mul": 2}[k]
            t = f"{self.expr(e[1], False, q)} {dict(add='+', sub='-', mul='*')[k]} {self.expr(e[2], True, q + 1)}"
        return f"({t})" if p > q else t

    def subs(self, xs: tuple) -> str:
        return ", &[" + ", ".join(self.expr(x) for x in xs) + "]" if xs else ""

    def named(self, f: str, i: int, x: tuple) -> str | None:
        if i == 0 and f in FILE_FIRST or f in ("sort_using", "sort_giving"):
            return self.file_const[x[1]]
        if i == 0 and f in ("bind", "unbind") or f == "reset":
            return self.const[x[1]]
        return None

    def element(self, f: str, i: int, x: tuple) -> str:
        t = self.named(f, i, x) or self.expr(x, x[0] == "num" and abs(x[1]) < 2**31)
        return t if x[0] == "str" and t.startswith("b") else "&" + (f"({t})" if x[0] in ("add", "sub", "mul") else t)

    def call(self, f: str, args: tuple, effect: bool = False) -> str:
        n = FIXED.get(f, len(args))
        a = [self.named(f, i, x) or self.expr(x, True) for i, x in enumerate(args[:n])]
        if f in FIXED:
            a.append("&[" + ", ".join(self.element(f, i, x) for i, x in enumerate(args) if i >= n) + "]")
        name = f + "_checked" if f in CLOSES and len(args) == 2 else f
        return f"{'ws.' if effect or f in METHODS else ''}{name}({', '.join(a)})?"

    def cond(self, c: tuple, p: int = 0) -> str:
        k = c[0]
        if k == "cmp":
            t, q = f"{self.expr(c[2])} {OPS[c[1]]} {self.expr(c[3], True)}", 3
        elif k == "test":
            t, q = self.expr(c[1]), 9
        elif k == "not":
            t, q = "!" + self.cond(c[1], 4), 4
        elif k == "and":
            t, q = f"{self.cond(c[1], 2)} && {self.cond(c[2], 3)}", 2
        else:
            t, q = f"{self.cond(c[1], 1)} || {self.cond(c[2], 2)}", 1
        return f"({t})" if p > q else t

    # ---- statements
    def block(self, body: list[tuple], ind: int) -> list[str]:
        out = []
        for s in body:
            out += self.stmt(s, ind)
            if ends(s):
                break
        return out

    def para(self, n: str) -> str:
        self.targets.add(n)
        return "para::" + self.fn[n].upper()

    def assign(self, s: tuple) -> str:
        return f"ws.{STORES[s[1]]}{'_at' if s[3] else ''}({self.const[s[2]]}, {self.expr(s[4], True)}{self.subs(s[3])})"

    def if_(self, c: str, a: list[tuple], b: list[tuple], ind: int) -> list[str]:
        pad = "    " * ind
        r = [f"{pad}if {c} {{"] + self.block(a, ind + 1)
        if not b:
            return r + [pad + "}"]
        if len(b) == 1 and b[0][0] in ("if", "effif", "try"):
            n = self.stmt(b[0], ind)
            return r + [pad + "} else " + n[0].strip()] + n[1:]
        return r + [pad + "} else {"] + self.block(b, ind + 1) + [pad + "}"]

    def stmt(self, s: tuple, ind: int) -> list[str]:
        pad, k = "    " * ind, s[0]
        if k == "assign":
            return [f"{pad}{self.assign(s)}?;"]
        if k == "try":
            c = f"ws.fits(|ws| {self.assign(s)})?"
            return self.if_(c, s[6], s[5], ind) if s[6] else self.if_("!" + c, s[5], [], ind)
        if k == "if":
            return self.if_(self.cond(simp(s[1])), s[2], s[3], ind)
        if k == "effif":
            return self.if_(self.call(s[1], s[2], True), s[3], s[4], ind)
        if k == "while":
            return [f"{pad}loop {{" if s[2] is None else f"{pad}while {self.cond(neg(s[2]))} {{"] + self.block(s[3], ind + 1) + [pad + "}"]
        if k == "times":
            return [f"{pad}for _ in times({self.expr(s[1], True)})? {{"] + self.block(s[2], ind + 1) + [pad + "}"]
        if k == "eff":
            return [f"{pad}{self.call(s[1], s[2], True)};"]
        if k == "perform":
            i, j = self.order.index(s[1]), self.order.index(s[2])
            names = self.order[i : j + 1]
            if i > j or any(self.goto[n] for n in names):
                return [f"{pad}ws.perform({self.para(s[1])}, {self.para(s[2])})?;"]
            return [f"{pad}{self.fn[n]}(ws)?;" for n in names]
        if k == "call":
            return [f"{pad}ws.call({self.para(s[1])}, {self.para(s[2])})?;"]
        if k == "goto":
            return [f"{pad}return Err(GoTo({self.para(s[1])}));"]
        return [
            pad + {"stop": "return Err(StopRun);", "goback": "return Err(GoBack);", "break": "break;", "continue": "continue;", "return": "return Ok(());"}[k]
        ]

    def func(self, name: str, body: list[tuple]) -> list[str]:
        return ["", f"fn {name}(ws: &mut Ws) -> Flow {{"] + self.block(body, 1) + ([] if any(map(ends, body)) else ["    Ok(())"]) + ["}"]

    # ---- data
    def item(self, it: Item, ind: int) -> list[str]:
        pad, k, v, o = "    " * ind, it.kind, it.value, ""
        if k[-1] in ("float", "double"):
            mk = f'{k[-1]}("{it.name}")'
        elif k[0] == "num":
            mk = f'num("{it.name}", {k[1]}, {k[2]})'
            o = ".signed()" * bool(k[3]) + (f".usage(Usage::{USAGES[k[4]]})" if k[4] != "disp" else "")
        elif k[0] in ("text", "textj"):
            mk = f'{"text" if k[0] == "text" else "text_right"}("{it.name}", {k[1]})'
        elif k[0] == "edited":
            mk = f'edited("{it.name}", "{k[1]}")'
            o = ".blank_when_zero()" * bool(k[5]) + ".comma()" * bool(k[6])
        else:
            mk = None
        o += (f".occurs({it.occurs})" if it.occurs else "") + (f'.redefines("{it.redefines}")' if it.redefines else "")
        if v is not None and v[0] != "none":
            o += {"num": lambda: f'.number("{digits(v[1], v[2])}")', "str": lambda: f".chars({bstr(v[1])})", "fill": lambda: f".all({bstr(v[1])})"}[v[0]]()
        if mk:
            return [f"{pad}{mk}{o},"]
        inside = [x for c in it.children for x in self.item(c, ind + 1)]
        return [f'{pad}group("{it.name}", &[', *inside, f"{pad}]){o},"]

    def file(self, f: dict[str, Any]) -> str:
        t = f'file("{f["name"]}", {bstr(f["assign"][1] if f["assign"] else "", text=True)[1:]}, "{f["rec"].name}")'
        t += {"line": ".line()", "indexed": ".indexed()", "sequential": ""}[f["org"]] + (f".{f['access']}()" if f["access"] != "sequential" else "")
        ks = f.get("keys") or []
        if ks:
            t += f'.key("{ks[0].name}")' + "".join(
                f'.alternate_key{"_duplicates" if d else ""}("{k.name}")' for k, (_, d) in zip(ks[1:], f["alt"], strict=False)
            )
        if f["varying"]:
            t += f".varying({f['varying']})"
        for m, n in (("depending", "depending_name"), ("status", "status_name"), ("assign_to", "to")):
            if f[n]:
                t += f'.{m}("{f[n]}")'
        return f"    {t}{'.optional()' * bool(f.get('optional'))}{'.declared()' * bool(f.get('declared'))},"

    def static(self, name: str, ty: str, rows: list[str]) -> list[str]:
        return [f"static {name}: &[{ty}] = &["] + rows + ["];"] if rows else [f"static {name}: &[{ty}] = &[];"]

    def program(self, title: str = "") -> str:
        title = " ".join(title.split())  # a file name must not be able to end the comment
        p = self.p
        funcs = []
        for n, _c, b in p.paras:
            funcs += self.func(self.fn[n], b)
        funcs += self.func("program", [("perform", self.order[0], self.order[p.nmain - 1])])
        out = [f"//! {title}", "#![allow(dead_code, nonstandard_style, clippy::all)]", "use cobol::*;", ""]
        out += self.static("ITEMS", "Item", [r for i in p.items for r in self.item(i, 1)])
        out += self.static("LINKAGE", "Item", [r for i in p.linkage for r in self.item(i, 1)])
        out += self.static("FILES", "File", [self.file(f) for f in self.files])
        out += ["static DATA: Data = data(ITEMS, LINKAGE, FILES)" + ".decimal_comma()" * bool(p.dpc) + ".ibm()" * bool(p.ibm) + ";", ""]
        out += [f"const {self.const[n]}: Field = Field({i});" for i, n in enumerate(self.items)]
        out += [f"const {self.file_const[f['name']]}: FileId = FileId({i});" for i, f in enumerate(self.files)]
        if self.targets:
            out += ["", "/// The paragraphs reached by a jump, a range or a CALL.", "mod para {", "    use cobol::Para;"]
            out += [f"    pub const {self.fn[n].upper()}: Para = Para({i});" for i, n in enumerate(self.order) if n in self.targets] + ["}"]
        out += funcs + ["", "fn main() {", f"    run(&DATA, &[{', '.join(self.fn[n] for n in self.order)}], program)", "}", ""]
        return "\n".join(out)


def generate(prog: Program, title: str = "") -> str:
    return Gen(prog).program(title)
