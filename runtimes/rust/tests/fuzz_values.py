"""Random calls on numbers, edited fields and texts, for fuzz.py."""

from fuzz_reference import rt
from fuzz_shapes import Shape, chars, coefficient, f, n, near, num_kind, number, picture, t


def digits(r, k):
    """`k` digits."""
    return "".join(r.choice("0123456789") for _ in range(k))


def numeric_text(r):
    """A number as people write it, often wrong."""
    x = r.random()
    if x < 0.7:
        a, b = digits(r, r.choice([0, 1, 2, 3, 5, 9, 20])), digits(r, r.choice([0, 0, 1, 2, 4, 19]))
        if len(a) > 3 and r.random() < 0.4:
            a = a[:-3] + "," + a[-3:]
        s = (
            " " * r.choice([0, 0, 1, 2])
            + r.choice(["", "", "", "+", "-", "$", "-$"])
            + " " * r.choice([0, 0, 0, 1])
            + a
            + r.choice(["", ".", "."])
            + b
            + " " * r.choice([0, 0, 1])
            + r.choice(["", "", "", "", "+", "-", "CR", "DB", "cr", "Db", "C", "D"])
            + " " * r.choice([0, 0, 2])
        )
    else:
        s = "".join(r.choice("0123456789 +-.,$CRDBV\t/*") for _ in range(r.randint(0, 9)))
    if r.random() < 0.05:
        s = digits(r, r.choice([37, 38, 39, 40]))
    if r.random() < 0.1:
        s = s.replace(".", ";").replace(",", ".").replace(";", ",")
    return t(s)


def gen_numbers(r):
    sh = Shape(r, ibm=r.random() < 0.4, comma=r.random() < 0.2)
    for _ in range(r.randint(3, 8)):
        k = num_kind(r, sh.ibm)
        v = near(r, k) if r.random() < 0.2 and not k.usage.endswith("5") else None
        if v and (abs(v[1]) >= 10**38 or rt._tdiv(v[1], 10 ** max(0, v[2] - k.scale)) % 10**k.digits == 0):
            v = None
        sh.top(sh.leaf(k, value=v))
    nums = sh.of(rt.Num)
    out = []
    for _ in range(60):
        i = r.choice(nums)
        k = sh.kinds[i]
        x = r.random()
        if x < 0.45:
            out.append((r.choice(["set", "set", "rounded", "checked", "checked_rounded"]), sh.loc(i), near(r, k) if r.random() < 0.8 else number(r)))
            out.append((r.choice(["get", "show", "zoned", "digits", "text"]), sh.loc(i)))
        elif x < 0.6:
            b = bytes(r.choice(b"0123456789 {}AIJRpqxy+-\x00\x0c\x1c\x1d\x1f\x12\x99\xff") for _ in range(k.size)) if r.random() < 0.7 else chars(r, k.size)
            if r.random() < 0.4:
                b = bytes(r.choice(b"0123456789  ") for _ in range(k.size))
            out.append(("raw", sh.loc(i), t(b)))
            out += [(m, sh.loc(i)) for m in ("get", "show", "zoned", "digits", "is_numeric_field")]
        elif x < 0.7:
            steps, size, k = "", 0, 0
            for _ in range(r.randint(2, 9)):  # chained operations: what a quotient keeps matters to the next one
                if size < 2 or k < 8 and r.random() < 0.4:
                    steps, size, k = steps + str(k), size + 1, k + 1
                else:
                    c = r.choice("////+-*<=nib")
                    steps, size = steps + c, size - (c not in "nib")
            while size > 1:
                steps, size = steps + r.choice("///+-*="), size - 1
            out.append(
                (
                    "formula",
                    t(steps),
                    *[n(r.choice([1, 2, 3, 7, 8, 56, 100, 1000, -4]), r.choice([0, 0, 0, 1])) if r.random() < 0.6 else number(r) for _ in range(k)],
                )
            )
        elif x < 0.8:
            op = r.choice(["add", "sub", "mul", "div", "div", "div", "less", "equal", "power", "fmax", "fmin", "remainder", "quotient", "fmod", "frem"])
            a, b = number(r), number(r)
            if op == "power":
                b = n(r.choice([0, 1, 2, 3, 5, 12, -1, 200, 3000, 10000]) * (c := r.choice([1, 1, 10])), len(str(c)) - 1)
            if op in ("fmod", "frem") and r.random() < 0.9:
                a, b = n(a[1]), n(b[1])
            extra = [n(r.randint(0, 6))] if op in ("remainder", "quotient") else []
            if op in ("fmax", "fmin"):
                extra = [number(r) for _ in range(r.randint(0, 3))]
            out.append((op, a, b, *extra))
        else:
            if r.random() < 0.3:
                if r.random() < 0.3:
                    out.append(("within", number(r), n(r.randrange(20))))
                    continue
                op = r.choice(["as_picture", "as_picture_rounded", "round_to"])
                out.append(
                    (op, number(r), n(r.randint(0, 40)), n(r.randint(0, 9)))
                    if op != "round_to"
                    else (op, number(r), n(r.randint(0, 7)), t(r.choice([b"even", b"near-zero", b"away", b"up", b"down"])))
                )
                continue
            op = r.choice(
                ["floor", "intpart", "fabs", "neg", "sqrt", "drawn", "cut", "test_date", "integer_of_date", "integer_of_day", "date_of_integer", "draw"]
            )
            date = n(
                r.choice(
                    [
                        r.randrange(16000000, 20300000),
                        r.randint(1601, 2100) * 10000 + r.randint(0, 13) * 100 + r.randint(0, 32),
                        99991231,
                        16010101,
                        -20200101,
                        20000229,
                        19000229,
                    ]
                )
            )
            a = {
                "drawn": n(r.randrange(2**31 - 1)),
                "test_date": date,
                "integer_of_date": date,
                "integer_of_day": n(r.randint(1600, 2101) * 1000 + r.choice([0, 1, 60, 365, 366, 367, r.randint(1, 366)])),
                "date_of_integer": n(r.choice([0, -5, 1, 365, 366, 3067671, 3067672, r.randrange(3067671), r.randrange(200000)])),
            }.get(op, number(r))
            if op == "cut":
                out.append((op, a, n(r.randint(1, 30)), n(r.randint(0, 12))))
            elif op == "draw":
                big = [j for j in nums if sh.kinds[j].scale == 0]
                if big:
                    out.append((op, sh.loc(r.choice(big)), r.choice([None, None, n(0), n(r.randrange(2**31)), n(-5), n(12345, 2)])))
            else:
                out.append((op, a))
    return sh, out


def gen_edited(r):
    sh = Shape(r, ibm=r.random() < 0.5, comma=r.random() < 0.25)
    for _ in range(8):
        p = picture(r)
        p = p.translate({44: 46, 46: 44}) if sh.comma else p
        sh.top(sh.leaf(rt.Edited(p, r.random() < 0.15, sh.comma)))
    out = []
    for i in sh.of(rt.Edited):
        for _ in range(12):
            d = r.randint(1, 10)
            v = r.choice([0, r.randrange(10**d), r.randrange(10**d), 10**d])
            out.append(
                (
                    r.choice(["set", "set", "rounded", "checked", "checked_rounded"]),
                    sh.loc(i),
                    n(-v if r.random() < 0.4 else v, r.choice([0, 0, 1, 2, 2, 3, 4, 6])),
                )
            )
            out.append(("text", sh.loc(i)))
    return sh, out


def any_text(r):
    """A text argument."""
    return t(chars(r))


def figurative(r):
    """A figurative constant: a pattern that repeats itself."""
    return f(r.choice([b" ", b"0", b"\xff", b"\0", b'"', b"AB", b"abc"]))


#: Repeated names are drawn more often
TEXT_CALLS = """
    compare compare compare_ebcdic part overlay upper lower reverse trim trim_left trim_right concatenate length ord_ ord_ebcdic char
    char_ebcdic is_alpha is_upper is_lower is_numeric numval numval numval_c numval_c numval_c_error test_numval text_to_num
    text_to_num unedit is_class edit_text
""".split()


def gen_texts(r):
    sh = Shape(r, ibm=r.random() < 0.4, comma=r.random() < 0.2)
    out = []
    for _ in range(80):
        op = r.choice(TEXT_CALLS)
        if op.startswith("compare"):
            x, y = any_text(r), any_text(r)
            if r.random() < 0.4:
                y = t(x[1] + r.choice([b"", b" ", b"  ", b"\x1f", b"!", b"\0"]))
            out.append((op, *r.choice([(x, y), (y, x), (x, figurative(r)), (figurative(r), x)])))
        elif op in ("part", "overlay"):
            s = any_text(r)
            z = len(s[1])
            args = [s, n(r.randint(0, z + 1)), n(r.randint(0, z + 1))]
            args[1] = n(args[1][1], r.choice([0] * 20 + [1]))
            out.append((op, *args, *([any_text(r) if r.random() < 0.7 else figurative(r)] if op == "overlay" else [])))
        elif op == "concatenate":
            out.append((op, *[any_text(r) for _ in range(r.randint(0, 4))]))
        elif op == "is_class":
            out.append((op, any_text(r), t(r.choice([b"AB ab01,. ", b"0123456789", b" ", b"ABCDEFGHIJKLMNOPQRSTUVWXYZ "]))))
        elif op == "edit_text":
            out.append((op, any_text(r) if r.random() < 0.8 else figurative(r), t(bytes(r.choice(b"XXXA9B0/") for _ in range(r.randint(1, 12))))))
        elif op in ("char", "char_ebcdic"):
            out.append((op, n(r.choice([0, 1, 256, 257, -1, r.randint(1, 256)]))))
        elif op == "text_to_num":
            s = (
                numeric_text(r)
                if r.random() < 0.6
                else t("".join(r.choice("0123456789") for _ in range(r.randint(0, 25))))
                if r.random() < 0.7
                else any_text(r)
            )
            k = r.randint(0, 9)
            if r.random() < 0.4:  # to a binary or packed field
                s = t(s[1] + r.choice([b"", b"a", b" ", b".", b".5.", b"12x"])) if r.random() < 0.5 else s
                s = t(s[1].ljust(r.choice([0, 20, 40]), r.choice([b"0", b" "])) + r.choice([b"", b"", b"b", b"7"]))
            out.append((op, s, n(38 - k if r.random() < 0.5 else r.randint(0, 20)), n(k)))
        elif op == "unedit":
            out.append((op, t(rt._edit(picture(r), False, coefficient(r) % 10**9 * r.choice([1, -1]), 2)) if r.random() < 0.7 else numeric_text(r)))
        elif "numval" in op or op == "is_numeric":
            out.append((op, numeric_text(r)))
        else:
            out.append((op, any_text(r) if r.random() < 0.93 else figurative(r)))
    return sh, out
