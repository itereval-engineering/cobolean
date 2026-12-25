"""The tests of the kit: one function per rule of the IBM mode. The draw is deterministic (one seed per rule).

A test = (data, statements). It displays a line "IDENT result". The sources only use characters shared by all
EBCDIC code pages, and whatever depends on the representation is displayed in hexadecimal."""

import random
import re
from dataclasses import dataclass


@dataclass
class Test:
    data: list
    code: list
    title: str = ""
    ident: str = ""
    rule: str = ""
    no_stop: bool = False  # no STOP RUN
    source: str = ""  # whole program written by hand
    needs: tuple = ()  # properties of the mainframe to check before judging the test (see compare.py)


@dataclass
class Rule:
    code: str
    name: str
    make: object
    count: int
    needs: tuple = ()  # for every test of the rule
    batch: int = 100  # tests per program
    draws: int = 0  # draws among which to choose the tests that tell 30 digits, 31 and no limit apart


def literal(n, d):
    """Integer n with d decimals -> COBOL literal."""
    t = str(abs(n)).rjust(d + 1, "0")
    return ("-" if n < 0 else "") + (t[:-d] + "." + t[-d:] if d else t)


def pic(i, d, signed=True):
    return "PIC " + ("S" if signed else "") + (f"9({i})" if i else "") + (f"V9({d})" if d else "")


def value(r, digits, signed=True):
    c = r.random()
    n = (
        0
        if c < 0.04
        else 10**digits - 1
        if c < 0.12
        else 10 ** (digits - 1)
        if c < 0.16
        else r.randrange(10 ** r.randint(1, digits))
        if c < 0.5
        else r.randrange(10 ** (digits - 1), 10**digits)
    )
    return -n if signed and r.random() < 0.4 else n


USAGES = ["", "COMP-3", "COMP", "COMP-5"]
SEP = "SIGN LEADING SEPARATE"


def item(r, name, i, d, usage="COMP-3", signed=True, v=None):
    v = value(r, i + d, signed) if v is None else v
    return f"01 {name} {pic(i, d, signed)} {usage} VALUE {literal(v, d)}."


def expression(r, names, depth, ops="+-*/"):
    if depth == 0 or r.random() < 0.12:
        return r.choice(names) if r.random() < 0.85 else r.choice(["2", "100", "1.5", "0.01", "12", "3", "7"])
    return f"( {expression(r, names, depth - 1, ops)} {r.choice(ops)} {expression(r, names, depth - 1, ops)} )"


def computation(r, sizes, depth, ops="+-*/", rounding=0.3, decimals_of=None):
    n = r.randint(2, 4)
    names = [f"A{k}@" for k in range(n)]
    dd = []
    for x in names:
        i, d = sizes(r)
        dd.append(item(r, x, i, d, r.choice(USAGES[:3])))
    while True:
        e = expression(r, names, depth, ops)
        if "@" in e and e[0] == "(":
            break
    d = r.choice([0, 0, 1, 2, 2, 3, 4, 6]) if decimals_of is None else decimals_of(r)
    dd.append(f"01 R@ {pic(18 - d, d)} {SEP}.")
    a = "ROUNDED " if r.random() < rounding else ""
    return Test(dd, ["MOVE 0 TO R@", f"COMPUTE R@ {a}= {e}", "ON SIZE ERROR DISPLAY '# E'", "NOT ON SIZE ERROR DISPLAY '# ' R@", "END-COMPUTE"], "COMPUTE")


def decimals(r):
    return computation(r, lambda r: (r.choice([1, 2, 3, 4, 5]), r.choice([0, 0, 1, 2, 3, 4])), r.choice([1, 2, 2, 3]))


def limit(r):
    """Large PICTURE and small values: the loss of decimals beyond 30 or 31 digits shows in the result.
    The generator only keeps useful tests (see `select_tests`)."""
    n = r.randint(2, 4)
    names, dd = [f"A{k}@" for k in range(n)], []
    for x in names:
        d = r.choice([2, 3, 4, 5, 6, 8])
        i = r.randint(8, 18) - d
        dd.append(item(r, x, max(1, i), d, "COMP-3", v=r.choice([1, 1, -1]) * r.randrange(1, 10 ** min(max(1, i) + d, d + r.randint(0, 4)))))
    while True:
        e = expression(r, names, r.choice([2, 2, 3]), r.choice(["*", "**/", "**+", "**-", "*/"]))
        if "@" in e and e[0] == "(" and "*" in e:
            break
    d = r.choice([2, 4, 6, 6, 8])
    dd.append(f"01 R@ {pic(18 - d, d)} {SEP}.")
    return Test(dd, ["MOVE 0 TO R@", f"COMPUTE R@ = {e}", "ON SIZE ERROR DISPLAY '# E'", "NOT ON SIZE ERROR DISPLAY '# ' R@", "END-COMPUTE"], "COMPUTE")


def rounding(r):
    i, d, k = r.randint(1, 8), r.randint(1, 6), r.randint(1, 3)
    e = max(0, d - k)
    v = value(r, i + d)
    if r.random() < 0.4:  # exactly halfway
        v = v - abs(v) % 10 ** (d - e) * (1 if v >= 0 else -1) + 5 * 10 ** (d - e - 1) * (1 if v >= 0 else -1)
    usage = r.choice(USAGES[:3])
    return Test(
        [item(r, "A@", i, d, "COMP-3", v=v), f"01 R@ {pic(r.randint(max(1, i - 2), i + 1), e)} {SEP}."],
        [
            "MOVE 0 TO R@",
            f"COMPUTE R@ {r.choice(['ROUNDED ', 'ROUNDED ', ''])}= A@ + 0",
            "ON SIZE ERROR DISPLAY '# E ' R@",
            "NOT ON SIZE ERROR DISPLAY '# ' R@",
            "END-COMPUTE",
        ],
        "rounding and overflow",
    )


def arithmetic(r):
    """ADD, SUBTRACT, MULTIPLY, DIVIDE."""
    dd = [item(r, x, r.randint(1, 7), r.choice([0, 1, 2, 3]), r.choice(USAGES[:3])) for x in ("A@", "B@")]
    d = r.choice([0, 1, 2, 3])
    dd.append(f"01 R@ {pic(r.randint(4, 11), d)} {SEP}.")
    a = r.choice(["", " ROUNDED"])
    op = r.choice(["ADD A@ B@ GIVING", "SUBTRACT A@ FROM B@ GIVING", "MULTIPLY A@ BY B@ GIVING", "DIVIDE A@ INTO B@ GIVING", "DIVIDE A@ BY B@ GIVING"])
    return Test(
        dd, ["MOVE 0 TO R@", f"{op} R@{a}", "ON SIZE ERROR DISPLAY '# E ' R@", "NOT ON SIZE ERROR DISPLAY '# ' R@", f"END-{op.split()[0]}"], op.split()[0]
    )


def remainder(r):
    d1, d2, quotient_decimals = r.choice([0, 0, 1, 2]), r.choice([0, 0, 1]), r.choice([0, 0, 1, 2])
    v = 0
    while v == 0:
        v = value(r, 3 + d2)
    return Test(
        [item(r, "A@", r.randint(2, 7), d1), item(r, "B@", 3, d2, v=v), f"01 Q@ {pic(12, quotient_decimals)} {SEP}.", f"01 R@ {pic(9, 4)} {SEP}."],
        ["DIVIDE A@ BY B@ GIVING Q@ REMAINDER R@", "DISPLAY '# ' Q@ ' ' R@"],
        "DIVIDE REMAINDER",
    )


def storage_bytes(name, n):
    return [f"MOVE {name} TO HXI", f"MOVE {n} TO HXN", "MOVE '#' TO HXT", "PERFORM HEXA"]


def size(i, d, usage):
    n = i + d
    return {"": n, "COMP-3": n // 2 + 1}.get(usage, 2 if n <= 4 else 4 if n <= 9 else 8)


def storage(r):
    """Bytes written by a MOVE."""
    i, d, usage, s = r.randint(1, 10), r.choice([0, 0, 2, 3]), r.choice(USAGES), r.random() < 0.8
    j, e = r.randint(1, 10), r.choice([0, 0, 2, 3])
    return Test(
        [item(r, "A@", j, e, r.choice(USAGES[:3]), r.random() < 0.8), "01 G@.", f"05 F@ {pic(i, d, s)} {usage}."],
        ["MOVE A@ TO F@"] + storage_bytes("G@", size(i, d, usage)),
        f"MOVE to {usage or 'DISPLAY'}",
        needs={"": ("ebcdic",), "COMP": ("big-endian",), "COMP-5": ("comp-5 big-endian",), "COMP-3": () if s else ("comp-3 F",)}[usage],
    )


def truncated(r):
    """TRUNC(STD): a binary field is cut to its PICTURE."""
    k = r.randint(1, 9)
    usage = r.choice(["COMP", "COMP", "COMP-5"])
    return Test(
        [item(r, "A@", 12, 0, v=value(r, r.randint(k, min(12, k + 4)))), f"01 F@ PIC S9({k}) {usage}.", f"01 R@ {pic(18, 0)} {SEP}."],
        [r.choice(["MOVE A@ TO F@", "COMPUTE F@ = A@", "ADD A@ 0 GIVING F@"]), "MOVE F@ TO R@", "DISPLAY '# ' R@"],
        f"{usage} too small",
    )


def signs(r):
    """NUMPROC(NOPFD): reading sign zones and sign nibbles."""
    if r.random() < 0.5:
        n = r.randint(1, 5)
        h = "".join("F" + r.choice("0123456789") for _ in range(n - 1)) + r.choice("CDF") + r.choice("0123456789")
        t = f"PIC S9({n})"
    else:
        n = r.randint(1, 4)
        h = "".join(r.choice("0123456789") for _ in range(2 * n - 1)) + r.choice("CDF")
        t = f"PIC S9({2 * n - 1}) COMP-3"
    return Test(
        [f"01 G@ PIC X({n}) VALUE X'{h}'.", f"01 F@ REDEFINES G@ {t}.", f"01 R@ {pic(9, 0)} {SEP}."],
        [
            "ADD F@ 1 GIVING R@",
            "DISPLAY '# ' R@",
            "IF F@ IS NUMERIC DISPLAY '# N' ELSE DISPLAY '# X' END-IF",
            "IF F@ < 0 DISPLAY '# NEG' ELSE DISPLAY '# POS' END-IF",
        ],
        "sign zones",
    )


def displayed(r):
    """DISPLAY of a numeric field, DISPSIGN(COMPAT). The last digit is not zero: { and } change with the code page."""
    i, d, usage, s = r.randint(1, 9), r.choice([0, 0, 2]), r.choice(USAGES), r.random() < 0.75
    v = value(r, i + d, s)
    if v % 10 == 0:
        v += 3 if v >= 0 else -3
    return Test([item(r, "F@", i, d, usage, s, v)], ["DISPLAY '# <' F@ '>'"], f"DISPLAY of a {usage or 'DISPLAY'}")


FORMATS = [
    "Z(@)9",
    "Z(@)9.99",
    "Z(@).99",
    "Z(@)ZZ.ZZ",
    "*(@)9.99",
    "*(@)**.**",
    "$(@)9.99",
    "$$,$$9.99",
    "$ZZ,ZZ9.99",
    "+(@)9.99",
    "-(@)9.99",
    "--,--9.99",
    "++,++9",
    "Z(@)9.99-",
    "Z(@)9.99+",
    "Z(@)9.99CR",
    "ZZ,ZZ9.99DB",
    "9(@).99",
    "99/99/99",
    "9B99B99",
    "ZZZ,ZZZ,ZZ9",
    "**,***,**9.99-",
    "+ZZ,ZZ9.9",
    "-9(@)",
    "+9(@).9",
    "9(@)CR",
    "0Z(@)9",
    "ZZ0ZZ9",
    "Z,ZZZ",
    "*,***.99",
    "$*,**9.99CR",
    "Z(@)9B-",
    "BZZ9.9",
    "$$$,$$$.$$",
    "--,---.--",
    "ZZB9/9",
    "$(@)",
    "+(@)",
    "****",
    "ZZ,ZZZ.ZZCR",
]


#: sign and currency together: added later, in a rule of their own so that the draw of EDI does not change
FORMATS2 = ["+$ZZ9.99", "-$ZZ9.99", "+$(@)9.99", "$ZZ9.99+", "$(@)9.99-", "$**9.99CR", "+$**,**9.99", "-$9(@).9"]


def edited2(r):
    return edited(r, FORMATS2)


def edited(r, formats=FORMATS):
    f = r.choice(formats).replace("@", str(r.randint(2, 6)))
    i, d = r.randint(1, 7), r.choice([0, 1, 2, 2, 3])
    v = value(r, i + d) if r.random() < 0.6 else value(r, r.randint(1, min(3, i + d)))
    z = " BLANK WHEN ZERO" if r.random() < 0.1 and "*" not in f else ""
    return Test([item(r, "A@", i, d, v=0 if z and r.random() < 0.5 else v), f"01 E@ PIC {f}{z}."], ["MOVE A@ TO E@", "DISPLAY '# <' E@ '>'"], f"PIC {f}")


SAFE = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .<(+&*);-/,%_>?:="


def word(r, n):
    return "".join(r.choice(SAFE) for _ in range(n))


def text_order(r):
    n, m = r.randint(1, 4), r.randint(1, 4)
    a = word(r, n)
    b = (a + word(r, 4))[:m] if r.random() < 0.4 else word(r, m)
    return Test(
        [f"01 A@ PIC X({n}) VALUE '{a}'.", f"01 B@ PIC X({m}) VALUE '{b}'."],
        ["IF A@ < B@ DISPLAY '# <' ELSE", "IF A@ > B@ DISPLAY '# >' ELSE", "DISPLAY '# =' END-IF END-IF"],
        "comparison of text",
    )


def sorting(r):
    n = r.randint(4, 8)
    s = r.choice(["ASCENDING", "DESCENDING"])
    return Test(
        ["01 T@.", f"05 X@ PIC X(2) OCCURS {n}."], [f"MOVE '{word(r, 2 * n)}' TO T@", f"SORT X@ {s} KEY X@", "DISPLAY '# <' T@ '>'"], "SORT of a table"
    )


def text(r):
    n, m = r.randint(1, 8), r.randint(1, 10)
    j = " JUSTIFIED RIGHT" if r.random() < 0.3 else ""
    dd = [f"01 A@ PIC X({n}) VALUE '{word(r, n)}'.", f"01 B@ PIC X({m}){j}."]
    c = r.random()
    src = "A@" if c < 0.7 else r.choice(["SPACES", "ZEROS", "ALL 'AB'", "'XYZ'"])
    return Test(dd, [f"MOVE {src} TO B@", "DISPLAY '# <' B@ '>'"], "MOVE of text")


def text_number(r):
    n, m = r.randint(1, 7), r.randint(1, 8)
    a = "".join(r.choice("0123456789") for _ in range(n))
    if r.random() < 0.6:
        return Test(
            [f"01 A@ PIC X({n}) VALUE '{a}'.", f"01 B@ {pic(m, r.choice([0, 0, 2]))} {SEP}."], ["MOVE A@ TO B@", "DISPLAY '# ' B@"], "MOVE text to number"
        )
    return Test([f"01 A@ PIC 9({n}) VALUE {int(a)}.", f"01 B@ PIC X({m})."], ["MOVE A@ TO B@", "DISPLAY '# <' B@ '>'"], "MOVE number to text")


def strings(r):
    a, b = ("".join(r.choice("ABC ,") for _ in range(r.randint(4, 10))) for _ in "ab")
    dd = [
        f"01 A@ PIC X({len(a)}) VALUE '{a}'.",
        f"01 B@ PIC X({len(b)}) VALUE '{b}'.",
        "01 C@ PIC X(12) VALUE ALL '-'.",
        "01 D@ PIC X(12) VALUE ALL '-'.",
        "01 P@ PIC 99 VALUE 1.",
        "01 N@ PIC 99 VALUE 0.",
    ]
    k = r.randrange(5)
    q = r.choice("ABC")
    if k == 0:
        return Test(
            dd,
            [
                f"STRING A@ DELIMITED BY '{q}'",
                f"B@ DELIMITED BY {r.choice(['SIZE', 'SPACE'])}",
                "INTO C@ WITH POINTER P@",
                "ON OVERFLOW DISPLAY '# OV'",
                "END-STRING",
                "DISPLAY '# <' C@ '> ' P@",
            ],
            "STRING",
        )
    if k == 1:
        return Test(
            dd,
            [
                f"UNSTRING A@ DELIMITED BY {r.choice(['', 'ALL '])}'{r.choice('ABC,')}'",
                "INTO C@ D@ WITH POINTER P@",
                "TALLYING IN N@",
                "ON OVERFLOW DISPLAY '# OV'",
                "END-UNSTRING",
                "DISPLAY '# <' C@ '><' D@ '> ' P@ N@",
            ],
            "UNSTRING",
        )
    if k == 2:
        return Test(
            dd,
            [
                f"INSPECT A@ TALLYING N@ FOR {r.choice(['ALL', 'LEADING'])} '{q}'" + r.choice(["", " BEFORE INITIAL 'B'", " AFTER INITIAL 'A'"]),
                "DISPLAY '# ' N@",
            ],
            "INSPECT TALLYING",
        )
    if k == 3:
        return Test(
            dd,
            [f"INSPECT A@ REPLACING {r.choice(['ALL', 'LEADING', 'FIRST'])} '{q}' BY 'Z'" + r.choice(["", " AFTER INITIAL ','"]), "DISPLAY '# <' A@ '>'"],
            "INSPECT REPLACING",
        )
    i = r.randint(1, len(a))
    n = r.randint(1, len(a) - i + 1)
    return Test(dd, [f"MOVE A@({i}:{n}) TO C@({r.randint(1, 4)}:{r.randint(1, 6)})", "DISPLAY '# <' C@ '>'"], "reference modification")


def functions(r):
    k = r.randrange(9)
    a, b = value(r, 5), 0
    while b == 0:
        b = value(r, 2)
    year, month, day = r.randint(1601, 2400), r.randint(1, 12), r.randint(1, 28)
    dd = [
        f"01 A@ {pic(5, 0)} COMP-3 VALUE {a}.",
        f"01 B@ {pic(3, 0)} COMP-3 VALUE {b}.",
        f"01 V@ {pic(4, 2)} COMP-3 VALUE {literal(value(r, 5), 2)}.",
        f"01 R@ {pic(12, 2)} {SEP}.",
        f"01 D@ PIC 9(8) VALUE {year * 10000 + month * 100 + day}.",
        f"01 X@ PIC X(8) VALUE '{r.choice([' 12.5  ', '-7     ', ' +3.25', '12-', ' 4 CR', '0'])}'.",
    ]
    e = [
        "FUNCTION MOD(A@, B@)",
        "FUNCTION REM(A@, B@)",
        "FUNCTION INTEGER(V@)",
        "FUNCTION INTEGER-PART(V@)",
        "FUNCTION INTEGER-OF-DATE(D@)",
        f"FUNCTION DATE-OF-INTEGER({r.randint(1, 290000)})",
        "FUNCTION NUMVAL(X@)",
        "FUNCTION MAX(A@, B@)",
        "FUNCTION MIN(A@, B@)",
    ][k]
    return Test(dd, [f"COMPUTE R@ = {e}", "DISPLAY '# ' R@"], e.split("(")[0])


def hexadecimal(r):
    """X'..' gives EBCDIC bytes; ORD gives the EBCDIC rank."""
    if r.random() < 0.5:
        c = r.choice(SAFE)
        return Test([f"01 A@ PIC X VALUE '{c}'.", "01 G@ PIC X."], ["MOVE A@ TO G@"] + storage_bytes("G@", 1), "byte of a character")
    c = r.choice(SAFE[:62])
    return Test(
        [f"01 A@ PIC X VALUE X'{c.encode('cp037').hex().upper()}'."],
        [f"IF A@ = '{r.choice([c, c, r.choice(SAFE[:62])])}'", "DISPLAY '# =' ELSE DISPLAY '# N' END-IF", "DISPLAY '# ' A@"],
        "hexadecimal literal",
    )


def compared_numbers(r):
    dd = [item(r, x, r.randint(1, 6), r.choice([0, 1, 2]), r.choice(USAGES[:3])) for x in ("A@", "B@")]
    if r.random() < 0.3:
        dd[1] = dd[0].replace("A@", "B@")
    g = r.choice(["A@", "( A@ * 2 )", "( A@ + B@ )", "( A@ - 1.5 )"])
    return Test(dd, [f"IF {g} < B@ DISPLAY '# <' ELSE", f"IF {g} > B@ DISPLAY '# >' ELSE", "DISPLAY '# =' END-IF END-IF"], "comparison of numbers")


def control(r):
    k = r.randrange(4)
    a, b, c = r.randint(0, 9), r.randint(1, 12), r.randint(1, 3)
    dd = [f"01 I@ PIC S9(4) COMP VALUE {a}.", "01 N@ PIC 9(4) VALUE 0."]
    if k == 0:
        return Test(
            dd,
            [
                f"PERFORM {r.choice(['', 'WITH TEST AFTER '])}VARYING I@ FROM {a} BY {c}",
                f"UNTIL I@ > {b}",
                "ADD 1 TO N@",
                "END-PERFORM",
                "MOVE I@ TO HXN",
                "DISPLAY '# ' N@ ' ' HXN",
            ],
            "PERFORM VARYING",
        )
    if k == 1:
        return Test(dd, [f"EVALUATE I@ WHEN {b} DISPLAY '# A'", f"WHEN {c} THRU {c + 3} DISPLAY '# B'", "WHEN OTHER DISPLAY '# C'", "END-EVALUATE"], "EVALUATE")
    if k == 2:
        return Test(dd + [f"01 C@ PIC 9 VALUE {a}.", f"88 K@ VALUE {c} THRU {c + 2} 9."], ["IF K@ DISPLAY '# V' ELSE DISPLAY '# F' END-IF"], "level 88")
    x = r.choice(["12A", "123", " 12", "ABC", "A C", "abc", "1 2"])
    return Test(
        dd + [f"01 C@ PIC X(3) VALUE '{x}'."],
        [
            "IF C@ IS NUMERIC DISPLAY '# N' END-IF",
            "IF C@ IS ALPHABETIC DISPLAY '# A' END-IF",
            "IF C@ IS ALPHABETIC-UPPER DISPLAY '# U' END-IF",
            "DISPLAY '# .'",
        ],
        "classes",
    )


def groups(r):
    i, u = r.randint(1, 4), r.choice(USAGES[:3])
    return Test(
        [
            "01 G@.",
            f"05 A@ PIC X({i}) VALUE '{word(r, i)}'.",
            f"05 B@ {pic(4, 0)} {u} VALUE {value(r, 4)}.",
            f"05 C@ PIC 9(3) VALUE {r.randrange(1000)}.",
            "01 H@ PIC X(16).",
        ],
        [r.choice(["INITIALIZE G@", "MOVE SPACES TO A@", "MOVE G@ TO H@", "INITIALIZE G@ REPLACING NUMERIC DATA BY 7"])]
        + storage_bytes("G@", i + size(4, 0, u) + 3),
        "groups and INITIALIZE",
        needs=("ebcdic", "big-endian"),
    )


def literals(r):
    """Integer digits counted for a literal: 0.01, .01, 00.01, 1.50..."""
    l = r.choice(["0.01", ".01", "00.01", "0.5", ".5", "0.010", ".125", "0.001", "1.5", "01.5", "10.01"])
    t = limit(r)
    e = f"( ( ( A0@ * {l} ) * ( A1@ * A0@ ) ) * {r.choice(['7', 'A1@', '100', '3.5'])} )"
    if r.random() < 0.5:
        e = f"( ( {l} * A0@ ) * ( A0@ + A1@ ) ) * A1@"
    t.data = [d for d in t.data if re.match(r"01 (A0|A1|R)@", d)]
    t.code[1] = f"COMPUTE R@ = {e}"
    return t


def rounded_quotient(r):
    """ROUNDED with a quotient inside: how many decimals does the quotient keep?"""
    dd = []
    for x in ("A@", "B@", "C@"):
        d = r.choice([0, 0, 1, 2, 3])
        v = 0
        while v == 0:
            v = value(r, 4)
        dd.append(item(r, x, 4 - min(d, 3), d, r.choice(USAGES[:3]), v=v))
    d = r.choice([0, 1, 2, 3, 4])
    dd.append(f"01 R@ {pic(18 - d, d)} {SEP}.")
    e = r.choice(["( A@ / B@ ) * C@", "( A@ / B@ - 1 ) * 100", "A@ - B@ / C@", "( A@ / B@ ) + ( C@ / B@ )", "( A@ + B@ / 3 ) * C@", "A@ / B@"])
    a = r.choice(["ROUNDED ", "ROUNDED ", "ROUNDED ", ""])
    return Test(
        dd,
        ["MOVE 0 TO R@", f"COMPUTE R@ {a}= {e}", "ON SIZE ERROR DISPLAY '# E'", "NOT ON SIZE ERROR DISPLAY '# ' R@", "END-COMPUTE"],
        "COMPUTE with a quotient" + (" and ROUNDED" if a else ""),
    )


def shifted_move(r):
    """MOVE that loses leading digits and adds decimals, every usage."""
    condition, sd = r.randint(3, 9), r.choice([0, 0, 1, 2])
    ri, rd = r.randint(1, condition - 1), sd + r.randint(1, 3)
    return Test(
        [
            item(r, "A@", condition, sd, r.choice(["COMP-3", "COMP-3", "", "COMP"]), v=value(r, condition + sd)),
            "01 G@.",
            f"05 F@ {pic(ri, rd)} {r.choice(['', 'COMP-3', 'COMP'])}.",
            f"01 R@ {pic(ri, rd)} {SEP}.",
        ],
        ["MOVE A@ TO F@", "MOVE F@ TO R@", "DISPLAY '# ' R@"],
        "MOVE with a shift",
    )


def sums(r):
    """Overflow of ADD and SUBTRACT when the result has more decimals than the operands."""
    dd = [item(r, x, r.randint(5, 8), r.choice([0, 1]), r.choice(["COMP-3", "COMP-3", "", "COMP"])) for x in ("A@", "B@")]
    dd.append(f"01 R@ {pic(r.randint(5, 7), r.choice([1, 2, 3]))} {SEP}.")
    a = r.choice(["", " ROUNDED"])
    return Test(
        dd,
        ["MOVE 0 TO R@", f"ADD A@ B@ GIVING R@{a}", "ON SIZE ERROR DISPLAY '# E ' R@", "NOT ON SIZE ERROR DISPLAY '# ' R@", "END-ADD"],
        "ADD with overflow",
    )


def move_all(r):
    """ALL constants in a field justified to the right or to the left."""
    m = r.choice(["AB", "ABC", "XYZW", "A"])
    n = r.randint(1, 13)
    return Test([f"01 B@ PIC X({n}){r.choice([' JUSTIFIED RIGHT', ''])}."], [f"MOVE ALL '{m}' TO B@", "DISPLAY '# <' B@ '>'"], "MOVE ALL")


def literals2(r):
    """Second draw of the literals, with other spellings."""
    l = r.choice([".1", "0.1", "00.1", "000.25", ".005", "0.05", "00.05", "09.9", "9.9", "007.5", "0.250", "00.75", "123.4", "0123.4"])
    t = limit(r)
    e = r.choice(
        [
            "( ( {l} * A0@ ) * ( A0@ + A1@ ) ) * A1@",
            "( ( A0@ * {l} ) * ( A1@ * A0@ ) ) * A1@",
            "( ( A0@ + {l} ) * ( A1@ * A0@ ) ) * A1@",
            "( ( A0@ * A1@ ) * ( A0@ - {l} ) ) * A0@",
        ]
    ).format(l=l)
    t.data = [d for d in t.data if re.match(r"01 (A0|A1|R)@", d)]
    t.code[1] = f"COMPUTE R@ = {e}"
    return t


def sums2(r):
    """Second draw of the overflows, with SUBTRACT."""
    dd = [item(r, x, r.randint(4, 8), r.choice([0, 0, 1, 2]), r.choice(["COMP-3", "", "COMP"])) for x in ("A@", "B@")]
    dd.append(f"01 R@ {pic(r.randint(4, 7), r.choice([1, 2, 3, 4]))} {SEP}.")
    o = r.choice(["ADD A@ B@ GIVING", "ADD A@ B@ GIVING", "SUBTRACT A@ FROM B@ GIVING"])
    a = r.choice(["", " ROUNDED", " ROUNDED", " ROUNDED"])
    return Test(
        dd,
        ["MOVE 0 TO R@", f"{o} R@{a}", "ON SIZE ERROR DISPLAY '# E ' R@", "NOT ON SIZE ERROR DISPLAY '# ' R@", f"END-{o.split()[0]}"],
        "overflow, second draw",
    )


def remainder2(r):
    """Second draw of DIVIDE REMAINDER, dividend with more decimals than the divisor and the quotient."""
    d2, quotient_decimals = r.choice([0, 0, 1]), r.choice([0, 0, 1])
    d1, v = d2 + quotient_decimals + r.choice([0, 1, 1, 2]), 0
    while v == 0:
        v = value(r, 4 + d2)
    u = r.choice(["COMP-3", "COMP-3", "COMP-3", ""])
    return Test(
        [item(r, "A@", r.randint(2, 7), d1, u), item(r, "B@", 4, d2, v=v), f"01 Q@ {pic(12, quotient_decimals)} {SEP}.", f"01 R@ {pic(9, 4)} {SEP}."],
        ["DIVIDE A@ BY B@ GIVING Q@ REMAINDER R@", "DISPLAY '# ' Q@ ' ' R@"],
        "DIVIDE REMAINDER, second draw",
    )


def move_all2(r):
    """MOVE ALL and JUSTIFIED, literals of 2 to 6 characters."""
    m = "PQRSTU"[: r.randint(2, 6)]
    n = r.randint(1, 20)
    return Test(
        [f"01 B@ PIC X({n}){r.choice([' JUSTIFIED RIGHT', ' JUSTIFIED RIGHT', ''])}."],
        [f"MOVE ALL '{m}' TO B@", "DISPLAY '# <' B@ '>'"],
        "MOVE ALL, second draw",
    )


def zero_division(r):
    """Division by zero inside an expression, with ON SIZE ERROR."""
    u, z = r.choice(USAGES[:3]), r.choice(USAGES[:3])
    dd = [
        item(r, "A@", r.randint(1, 5), r.choice([0, 1, 4]), u, v=r.randint(1, 9)),
        item(r, "Z@", r.randint(1, 5), r.choice([0, 1, 4]), z, v=0),
        f"01 R@ {pic(16, 2)} {SEP}.",
    ]
    e = r.choice(
        [
            "A@ / Z@",
            "Z@ / Z@",
            "A@ / ( A@ - A@ )",
            "( Z@ / Z@ ) / ( A@ + A@ )",
            "( A@ / Z@ ) * ( A@ - 3 )",
            "( Z@ / Z@ ) + ( A@ * A@ )",
            "( A@ - A@ ) / ( A@ - A@ )",
            "( A@ / A@ ) / ( Z@ + Z@ )",
            "( A@ * A@ ) - ( ( A@ + 1 ) / Z@ )",
        ]
    )
    return Test(
        dd,
        ["MOVE 0 TO R@", f"COMPUTE R@{r.choice(['', ' ROUNDED'])} = {e}", "ON SIZE ERROR DISPLAY '# E'", "NOT ON SIZE ERROR DISPLAY '# ' R@", "END-COMPUTE"],
        f"division by zero: {e.replace('@', '')}",
    )


# Never change the draw of an existing rule: IBM results already obtained could no longer be compared. Add a rule.
RULES = [
    Rule("DEC", "Decimals of intermediate results", decimals, 1500),
    Rule("LIM", "Limit of 30 digits (31 with EXTEND)", limit, 700, (), 100, 6000),
    Rule("ARR", "Rounding, truncation and ON SIZE ERROR", rounding, 300),
    Rule("ARI", "ADD, SUBTRACT, MULTIPLY, DIVIDE", arithmetic, 400),
    Rule("RST", "DIVIDE ... REMAINDER", remainder, 150),
    Rule("CMP", "Comparison of numbers", compared_numbers, 200),
    Rule("OCT", "Bytes in storage (DISPLAY, COMP-3, COMP, COMP-5)", storage, 500),
    Rule("TRU", "TRUNC(STD): binary fields cut to their PICTURE", truncated, 200),
    Rule("SGN", "Reading signs, NUMPROC(NOPFD)", signs, 150, ("ebcdic",)),
    Rule("AFF", "DISPLAY of numbers, DISPSIGN(COMPAT)", displayed, 300, ("ebcdic", "signs displayed as on z/OS")),
    Rule("EDI", "Edited numbers (Z, *, $, +, -, CR, DB)", edited, 1000, (), 50),
    Rule("EDS", "Edited numbers with both sign and $", edited2, 200, (), 50),
    Rule("ORD", "EBCDIC order in comparisons", text_order, 500, ("ebcdic", "order")),
    Rule("TRI", "EBCDIC order in SORT", sorting, 100, ("ebcdic", "order")),
    Rule("HEX", "EBCDIC bytes and literals X'..'", hexadecimal, 150, ("ebcdic",)),
    Rule("TXT", "MOVE of text", text, 250),
    Rule("NUM", "MOVE between text and number", text_number, 200),
    Rule("CHA", "STRING, UNSTRING, INSPECT, reference modification", strings, 400),
    Rule("FON", "Intrinsic functions", functions, 300),
    Rule("CTL", "PERFORM, EVALUATE, 88 levels, classes", control, 200),
    Rule("GRP", "Groups and INITIALIZE", groups, 200),
    Rule("LIT", "Digits counted for a decimal literal", literals, 200, (), 100, 2500),
    Rule("RND", "Decimals of a quotient under ROUNDED", rounded_quotient, 400),
    Rule("DEP", "MOVE losing leading digits and adding decimals", shifted_move, 300),
    Rule("SOM", "Overflow of ADD", sums, 200),
    Rule("JUS", "MOVE ALL and JUSTIFIED", move_all, 60),
    Rule("LIU", "Digits counted for a decimal literal, second draw", literals2, 200, (), 100, 2500),
    Rule("SOU", "Overflow of ADD and SUBTRACT, second draw", sums2, 300),
    Rule("RSU", "DIVIDE ... REMAINDER, second draw", remainder2, 150),
    Rule("DEQ", "MOVE losing leading digits, second draw", shifted_move, 200),
    Rule("JUT", "MOVE ALL and JUSTIFIED, second draw", move_all2, 60),
    Rule("DZE", "Division by zero in an expression", zero_division, 100, (), 25),
]


#: What the model refuses: the answer of IBM is recorded, without an expected value. (data, statements, title)
def explorations():
    R = f"01 R@ {pic(12, 6)} {SEP}."
    A = [f"01 A@ {pic(5, 2)} COMP-3 VALUE 12345.67.", f"01 B@ {pic(3, 2)} COMP-3 VALUE -7.03.", "01 N@ PIC S9(3) COMP-3 VALUE 3.", R]

    def calculation(e, t):
        return Test(A, [f"COMPUTE R@ = {e}", "ON SIZE ERROR DISPLAY '# E' NOT ON SIZE ERROR", "DISPLAY '# ' R@ END-COMPUTE"], t)

    out = [
        calculation(e, "function in an expression")
        for e in ("FUNCTION MAX(A@, B@) / 3", "FUNCTION INTEGER(A@) / N@ * 7", "FUNCTION NUMVAL('12.345') / 7", "1 / FUNCTION ABS(B@)")
    ]
    out += [calculation(e, "exponentiation") for e in ("B@ ** N@", "A@ ** 0.5", "N@ ** 40 / N@ ** 39", "B@ ** -2", "A@ ** 2 / 3", "2 ** 0.5", "( A@ / 7 ) ** 2")]
    out += [calculation(e, "decimals in a divisor") for e in ("A@ / ( B@ / 3 )", "N@ / ( A@ * B@ )", "1 / ( A@ / B@ )", "A@ / ( B@ + 0.0001 )")]
    out += [
        Test(A, [f"IF {c} DISPLAY '# V' ELSE DISPLAY '# F' END-IF"], "division in a condition")
        for c in ("N@ / 7 = 0.42857", "A@ / 3 > 4115.22", "A@ / 3 = 4115.223333", "N@ / 7 * 7 = 3", "1 / 3 * 3 = N@ / N@", "10 / N@ * N@ = 10")
    ]
    out += [
        Test(["01 A@ PIC X(3) VALUE 'aB1'.", "01 B@ PIC X(3) VALUE 'AB1'."], [f"DISPLAY '# <' FUNCTION {f}(A@, B@) '>'"], "MAX and MIN of text")
        for f in ("MAX", "MIN")
    ]
    out += [
        Test(
            [f"01 G@ PIC X(2) VALUE X'{h}'.", "01 F@ REDEFINES G@ PIC S9(3) COMP-3.", f"01 R@ {pic(9, 0)} {SEP}."],
            ["ADD F@ 1 GIVING R@", "DISPLAY '# ' R@"],
            "non-standard COMP-3 sign",
        )
        for h in ("123A", "123B", "123E")
    ]
    out += [
        Test(
            [f"01 G@ PIC X(3) VALUE X'{h}'.", "01 F@ REDEFINES G@ PIC S9(3).", f"01 R@ {pic(9, 0)} {SEP}."],
            ["ADD F@ 1 GIVING R@", "DISPLAY '# ' R@"],
            "non-standard sign zone",
        )
        for h in ("F1F2A3", "F1F2B3", "F1F2E3", "C1F2F3", "40F2F3")
    ]
    return out


def measurements():
    """Cases the translator refuses for lack of a source, to be measured. (grouped tests, isolated tests because the compiler may reject them).
    The order is frozen: add at the end of each list."""
    R = f"01 R@ {pic(12, 6)} {SEP}."
    A = [
        f"01 A@ {pic(5, 2)} COMP-3 VALUE 12345.67.",
        f"01 B@ {pic(3, 2)} COMP-3 VALUE -7.03.",
        "01 N@ PIC S9(3) COMP-3 VALUE 3.",
        "01 H@ PIC S9(9) COMP VALUE 1000.",
        "01 T@ PIC X(12) VALUE ' 1234.5678  '.",
        R,
    ]

    def calculation(e):
        return Test(
            A,
            [f"COMPUTE R@ = {e}", "ON SIZE ERROR DISPLAY '# E' NOT ON SIZE ERROR", "DISPLAY '# ' R@ END-COMPUTE"],
            "function in an expression: " + e.replace("@", ""),
        )

    def condition(c):
        return Test(A, [f"IF {c} DISPLAY '# V' ELSE DISPLAY '# F' END-IF"], "condition: " + c.replace("@", ""))

    safe = [
        calculation(e)
        for e in (
            "FUNCTION INTEGER(A@ / N@)",
            "FUNCTION INTEGER(A@ / N@) / 7",
            "FUNCTION INTEGER(B@) / N@",
            "FUNCTION INTEGER-PART(B@) / N@",
            "FUNCTION INTEGER(A@) * B@ / N@",
            "FUNCTION MOD(H@, 7) / N@",
            "FUNCTION MOD(H@, 7) / 7 * 7",
            "FUNCTION MOD(H@, 7) * B@ / N@",
            "( H@ - FUNCTION MOD(H@, 7) ) / 7",
            "1 / FUNCTION MOD(H@, 7)",
            "FUNCTION REM(H@, 7) / N@",
            "FUNCTION REM(A@, B@) / N@",
            "FUNCTION NUMVAL(T@) / N@",
            "FUNCTION NUMVAL(T@) * N@",
            "FUNCTION NUMVAL(T@) * B@ / N@",
            "FUNCTION NUMVAL(T@) + A@ / N@",
            "1 / FUNCTION NUMVAL(T@)",
            "FUNCTION NUMVAL('0.1') * 3",
            "FUNCTION NUMVAL('0.1') + 0.2",
            "FUNCTION NUMVAL-C('$1,234.56') / 7",
            "FUNCTION LENGTH(T@) / 7",
            "( FUNCTION LENGTH(T@) - 5 ) / 2",
            "FUNCTION LENGTH(T@) / 7 * 7",
            "A@ / FUNCTION LENGTH(T@)",
            "LENGTH OF T@ / 7",
            "LENGTH OF T@ / 7 * 7",
            "FUNCTION ORD('A') / 7",
            "FUNCTION ABS(B@) / N@",
            "FUNCTION SUM(A@, B@) / N@",
        )
    ]
    safe += [
        condition(c)
        for c in (
            "A@ / N@ = 4115.22",
            "A@ / N@ > 4115.22",
            "A@ / N@ > 4115.2233",
            "A@ / N@ > 4115.22333333",
            "A@ / N@ = 4115.22333333333333",
            "N@ / 7 > 0.42",
            "N@ / 7 > 0.428571",
            "N@ / 7 = N@ / 7",
            "A@ / B@ < -1756.14",
            "A@ / B@ * B@ = A@",
            "A@ / N@ * N@ = A@",
            "1 / N@ + 1 / N@ + 1 / N@ = 1",
            "H@ / N@ = 333",
            "H@ / N@ > 333",
            "N@ / A@ > 0",
            "N@ / A@ > 0.0002",
            "N@ / A@ > 0.000243",
            "N@ / ( B@ / N@ ) < -1.28",
            "N@ / ( B@ / N@ ) < -1.2802275",
            "10 / ( A@ / 1000 ) > 0.81",
            "10 / ( A@ / 1000 ) > 0.81000059",
            "FUNCTION NUMVAL(T@) = 1234.5678",
            "FUNCTION NUMVAL(T@) > 1234.5677",
            "FUNCTION NUMVAL('0.1') * 3 = 0.3",
            "FUNCTION MOD(H@, 7) / N@ > 1.99",
        )
    ]
    # PIC with P: bytes stored, MOVE both ways, display, arithmetic
    for p, n, v in (("99PPP", 2, "12345"), ("PPP99", 2, "0.00012"), ("VPP99", 2, "0.0012"), ("S9PP", 1, "-700"), ("9(3)P(4)", 3, "1234567"), ("9P", 1, "95")):
        for u, o in (("", n), (" COMP-3", n // 2 + 1), (" COMP", 2)):
            safe.append(
                Test(
                    [f"01 G@ PIC X({o}).", f"01 P@ REDEFINES G@ PIC {p}{u}.", f"01 R@ {pic(9, 6)} {SEP}.", "01 W@ PIC S9(4) COMP."],
                    [
                        f"MOVE {v} TO P@",
                        "DISPLAY '# <' P@ '>'",
                        "MOVE P@ TO R@",
                        "DISPLAY '# ' R@",
                        "COMPUTE R@ = P@ * 2",
                        "DISPLAY '# ' R@",
                        "COMPUTE R@ = P@ / 3",
                        "DISPLAY '# ' R@",
                    ]
                    + storage_bytes("G@", o),
                    f"PIC {p}{u}",
                )
            )

    def layout(title, items, follow=False):
        return Test(
            ["01 G@.", *items],
            ["MOVE ALL '.' TO G@", *(["MOVE 'ZZ' TO S@"] if follow else []), "MOVE FUNCTION LENGTH(G@) TO L@", "DISPLAY '# ' L@ ' <' G@ '>'"],
            title,
        )

    L = "01 L@ PIC 9(4)."
    X, Z = "05 A@ PIC X(2).", "05 S@ PIC X(2)."
    isolated = [
        layout("longer REDEFINES: " + t, [*c, *([Z] if z else []), L], z)
        for t, c in (
            ("simple", [X, "05 T@ PIC X(3).", "05 U@ REDEFINES T@ PIC X(5)."]),
            ("group", [X, "05 T@ PIC X(3).", "05 U@ REDEFINES T@.", "10 V@ PIC X(4).", "10 W@ PIC S9(5) COMP-3."]),
            ("on a group", [X, "05 T@.", "10 V@ PIC X(1).", "10 W@ PIC X(2).", "05 U@ REDEFINES T@ PIC X(5)."]),
            ("twice", [X, "05 T@ PIC X(3).", "05 U@ REDEFINES T@ PIC X(5).", "05 V@ REDEFINES T@ PIC X(4)."]),
            ("with OCCURS", [X, "05 T@ PIC X(3).", "05 U@ REDEFINES T@ PIC X(2) OCCURS 3."]),
            ("shorter", [X, "05 T@ PIC X(3).", "05 U@ REDEFINES T@ PIC X(2)."]),
        )
        for z in (False, True)
    ]
    isolated += [
        Test(
            ["01 G@.", "05 E@ OCCURS 2.", "10 A@ PIC X(2).", "10 T@ PIC X(3).", "10 U@ REDEFINES T@ PIC X(5).", L],
            ["MOVE ALL '.' TO G@", "MOVE 'Z' TO A@(2)", "MOVE FUNCTION LENGTH(G@) TO L@", "DISPLAY '# ' L@ ' <' G@ '>'"],
            "longer REDEFINES in a table",
        ),
        Test(
            ["01 T@ PIC X(3).", "01 U@ REDEFINES T@ PIC X(5).", "01 S@ PIC X(2) VALUE 'ZZ'."],
            ["MOVE 'ABCDE' TO U@", "DISPLAY '# <' T@ '><' U@ '><' S@ '>'"],
            "longer REDEFINES at level 01",
        ),
    ]
    isolated += [
        Test([f"01 P@ PIC {p}."], ["MOVE 0 TO P@", "DISPLAY '# <' P@ '>'"], f"PIC {p}")
        for p in ("9P9", "P9P", "99PPV", "99PPV9", "PPV99", "P(17)9", "ZZPP", "S9(16)PPP")
    ]
    for t, c, v in (
        ("POINTER", ["05 P@ USAGE POINTER."], ""),
        ("INDEX", ["05 P@ USAGE INDEX."], ""),
        ("FILLER", ["05 FILLER PIC X(3)."], ""),
        ("FILLER, WITH FILLER", ["05 FILLER PIC X(3)."], " WITH FILLER"),
        ("POINTER, INDEX and FILLER", ["05 P@ USAGE POINTER.", "05 I@ USAGE INDEX.", "05 FILLER PIC X(3)."], ""),
        ("INDEX and POINTER in a subgroup", ["05 H@.", "10 P@ USAGE POINTER.", "10 I@ USAGE INDEX."], ""),
    ):
        isolated.append(
            Test(
                ["01 B@ PIC X(24).", "01 G@ REDEFINES B@.", "05 A@ PIC X(2).", *c, "05 N@ PIC S9(3) COMP-3.", "05 Z@ PIC X(2)."],
                ["MOVE ALL '7' TO B@", f"INITIALIZE G@{v}"] + storage_bytes("B@", 24),
                "INITIALIZE of a group with " + t,
            )
        )
    return safe, isolated


RECORD_PROGRAM = """IDENTIFICATION DIVISION.
PROGRAM-ID. {name}.
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
SELECT F1 ASSIGN TO {dd} FILE STATUS IS S1.
SELECT F2 ASSIGN TO {dd} FILE STATUS IS S2.
SELECT F3 ASSIGN TO {dd} FILE STATUS IS S3.
DATA DIVISION.
FILE SECTION.
FD F1{clause}.
01 R1 PIC X(20).
FD F2.
01 R2 PIC X(20).
FD F3.
01 R3 PIC X(30).
WORKING-STORAGE SECTION.
01 S1 PIC XX.
01 S2 PIC XX.
01 S3 PIC XX.
PROCEDURE DIVISION.
MAIN.
DISPLAY '*START {name}'.
OPEN OUTPUT F1.
DISPLAY '{t} OPEN ' S1.
MOVE ALL 'A' TO R1.
WRITE R1.
DISPLAY '{t} WRITE ' S1.
MOVE ALL 'B' TO R1.
WRITE R1.
CLOSE F1.
DISPLAY '{t} CLOSE ' S1.
OPEN INPUT F2.
DISPLAY '{t} READING 20 : ' S2.
IF S2 = '00'
MOVE SPACES TO R2
READ F2 AT END CONTINUE END-READ
READ F2 AT END CONTINUE END-READ
DISPLAY '{t} ' S2 ' <' R2 '>'
CLOSE F2
END-IF.
OPEN INPUT F3.
DISPLAY '{t} READING 30 : ' S3.
IF S3 = '00'
MOVE SPACES TO R3
READ F3 AT END CONTINUE END-READ
READ F3 AT END CONTINUE END-READ
DISPLAY '{t} ' S3 ' <' R3 '>'
CLOSE F3
END-IF.
DISPLAY '*END {name}'.
STOP RUN.
"""


def lengths(n0):
    """FD whose RECORD clause does not give the length of the 01. [(name, test, files)]; the DD sets no length."""
    out = []
    for k, c in enumerate(
        (
            "",
            " RECORD CONTAINS 20 CHARACTERS",
            " RECORD CONTAINS 30 CHARACTERS",
            " RECORD CONTAINS 10 TO 30 CHARACTERS",
            " RECORD CONTAINS 15 CHARACTERS",
            " BLOCK CONTAINS 0 RECORDS RECORD CONTAINS 30",
        ),
        1,
    ):
        name, t = f"KMSF{k:02d}", Test([], [], "FD" + (c or " without a RECORD clause") + ", 01 of 20 bytes", f"MES{n0 + k:04d}", "MES")
        dd = f"MESF{k}"
        c = "\n".join([""] + re.findall(r"(?:RECORD|BLOCK) CONTAINS(?: \w+)+?(?= RECORD CONTAINS|$)", c))
        t.source = RECORD_PROGRAM.format(name=name, t=t.ident, clause=c, dd=dd)
        out.append((name, t, [{"dd": dd, "length": 0, "key": (), "alternate": ()}]))
    return out


def invalid_numbers():
    """Numeric fields with non-numeric contents, the most frequent stop of our translations on real programs. The model stops:
    the answer of IBM is recorded. One program per test, because some of them abend. The order is frozen."""
    R, out = f"01 R@ {pic(9, 0)} {SEP}.", []
    ops = {
        "ADD": ["ADD F@ 1 GIVING R@", "DISPLAY '# ' R@"],
        "= 0": ["IF F@ = 0 DISPLAY '# V' ELSE DISPLAY '# F' END-IF"],
        "> 5": ["IF F@ > 5 DISPLAY '# V' ELSE DISPLAY '# F' END-IF"],
        "MOVE": ["MOVE F@ TO R@", "DISPLAY '# ' R@"],
        "MOVE to an edited format": ["MOVE F@ TO E@", "DISPLAY '# <' E@ '>'"],
        "NUMERIC": ["IF F@ NUMERIC DISPLAY '# V' ELSE DISPLAY '# F' END-IF"],
        "MOVE, same format": ["MOVE F@ TO H@"] + storage_bytes("K@", 3),
        "MOVE to COMP-3": ["MOVE F@ TO P@"] + storage_bytes("Q@", 2),
        "DISPLAY": ["DISPLAY '# <' F@ '>'"],
    }
    groups_of_fields = [
        (
            "9(3)",
            3,
            [
                ("spaces", "SPACES"),
                ("binary zeros", "LOW-VALUES"),
                ("leading space", "' 12'"),
                ("trailing space", "'12 '"),
                ("space in the middle", "'1 2'"),
                ("letters", "'ABC'"),
                ("point", "'1.5'"),
            ],
            ["ADD", "= 0", "> 5", "MOVE", "MOVE to an edited format", "MOVE, same format"],
        ),
        (
            "S9(3)",
            3,
            [("spaces", "SPACES"), ("leading space", "' 12'"), ("trailing space", "'12 '")],
            ["ADD", "= 0", "MOVE", "NUMERIC", "MOVE, same format", "MOVE to COMP-3"],
        ),
        (
            "S9(3) COMP-3",
            2,
            [("spaces", "X'4040'"), ("binary zeros", "X'0000'"), ("letters", "X'C1C2'"), ("wrong digit", "X'1A3C'")],
            ["ADD", "= 0", "MOVE", "NUMERIC", "MOVE to COMP-3", "DISPLAY"],
        ),
    ]
    for p, n, contents, chosen in groups_of_fields:
        for t, v in contents:
            for o in chosen:
                out.append(
                    Test(
                        [
                            f"01 G@ PIC X({n}) VALUE {v}.",
                            f"01 F@ REDEFINES G@ PIC {p}.",
                            R,
                            "01 E@ PIC ZZ9.",
                            "01 K@ PIC X(3).",
                            f"01 H@ REDEFINES K@ PIC {'S9(3)' if p[0] == 'S' else '9(3)'}.",
                            "01 Q@ PIC X(2).",
                            "01 P@ REDEFINES Q@ PIC S9(3) COMP-3.",
                        ],
                        ops[o],
                        f"PIC {p} containing: {t}; {o}",
                    )
                )
    return out


WITHOUT_DD = """IDENTIFICATION DIVISION.
PROGRAM-ID. {name}.
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
SELECT {opt}F1 ASSIGN TO {dd} {org}FILE STATUS IS S1.
DATA DIVISION.
FILE SECTION.
FD F1.
01 R1.
05 K1 PIC X(5).
05 FILLER PIC X(15).
WORKING-STORAGE SECTION.
01 S1 PIC XX.
PROCEDURE DIVISION.
MAIN.
DISPLAY '*START {name}'.
OPEN {mode} F1.
DISPLAY '{t} OPEN ' S1.
{follow}CLOSE F1.
DISPLAY '{t} CLOSE ' S1.
DISPLAY '*END {name}'.
STOP RUN.
"""
PRINT_FILE = """IDENTIFICATION DIVISION.
PROGRAM-ID. {name}.
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
SELECT F1 ASSIGN TO {dd} FILE STATUS IS S1.
SELECT F2 ASSIGN TO {dd} FILE STATUS IS S2.
DATA DIVISION.
FILE SECTION.
FD F1.
01 R1 PIC X(10).
FD F2.
01 R2 PIC X({n}).
WORKING-STORAGE SECTION.
01 S1 PIC XX.
01 S2 PIC XX.
01 I PIC 9(2).
01 G2 PIC X(12).
01 J PIC 9(2).
01 O PIC 9(3).
01 Q PIC 9(3).
01 H PIC X(24).
01 D PIC X(16) VALUE '0123456789ABCDEF'.
PROCEDURE DIVISION.
MAIN.
DISPLAY '*START {name}'.
OPEN OUTPUT F1.
{writes}
CLOSE F1.
DISPLAY '{t} CLOSE ' S1.
OPEN INPUT F2.
DISPLAY '{t} OPEN ' S2.
PERFORM VARYING I FROM 1 BY 1 UNTIL I > 12 OR S2 NOT = '00'
MOVE SPACES TO R2
READ F2 AT END CONTINUE END-READ
IF S2 = '00' OR '04'
MOVE R2 TO G2
MOVE SPACES TO H
PERFORM VARYING J FROM 1 BY 1 UNTIL J > {n}
COMPUTE O = FUNCTION ORD(G2(J:1)) - 1
DIVIDE O BY 16 GIVING Q REMAINDER O
MOVE D(Q + 1:1) TO H(J * 2 - 1:1)
MOVE D(O + 1:1) TO H(J * 2:1)
END-PERFORM
DISPLAY '{t} ' I ' ' H
END-IF
END-PERFORM.
CLOSE F2.
DISPLAY '*END {name}'.
STOP RUN.
"""


def names():
    """ASSIGN to a name that nothing defines, names that are not DD names, WRITE ADVANCING. [(name, test, files)]"""
    out = []

    def add_test(title, template, files=(), **k):
        i = len(out) + 1
        name = f"KASG{i:02d}"
        t = Test([], [], title, f"ASG{i:04d}", "ASG")
        t.source = template.format(name=name, t=t.ident, **k)
        out.append((name, t, list(files)))

    INDEXED = "\nORGANIZATION IS INDEXED ACCESS IS DYNAMIC\nRECORD KEY IS K1 "
    for opt in ("", "OPTIONAL "):
        for org, o in (("sequential", ""), ("indexed", INDEXED)):
            for mode in ("INPUT", "OUTPUT", "I-O", "EXTEND"):
                if o and mode == "EXTEND":
                    continue
                su = "MOVE 'AAAAA' TO R1.\nWRITE R1.\nDISPLAY '{t} WRITE ' S1.\n" if mode in ("OUTPUT", "EXTEND") else "READ F1.\nDISPLAY '{t} READ ' S1.\n"
                add_test(
                    f"{opt}{org} file without DD, OPEN {mode}",
                    WITHOUT_DD,
                    opt=opt,
                    dd=f"NONE{len(out) + 1}",
                    org=o,
                    mode=mode,
                    follow=su.replace("{t}", f"ASG{len(out) + 1:04d}"),
                )
    for dd in ("'data.txt'", "'DATA/RECORDS.DAT'", "DATA-FILE", "UT-S-NONE", "AS-NONE", "AVERYLONGFILENAMES", "'none'", "DISK", "PRINTER", "DDFIELD"):
        add_test(f"ASSIGN TO {dd}, OPEN OUTPUT", WITHOUT_DD, opt="", dd=dd, org="", mode="OUTPUT", follow="")
    A = {
        "0 LINES": ["AFTER ADVANCING 1 LINE", "AFTER ADVANCING 0 LINES", "AFTER ADVANCING 0 LINES", "AFTER ADVANCING 1 LINE"],
        "1, 2, 3 and 5 LINES": [f"AFTER ADVANCING {n} LINES" for n in (1, 2, 3, 5)],
        "PAGE": ["AFTER ADVANCING PAGE", "AFTER ADVANCING 1 LINE", "AFTER ADVANCING PAGE"],
        "BEFORE": ["BEFORE ADVANCING 1 LINE", "BEFORE ADVANCING 0 LINES", "BEFORE ADVANCING PAGE", "BEFORE ADVANCING 2 LINES"],
        "without ADVANCING": ["", ""],
        "with and without ADVANCING": ["AFTER ADVANCING 1 LINE", "", "AFTER ADVANCING 2 LINES"],
    }
    for t, L in A.items():
        for n in (10, 11):
            dd = f"PAPER{'AB'[n - 10]}{len(out) + 1:02d}"
            add_test(
                f"WRITE {t}, read back in {n}",
                PRINT_FILE,
                [{"dd": dd, "length": 0, "key": (), "alternate": ()}],
                dd=dd,
                n=n,
                writes="\n".join(f"MOVE 'PRINT {k}' TO R1.\nWRITE R1 {x}.".replace(" .", ".") for k, x in enumerate(L, 1)),
            )
    return out


#: Invalid data: the program may abend, so there is one program per test.
def risks():
    S = f"01 R@ {pic(9, 0)} {SEP}."
    out = [
        Test([f"01 G@ PIC X({n}) VALUE {v}.", f"01 F@ REDEFINES G@ {t}.", S], ["ADD F@ 1 GIVING R@", "DISPLAY '# ' R@"], title)
        for n, v, t, title in (
            (2, "X'4040'", "PIC S9(3) COMP-3", "COMP-3 filled with spaces"),
            (2, "X'0000'", "PIC S9(3) COMP-3", "COMP-3 filled with binary zeros"),
            (3, "SPACES", "PIC 9(3)", "DISPLAY filled with spaces"),
            (3, "LOW-VALUES", "PIC 9(3)", "DISPLAY filled with binary zeros"),
        )
    ]
    Z = ["01 Z@ PIC 9 VALUE 0.", S]
    out.append(Test(Z, ["MOVE 5 TO R@", "COMPUTE R@ = 7 / Z@", "DISPLAY '# ' R@"], "division by zero without ON SIZE ERROR"))
    out.append(
        Test(
            ["01 A@ PIC S9(18) COMP-3 VALUE 999999999999999999.", "01 R@ PIC S9(18) SIGN LEADING SEPARATE."],
            ["COMPUTE R@ = A@ * A@ / A@", "DISPLAY '# ' R@"],
            "intermediate result too large without ON SIZE ERROR",
        )
    )
    out.append(Test(["01 T@.", "05 X@ PIC X OCCURS 3 VALUE 'A'.", "01 I@ PIC 9 VALUE 5."], ["DISPLAY '# <' X@(I@) '>'"], "subscript outside the table"))
    out += [
        Test([f"01 F@ {t} VALUE 1."], ["DISPLAY '# ' F@"], title)
        for t, title in (
            ("PIC 9(18)", "PICTURE of 18 digits (accepted everywhere)"),
            ("PIC 9(19)", "PICTURE of 19 digits (rejection expected with COMPAT)"),
            ("PIC 9(32)", "PICTURE of 32 digits (rejection expected)"),
        )
    ]
    out.append(
        Test(
            ["01 G@ PIC X(2) VALUE X'7FFF'.", "01 F@ REDEFINES G@ PIC S9(3) COMP.", S],
            ["ADD F@ 1 GIVING R@", "DISPLAY '# ' R@", "DISPLAY '# <' F@ '>'"],
            "COMP larger than its PICTURE",
        )
    )
    out.append(
        Test(
            ["01 A@ PIC X(4) VALUE '1A 3'.", "01 F@ PIC 9(4).", "01 G@ REDEFINES F@ PIC X(4)."],
            ["MOVE A@ TO F@"] + storage_bytes("G@", 4),
            "non-numeric text to a number",
        )
    )
    out.append(
        Test(
            [f"01 A@ {pic(3, 2)} COMP-3 VALUE -0.04.", "01 E1@ PIC -9.9.", "01 E2@ PIC Z9.9CR."],
            ["MOVE A@ TO E1@", "MOVE A@ TO E2@", "DISPLAY '# <' E1@ '><' E2@ '>'"],
            "negative number edited as zeros",
        )
    )
    out.append(
        Test(
            [f"01 A@ {pic(3, 2)} COMP-3 VALUE -0.04.", "01 G@.", "05 F@ PIC S9(3) COMP-3.", "01 H@.", "05 K@ PIC S9(3)."],
            ["MOVE A@ TO F@", "MOVE A@ TO K@"] + storage_bytes("G@", 2) + storage_bytes("H@", 3),
            "sign of a negative number truncated to zero",
        )
    )
    out.append(
        Test(["01 G@.", "05 A@ PIC X(2).", "05 B@ PIC 9(2).", "05 C@ PIC S9(3) COMP-3.", "05 D@ PIC S9(4) COMP."], storage_bytes("G@", 8), "storage without VALUE")
    )
    without_stop = Test(["01 A@ PIC X VALUE 'F'."], ["DISPLAY '# <' A@ '>'"], "main program without STOP RUN (error IGZ0037S expected)")
    without_stop.no_stop = True
    out.append(without_stop)
    return out


FILES = """IDENTIFICATION DIVISION.
PROGRAM-ID. KFIC01.
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
SELECT FA ASSIGN TO FICA ORGANIZATION IS SEQUENTIAL FILE STATUS IS SA.
SELECT FB ASSIGN TO FICB ORGANIZATION IS SEQUENTIAL FILE STATUS IS SB.
DATA DIVISION.
FILE SECTION.
FD FA.
01 EA PIC X(20).
FD FB.
01 EB PIC X(20).
WORKING-STORAGE SECTION.
01 SA PIC XX.
01 SB PIC XX.
01 N PIC 9 VALUE 0.
PROCEDURE DIVISION.
MAIN.
DISPLAY '*START KFIC01'.
OPEN OUTPUT FA.
DISPLAY 'FIC0001 ' SA.
MOVE 'FIRST' TO EA.
WRITE EA.
DISPLAY 'FIC0001 ' SA.
MOVE 'SECOND' TO EA.
WRITE EA.
CLOSE FA.
DISPLAY 'FIC0001 ' SA.
OPEN INPUT FA.
DISPLAY 'FIC0002 ' SA.
PERFORM UNTIL SA NOT = '00'
READ FA NOT AT END ADD 1 TO N DISPLAY 'FIC0002 <' EA '>'
END-READ
END-PERFORM.
DISPLAY 'FIC0003 ' SA ' ' N.
CLOSE FA.
OPEN INPUT FB.
DISPLAY 'FIC0004 ' SB.
OPEN INPUT FB FA.
DISPLAY 'FIC0005 ' SB ' ' SA.
CLOSE FA.
READ FA END-READ.
DISPLAY 'FIC0006 ' SA.
DISPLAY '*END KFIC01'
STOP RUN.
"""


#: Programs written by hand: (name, tests, standard input)
def specials():
    probe = Test(
        [
            "01 A1@ PIC X VALUE '0'.",
            "01 G2@.",
            "05 F2@ PIC S9(4) COMP VALUE 1.",
            "01 G3@.",
            "05 F3@ PIC S9(4) COMP-5 VALUE 1.",
            "01 G4@.",
            "05 F4@ PIC 9(3) COMP-3 VALUE 1.",
        ],
        storage_bytes("A1@", 1)
        + storage_bytes("G2@", 2)
        + storage_bytes("G3@", 2)
        + storage_bytes("G4@", 2)
        + ["IF 'a' < A1@ DISPLAY '# SEQ E' ELSE DISPLAY '# SEQ A' END-IF"],
        "data representation",
    )
    probe.ident, probe.rule = "SON0001", "SON"
    signed = Test(["01 A@ PIC S9 COMP-3 VALUE 1."], ["DISPLAY '# <' A@ '>'"], "display of a positive COMP-3", ident="SON0002", rule="SON")
    accepts = [
        Test(["01 A@ PIC X(5)."], ["ACCEPT A@", "DISPLAY '# <' A@ '>'"], "ACCEPT shorter than the line"),
        Test(["01 A@ PIC X(12)."], ["ACCEPT A@", "DISPLAY '# <' A@ '>'"], "ACCEPT longer than the line"),
        Test(["01 A@ PIC 9(3)."], ["ACCEPT A@", "DISPLAY '# <' A@ '>'"], "numeric ACCEPT, zeros typed"),
        Test(["01 A@ PIC 9(3)V99.", f"01 R@ {pic(6, 2)} {SEP}."], ["ACCEPT A@", "MOVE A@ TO R@", "DISPLAY '# ' R@"], "ACCEPT with implied decimals"),
        Test(["01 A@.", "05 B@ PIC X(2).", "05 C@ PIC 9(2)."], ["ACCEPT A@", "DISPLAY '# <' B@ '><' C@ '>'"], "ACCEPT of a group"),
    ]
    for k, t in enumerate(accepts, 1):
        t.ident, t.rule = f"ACC{k:04d}", "ACC"
    file_tests = [
        Test([], [], t, ident=f"FIC{k:04d}", rule="FIC", source=FILES)
        for k, t in enumerate(
            ("writing", "reading back", "end of file", "missing file", "OPEN of two files, one missing", "reading a closed file"), 1
        )
    ]
    val = [
        Test(
            ["01 A@ PIC S9(9)V99 COMP-3 VALUE 12024546.51.", "01 B@ PIC S9(9)V99 COMP-3 VALUE 11674330.16.", f"01 R@ PIC S9(3)V999 {SEP}."],
            ["COMPUTE R@ ROUNDED = ( ( A@ / B@ ) - 1.0 ) * 100", "DISPLAY '# ' R@"],
            "published z/OS value: 2.990",
        ),
        Test(
            [f"01 R@ {pic(9, 2)} {SEP}."],
            ["COMPUTE R@ = ( ( 399 / 100 ) - ( 211 / 100 ) ) * 100", "DISPLAY '# ' R@"],
            "published Enterprise COBOL 4.2 value: 100",
        ),
    ]
    for k, t in enumerate(val, 1):
        t.ident, t.rule = f"VAL{k:04d}", "VAL"
    return [("KVAL01", val, ""), ("KFIC01", file_tests, ""), ("KSON01", [probe, signed], ""), ("KACC01", accepts, "ABCDEFGH\nXYZ\n040\n12345\nQR42\n")]


def draw(rule):
    r = random.Random("kit-ibm-1-" + rule.code)
    seen, out = set(), []
    while len(out) < (rule.draws or rule.count):
        t = rule.make(r)
        key = (tuple(t.data), tuple(t.code))
        if key in seen:
            continue
        seen.add(key)
        t.rule, t.needs = rule.code, tuple(sorted({*t.needs, *rule.needs}))
        out.append(t)
    return out
