"""Resolved COBOL tree (cobparse) -> readable Java. NOT trusted: Lean checks the result (see JavaProof/Check.lean)."""

from __future__ import annotations

import re
from collections.abc import Iterator
from typing import TYPE_CHECKING, Any

from cobolean.parser.model import FLOATS
from cobolean.python_writer import has_goto, neg, simp

if TYPE_CHECKING:
    from cobolean.parser.model import Item, Program
    from cobolean.parser.trees import Written

FIGN = {" ": "SPACES", "0": "ZEROS", "\xff": "HIGH_VALUES", "\x9f": "EBCDIC_HIGH_VALUES", "\0": "LOW_VALUES", '"': "QUOTES"}
CMP = {"eq": "==", "ne": "!=", "lt": "<", "le": "<=", "gt": ">", "ge": ">="}
SETTERS = {"move": "set", "raw": "setRaw", "round": "setRounded", "check": "setChecked", "checkround": "setCheckedRounded"}
GETTERS = {"value": "get", "text": "text", "show": "show", "zoned": "zoned", "digits": "digits", "filled": "filled", "calculated": "calculated", "ref": "ref"}
#: usage -> method of Num; an IBM program says the same words for IBM's formats
USAGES = {
    "disp": "",
    "lead": ".leading()",
    "sepT": ".separateTrailing()",
    "sepL": ".separateLeading()",
    "comp": ".comp()",
    "comp3": ".comp3()",
    "comp5": ".comp5()",
    "compx": ".compx()",
    "index": ".index()",
}
IBM_USAGES = {
    "zdisp": "",
    "zlead": ".leading()",
    "sepT": ".separateTrailing()",
    "sepL": ".separateLeading()",
    "zcomp": ".comp()",
    "zcomp3": ".comp3()",
    "zcomp5": ".comp5()",
    "index": ".index()",
}

#: The functions of the library, by class. One letter per argument, `*` repeats the last ones.
#: D: a Dec; d: a calculated number, an int if all the `d` of the call are literals; f: a file; x: an item; .: anything else.
LIBRARY = {
    "Control": "bind:x. unbind:x initialize:. reset:x* call_external:. call_unknown:",
    "Numbers": "div:Dd argument_quotient:Dd. power:Dd remainder:Dd. fmax:D* fmin:D* floor:D intpart:D fabs:D float_max:DD float_min:DD float_order:DD fmod:Dd frem:Dd sqrt:D real_function:D. draw:.D drawn:D as_picture:Ddd as_picture_rounded:Ddd round_to:Dd. within:Dd whole_within:Ddd is_numeric_field:. moved:..",
    "Texts": "compare:.. part:.dd overlay:.dd. upper:. lower:. reverse:. trim:. trim_left:. trim_right:. length:. ord_:. char:D "
    "concatenate:.* is_numeric:. is_alpha:. is_upper:. is_lower:. is_class:.. edit_text:.. text_to_num:... unedit:. unedit_as:... numval:. numval_c:. numval_c_error:. "
    "test_numval:. string_into:.* string_into_part:.dd.* unstring:.* inspect_tally:.* inspect_replace:.* "
    "inspect_replace_part:.dd.* inspect_convert:..... inspect_convert_part:.dd....",
    "Dates": "test_date:D integer_of_date:D integer_of_day:D date_of_integer:D",
    "Console": "display:.* display_no_advancing:.* display_error:.* accept:. accept_omitted: clock:. current_date: environment:. has_environment:. set_environment:.. "
    "command_line: argument_count: accept_argument:. argument_position:D sleep:D. run_command:..",
    "Files": "open_input:f. open_output:f. open_extend:f. open_io:f. close:f. close_lock:f. close_no_rewind:f. close_unit:f. read:f "
    "read_at_end:f read_previous:f. read_key:f.. start:f.... write:f. write_or:f. write_after:f.d write_before:f.d rewrite:f.. "
    "delete:f. at_end:f invalid_key:f failed:f opened_as:f. file_error:f several_files:",
    "Sorts": "sort_begin:f release:f. sort_file:f.* sort_ordered:f.* return_:f sort_using:f* sort_giving:f* sort_end:f sort_table:.*",
    "Ibm": "quotient:Dd. cut:D.. float_error:D. settled:DD. certain:DD positive_root:D compare_ebcdic:.. ord_ebcdic:. char_ebcdic:D accept_raw:. past_end:",
    "Outside": "exchange:..D*",
    "Routines": "system_routine:....",
}
WHERE = {f.partition(":")[0]: (cls, f.partition(":")[2]) for cls, fs in LIBRARY.items() for f in fs.split()}
RENAMED = {"ord_": "ord", "char": "char_", "return_": "returnRecord"}
#: control functions, and helpers of the library that calls write
HELPERS = {
    "dec": "Numbers",
    "by": "Texts",
    "byAll": "Texts",
    "into": "Texts",
    "counting": "Texts",
    "replacing": "Texts",
    "ascending": "Sorts",
    "descending": "Sorts",
}

KEYWORDS = (
    set(
        """abstract assert boolean break byte case catch char class const continue default do double else enum
extends final finally float for goto if implements import instanceof int interface long native new package private
protected public return short static strictfp super switch synchronized this throw throws transient try void volatile
while true false null var record yield sealed permits main program args ws all run para perform call times fits forever clone
finalize notify wait""".split()
    )
    | {"goTo", "goBack", "stopRun", "getClass", "hashCode", "notifyAll", "toString", "equals"}
    | set(HELPERS)
)
CLASSES = set(LIBRARY) | set(
    """Dec Num NumFormat GnuFormats Edited Item Group Ref Storage Run Para Jump CobolError FatalError SizeError
Text Fill CobolFile Ebcdic IbmFormats IbmEdit String Object Integer Runnable System Math""".split()
)

#: A method cannot exceed 64 KB of bytecode: longer texts are cut into several methods.
LONGEST = 16000
#: Fields for one class: their creation is one method too.
FIELDS = 900


class Refused(Exception):
    pass


def camel(s: str) -> str:
    p = [x for x in s.lower().split("_") if x]
    return p[0] + "".join(x[:1].upper() + x[1:] for x in p[1:])


def jname(f: str) -> str:
    return RENAMED.get(f) or camel(f)


KEYWORDS |= {jname(f) for f in WHERE}


def jstr(s: str) -> str:
    return '"' + "".join("\\\\" if c == "\\" else '\\"' if c == '"' else c if 32 <= ord(c) < 127 else f"\\{ord(c):03o}" for c in s) + '"'


def ends(s: tuple) -> bool:
    """Nothing runs after this statement: javac refuses what follows. The same function as `ends` in JavaProof/Compile.lean."""
    k = s[0]
    if k in ("goto", "goback", "stop", "break", "continue", "return"):
        return True
    if k in ("if", "effif", "try"):
        a, b = {"if": (2, 3), "effif": (3, 4), "try": (5, 6)}[k]
        return any(map(ends, s[a])) and any(map(ends, s[b]))
    return False


def movable(body: list[tuple], loop: bool = False) -> bool:
    """The statements can go to another method: no `return`, no `break` or `continue` of a loop that is outside."""
    for s in body:
        if s[0] == "return" or s[0] in ("break", "continue") and not loop:
            return False
        inner = {"if": (2, 3), "effif": (3, 4), "try": (5, 6), "while": (3,), "times": (2,)}.get(s[0], ())
        if not all(movable(s[i], loop or s[0] in ("while", "times")) for i in inner):
            return False
    return True


class Gen:
    TAB = "    "

    def __init__(self, prog: Program, cls: str) -> None:
        self.p, self.cls = prog, cls + "Program" if cls in CLASSES else cls
        self.order = [n for n, _, _ in prog.paras]
        self.goto = {n: has_goto(b) for n, _, b in prog.paras}
        self.files = {f["name"]: f for f in prog.files.values() if f.get("used")}
        self.kinds = {i.name: i.kind for i in self.walk(prog.items + prog.linkage)}
        self.id: dict[str, str] = {}
        taken = set()
        for n in [*self.kinds, *self.files, *self.order]:
            base = c = camel(n)
            if c in KEYWORDS or re.fullmatch(r"k\d+", c):
                base = c = c + "_"
            k = 2
            while c.lower() in taken:
                c, k = f"{base}_{k}", k + 1
            taken.add(c.lower())
            self.id[n] = c
        self.targets: set[str] = set()  # paragraphs that need a constant P_X
        self.used = {"Control"}  # classes of the library to import
        self.pieces: list[str] = []  # methods cut out of a long paragraph
        self.k = 0

    def walk(self, xs: list[Item]) -> Iterator:
        for x in xs:
            yield x
            yield from self.walk(x.children)

    # ---- expressions
    def dec(self, v: Written | int, s: int) -> str:
        self.used.add("Numbers")
        if s:
            d = str(abs(v)).rjust(s + 1, "0")
            return f'dec("{"-" if v < 0 else ""}{d[:-s]}.{d[-s:]}")'
        return f"dec({v})" if abs(v) < 2**31 else f'dec("{v}")'

    def expr(self, e: tuple, dec: bool = False) -> str:
        """`dec`: a Dec is needed, not an int."""
        k = e[0]
        if k == "num":
            return str(e[1]) if not dec and not e[2] and abs(e[1]) < 2**31 else self.dec(e[1], e[2])
        if k == "str":
            return jstr(e[1])
        if k == "fill":
            return FIGN.get(e[1]) or f"all({jstr(e[1])})"
        if k == "none":
            return "null"
        if k == "load":
            return f"{self.id[e[2]]}.{GETTERS[e[1]]}({', '.join(self.expr(x, True) for x in e[3])})"
        if k == "prim":
            return self.call(e[1], e[2])
        if k in ("div", "pow"):
            return self.call({"div": "div", "pow": "power"}[k], [e[1], e[2]])
        if k == "neg":
            return self.expr(e[1], True) + ".negate()"
        return f"{self.expr(e[1], True)}.{dict(add='plus', sub='minus', mul='times')[k]}({self.expr(e[2])})"

    def call(self, f: str, args: tuple | list[tuple]) -> str:
        cls, spec = WHERE[f]
        self.used.add(cls)
        if spec.endswith("*"):
            spec = spec[:-1] + spec[-2:-1] * len(args)
        calc = [x for c, x in zip(spec, args, strict=False) if c == "d"]
        whole = all(x[0] == "num" and x[2] == 0 and abs(x[1]) < 2**31 or x[0] == "str" for x in calc)
        a = []
        for c, x in zip(spec, args, strict=False):
            if c in "fx":
                a.append(self.id[x[1]])
            else:
                a.append(self.expr(x, c == "D" or c == "d" and not whole))

        def group(name, xs):
            return self.used.add(HELPERS[name]) or f"{name}({', '.join(xs)})"

        if f == "unstring":
            n = args[3][1]
            a = (
                a[:3]
                + [group("byAll" if args[i][1] else "by", [a[i + 1]]) for i in range(4, 4 + 2 * n, 2)]
                + [group("into", a[i : i + 3]) for i in range(4 + 2 * n, len(a), 3)]
            )
        elif f.startswith("inspect_") and "convert" not in f:
            i = 3 if f.endswith("_part") else 1
            a = a[:i] + [group("counting" if f == "inspect_tally" else "replacing", a[j : j + 5]) for j in range(i, len(a), 5)]
        elif f in ("sort_file", "sort_ordered", "sort_table"):
            i = 2 if f == "sort_table" else 1
            a = a[:i] + [group({"asc": "ascending", "desc": "descending"}[args[j][1]], [a[j + 1]]) for j in range(i, len(a), 2)]
        return f"{jname(f)}({', '.join(a)})"

    def cond(self, c: tuple, p: int = 0) -> str:
        k = c[0]
        if k == "cmp":
            if c[2][0] == "prim" and c[2][1] in ("compare", "compare_ebcdic") and c[3] == ("num", 0, 0):
                return f"{self.expr(c[2])} {CMP[c[1]]} 0"
            return f"{self.expr(c[2], True)}.{c[1]}({self.expr(c[3])})"
        if k == "test":
            return self.expr(c[1])
        if k == "not":
            t = self.cond(c[1], 3)
            return f"!({t})" if c[1][0] == "cmp" and " " in t and not t.startswith("(") else "!" + t
        t = f"{self.cond(c[1], 2 if k == 'and' else 1)} {'&&' if k == 'and' else '||'} {self.cond(c[2], 3 if k == 'and' else 2)}"
        return f"({t})" if p > (2 if k == "and" else 1) else t

    # ---- statements
    def block(self, body: list[tuple], ind: int) -> list[str]:
        """Dead statements are left out. A text too long for one method is cut."""
        parts = []
        for s in body:
            parts.append((s, self.stmt(s, ind)))
            if ends(s):
                break

        def size(ps):
            return sum(len(x) for _, ls in ps for x in ls)

        while size(parts) > LONGEST:
            best = None  # the longest run of movable statements that fits in a method
            i = 0
            while i < len(parts):
                j = i
                while j < len(parts) and movable([parts[j][0]]) and parts[j][0][0] != "piece" and (j == i or size(parts[i : j + 1]) <= LONGEST):
                    j += 1
                if j > i and size(parts[i:j]) > 200 and (best is None or size(parts[i:j]) > size(parts[best[0] : best[1]])):
                    best = i, j
                i = max(j, i + 1)
            if best is None:
                break  # javac decides
            i, j = best
            name = f"{self.here}_part{len(self.pieces) + 1}"
            cut = [x[len(self.TAB) * (ind - 1) :] if x.startswith(self.TAB * ind) else x for _, ls in parts[i:j] for x in ls]
            self.pieces.append("\n".join([f"{self.TAB}private static void {name}() {{", *cut, self.TAB + "}"]))
            parts[i:j] = [(("piece",), [f"{self.TAB * ind}{name}();"])]
        return [x for _, ls in parts for x in ls]

    def para(self, n: str) -> str:
        self.targets.add(n)
        return "P_" + re.sub(r"(?<!^)([A-Z])", r"_\1", self.id[n]).upper()

    def if_(self, c: str, a: list[tuple], b: list[tuple], ind: int) -> list[str]:
        pad = self.TAB * ind
        r = [f"{pad}if ({c}) {{"] + self.block(a, ind + 1)
        if not b:
            return r + [pad + "}"]
        if len(b) == 1 and b[0][0] in ("if", "effif"):
            n = self.stmt(b[0], ind)
            if n[0].startswith(pad + "if ("):
                return r + [pad + "} else " + n[0].strip()] + n[1:]
        return r + [pad + "} else {"] + self.block(b, ind + 1) + [pad + "}"]

    def stmt(self, s: tuple, ind: int) -> list[str]:
        pad, k = self.TAB * ind, s[0]

        def ix(xs):
            return "".join(", " + self.expr(x, True) for x in xs)

        if k == "assign":
            return [f"{pad}{self.id[s[2]]}.{SETTERS[s[1]]}({self.expr(s[4])}{ix(s[3])});"]
        if k == "try":
            # the whole assignment is in the lambda: value, then subscripts, then the store, as in the model
            c = f"fits(() -> {self.id[s[2]]}.{SETTERS[s[1]]}({self.expr(s[4])}{ix(s[3])}))"
            if not s[5] and not s[6]:
                return [f"{pad}{c};"]
            if not s[6]:
                return self.if_("!" + c, s[5], [], ind)
            return self.if_(c, s[6], s[5], ind)
        if k == "if" and not s[2]:
            return self.if_(self.cond(neg(s[1])), s[3], [], ind)  # IF ... CONTINUE ELSE
        if k == "effif" and not s[3] and not s[4]:
            return [f"{pad}{self.call(s[1], s[2])};"]
        if k == "effif" and not s[3]:
            return self.if_("!" + self.call(s[1], s[2]), s[4], [], ind)
        if k == "if":
            return self.if_(self.cond(simp(s[1])), s[2], s[3], ind)
        if k == "effif":
            return self.if_(self.call(s[1], s[2]), s[3], s[4], ind)
        if k == "while":
            return [f"{pad}while ({'forever()' if s[2] is None else self.cond(neg(s[2]))}) {{"] + self.block(s[3], ind + 1) + [pad + "}"]
        if k == "times":
            self.k += 1
            return [f"{pad}for (var k{self.k} : times({self.expr(s[1])})) {{"] + self.block(s[2], ind + 1) + [pad + "}"]
        if k == "eff":
            return [f"{pad}{self.call(s[1], s[2])};"]
        if k == "perform":
            i, j = self.order.index(s[1]), self.order.index(s[2])
            names = self.order[i : j + 1]
            if i > j or any(self.goto[n] for n in names):
                return [f"{pad}perform({self.para(s[1])}, {self.para(s[2])});"]
            return [f"{pad}{self.id[n]}();" for n in names]
        if k == "call":
            return [f"{pad}call({self.para(s[1])}, {self.para(s[2])});"]
        if k == "goto":
            return [f"{pad}throw goTo({self.para(s[1])});"]
        return [pad + {"stop": "throw stopRun();", "goback": "throw goBack();", "break": "break;", "continue": "continue;", "return": "return;"}[k]]

    # ---- data
    def item(self, it: Item, parent: str, linkage: bool = False) -> list[str]:
        k, n = it.kind, self.id[it.name]
        if k[-1] in FLOATS:
            ty, mk = "Floating", f"({jstr(it.name)})" + ".comp1()" * (k[-1] == "float")
        elif k[0] == "num":
            usages = IBM_USAGES if self.p.ibm else USAGES
            if self.p.ibm and k[4] == "disp" and not k[3]:
                usages = USAGES  # without sign, both dialects agree
            if k[4] not in usages:
                raise Refused(f"usage {k[4]} in this dialect")
            ty, mk = "Num", f"({jstr(it.name)}, {k[1]}{f', {k[2]}' if k[2] else ''})" + ".signed()" * bool(k[3]) + usages[k[4]]
        elif k[0] in ("text", "textj"):
            ty, mk = "Text", f"({jstr(it.name)}, {k[1]})" + ".right()" * (k[0] == "textj")
        elif k[0] == "edited":
            ty, mk = "Edited", f"({jstr(it.name)}, {jstr(k[1])})" + ".blankWhenZero()" * bool(k[5]) + ".comma()" * bool(k[6])
        else:
            ty, mk = "Group", f"({jstr(it.name)})"
        mk = (
            (f"linkage{ty}" if linkage else ty.lower())
            + mk
            + f".occurs({it.occurs})" * bool(it.occurs)
            + (f".redefines({self.id[it.redefines]})" if it.redefines else "")
            + (f".value({self.expr(it.value)})" if it.value is not None else "")
        )
        r = [f"{self.TAB}static final {ty} {n} = {parent}.{mk};"]
        for c in it.children:
            r += self.item(c, n)
        return r

    def file(self, f: dict[str, Any]) -> str:
        t = f"ws.file({jstr(f['name'])}, {jstr(f['assign'][1] if f['assign'] else '')}, {self.id[f['rec'].name]})"
        t += {"line": ".line()", "indexed": ".indexed()", "sequential": ""}[f["org"]]
        t += {"sequential": "", "random": ".random()", "dynamic": ".dynamic()"}[f["access"]]
        if ks := f.get("keys"):
            t += f".key({self.id[ks[0].name]})"
            t += "".join(f".alternateKey{'WithDuplicates' * bool(d)}({self.id[k.name]})" for k, (_, d) in zip(ks[1:], f["alt"], strict=False))
        t += f".varying({f['varying']})" * bool(f["varying"])
        for k, n in (("depending", "depending_name"), ("status", "status_name"), ("assignTo", "to")):
            if f[n]:
                t += f".{k}({self.id[f[n]]})"
        t += ".optional()" * bool(f.get("optional")) + ".declared()" * bool(f.get("declared"))
        return f"{self.TAB}static final CobolFile {self.id[f['name']]} = {t};"

    def program(self, title: str = "") -> str:
        p, T = self.p, self.TAB
        data = [f"{T}static final Storage ws = new Storage(){'.ibm()' * bool(p.ibm)}{'.decimalComma()' * bool(p.dpc)};", ""]
        for i in p.items:
            data += self.item(i, "ws")
        for i in p.linkage:
            data += self.item(i, "ws", True)
        data += [""] + [self.file(f) for f in self.files.values()] if self.files else []
        body = []
        for n, _c, b in p.paras:
            self.pieces, self.here = [], self.id[n]
            body += ["", f"{T}static void {self.id[n]}() {{"] + self.block(b, 2) + [T + "}"]
            for x in self.pieces:
                body += ["", x]
        body += ["", f"{T}static void program() {{"] + self.stmt(("perform", self.order[0], self.order[p.nmain - 1]), 2) + [T + "}"]
        ps = [self.para(n) if n in self.targets else f"para({self.cls}::{self.id[n]})" for n in self.order]
        consts = [""] * bool(self.targets) + [f"{T}static final Para {self.para(n)} = para({self.cls}::{self.id[n]});" for n in self.order if n in self.targets]
        # long DATA DIVISIONs: the first fields go to classes that this one extends
        above, parent = [], ""
        while len(data) > FIELDS:
            name = f"{self.cls}Data{len(above) + 1}"
            above.append("\n".join([f"abstract class {name}{parent} {{", *data[:FIELDS], "}", ""]))
            data, parent = data[FIELDS:], f" extends {name}"
        out = [f"import static cobol.{c}.*;" for c in LIBRARY if c in self.used] + ["", "import cobol.*;", ""] + above
        title = re.sub(r"[^\w .()+-]", "_", title)  # a file name must not be able to close the comment
        out += [f"/** {title} */"] if title else []
        out += [
            f"public final class {self.cls}{parent} {{",
            *data,
            *consts,
            *body,
            "",
            f"{T}public static void main(String[] args) {{",
            f"{T}{T}run(args, ws, {self.cls}::program,",
        ]
        out += [f"{T}{T}{T}{x}{',' if i < len(ps) - 1 else ');'}" for i, x in enumerate(ps)]
        return "\n".join(out + [T + "}", "}", ""])
