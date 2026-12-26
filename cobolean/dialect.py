"""The IBM Enterprise COBOL dialect: what differs from GnuCOBOL in the resolved tree. TRUSTED.

Options modelled: the defaults of IBM, TRUNC(STD), NUMPROC(NOPFD), DISPSIGN(COMPAT), and ARITH(COMPAT)
or ARITH(EXTEND). Sources and doubts are listed in IBM.md. A form whose result is not documented
precisely enough is refused.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from cobolean.ibm_floating import decimal_exponent, has_division
from cobolean.ibm_functions import INTEGERS, guarded, is_whole, whole_range
from cobolean.source import Unsupported

if TYPE_CHECKING:
    from cobolean.parser.model import Item, Program
    from cobolean.parser.trees import Written
    from cobolean.source import Tok

USAGE = {"lead": "zlead", "comp3": "zcomp3", "comp": "zcomp", "comp5": "zcomp5"}
HIGH = b"\xff".decode("cp037").encode("latin-1").decode("latin-1")  # the character of the EBCDIC byte FF


#: compiler options without effect on what a program of the model computes, or whose default is the one modelled
HARMLESS = set(
    """ADATA ADV AFP ARCH AWO BUFSIZE BUF CICS COMPILE C COPYLOC COPYRIGHT DATA DBCS DECK D DIAGTRUNC DTR DLL DUMP DU DYNAM DYN
EXPORTALL EXP FASTSRT FSRT FLAG F FLAGSTD HGPR INLINE INL LANGUAGE LANG LIB LINECOUNT LC LIST MAP MDECK MD NAME NSYMBOL NS NUMBER NUM
OBJECT OBJ OFFSET OFF OPTFILE OPTIMIZE OPT OUTDD OUT PGMNAME PGMN QUALIFY RENT RMODE RULES SEQUENCE SEQ SERVICE SERV SIZE SZ
SOURCE S SPACE SQL SQLCCSID SQLC SQLIMS SSRANGE SSR STGOPT SO SUPPRESS TERMINAL TERM TEST THREAD TUNE VBREF VLR VSAMOPENFS VS WORD WD
XREF X XMLPARSE XP ZWB""".split()
)
#: options with an effect: the values that are modelled (ARITH is read apart)
MODELLED = {
    "TRUNC": {"STD"},
    "NUMPROC": {"NOPFD"},
    "DISPSIGN": {"COMPAT", "C"},
    "DS": {"COMPAT", "C"},
    "CODEPAGE": {"37", "1140"},
    "CP": {"37", "1140"},
    "INTDATE": {"ANSI"},
    "LP": {"32"},
}
ABSENT = {
    "NOINITCHECK",
    "NOIC",
    "NOINITIAL",
    "NOINVDATA",
    "NONUMCHECK",
    "NONC",
    "NOPARMCHECK",
    "NOPC",
    "NOZONECHECK",
    "NOZC",
    "NOEXIT",
    "NOCURRENCY",
    "NOCURR",
    "NOWORD",
    "NOWD",
}


@dataclass
class Ibm:
    arith: str = "COMPAT"
    high: str = HIGH
    checks_each_file: bool = True  # OPEN and CLOSE of several files: IBM handles the error of each one
    past_end: bool = True  # a main program that runs past its last statement is terminated
    guess: bool = False  # answer even where nothing says what z/OS does (for tests on a real compiler)
    # The integer digits of a literal: "written" before its point, those of its "value", or at least "one". IBM documents no
    # choice (0.01, 01.5 and .01 differ): a result that depends on it is refused.
    literals: str = "written"
    quote: str = ""  # what QUOTE means: '"' (option QUOTE), "'" (APOST), "" if nothing says it

    @staticmethod
    def hexadecimal(text: str) -> str:
        """The characters of the EBCDIC bytes of a X"..." literal."""
        return text.encode("latin-1").decode("cp037")

    def with_options(self, toks: list[Tok]) -> Ibm:
        """The dialect that the CBL and PROCESS statements before the program ask for. `toks`: the tokens of the source."""
        end = next((i for i, t in enumerate(toks) if t.text in ("IDENTIFICATION", "ID", "PROGRAM-ID")), 0)
        arith, quote, i = self.arith, self.quote, 0
        while i < end:
            name, line, values = toks[i].text, toks[i].line, []
            i += 1
            if i < end and toks[i].text == "(":
                depth = 0
                while i < end:
                    depth += {"(": 1, ")": -1}.get(toks[i].text, 0)
                    values.append(toks[i].text)
                    i += 1
                    if not depth:
                        break
                values = values[1:-1]
            if toks[i - 1].kind == "op" and not values or name in ("CBL", "PROCESS"):
                continue
            if name in ("ARITH", "AR") and values and values[0][:1] in ("C", "E"):
                arith = "COMPAT" if values[0][0] == "C" else "EXTEND"
            elif name in ("APOST", "QUOTE", "Q"):
                quote = "'" if name == "APOST" else '"'
            elif not (
                name in HARMLESS
                or name in ABSENT
                or name[:2] == "NO"
                and name[2:] in HARMLESS - {"ADV", "ZWB"}
                or name in MODELLED
                and set(values) <= MODELLED[name]
            ):
                raise Unsupported(f"compiler option {name}{'(' + ' '.join(values) + ')' if values else ''} (IBM)", line)
        return replace(self, arith=arith, quote=quote)

    @property
    def digits(self) -> int:
        """Largest PICTURE of a number."""
        return 18 if self.arith == "COMPAT" else 31

    @property
    def carried(self) -> int:
        """Digits of an intermediate result."""
        return 30 if self.arith == "COMPAT" else 31

    def kind(self, k: tuple, line: int) -> tuple:
        if k[0] != "num":
            return k
        if k[1] > self.digits:
            raise Unsupported(f"PIC over {self.digits} digits (IBM)", line)
        us = "zdisp" if k[4] == "disp" and k[3] else USAGE.get(k[4], k[4])
        return (*k[:4], us)

    # -- arithmetic: Programming Guide, "Intermediate results and arithmetic precision" -----------------
    def arithmetic(self, e: tuple, scales: list[int], items: dict[str, Item], line: int) -> tuple:
        """`e` with the decimals that IBM drops on the way. `scales`: decimals needed by the final
        results (one more if ROUNDED); `items`: name -> item."""
        if e[0] in ("num", "load") or e[:2] in (("prim", "settled"), ("prim", "certain")):
            return e
        if decimal_exponent(e, items):
            raise Unsupported("exponentiation (IBM)", line)
        if e[0] == "prim" and e[1] not in INTEGERS and not any(x[0] not in ("num", "load", "str", "prim") for x in e[2]):
            return e  # a function alone, not inside an expression
        if has(e, "prim"):
            checked = guarded(e, items)
            if whole_range(checked, items):
                return e if whole_range(e, items) else checked
        inside, outside = [], []
        self._decimals(e, items, line, outside, inside, False)
        dmax = max([0, *scales, *outside])
        if any(d > dmax for d in inside) and has(e, "div"):
            raise Unsupported("decimals inside a divisor (IBM)", line)
        r = self._node(e, dmax, items, line)[0]
        if not self.guess and any(replace(self, literals=x)._node(e, dmax, items, line)[0] != r for x in ("value", "one")):
            raise Unsupported("literal whose zeros could count as digits (IBM)", line)
        return r

    def compared(self, x: tuple, y: tuple, items: dict[str, Item], line: int) -> tuple[tuple, tuple]:
        """The two numbers of a condition."""
        if has(x, "div") or has(y, "div"):
            raise Unsupported("division in a condition (IBM)", line)
        return self.arithmetic(x, [], items, line), self.arithmetic(y, [], items, line)

    def spelling_matters(self, e: tuple, scales: list[int], items: dict[str, Item], line: int) -> bool:
        """Does the result depend on how the digits of the literals are counted?"""
        one = replace(self, guess=True, literals="one")
        return self.literals != "one" and has(e, "num") and self.arithmetic(e, scales, items, line) != one.arithmetic(e, scales, items, line)

    def _decimals(self, e: tuple, items: dict[str, Item], line: int, out: list[int], divisors: list[int], divisor: bool) -> None:
        k = e[0]
        if k in ("div", "pow"):
            self._decimals(e[1], items, line, out, divisors, divisor)
            if e[2][0] not in ("num", "load"):
                self._decimals(e[2], items, line, out, divisors, True)
        elif k in ("add", "sub", "mul", "neg"):
            for x in e[1:]:
                self._decimals(x, items, line, out, divisors, divisor)
        else:
            (divisors if divisor else out).append(self._leaf(e, items, line)[1])

    def _leaf(self, e: tuple, items: dict[str, Item], line: int) -> tuple[int, int]:
        """(integer digits, decimals) of an operand."""
        if e[0] == "num":
            digits = len(str(abs(e[1]))) - e[2] if e[1] else 0
            if self.literals == "value":
                return max(0, digits), e[2]
            return max(1, digits) if self.literals == "one" else getattr(e[1], "places", max(1, digits)), e[2]
        if e[0] == "load":
            _, d, s, _, u = items[e[2]].kind
            if u in ("zcomp5", "comp5", "index"):
                d = {2: 5, 4: 10}.get(items[e[2]].size, 19)
            return d - s, s
        if e[0] == "prim" and e[1] in INTEGERS:
            return 9, 0
        if e[0] == "prim" and e[1] in ("fmod", "frem") and e[2][1][0] in ("num", "load"):
            return self._leaf(e[2][1], items, line)[0], 0
        if e[0] == "prim" and e[1] in ("floor", "intpart", "fabs", "fmax", "fmin") and not has_division(e):
            return self._mixed(e, items, line)
        raise Unsupported("function inside an expression (IBM)", line)

    def _mixed(self, e: tuple, items: dict[str, Item], line: int) -> tuple[int, int]:
        """The functions whose digits IBM gives (Programming Guide, "Intrinsic functions evaluated in fixed-point arithmetic")."""
        found = []
        for x in e[2]:
            value, i, d = self._node(x, self.carried, items, line)
            if value != x:
                raise Unsupported("function inside an expression (IBM)", line)  # its argument is cut
            found.append((i, d))
        i, d = max(i for i, _ in found), max(d for _, d in found)
        return {"floor": (i + 1, 0), "intpart": (i, 0)}.get(e[1], (i, d))

    def _power(self, a: tuple, n: tuple, dmax: int, line: int) -> tuple[tuple, int, int]:
        """A power of whole numbers whose exponent is known at the run only: IBM multiplies, with `dmax` decimals. Exact."""
        top = self.carried - dmax
        if top < 1:
            raise Unsupported("exponentiation (IBM)", line)
        return ("prim", "within", (("pow", a, n), ("num", top, 0))), top, dmax

    def _node(self, e: tuple, dmax: int, items: dict[str, Item], line: int) -> tuple[tuple, int, int]:
        k = e[0]
        if k == "neg":
            x, i, d = self._node(e[1], dmax, items, line)
            return ("neg", x), i, d
        if k not in ("add", "sub", "mul", "div", "pow"):
            return (e, *self._leaf(e, items, line))
        a, i1, d1 = self._node(e[1], dmax, items, line)
        if k == "pow":
            n = e[2]
            if n[0] != "num" and is_whole(a, items) and is_whole(n, items):
                return self._power(a, n, dmax, line)
            if n[0] != "num" or n[2] or not 1 <= n[1] <= 30 or (i1 + d1) * n[1] > self.carried:
                raise Unsupported("exponentiation (IBM)", line)
            return ("pow", a, n), i1 * n[1], d1 * n[1]
        b, i2, d2 = self._node(e[2], dmax, items, line)
        if k == "div":
            d = max(d1 - d2, dmax)
            return self._cut(("prim", "quotient", (a, b, ("num", d, 0))), i1 + d2, d, dmax)
        if k == "mul":
            return self._cut(("mul", a, b), i1 + i2, d1 + d2, dmax)
        return self._cut((k, a, b), max(i1, i2) + 1, max(d1, d2), dmax)

    def _cut(self, e: tuple, i: int, d: int, dmax: int) -> tuple[tuple, int, int]:
        n = self.carried
        if i + d <= n:
            return e, i, d
        if d <= dmax:
            i = n - d
        elif i + dmax <= n:
            d = n - i
        else:
            i, d = n - dmax, dmax
        return ("prim", "cut", (e, ("num", i, 0), ("num", d, 0))), i, d


def has(e: Written | int | str | tuple, tag: str) -> bool:
    return isinstance(e, tuple) and bool(e) and (e[0] == tag or any(has(x, tag) for x in e))


def is_text(e: tuple) -> bool:
    return e[0] in ("str", "fill") or e[0] == "load" and e[1] in ("text", "digits")


def dialect(prog: Program) -> None:
    """The rest of the tree: order of characters, HIGH-VALUES, DISPLAY and ACCEPT."""

    def go(x, bounded=False):  # `bounded`: inside a calculation in floating point whose error is known
        if isinstance(x, list):
            return [go(y) for y in x]
        if not isinstance(x, tuple) or not x:
            return x
        if x[:2] in (("prim", "settled"), ("prim", "certain")):
            return (*x[:2], tuple(go(y, True) for y in x[2]))
        if x[:2] == ("prim", "positive_root") and not bounded:
            raise Unsupported("FUNCTION SQRT outside a calculation or a MOVE (IBM)")
        if x == ("fill", "\xff"):
            return ("fill", prog.ibm.high)
        if x[:2] == ("load", "show"):
            return ("load", "zoned", *map(go, x[2:]))
        if x[0] == "cmp" and x[1] not in ("eq", "ne") and x[2][:2] == ("prim", "compare"):
            return ("cmp", x[1], ("prim", "compare_ebcdic", go(x[2][2])), x[3])
        if x[:2] in (("prim", "ord_"), ("prim", "char")):
            return ("prim", {"ord_": "ord_ebcdic", "char": "char_ebcdic"}[x[1]], go(x[2]))
        if x[:2] in (("prim", "fmax"), ("prim", "fmin")) and any(map(is_text, x[2])):
            raise Unsupported("MAX/MIN of texts (IBM)")
        if x[:2] == ("eff", "reset"):
            raise Unsupported("fields without VALUE in a second call (IBM)")
        if x[:2] == ("eff", "accept"):
            return ("eff", "accept_raw", x[2])
        return tuple(go(y, bounded) for y in x)

    def items(xs):
        for it in xs:
            it.value = go(it.value)
            items(it.children)

    try:
        prog.paras = [(n, c, go(b)) for n, c, b in prog.paras]
        items(prog.items + prog.linkage)
    except Unsupported as e:
        prog.issue(e)
