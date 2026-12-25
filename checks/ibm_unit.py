# ruff: noqa: B023  (ask calls each function at once, inside the loop)
"""IBM mode: each function of the Java library against the one of cobolrt.py, on random inputs and edge cases.

uv run python checks/ibm_unit.py [cases] [--sources FOLDER]

--sources: another copy of runtimes/java/cobol, for ibm_mutants.py. One JVM receives all the questions."""

import argparse
import collections
import random
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

from java_library import SOURCES, compiled

from cobolean import paths
from cobolean.targets import JAVA_ENVIRONMENT

sys.path.insert(0, str(paths.PYTHON_RUNTIME))
import cobolrt as P

R = random.Random(20261222)
fixed = []  # (call, value known to be right, number of the question)
Q = []  # (question, answer of Python)


def ask(f, *a):
    def show(v):
        n, s = P._num(v)
        return f"{n}e{s}"

    try:
        r = f(show)
    except P.SizeError:
        r = "SizeError"
    except P.CobolError as e:
        r = f"CobolError {e}"
    Q.append(("\t".join(map(str, a)), r))


def integer(d):
    return R.choice([1, -1]) * R.choice([0, 1, 10**d - 1, 10**d, 10 ** max(0, d - 1), R.randrange(10 ** R.randrange(1, d + 4)), R.randrange(10**d)])


def main(n, classes):
    for _ in range(n):
        u = R.choice(["zdisp", "zlead", "zcomp3", "zcomp", "zcomp5"])
        d = R.randrange(1, 19 if u in ("zcomp", "zcomp5") else 32)
        k = P.Num(d, R.randrange(d + 1), R.random() < 0.7, u)
        v = integer(d)
        if u == "zcomp5" and R.random() < 0.3:
            v = R.choice([1, -1]) * (2 ** (8 * k.size - R.randrange(2)) - R.randrange(3))

        def put(_):
            b = P._put_num(k, v)
            return f"{b.hex()} {str(P._fits(k, v)).lower()}"

        ask(put, "store", u, d, k.scale, int(k.signed), v)
        b = bytearray(P._put_num(k, v))
        x = R.random()
        if x < 0.35:
            b[R.randrange(len(b))] = R.choice([32, 0, 255, 64, 65, 74, 123, 125, R.randrange(256)])
        elif x < 0.5:
            b[0 if u == "zlead" else -1] = R.choice(b"0123456789{}AIJR@S/Z")
        elif x < 0.55:
            b = bytearray(R.randbytes(len(b)))
        elif x < 0.6 and u == "zcomp3":  # sign F, then a leading half byte
            h = bytes(b).translate(P._TO_EBCDIC).hex()
            b = bytearray(bytes.fromhex(R.choice("0123") + h[1:-1] + R.choice("abcdef")).translate(P._OF_EBCDIC))
        ask(lambda show: f"{P._get_num(k, bytearray(b))}e{k.scale}", "load", u, d, k.scale, int(k.signed), bytes(b).hex())

        def zoned(_):
            v = P._get_num(k, bytearray(b))
            return P._zoned(k, v, bytearray(b))

        ask(zoned, "zoned", u, d, k.scale, int(k.signed), bytes(b).hex())
        # the counters of INSPECT, STRING and UNSTRING, in a field of any format
        c, limit = P.Num(d, 0 if R.random() < 0.8 else k.scale, k.signed, u), 10 ** min(d, 18)
        n1 = R.choice([0, 1, limit - 1, limit, limit + 1, R.randrange(100), R.randrange(2**33), 2 ** (8 * min(c.size, 7) - 1), 2 ** (8 * min(c.size, 7))])

        def loc(data):
            P.W.ws = P.Storage([P.Item("x", c)], ibm=True)
            P.W.ws._mem[:] = data
            return P.Loc(P.W.ws._items["x"], 0)

        def putint(_):
            P._put_int(loc(bytes(c.size)), n1)
            return P.W.ws._mem.hex()

        n2 = R.choice([0, 1, -1, 2**31 - 1, 2**31, -(2**31), n1])
        held = bytes(P._put_num(c, n2))
        ask(putint, "putint", u, d, c.scale, int(c.signed), n1)
        ask(lambda _: str(P._get_int(loc(held))), "getint", u, d, c.scale, int(c.signed), held.hex())
    for _ in range(n):
        a, b = ((integer(R.randrange(1, 31)), R.randrange(12)) for _ in range(2))
        x, y = Decimal(a[0]).scaleb(-a[1]), Decimal(b[0]).scaleb(-b[1])
        t, w = f"{a[0]}e{a[1]}", f"{b[0]}e{b[1]}"
        i, j = R.randrange(0, 31), R.randrange(0, 20)

        def exact(v, j):
            return f"{P._num(v)[0] * 10 ** (j - P._num(v)[1])}e{j}"

        ask(lambda show: exact(P.quotient(x, y, j), j), "quotient", t, w, j)
        ask(lambda show: exact(P.cut(x, i, j), j), "cut", t, i, j)
    for _ in range(n):
        p = picture()
        v, s = R.choice([0, 1, -1, integer(R.randrange(1, 10))]), R.randrange(5)
        z = R.random() < 0.15
        ask(lambda show: P._edit_ibm(p, z, v, s), "edit", p, int(z), v, s)
    for _ in range(n):
        a = R.randbytes(R.randrange(1, 6)) if R.random() < 0.5 else bytes(R.choices(b"aZ09 ^|[]~", k=R.randrange(1, 6)))
        b = R.choice([a, a + b" ", a[:-1] + R.randbytes(1), bytes(R.choices(b"aZ09 ^|[]~", k=R.randrange(1, 6)))]) or b" "
        x, y = a.decode("latin-1"), b.decode("latin-1")
        ask(lambda show: str(P.compare_ebcdic(x, y)), "compare", a.hex(), b.hex())
        ask(lambda show: f"{P.compare_ebcdic(x, P.ALL(y))} {P.compare_ebcdic(P.ALL(y), x)}", "comparefill", a.hex(), b.hex())
    for a in range(256):
        for b in range(256):
            ask(lambda show: str(P.compare_ebcdic(chr(a), chr(b))), "compare", f"{a:02x}", f"{b:02x}")
        ask(lambda show: show(P.ord_ebcdic(chr(a))), "ord", f"{a:02x}")
    for a in range(-2, 260):
        ask(lambda show: str(ord(P.char_ebcdic(a))), "char", a)
    # NUMVAL: CR and DB make the number negative, even at the very end of the text. The values are written here to see an
    # error that Python and Java would make together; GnuCOBOL leaves 5 positive in NUMVAL("5CR").
    P.W.ws = P.Storage([], ibm=True)
    for t, v in {
        "5CR": "-5e0",
        "5CR ": "-5e0",
        "5DB": "-5e0",
        " 12.50DB": "-125e1",
        "5-": "-5e0",
        "5+": "5e0",
        "-5": "-5e0",
        " - 5 ": "-5e0",
        "7": "7e0",
    }.items():
        for f, g in (("numval", P.numval), ("numvalc", P.numval_c)):
            ask(lambda show: show(g(t)), f, t.encode().hex())
            fixed.append((f'{f}("{t}")', v, len(Q) - 1))
    for t, v in {"$5CR": "-5e0", "$5CR ": "-5e0", "$1,234.56DB": "-123456e2", "-$5": "-5e0", "$5": "5e0"}.items():
        ask(lambda show: show(P.numval_c(t)), "numvalc", t.encode().hex())
        fixed.append((f'numvalc("{t}")', v, len(Q) - 1))
    for _ in range(n // 3):
        t = "".join(
            R.choice(["", " "]) + x
            for x in (
                R.choice(["", "", "+", "-"]),
                R.choice(["", "", "$"]),
                R.choice(["5", "12", "1,234", "0", ""]),
                R.choice(["", ".", ".5", ".25"]),
                R.choice(["", "", "+", "-", "CR", "DB", "cr", "C", "x"]),
            )
        ) + R.choice(["", " "])
        if not t:
            continue
        for f, g in (("numval", P.numval), ("numvalc", P.numval_c), ("numvalcerror", P.numval_c_error), ("testnumval", P.test_numval)):
            ask(lambda show: show(g(t)), f, t.encode().hex())
    return report(classes)


def report(classes):
    """Ask Java the same questions and print the answers that differ."""
    text = "".join(q + "\n" for q, _ in Q).encode("latin-1")
    r = subprocess.run(["java", "-cp", str(classes), "cobol.IbmProbe"], input=text, capture_output=True, env=JAVA_ENVIRONMENT)
    out = r.stdout.decode("latin-1").split("\n")[:-1]
    if len(out) != len(Q):
        sys.exit(f"{len(out)} answers for {len(Q)} questions\n" + r.stderr.decode()[-2000:])
    n, bad = collections.Counter(), []
    for (q, py), ja in zip(Q, out, strict=False):
        kind = q.split("\t")[0]
        n[kind, "stop" if "Error" in py else "value"] += 1
        if py != ja:
            bad.append((q, py, ja))
    print(dict(sorted((" ".join(k), v) for k, v in n.items())))
    bad += [(q, "known value " + v, f"Python {Q[i][1]}, Java {out[i]}") for q, v, i in fixed if not Q[i][1] == out[i] == v]
    print(f"{len(Q)} questions, {len(bad)} differences")
    for q, py, ja in bad[:20]:
        print(repr(q), "| Python", repr(py), "| Java", repr(ja))
    return bool(bad)


def picture():
    """A random edited PICTURE, in the form that the standard allows."""
    end = R.choice(["", "", "", "+", "-", "CR", "DB"])
    sign = "" if end else R.choice(["", "", "+", "-"])
    money, body = R.choice(["", "", "$"]), R.choice("9ZZ*$+-")
    if body in "+-" and (end or sign):
        body = "Z"
    if body == "$":
        money = ""
    if body in "+-":
        sign = ""
    n, floats = R.randrange(2, 9), R.randrange(1, 9)
    c = [body if k < floats else "9" for k in range(n)]
    if body in "$+-":
        c = [body] + c
    for _ in range(R.choice([0, 0, 1, 1, 2, 3])):
        c.insert(R.randrange(0, len(c)), R.choice(",,,B0/"))
    dec = R.choice(["", "", ".9", ".99", "V99", ".ZZ" if body == "Z" and floats >= n else "." + body * 2 if floats >= n else ".99"])
    return sign + money + "".join(c) + dec + end


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cases", type=int, nargs="?", default=60000)
    parser.add_argument("--sources", type=Path, default=SOURCES)
    options = parser.parse_args()
    sys.exit(main(options.cases, compiled(Path(__file__).with_name("IbmProbe.java"), sources=options.sources)))
