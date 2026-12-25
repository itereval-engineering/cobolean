"""Java text library (Texts, Dates, Text, Fill, Ref.putText) against cobolrt.py, on random calls.

uv run python checks/texts/texts_vs_python.py [cases per process] [first seed]     (one process per core)"""

import collections
import os
import random
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from java_library import compiled

from cobolean import paths
from cobolean.targets import JAVA_ENVIRONMENT

sys.path.insert(0, str(paths.PYTHON_RUNTIME))
import cobolrt as rt
from cobolrt import ALL, Edited, Item, Num, Storage, Text

HERE = Path(__file__).resolve().parent
MODES = ["characters", "all", "leading", "first", "trailing"]
PICS = ["ZZ9.99", "-----9", "$$$9.99", "**9", "999CR", "ZZZ", "+++9", "Z,ZZ9.9-"]


IMAGES = {}  # what an edited field shows -> its PICTURE


class Gen:
    def __init__(self, seed):
        self.r = random.Random(seed)

    def text(self, lo=0, hi=12, abc=None):
        r = self.r
        abc = abc or r.choice(["ab", "ab ", "abc ,", "01 ", "0123456789", "0123456789 .,+-", "aAzZ[`{@ \xe9\xff\0", "".join(map(chr, range(256)))])
        s = "".join(r.choice(abc) for _ in range(r.randint(lo, hi)))
        if r.random() < 0.15:
            s = " " * r.randint(0, 3) + s
        if r.random() < 0.15:
            s += " " * r.randint(0, 3)
        return s[:hi] if len(s) > hi else s

    def number_text(self):
        r = self.r
        if r.random() < 0.15:
            return (
                r.choice(["", "", " ", "-", "+"]) + self.text(0, 6, r.choice(["0", "0 ,.", "x"])) + self.text(0, 6, r.choice(["ab-", "a0 ", "$.5", "\0\xff"]))
            )
        if r.random() < 0.25:
            return self.text(0, 14, r.choice(["0123456789. ,+-", "01 .-+$,", "1 .CRDBcrdb-+", "$1,. "]))

        def d(n):
            return "".join(r.choice("0123456789") if r.random() < 0.8 else "0" for _ in range(r.randint(0, n)))

        big = r.choice([3, 6, 6, 20, 40])
        a = d(big)
        if r.random() < 0.3 and len(a) > 3:
            a = a[:-3] + "," + a[-3:]
        s = (
            " " * r.choice([0, 0, 1, 2])
            + r.choice(["", "", "", "+", "-", "- ", "+ "])
            + r.choice(["", "", "", "$"])
            + a
            + r.choice(["", "", ".", ","])
            + d(r.choice([0, 2, 4]))
            + r.choice(["", "", "", " ", "-", "+", " -", "CR", "DB", "cr", " Db", "V", "C", "D"])
            + " " * r.choice([0, 0, 1, 3])
        )
        if s and r.random() < 0.15:
            i = r.randrange(len(s))
            s = s[:i] + r.choice(" .,+-$a\t\n0V") + s[i + r.randint(0, 1) :]
        return s

    def fill(self):
        return ALL(self.r.choice([" ", "0", "\xff", "\0", '"', "ab", "abc", "*-"]))

    def tf(self, *a):
        return self.fill() if self.r.random() < 0.15 else self.text(*a)

    def field(self, counter=False):
        r = self.r
        if not counter and r.random() < 0.6:
            return (r.choice("xxxjg"), r.randint(1, 14))
        if not counter and r.random() < 0.04:
            return ("e", r.choice(PICS))
        u = r.choice(["disp"] * 5 + ["comp", "comp3", "comp5", "lead", "sepT", "sepL", "index"])
        d = 9 if u == "index" else r.choice([1, 2, 2, 3, 4, 5, 7, 9, 10, 15, 18, 25, 38] if u in ("disp", "comp3") else [1, 2, 3, 4, 5, 9, 12, 18])
        sc = 0 if counter and r.random() < 0.97 or u in ("index", "comp5") else r.choice([0, 0, 1, 2, d])
        return ("n", d, min(sc, d), int(u != "index" and (u[:3] == "sep" or u == "lead" or r.random() < 0.5)), u)

    def pos(self, size):
        r = self.r
        return r.randint(1, max(1, size)) if r.random() < 0.8 else r.choice([0, -1, size + 1, size + 2, 10**12, r.randint(-3, size + 3)])

    def range_(self, size, ints=True):
        r = self.r
        a = self.pos(size)
        n = r.randint(1, max(1, size - a + 1)) if r.random() < 0.85 and a <= size else self.pos(size)
        if max(abs(a), abs(n)) < 2**31 and r.random() < 0.5:
            return [("i", a), ("i", n)]
        if r.random() < 0.03:
            return [Decimal(a).scaleb(-1), n]
        return [a, n]

    def case(self):
        """(flags, fields, memory, op, arguments)"""
        r = self.r
        op = r.choice(OPS)
        flags = r.choice(["", "", "", "", "", "c", "i", "ic"])
        fs, mem, _F = [], b"", []

        def new(counter=False, value=None, f=None):
            nonlocal mem
            f = f or self.field(counter)
            if "i" in flags and f[0] in "ne":
                f = ("x", 5)  # numbers of IBM: tested by their own thread
            k = kind(f, flags)
            if f[0] in "xjge":
                b = self.text(k.size, k.size).encode("latin-1") if r.random() < 0.9 else b" " * k.size
            elif value is None and r.random() < 0.1:
                b = bytes(r.choice(b"0123 ab\0") for _ in range(k.size))
            else:
                v = value if value is not None else r.choice([0, 1, 2, r.randint(0, 10**k.digits)])
                b = rt._put_num(k, -v if k.signed and value is None and r.random() < 0.2 and v else v)
            fs.append(f)
            mem += b
            return ("r", len(fs) - 1)

        def counter(p=0.5, size=None):
            return new(True, None if size is None else max(0, self.pos(size))) if r.random() < p else None

        def bounds():
            return [self.text(1, 2) if r.random() < 0.25 else None for _ in range(2)]

        def size(ref):
            return kind(fs[ref[1]], flags).size

        if op == "compare":
            a = self.tf(0, 8)
            b = self.tf(0, 8)
            if isinstance(a, str) and r.random() < 0.5:
                b = a + " " * r.randint(0, 2) + r.choice(["", "", "\0", "a", "\x1f"])
            args = [a, b] if r.random() < 0.5 else [b, a]
        elif op == "part":
            s = self.text(0, 10)
            args = [s, *self.range_(len(s))]
        elif op == "overlay":
            s = self.text(0, 10)
            args = [s, *self.range_(len(s)), self.tf(0, 8)]
        elif op in ("char",):
            args = [r.choice([r.randint(-2, 260), 10**20, -(10**20), Decimal("3.0")])]
        elif op == "concatenate":
            args = [self.tf(0, 5) for _ in range(r.randint(1, 4))]
        elif op == "is_class":
            abc = r.choice(["01", "abc ", "AF9-"])
            args = [self.text(0, 6, abc) if r.random() < 0.8 else self.tf(0, 6), self.text(1, 6, abc) or "a"]
        elif op == "edit_text":
            args = [self.tf(0, 10), "".join(r.choice("XXXA9B0/") for _ in range(r.randint(1, 12)))]
        elif op == "text_to_num":
            args = [
                self.number_text() if r.random() < 0.9 or "i" in flags else self.tf(),
                ("i", r.randint(0, 9) if r.random() < 0.8 else 38),
                ("i", r.choice([0, 0, 2, 4])),
            ]
        elif op == "unedit" and r.random() < 0.5:
            pic = r.choice(PICS)
            t = rt._edit(pic, False, r.choice([-1, 1]) * r.randint(0, 10 ** r.randint(0, 6)), 2)
            IMAGES[t] = pic
            args = [t]
        elif op in ("unedit", "numval", "numval_c", "numval_c_error", "test_numval"):
            args = [self.number_text() if r.random() < 0.95 else self.tf()]
        elif op in ("test_date", "integer_of_date", "integer_of_day", "date_of_integer"):
            y = r.choice([1600, 1601, 1700, 1900, 2000, 2024, 9999, 10000, r.randint(1601, 9999)])
            args = [
                r.choice(
                    [
                        y * 10000 + r.randint(0, 13) * 100 + r.randint(0, 32),
                        y * 1000 + r.choice([0, 1, 59, 60, 365, 366, 367, r.randint(1, 366)]),
                        r.randint(-3, 3067672),
                        r.randint(3067669, 3067675),
                        r.randint(-(10**8), 10**8),
                        10**25,
                        Decimal("20240101.0"),
                    ]
                )
            ]
        elif op == "_put_text":
            args = [new(), self.number_text() if r.random() < 0.6 else self.text(0, 16)]
        elif op in ("string_into", "string_into_part"):
            dst = new(f=(r.choice("xxjg"), r.randint(1, 14) if r.random() < 0.8 else r.randint(90, 300)))
            w = self.range_(size(dst)) if op[-4:] == "part" else []
            ptr = counter(0.5, size(dst))
            args = [dst, *w, ptr]
            for _ in range(r.randint(1, 4)):
                args += [self.tf(0, 6) if r.random() < 0.8 else self.text(50, 150), None if r.random() < 0.5 else self.text(1, 2)]
        elif op == "unstring":
            abc = r.choice(["ab,", "a,; ", "01,-", "12 "])
            s = self.text(0, 20, abc) if r.random() < 0.8 else self.text(0, 300, abc * 8 + "z" * 200)
            nd = r.choice([0, 1, 1, 2, 3])
            args = [s, counter(0.4, len(s)), counter(0.4), ("i", nd)]
            for _ in range(nd):
                args += [("i", r.randint(0, 1)), self.text(1, 2, abc) or ","]
            for _ in range(r.randint(1, 4)):
                args += [new(), new() if r.random() < 0.3 else None, counter(0.3)]
        elif op == "inspect_tally":
            abc = r.choice(["ab", "ab ", "0 1"])
            args = [new(f=("x", r.randint(1, 14))) if r.random() < 0.6 else self.text(0, 14, abc)]
            for _ in range(r.randint(1, 4)):
                m = r.choice(MODES)
                args += [counter(1), ("m", m), None if m == "characters" else self.text(1, 2, abc) or "a", *bounds()]
        elif op in ("inspect_replace", "inspect_replace_part"):
            f = new(f=(r.choice("xxg"), r.randint(1, 14)))
            args = [f, *(self.range_(size(f)) if op[-4:] == "part" else [])]
            for _ in range(r.randint(1, 4)):
                m = r.choice(MODES)
                p = None if m == "characters" else self.text(1, 3) or "a"
                n = len(p or "a")
                args += [("m", m), p, self.fill() if r.random() < 0.2 else self.text(n, n) if r.random() < 0.95 else self.text(1, 3) or "b", *bounds()]
        elif op in ("inspect_convert", "inspect_convert_part"):
            f = new(f=(r.choice("xxg"), r.randint(1, 14)))
            p = self.text(0, 5)
            n = len(p)
            args = [
                f,
                *(self.range_(size(f)) if op[-4:] == "part" else []),
                p,
                self.fill() if r.random() < 0.2 else self.text(n, n) if r.random() < 0.95 else self.text(0, 5),
                *bounds(),
            ]
        else:
            args = [self.tf(0, 14)]
        return flags, fs, mem, op, args


OPS = """compare part overlay upper lower reverse trim trim_left trim_right length ord_ char concatenate is_numeric is_alpha is_upper is_lower is_class edit_text
text_to_num text_to_num unedit numval numval numval_c numval_c numval_c_error test_numval test_date integer_of_date integer_of_day date_of_integer _put_text _put_text
string_into string_into string_into_part unstring unstring unstring inspect_tally inspect_tally inspect_replace inspect_replace inspect_replace_part
inspect_convert inspect_convert_part""".split()
OPS = os.environ.get("ONLY", "").split() or OPS  # ONLY="numval compare": these functions only


def kind(f, flags=""):
    if f[0] in "xg":
        return Text(f[1])
    if f[0] == "j":
        return Text(f[1], right=True)
    if f[0] == "e":
        return Edited(f[1], comma="c" in flags)
    return Num(f[1], f[2], bool(f[3]), f[4])


def token(a):
    if a is None:
        return "n"
    if isinstance(a, str):
        return "s" + a.encode("latin-1").hex()
    if isinstance(a, ALL):
        return "f" + a.s.encode("latin-1").hex()
    if isinstance(a, tuple):
        return a[0] + str(a[1])
    n, s = (a, 0) if type(a) is int else (int(a.scaleb(-a.as_tuple()[2])), -a.as_tuple()[2])
    return f"d{n}/{s}"


def show(v):
    if v is None:
        return "-"
    if v is True or v is False:
        return str(v).lower()
    if isinstance(v, str):
        return "s" + v.encode("latin-1").hex()
    if type(v) is int:
        return f"d{v}/0i"
    n, s = rt._num(v)
    while s and n % 10 == 0:
        n, s = n // 10, s - 1
    return f"d{n}/{s}"


def python(c):
    flags, fs, mem, op, args = c
    st = Storage(
        [
            Item(
                "all",
                children=[Item(f"f{i}", children=[Item(f"f{i}a", Text(f[1]))]) if f[0] == "g" else Item(f"f{i}", kind(f, flags)) for i, f in enumerate(fs)],
            )
        ]
        if fs
        else [],
        comma="c" in flags,
        ibm="i" in flags,
    )
    st._mem[:] = mem
    rt.W.ws = st
    a = [getattr(st.ref, f"f{x[1]}") if isinstance(x, tuple) and x[0] == "r" else x[1] if isinstance(x, tuple) else x for x in args]
    if op == "unedit" and isinstance(a[0], ALL):
        a = [a[0].s, *a[1:]]  # the translator only gives it the text of a field
    try:
        v = getattr(rt, op)(*a)
    except (rt.CobolError, rt.SizeError) as e:
        return "77\t" + str(e)
    except (ValueError, IndexError, AttributeError) as e:
        return "77\tPython crashes: " + repr(e)  # a defect of cobolrt.py: Java must stop
    return (str(v) if op == "compare" else show(v)) + "\t" + bytes(st._mem).hex()


def prepare(seed, number):
    """The calls, one per line, and what Python answers."""
    g, lines, want = Gen(seed), [], []
    for _ in range(number):
        c = g.case()
        lines.append("\t".join([c[0], ";".join(",".join(map(str, f)) for f in c[1]), c[2].hex(), c[3], *map(token, c[4])]))
        want.append(python(c))
    return lines, want


def compare(lines, want, classpath, timeout=None):
    p = subprocess.run(
        ["java", "-cp", classpath, "cobol.TextsProbe"], input="\n".join(lines) + "\n", capture_output=True, text=True, timeout=timeout, env=JAVA_ENVIRONMENT
    )
    got = p.stdout.splitlines()
    if len(got) != len(lines):
        return {("crash", "DIFFERENT"): 1}, [("crash", len(got), p.stderr[-2000:])]
    n, bad = collections.Counter(), []
    for line, w, j in zip(lines, want, got, strict=False):
        op = line.split("\t")[3]
        if "Python crashes" in w:
            n[op, "crash"] += 1
        if j.startswith("77\tnot written yet"):
            n[op, "todo"] += 1
        elif j.startswith("77\tGnuCOBOL differs"):
            n[op, "refused"] += 1  # known defect of the reference
        elif w == j or w[:3] == j[:3] == "77\t":
            n[op, "stop" if w[:3] == "77\t" else "same"] += 1
        else:
            n[op, "DIFFERENT"] += 1
            bad.append((line, w, j))
    return n, bad


def work(task):
    seed, number, classes = task
    return compare(*prepare(seed, number), classes)


if __name__ == "__main__":
    number, first = int((sys.argv + ["60000"])[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 1
    classes = str(compiled(HERE / "TextsProbe.java"))
    total, bad = collections.Counter(), []
    cores = os.cpu_count()
    with ProcessPoolExecutor(cores) as ex:
        for n, b in ex.map(work, [(seed, number, classes) for seed in range(first, first + cores)]):
            total.update(n)
            bad += b
    kinds = ["same", "stop", "refused", "todo", "crash", "DIFFERENT"]
    print(f"{'':22}" + "".join(f"{k:>11}" for k in kinds))
    for op in dict.fromkeys(OPS):
        print(f"{op:22}" + "".join(f"{total[op, k]:11}" for k in kinds))
    print(f"{'total':22}" + "".join(f"{sum(v for k, v in total.items() if k[1:] == (x,)):11}" for x in kinds))
    for b in bad[:12]:
        print(*b, sep="\n   ")
    sys.exit(bool(bad))
