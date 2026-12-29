"""COBOL programs that try the numbers on random cases, for numbers_vs_cobol.py."""

import re
import subprocess
import tempfile
from pathlib import Path

from numbers_cases import picture, rnd, tree, zeros

from cobolean.parser import counted_digits

USAGE = {
    "disp": "",
    "lead": " SIGN LEADING",
    "sepT": " SIGN TRAILING SEPARATE",
    "sepL": " SIGN LEADING SEPARATE",
    "comp3": " COMP-3",
    "comp": " COMP",
    "comp5": " COMP-5",
    "compx": " COMP-X",
}


#: the sizes of COMP-X fields that take as many bytes as COMP
COMPX_DIGITS = (1, 2, 3, 4, 8, 9, 17, 18)


def size(d, u):
    return d if u in ("disp", "lead") else d + 1 if u[:3] == "sep" else d // 2 + 1 if u == "comp3" else 1 if d <= 2 else 2 if d <= 4 else 4 if d <= 9 else 8


def pic(d, s, g):
    return ("S" if g else "") + (f"9({d - s})" if d > s else "") + (f"V9({s})" if s else "")


def kind(big=0.4):
    u = rnd.choice(["disp", "disp", "disp", "lead", "sepT", "sepL", "comp3", "comp3", "comp", "comp", "comp5", "compx"])
    d = rnd.randrange(1, 19) if u in ("comp", "comp5", "compx") or rnd.random() > big else rnd.randrange(1, 39)
    if u == "compx":
        d = rnd.choice(COMPX_DIGITS)
    return d, 0 if rnd.random() < 0.4 else rnd.randrange(d + 1), rnd.random() < 0.7 or u in ("lead", "sepT", "sepL"), u


def number(d=None, s=None):
    d = d or rnd.choice([rnd.randrange(1, 10), rnd.randrange(1, 19), rnd.randrange(1, 39)])
    s = rnd.choice([0, 0, rnd.randrange(d + 1), min(d, 2)]) if s is None else s
    v = rnd.choice([rnd.randrange(10**d), rnd.randrange(10 ** rnd.randrange(1, d + 1)), 10**d - 1, 10 ** (d - 1), rnd.randrange(10**d) // 10 * 10 + 5])
    return (-v if rnd.random() < 0.4 else v), s, d


PICTURES = []  # those that cobc accepts


class Prog:
    """A COBOL program that shows the result of many cases, and the same cases for NumbersRun.java."""

    def __init__(self):
        self.data, self.code, self.cases, self.n = [], [], [], 0

    def source(self, v, s, d):
        """A field that holds v, in a random format."""
        self.n += 1
        u = rnd.choice(["disp", "disp", "comp3", "sepT"] + ["comp", "comp5", "compx"][: 3 if d in COMPX_DIGITS else 2] * (d <= 18))
        t = str(abs(v)).rjust(s + 1, "0")
        t = t[: len(t) - s] + ("." + t[len(t) - s :] if s else "")
        if s:
            t = t.lstrip("0") if t[0] == "0" else t
        self.data.append(f"01 A{self.n} PIC {pic(d, s, True)}{USAGE[u]} VALUE {'-' if v < 0 else ''}{t}.")
        return f"A{self.n}"

    def target(self, k):
        self.n += 1
        d, s, g, u = k
        x = f"R{self.n}"
        self.data += [f"01 {x} PIC {pic(d, s, g)}{USAGE[u]}.", f"01 {x}X REDEFINES {x} PIC X({size(d, u)})."]
        return x

    def show(self, x, n):
        self.code.append(f"DISPLAY {x} WITH NO ADVANCING")
        return n

    def add(self, java, parts):
        self.cases.append((java, parts))

    def calc(self, f, args, k=None, mode=None):
        """A calculation stored in a field, with or without rounding and ON SIZE ERROR."""
        k = k or kind()
        mode = mode or rnd.choice(["value", "rounded", "checked", "checked_rounded"])
        a = [self.source(*x) for x in args]
        x = self.target(k)
        e = {
            "id": "{0}",
            "add": "{0} + {1}",
            "sub": "{0} - {1}",
            "mul": "{0} * {1}",
            "neg": "- {0}",
            "div": "{0} / {1}",
            "power": "{0} ** {1}",
            "chain": "({0} + {1}) / {2} * {3} - {1} / {0}",
            "floor": "FUNCTION INTEGER({0})",
            "intpart": "FUNCTION INTEGER-PART({0})",
            "fabs": "FUNCTION ABS({0})",
            "fmod": "FUNCTION MOD({0} {1})",
            "frem": "FUNCTION REM({0} {1})",
            "sqrt": "FUNCTION SQRT({0})",
            "fmax": "FUNCTION MAX(" + " ".join(a) + ")",
            "fmin": "FUNCTION MIN(" + " ".join(a) + ")",
            "random": "FUNCTION RANDOM({0})",
        }[f].format(*a)
        self.code.append("MOVE '.' TO OK")
        if f == "id" and mode == "value":
            self.code.append(f"MOVE {a[0]} TO {x}")
        else:
            self.code.append(f"COMPUTE {x}{' ROUNDED' if 'rounded' in mode else ''} = {e}")
            self.code.append("ON SIZE ERROR MOVE '!' TO OK END-COMPUTE")
            if "checked" not in mode:
                self.code.pop()
        self.code.append("DISPLAY OK WITH NO ADVANCING")
        self.show(x + "X", 0)
        d, s, g, u = k
        self.add(f"G {mode} {d} {s} {int(g)} {u} {f} " + " ".join(f"{v}e{t}" for v, t, _ in args), ("calc", size(d, u)))

    def rounding(self):
        """ROUNDED MODE of a value or of a calculation, often near a half."""
        name, java = rnd.choice(
            [("NEAREST-EVEN", "even"), ("NEAREST-TOWARD-ZERO", "near-zero"), ("AWAY-FROM-ZERO", "away"), ("TOWARD-GREATER", "up"), ("TOWARD-LESSER", "down")]
        )
        d, s, g, u = k = kind()
        e = rnd.randrange(1, 5)
        if rnd.random() < 0.6 and s + e < 38:
            w = 10**e
            n = rnd.randrange(10 ** rnd.randrange(1, min(d, 37 - e) + 1)) * w + rnd.choice([0, 1, w // 2 - 1, w // 2, w // 2 + 1, w - 1])
            t = [f"{rnd.choice([1, -1]) * n}e{s + e}"]
        else:
            t = tree(rnd.randrange(1, 3), lambda: f"{rnd.choice([1, 1, -1]) * rnd.randrange(1, 10 ** rnd.randrange(1, 7))}e{rnd.choice([0, 0, 1, 2, 5])}")
        x = self.target(k)
        size_error = rnd.random() < 0.5
        self.code += ["MOVE '.' TO OK", f"COMPUTE {x} ROUNDED MODE IS {name} = {self.cobol_of(list(t))}"] + [
            "ON SIZE ERROR MOVE '!' TO OK END-COMPUTE"
        ] * size_error
        self.code.append("DISPLAY OK WITH NO ADVANCING")
        self.show(x + "X", 0)
        self.add(f"G {'checked' if size_error else 'value'} {d} {s} {int(g)} {u} round_to {s} {java} " + " ".join(t), ("calc", size(d, u)))

    def cobol_of(self, t):
        """The COBOL expression of a calculation written operators first."""
        o = t.pop(0)
        if o not in "+-*/~":
            v, s = map(int, o.split("e"))
            return self.source(v, s, max(len(str(abs(v))), s))
        a = self.cobol_of(t)
        return f"(- {a})" if o == "~" else f"({a} {o} {self.cobol_of(t)})"

    def nested(self):
        def leaf():
            return f"{rnd.choice([1, 1, -1]) * rnd.choice([1, 2, 3, 4, 5, 7, 8, 10, 16, 25, 56, 100, 125, 1000, rnd.randrange(1, 10**6)])}e{rnd.choice([0, 0, 1, 2, 5])}"

        t = tree(rnd.randrange(1, 4), leaf)
        if rnd.random() < 0.5:
            k = (38, rnd.choice([18, 30, 37]), True, "disp")
            x = self.target(k)
            e = self.cobol_of(list(t))
            self.code += ["MOVE '.' TO OK", f"COMPUTE {x} = {e}", "ON SIZE ERROR MOVE '!' TO OK END-COMPUTE", "DISPLAY OK WITH NO ADVANCING"]
            self.show(x + "X", 0)
            return self.add(f"G checked 38 {k[1]} 1 disp tree " + " ".join(t), ("calc", 38))
        u = (
            tree(rnd.randrange(1, 3), leaf)
            if rnd.random() < 0.4
            else rnd.choice([["*", "/", *t, "7e0", "7e0"], ["/", *t, "1e0"], ["/", "/", *t, "8e0", "125e3"]])
        )
        x, y = self.cobol_of(list(t)), self.cobol_of(list(u))
        for o, c in (("<", "-1"), ("=", "0"), (">", "1")):
            self.code += [f"IF {x} {o} {y} DISPLAY '{c}' WITH NO ADVANCING END-IF"]
        self.add("cmptree " + " ".join(t + u), ("text", 0))

    def chained(self):
        """A / B / C = A / E with E = B * C: equal on paper, not always in COBOL."""
        a, b, c = (rnd.choice([1, 2, 3, 5, 7, 8, 9, 11, 16, 56, 100, rnd.randrange(1, 999)]) for _ in range(3))
        t, u = ["/", "/", f"{a}e0", f"{b}e0", f"{c}e0"], ["/", f"{a}e0", f"{b * c}e0"]
        x, y = self.cobol_of(list(t)), self.cobol_of(list(u))
        for o, k in (("<", "-1"), ("=", "0"), (">", "1")):
            self.code += [f"IF {x} {o} {y} DISPLAY '{k}' WITH NO ADVANCING END-IF"]
        self.add("cmptree " + " ".join(t + u), ("text", 0))

    def store(self):
        d, s, g, u = k = kind()
        if rnd.random() < 0.5:
            self.calc("id", [number()], k)
            return
        e = rnd.randrange(0, 3)
        w = min(38, d + 1 + e)  # near the capacity
        t = min(s + e, w)
        v = 10**d + rnd.choice([-1, 0, 1, -5, 5, rnd.randrange(-(10**d), 10**d)])
        v = min(abs(v) * 10**e + rnd.randrange(10**e), 10**w - 1)
        self.calc("id", [(rnd.choice([1, -1]) * v, t, w)], k)

    def function(self):
        f = rnd.choice("add sub mul neg div div div power fmax fmin floor intpart fabs fmod frem sqrt chain random".split())
        a = [number() for _ in range({"neg": 1, "floor": 1, "intpart": 1, "fabs": 1, "sqrt": 1, "chain": 4, "random": 1}.get(f, 2))]
        if f in ("fmod", "frem"):
            a = [number(rnd.randrange(1, 19), *([] if rnd.random() < 0.7 else [0])) for _ in a]
            a[1] = a[1] if a[1][0] else (7, 0, 1)
        if f == "power":
            a = [number(rnd.randrange(1, 8)), (rnd.randrange(9), 0, 1)]
        if f == "random":
            a = [(rnd.randrange(2**31 - 1), 0, 10)]
        if f in ("fmax", "fmin"):
            a += [number() for _ in range(rnd.randrange(3))]
        self.calc(f, a, rnd.choice([None, (38, 18, True, "disp"), (38, rnd.randrange(39), True, "comp3")]))

    def remainder(self):
        a, b = number(rnd.randrange(1, 19)), number(rnd.randrange(1, 10))
        b = b if b[0] else (3, 0, 1)
        sc = rnd.randrange(6)
        q = self.target((30, sc, True, "disp"))
        k = (38, rnd.randrange(19), True, "disp")
        r = self.target(k)
        self.code.append(f"DIVIDE {self.source(*a)} BY {self.source(*b)} GIVING {q} REMAINDER {r}")
        self.show(r + "X", 0)
        self.add(f"G value 38 {k[1]} 1 disp remainder {a[0]}e{a[1]} {b[0]}e{b[1]} {sc}e0", ("bytes", 38))

    def load(self):
        d, s, g, u = kind()
        n = size(d, u)
        x = self.target((d, s, g, u))
        q = rnd.random()
        v = rnd.randrange(10 ** rnd.randrange(1, d + 1))
        neg = g and rnd.random() < 0.4 and v
        z = str(v).rjust(d, "0").encode()
        if u == "comp3":
            b = bytes.fromhex(str(v).rjust(2 * n - 1, "0") + ("d" if neg else "c" if g else "f"))
        elif u in ("comp", "comp5", "compx"):
            b = (-v if neg else v).to_bytes(n, "big" if u in ("comp", "compx") else "little", signed=g)
        else:
            b = bytearray(z)
            if neg and u in ("disp", "lead"):
                b[0 if u == "lead" else -1] += 64
            sg = b"-" if neg else b"+"
            b = b + sg if u == "sepT" else sg + b if u == "sepL" else b
        b = bytearray(b)
        if q < 0.25:
            b[rnd.randrange(n)] = rnd.choice(b"0123456789 +-pqyz@AJ{}\x00\x0c\x0d\x0f\xff\x9c\x1c\x9d")
        elif q < 0.35:
            b = bytearray(rnd.randbytes(n))
        elif q < 0.45:
            b = bytearray(rnd.choice(b"0123456789  ") for _ in b)
        if u == "comp" and g and rnd.random() < 0.3:
            b = zeros(d, n)
        d if u != "comp5" else {1: 3, 2: 5, 4: 10, 8: 19 if g else 20}[n]
        self.code += [f"MOVE X'{b.hex()}' TO {x}X", f"IF {x} IS NUMERIC DISPLAY 'Y' WITH NO ADVANCING", "ELSE DISPLAY 'N' WITH NO ADVANCING END-IF"]
        self.code.append(f"DISPLAY '<' {x} '>' WITH NO ADVANCING")
        if u != "comp5" and not s:  # the text of the digits
            self.data.append(f"01 T{self.n} PIC X(40).")
            self.code += [f"MOVE {x} TO T{self.n}", f"DISPLAY '[' T{self.n} ']' WITH NO ADVANCING"]
        self.data.append(f"01 V{self.n} PIC {pic(38, s, True)} SIGN LEADING SEPARATE.")
        self.code += [f"COMPUTE V{self.n} = {x}", f"DISPLAY V{self.n} WITH NO ADVANCING"]
        self.add(f"L 0 {d} {s} {int(g)} {u} {b.hex()}", ("load", None))

    def compare(self):
        a = number()
        b = number() if rnd.random() < 0.5 else (a[0], a[1], a[2])
        if a == b and a[2] < 36:
            b = (a[0] * 100 + rnd.choice([0, 0, 1]), a[1] + 2, a[2] + 2)
        x, y = self.source(*a), self.source(*b)
        for o in ("=", "NOT =", "<", "<=", ">", ">="):
            self.code += [f"IF {x} {o} {y} DISPLAY 'T' WITH NO ADVANCING", "ELSE DISPLAY 'F' WITH NO ADVANCING END-IF"]
        self.add(f"cmp {a[0]}e{a[1]} {b[0]}e{b[1]}", ("cmp", 6))

    def edited(self):
        p = rnd.choice(PICTURES)
        v, s, d = number(rnd.randrange(1, 13))
        r = rnd.random() < 0.3
        c = not r and rnd.random() < 0.4
        bwz = rnd.random() < 0.15 and "*" not in p
        self.n += 1
        x = f"E{self.n}"
        n = len(p) - p.count("V")
        self.data += [f"01 {x} PIC {p}{' BLANK WHEN ZERO' if bwz else ''}.", f"01 {x}X REDEFINES {x} PIC X({n})."]
        a = self.source(v, s, d)
        self.code.append(f"COMPUTE {x} ROUNDED = {a}" if r else f"COMPUTE {x} = {a}" if c else f"MOVE {a} TO {x}")
        self.show(x + "X", 0)
        if (r or c) and re.search("[-+$]", p):
            self.add(f"C {int(r)} {int(bwz)} {p} {' '.join(map(str, counted_digits(p)))} {v}e{s}", ("bytes", n))
        else:
            self.add(f"E {int(r)} {int(bwz)} 0 {p} {v}e{s}" + " COMPUTE" * c, ("bytes", n))

    def text(self):
        h = ["IDENTIFICATION DIVISION.", "PROGRAM-ID. T.", "DATA DIVISION.", "WORKING-STORAGE SECTION.", "01 OK PIC X."]
        return "\n".join(h + self.data + ["PROCEDURE DIVISION."] + self.code + ["STOP RUN."]) + "\n"


def pictures(ps):
    """The edited PICTUREs that cobc accepts."""
    with tempfile.TemporaryDirectory() as w:
        Path(w, "t.cbl").write_text(
            "\n".join(
                ["IDENTIFICATION DIVISION.", "PROGRAM-ID. T.", "DATA DIVISION.", "WORKING-STORAGE SECTION."]
                + [f"01 E{i} PIC {p}." for i, p in enumerate(ps)]
                + ["PROCEDURE DIVISION.", *[f"MOVE 1 TO E{i}" for i in range(len(ps))], "STOP RUN."]
            )
            + "\n"
        )
        e = subprocess.run(["cobc", "-x", "-w", "-free", "-fsyntax-only", "t.cbl"], capture_output=True, text=True, cwd=w).stderr
    bad = {int(x) - 5 for x in re.findall(r"t\.cbl:(\d+): error", e)}
    bad |= {int(x) for x in re.findall(r"'E(\d+)'", e)}
    return [p for i, p in enumerate(ps) if i not in bad]


def build(cases):
    p = Prog()
    make = [p.store] * 5 + [p.function] * 5 + [p.load] * 4 + [p.compare] + [p.remainder] + [p.edited] * 5 + [p.nested] * 4 + [p.chained] + [p.rounding] * 3
    while len(p.cases) < cases:
        rnd.choice(make)()
        p.code.append("DISPLAY '~~#' WITH NO ADVANCING")
    return p


def prepare(programs):
    """The PICTUREs are filtered twice: one that cobc refuses can hide another."""
    PICTURES.extend(p.rstrip(",") for _ in range(1 + programs // 4) for p in pictures(pictures([picture() for _ in range(200)])))
