"""Random programs on texts: STRING, UNSTRING, INSPECT and functions."""

from programs_base import Prog, chars, q, x

PATTERNS = [b"A", b"B", b" ", b"AB", b"a", b"0", b",", b"  ", b"AA", b"1"]


def strings(r):
    p = Prog(r)
    plain = r.random() < 0.4  # the others often stop: counters too small, or in the formats where GnuCOBOL does otherwise
    ints = [
        (f"N{i}", p.int(f"n{i}", r.choice([1, 1, 2, 3, 5, 8, 9]), *() if plain else (r.choice([1, 1, 2, 3, 4]), r.choice(["disp", "comp", "comp3", "comp5"]))))
        for i in range(3)
    ]
    sizes = [r.randint(2, 25) for _ in range(3)]
    texts = [(f"T{i}", p.text(f"t{i}", z, chars(r, z)), z) for i, z in enumerate(sizes)]
    source = p.text("s", 25)
    figures = [("SPACE", b" "), ("ZERO", b"0")]

    def bounds():
        c, a = "", []
        for w in ("BEFORE", "AFTER"):
            b = r.choice(PATTERNS) if r.random() < 0.25 else None
            c += f" {w} INITIAL {q(b)}" if b else ""
            a.append(x(b) if b else "-")
        return c, a

    for _ in range(60):
        t, at, z = r.choice(texts)
        n, count = r.choice(ints)
        k = r.random()
        if k < 0.12:
            b = chars(r, r.randint(1, 25))
            p.do(f"MOVE {q(b)} TO {t}", "set", at, x(b), show=[(t, at)])
        elif k < 0.17:
            if not plain and r.random() < 0.6:
                b = numeral(r) + r.choice([b"", b"", b"", b"a", b".", b" "])
                p.do(f"MOVE {q(b)} TO S MOVE S TO {n}", "set", source, x(b))
                p.do("CONTINUE", "unstring", x(b.ljust(25)), "-", "-", "n:1:0", "n:0:0", "t:00", count, "-", "-", show=[(n, count)])  # one piece
                continue
            v = r.randint(0, 27)
            p.do(f"MOVE {v} TO {n}", "set", count, f"n:{v}:0", show=[(n, count)])
        elif k < 0.37:
            parts, c = [], ""
            for _ in range(r.randint(1, 4)):
                b, d = chars(r, r.randint(1, 12)), r.choice(PATTERNS) if r.random() < 0.5 else None
                parts += [x(b), x(d) if d else "-"]
                c += f" {q(b)} DELIMITED BY {q(d) if d else 'SIZE'}"
            ptr = r.random() < 0.5
            p.do(
                f"STRING{c} INTO {t}{f' WITH POINTER {n}' if ptr else ''}",
                "string_into",
                at,
                count if ptr else "-",
                *parts,
                flag="END-STRING",
                show=[(t, at), (n, count)],
            )
        elif k < 0.6:
            b = chars(r, 25)
            p.do(f"MOVE {q(b)} TO S", "set", source, x(b))
            d = [(r.randint(0, 1), r.choice(PATTERNS)) for _ in range(r.choice([0, 1, 1, 2, 3]))]
            c = "UNSTRING S" + (" DELIMITED BY " + " OR ".join(("ALL " if a else "") + q(b) for a, b in d) if d else "") + " INTO"
            rest = [w for a, b in d for w in (f"n:{a}:0", x(b))]
            for _ in range(r.randint(1, 4)):
                u, v, w = r.choice(texts + [(*i, 4) for i in ints] * (r.random() < 0.15)), r.choice(texts), r.choice(ints)
                dl, cn = r.random() < 0.3 and d, r.random() < 0.4 and d
                c += f" {u[0]}" + (f" DELIMITER IN {v[0]}" if dl else "") + (f" COUNT IN {w[0]}" if cn else "")
                rest += [u[1], v[1] if dl else "-", w[1] if cn else "-"]
            ptr, tally = r.choice([None, *ints]), r.choice([None, *ints])
            c += (f" WITH POINTER {ptr[0]}" if ptr else "") + (f" TALLYING IN {tally[0]}" if tally else "")
            p.do(
                c,
                "unstring",
                x(b),
                ptr[1] if ptr else "-",
                tally[1] if tally else "-",
                f"n:{len(d)}:0",
                *rest,
                flag="END-UNSTRING",
                show=[*[(a, b) for a, b, _ in texts], *ints],
            )
        elif k < 0.7:
            c, rest = f"INSPECT {t} TALLYING", []
            for _ in range(r.randint(1, 3)):
                m = r.choice(["ALL", "ALL", "LEADING", "TRAILING", "CHARACTERS"])
                b, (bc, ba), i = r.choice(PATTERNS), bounds(), r.choice(ints)
                c += f" {i[0]} FOR {m}" + (f" {q(b)}" if m != "CHARACTERS" else "") + bc
                rest += [i[1], x(m.lower()), x(b) if m != "CHARACTERS" else "-", *ba]
            p.do(c, "inspect_tally", at, *rest, show=ints)
        elif k < 0.8:
            c, rest = f"INSPECT {t} REPLACING", []
            for _ in range(r.randint(1, 3)):
                m = r.choice(["ALL", "ALL", "LEADING", "FIRST", "TRAILING", "CHARACTERS"])
                b, (bc, ba) = r.choice(PATTERNS), bounds()
                if r.random() < 0.2:
                    w, v = r.choice(figures)
                    arg = "f:" + v.hex()
                else:
                    v = chars(r, len(b) if m != "CHARACTERS" else 1)
                    w, arg = q(v), x(v)
                c += f" {m}" + (f" {q(b)}" if m != "CHARACTERS" else "") + f" BY {w}" + bc
                rest += [x(m.lower()), x(b) if m != "CHARACTERS" else "-", arg, *ba]
            p.do(c, "inspect_replace", at, *rest, show=[(t, at)])
        elif k < 0.86:
            a = chars(r, r.randint(1, 5))
            b, (bc, ba) = chars(r, len(a)), bounds()
            p.do(f"INSPECT {t} CONVERTING {q(a)} TO {q(b)}{bc}", "inspect_convert", at, x(a), x(b), *ba, show=[(t, at)])
        else:
            function(p, r)
    return p


def numeral(r):
    """A number as people write it, sometimes wrong."""
    s = (
        " " * r.randint(0, 2)
        + r.choice(["", "", "-", "+"])
        + " " * r.randint(0, 1)
        + r.choice(["", "", "", "$"])
        + str(r.randint(0, 10 ** r.randint(1, 5)))
        + r.choice(["", ".", ".5", ".25", ",123", "-49", ".."])
        + " " * r.randint(0, 1)
        + r.choice(["", "", "", "CR", "DB", "cr", "Db", "-", "+", "C", "$"])
        + " " * r.randint(0, 2)
    )
    return s.encode() or b"0"


def function(p, r):
    """A function whose result is a text or an integer, shown between brackets."""
    b = chars(r, r.randint(1, 12))
    k = r.randrange(11)
    if k < 6:
        c, f = [
            ("UPPER-CASE({})", "upper"),
            ("LOWER-CASE({})", "lower"),
            ("REVERSE({})", "reverse"),
            ("TRIM({})", "trim"),
            ("TRIM({} LEADING)", "trim_left"),
            ("TRIM({} TRAILING)", "trim_right"),
        ][k]
        w, a = q(b), x(b)
        if r.random() < 0.1:
            w, a = r.choice([("SPACE", "f:20"), ("QUOTE", "f:22"), ("ZERO", "f:30")])
        c = "FUNCTION " + c.format(w)
        p.calls.append(f"do {f} {a}")
    elif k in (6, 9, 10):
        t = b if r.random() < 0.2 else numeral(r)
        f, g = r.choice([("NUMVAL", "numval"), ("NUMVAL-C", "numval_c"), ("TEST-NUMVAL", "test_numval"), ("TEST-NUMVAL-C", "numval_c_error")])
        p.data.append(f"01 V{p.n} PIC S9(9)V9(6) SIGN LEADING SEPARATE.")
        c = f"COMPUTE V{p.n} = FUNCTION {f}({q(t)})"
        p.code.append(c)
        p.calls.append(f"do {g} {x(t)}")
        p.see(f"V{p.n}", c, "zero" if f == "TEST-NUMVAL-C" else "number")
        p.n += 1
        return
    else:
        a = b[: r.randint(1, len(b))] + chars(r, r.randint(0, 3), b"  AB")
        o = r.choice("<=>")
        c = f"IF {q(a)} {o} {q(b)} MOVE '1' TO FLAG ELSE MOVE '0' TO FLAG END-IF"
        p.code.append(c)
        p.calls.append(f"do compare {x(a)} {x(b)}")
        p.see("FLAG", c, o)
        return
    p.see(c, c)
