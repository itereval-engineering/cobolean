"""Random cases for the numbers of the libraries: fields, edited pictures, functions and calculations.

One case is one line of text, which numbers_vs_python.py, numbers_vs_model.py, NumbersRun.java, NumbersRun.lean and model.rs read."""

import random
import re
import sys

from cobolean import paths

sys.path.insert(0, str(paths.PYTHON_RUNTIME))
import cobolrt as rt

rnd = random.Random()
USAGES = ["disp", "disp", "disp", "lead", "sepT", "sepL", "comp3", "comp3", "comp", "comp", "comp5", "compx", "index"]
RAW = [b"0123456789", b"0123456789", b" ", b" 0123456789", b".,-+/:;", b"ABCD 012", b"\0", b"\xff", bytes(range(256))]
EDGE = [2**31, 2**63, 2**63 - 1, 2**64, 10**17, 10**18, 10**19, 2**15, 2**7, 5 * 10**17, 999999999999999999]


def integer(most=40):
    k = rnd.random()
    if k < 0.08:
        v = 0
    elif k < 0.2:
        v = rnd.choice(EDGE) + rnd.randrange(-2, 3)
    elif k < 0.35:
        v = 10 ** rnd.randrange(most) + rnd.choice([-1, 0, 0, 1])
    else:
        v = rnd.randrange(10 ** rnd.randrange(1, most + 1))
    return v if rnd.random() < 0.6 else -v


def number(most=40, scales=20):
    v = integer(most)
    if rnd.random() < 0.3:
        v *= 10 ** rnd.randrange(6)
    if rnd.random() < 0.2:
        v = v // 10 * 10 + rnd.choice([4, 5, 5, 6])
    return f"{v}e{0 if rnd.random() < 0.4 else rnd.randrange(scales)}"


def kind():
    u = rnd.choice(USAGES)
    d = rnd.randrange(1, 19) if u.endswith(("comp", "comp5", "compx")) or rnd.random() < 0.6 else rnd.randrange(1, 39)
    if u == "index":
        return "9 0 1 index"
    s = 0 if rnd.random() < 0.4 else rnd.randrange(d + 1)
    return f"{d} {s} {int(rnd.random() < 0.7 or u in ('lead', 'sepT', 'sepL', 'zlead'))} {u}"


def store():
    k = kind()
    d, s = map(int, k.split()[:2])
    if rnd.random() < 0.5:
        v = number()
    else:  # near the capacity of the field
        x = 10**d + rnd.choice([-1, 0, 1, -5, 5, rnd.randrange(-(10**d), 10**d)])
        e = rnd.randrange(4)
        v = f"{rnd.choice([1, -1]) * (x * 10**e + rnd.randrange(10**e))}e{s + e}"
    return f"S {rnd.choice(['value', 'rounded', 'checked', 'checked_rounded'])} {k} {v}"


def zeros(d, n):
    """A negative COMP of n bytes that is over its PICTURE of d digits and ends with zeros."""
    e = min(rnd.randrange(d, d + 3), len(str(2 ** (8 * n - 1))) - 1)
    return (-rnd.randrange(1, 2 ** (8 * n - 1) // 10**e + 1) * 10**e).to_bytes(n, "big", signed=True)


def load():
    k = kind()
    d, s, g, u = k.split()
    K = rt.Num(int(d), int(s), g == "1", u)
    if u == "comp" and g == "1" and rnd.random() < 0.2:
        return f"L 0 {k} {zeros(int(d), K.size).hex()}"
    b = bytearray(rt._put_num(K, rnd.choice([1, 1, -1]) * rnd.randrange(10 ** rnd.randrange(1, int(d) + 1))))
    q = rnd.random()
    if q < 0.3:
        b[rnd.randrange(len(b))] = rnd.choice(b"0123456789 +-pqyz@AJ{}\x00\x0c\x0d\x0f\xff\x9c\x1c\x9d")
    elif q < 0.4:
        b = bytearray(rnd.randbytes(len(b)))
    elif q < 0.5:
        b = bytearray(rnd.choice(b"0123456789  ") for _ in b)
    elif q < 0.55:
        b[0] = rnd.randrange(256)
    elif q < 0.6:
        b[-1] = rnd.randrange(256)
    return f"L {int(rnd.random() < 0.3)} {k} {b.hex()}"


def picture():
    """An edited PICTURE: the form of the standard, with insertions everywhere."""
    while True:
        end = rnd.choice(["", "", "", "+", "-", "CR", "DB"])
        start = "" if end and rnd.random() < 0.9 else rnd.choice(["", "", "+", "-"])
        money = rnd.choice(["", "", "", "$"])
        body = rnd.choice("99ZZ**$+-")
        if body in "+-" and (end or start):
            body = "Z"
        if body == "$":
            money = ""
        n, fl = rnd.randrange(1, 9), rnd.randrange(1, 9)
        c = [body if k < fl else "9" for k in range(n)]
        if body in "$+-":
            c = [body] + c
        for _ in range(rnd.choice([0, 0, 1, 1, 2, 3])):
            c.insert(rnd.randrange(len(c) + 1), rnd.choice(",,,B0/"))
        dec = "" if rnd.random() < 0.35 else rnd.choice("..V") + (body if fl >= n and body != "9" and rnd.random() < 0.5 else "9") * rnd.randrange(1, 5)
        p = rnd.choice([start + money, start + money, money + start]) + "".join(c) + dec + end
        if re.fullmatch(r"9*(V9*)?", p) is None:
            return p


def edited():
    p, comma = picture(), rnd.random() < 0.2
    if comma:
        p = p.translate({44: 46, 46: 44})
    return f"E {int(rnd.random() < 0.3)} {int(rnd.random() < 0.15)} {int(comma)} {p} {number(12, 6)}"


def function():
    f = rnd.choice("add sub mul neg cmp cmp div div div power remainder remainder fmax fmin floor intpart fabs fmod frem sqrt drawn chain".split())
    n = {"neg": 1, "floor": 1, "intpart": 1, "fabs": 1, "sqrt": 1, "drawn": 1, "chain": 4}.get(f, 2)
    a = [number() for _ in range(n)]
    if f in ("fmax", "fmin"):
        a = [number() for _ in range(rnd.randrange(1, 5))]
    if f == "cmp" and rnd.random() < 0.4:
        v, e = a[0].split("e")
        a[1] = f"{int(v) * 1000 + rnd.choice([0, 0, 1, -1])}e{int(e) + 3}"
    if f in ("fmod", "frem") and rnd.random() < 0.3:
        a = [x.split("e")[0] + "e0" for x in a]
    if f == "power":
        a = [number(9, 5), rnd.choice([f"{rnd.randrange(12)}e0", f"{rnd.randrange(12)}00e2", "2e0", "9999e0" if rnd.random() < 0.02 else "3e0", number(5, 3)])]
    if f in ("div", "remainder") and rnd.random() < 0.4:
        a[1] = f"{rnd.choice([1, 2, 3, 4, 5, 7, 8, 12, 100, 360])}e{rnd.randrange(3)}"
    if f == "remainder":
        a.append(f"{rnd.randrange(19)}e0")
    if f == "drawn":
        a = [f"{rnd.choice([0, 1, 2147483647, rnd.randrange(2**31), rnd.randrange(1000)])}e0"]
    return " ".join([f, *a])


def tree(depth, leaf, ops="//////**+-~"):
    """A random calculation, operators first: the decimals of a quotient count for the next division."""
    if depth == 0 or rnd.random() < 0.15:
        return [leaf()]
    o = rnd.choice(ops)
    return [o, *tree(depth - 1, leaf, ops)] + (tree(depth - 1, leaf, ops) if o not in "~q" else [])


def small():
    """Numbers whose quotients are often exact."""
    return (
        f"{rnd.choice([1, -1, 1]) * rnd.choice([1, 2, 3, 4, 5, 7, 8, 10, 16, 25, 56, 100, 125, 1000, rnd.randrange(1, 10**6)])}e{rnd.choice([0, 0, 1, 2, 5])}"
    )


def nested():
    def leaf():
        return small() if rnd.random() < 0.85 else number(20, 12)

    t = tree(rnd.randrange(1, 5), leaf, "///////***+-~q")
    if rnd.random() < 0.6:
        return " ".join(["tree", *t])
    return " ".join(["cmptree", *t, *(tree(rnd.randrange(1, 4), leaf) if rnd.random() < 0.5 else ["*", "/", *t, "7e0", "7e0"])])


REALS = ("EXP", "EXP10", "LOG", "LOG10", "SIN", "COS", "TAN", "ASIN", "ACOS", "ATAN")


def real():
    """EXP, LOG or a function of an angle, often near a number where the result is 0 or 1."""
    f, s = rnd.choice(REALS), rnd.choice([0, 0, 1, 2, 4, 6, 9, 18, 25, 37])
    largest = {"ASIN": 1, "ACOS": 1, "EXP": rnd.choice([2, 30, 210]), "EXP10": rnd.choice([3, 88])}.get(f, rnd.choice([2, 40, 10**5, 10**12]))
    v = rnd.randrange(largest * 10**s + 2)
    if rnd.random() < 0.3:
        v = rnd.randrange(9) * 785398163397448309615660845819875721 // 10 ** (36 - s) if s < 37 and f not in ("EXP", "EXP10") else 10**s
        v += rnd.randrange(-2, 3)
    return f"{f} {v if rnd.random() < 0.6 else -v}e{s}"


def raw():
    """A DISPLAY number whose bytes are not all digits: r, or R with a sign, its decimals, its bytes."""
    signed = rnd.random() < 0.4
    n = rnd.choice([1, 2, 3, 4, 5, 9, 10, 18, rnd.randrange(1, 19)])
    first, last = (rnd.choice(RAW[:4] if signed else RAW) for _ in range(2))
    k = rnd.randrange(n + 1)
    b = bytearray([rnd.choice(first) for _ in range(k)] + [rnd.choice(last) for _ in range(n - k)])
    if b.isdigit():
        b[rnd.randrange(n)] = 32 if signed else rnd.choice(b" \0\xff.,A")
    return f"{'R' if signed else 'r'}{0 if rnd.random() < 0.5 else rnd.randrange(n + 1)}:{b.hex()}"


def with_raw(*makers):
    """A case where some of the numbers are raw."""
    case = rnd.choice(makers or [store, function, function, function, nested, kept])()
    if case.startswith("drawn"):  # its number always comes from the library
        return with_raw(*makers)
    numbers = [m.span() for m in re.finditer(r"(?<![^ ])-?\d+e\d+(?![^ ])", case)][: 2 if case.startswith("remainder") else None]  # then a number of decimals
    for a, b in sorted(rnd.sample(numbers, rnd.randrange(1, min(3, len(numbers)) + 1)), reverse=True):
        case = case[:a] + raw() + case[b:]
    return case


MODES = ["even", "near-zero", "away", "up", "down"]


def kept():
    """What is kept of a calculation, often near a half."""
    d = rnd.randrange(8)
    f = rnd.choice(["as_picture", "as_picture_rounded", "round_to", "round_to", "within"])
    if rnd.random() < 0.5:
        e = rnd.randrange(1, 6)
        u = 10**e
        t = [f"{rnd.choice([1, -1]) * (integer(rnd.choice([3, 25])) * u + rnd.choice([0, 1, u // 2 - 1, u // 2, u // 2 + 1, u - 1]))}e{d + e}"]
    else:
        t = tree(rnd.randrange(3), lambda: small() if rnd.random() < 0.6 else number(20, 12), "///**+-~")
    return " ".join([f, *([str(d), rnd.choice(MODES)] if f == "round_to" else [str(rnd.randrange(1, 20)), str(d)]), *t])


def draw():
    return f"draw {rnd.choice([0, 1, -5, 2147483646, 2147483647, 2147483648, rnd.randrange(2**31)])}e{rnd.choice([0, 0, 2])}"


MAKERS = [store] * 5 + [load] * 4 + [edited] * 6 + [function] * 7 + [nested] * 6 + [kept] * 4 + [with_raw] * 6 + [lambda: with_raw(edited)] * 3
