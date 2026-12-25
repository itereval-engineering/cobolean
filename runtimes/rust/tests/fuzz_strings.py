"""Random calls on groups and tables, STRING, UNSTRING, INSPECT, ACCEPT and DISPLAY, for fuzz.py."""

from fuzz_reference import rt
from fuzz_shapes import Shape, chars, f, integer_field, n, near, num_kind, picture, t


def mixed(sh, depth, dims, left):
    """Random fields of a group."""
    r, out = sh.r, []
    for _ in range(r.randint(1, 4)):
        occ = r.choice([0, 0, 0, 2, 3]) if len(dims) < 3 else 0
        x = r.random()
        v = None
        if x < 0.2 and left:
            i, it = sh.group(depth, lambda d, m: mixed(sh, d, m, left - 1), occ, dims)
        elif x < 0.6:
            k = num_kind(r, sh.ibm)
            if r.random() < 0.3:
                v = n(r.randrange(1, 10 ** min(k.digits, 2)), k.scale)
            i, it = sh.leaf(k, depth, dims, occ, value=v, filler=r.random() < 0.1)
        elif x < 0.9:
            z = r.randint(1, 9)
            if r.random() < 0.5:
                v = t(chars(r, r.randint(1, 10))) if r.random() < 0.7 else f(r.choice([b"0", b"AB", b"*"]))
            i, it = sh.leaf(rt.Text(z, r.random() < 0.15), depth, dims, occ, value=v, filler=r.random() < 0.1)
        else:
            i, it = sh.leaf(rt.Edited(picture(r), False, False), depth, dims, occ)
        out.append(it)
        if r.random() < 0.15 and not occ and sh.names[i][0] != "_" and sh.kinds[i] is not None:
            z = sh.kinds[i].size
            out.append(sh.leaf(rt.Text(r.randint(1, z)), depth, dims, 0, redefines=i)[1])
    return out


def pattern(r):
    """What STRING, UNSTRING and INSPECT look for."""
    return t(r.choice([b"A", b"B", b" ", b"AB", b"a", b"0", b",", b"  ", b"AA", b"1"]))


def limit(r):
    """A BEFORE or AFTER phrase, or none."""
    return pattern(r) if r.random() < 0.3 else None


def source(r):
    """A text where the patterns are frequent."""
    return t(chars(r, r.randint(1, 25), b"AAB ,ab0"))


def pointer(sh, ints):
    """A POINTER or TALLYING phrase, or none."""
    return sh.loc(sh.r.choice(ints)) if sh.r.random() < 0.4 else None


def replacing(r):
    """The clauses of INSPECT REPLACING."""
    a = []
    for _ in range(r.randint(1, 3)):
        m = r.choice([b"all", b"all", b"leading", b"first", b"trailing", b"characters"])
        p = None if m == b"characters" else pattern(r)
        by = f(r.choice([b" ", b"0", b"xy"])) if r.random() < 0.3 else t(chars(r, 1 if p is None else len(p[1])))
        a += [t(m), p, by, limit(r), limit(r)]
    return a


def gen_strings(r):
    """Groups, tables, REDEFINES, LINKAGE; STRING, UNSTRING, INSPECT, ACCEPT, DISPLAY."""
    sh = Shape(r, ibm=r.random() < 0.3, comma=r.random() < 0.15)
    for _ in range(3):
        sh.top(sh.group(0, lambda d, m: mixed(sh, d, m, 2), r.choice([0, 0, 0, 3])))
    ints = [integer_field(sh) for _ in range(3)]
    texts = [sh.top(sh.leaf(rt.Text(r.randint(1, 30)), value=t(chars(r, 20)))) for _ in range(3)]
    if r.random() < 0.3:
        sh.top(sh.leaf(rt.Text(max(1, sh.kinds[texts[0]].size - 1)), redefines=texts[0]))
    sh.link = True
    links = [sh.top(sh.group(0, lambda d, m: mixed(sh, d, m, 1))), sh.top(sh.leaf(rt.Text(r.randint(1, 6)))), sh.top(sh.leaf(num_kind(r, sh.ibm)))]
    first_link = links[0]
    every = [i for i in range(len(sh.names))]
    mine = [i for i in every if i < first_link]
    dest = [i for i in every if not isinstance(sh.kinds[i], rt.Edited)]
    out = []
    if r.random() < 0.9:
        for x in links:
            out.append(("bind", ("r", x), sh.loc(r.choice([i for i in mine if sh.kinds[i] is None or isinstance(sh.kinds[i], rt.Text)]))))
    for _ in range(40):
        x = r.random()
        i = r.choice(every)
        area = r.choice(texts)
        size = sh.kinds[area].size
        a = r.randint(1, size)
        z = r.randint(1, size - a + 1) if r.random() < 0.95 else size + 1
        if x < 0.2:
            k = sh.kinds[i]
            if isinstance(k, (rt.Num, rt.Edited)):
                out.append(("set", sh.loc(i, 0.02), near(r, k)))
            elif k is not None:
                out.append(("set", sh.loc(i, 0.02), t(chars(r)) if r.random() < 0.8 else f(r.choice([b" ", b"0", b"ab"]))))
            else:
                out.append(("raw", sh.loc(i, 0.02), t(chars(r))))
        elif x < 0.3:
            out.append((r.choice(["text", "text", "get", "show", "digits", "zoned"]), sh.loc(i, 0.05)))
        elif x < 0.34:
            out.append(("initialize", sh.loc(i)))
        elif x < 0.345:
            out.append(("unbind", ("r", r.choice(links))))
        elif x < 0.36:
            out.append(("reset", *[("r", i) for i in r.sample([texts[1], ints[0]], 1)]))
        elif x < 0.42:
            out.append((r.choice(["display", "display_no_advancing", "display_error"]), *[t(chars(r)) for _ in range(r.randint(0, 3))]))
        elif x < 0.47:
            out.append((r.choice(["accept", "accept", "accept_raw", "accept_omitted"]), sh.loc(r.choice(dest if r.random() < 0.2 else texts))))
            if out[-1][0] == "accept_omitted":
                out[-1] = out[-1][:1]
        elif x < 0.6:
            parts = []
            for _ in range(r.randint(1, 4)):
                parts += [source(r), None if r.random() < 0.5 else pattern(r)]
            out.append(
                ("string_into", sh.loc(r.choice(texts)), pointer(sh, ints), *parts)
                if r.random() < 0.7
                else ("string_into_part", sh.loc(area), n(a), n(z), pointer(sh, ints), *parts)
            )
        elif x < 0.78:
            nd = r.choice([0, 1, 1, 2, 3])
            rest = []
            for _ in range(nd):
                rest += [n(r.randint(0, 1)), pattern(r)]
            for _ in range(r.randint(1, 4)):
                rest += [
                    sh.loc(r.choice(texts if sh.ibm or r.random() < 0.8 else dest)),
                    sh.loc(r.choice(texts + ints)) if r.random() < 0.3 and not sh.ibm else None,
                    sh.loc(r.choice(ints)) if r.random() < 0.4 else None,
                ]
            out.append(("unstring", source(r), pointer(sh, ints), pointer(sh, ints), n(nd), *rest))
        elif x < 0.86:
            rest = []
            for _ in range(r.randint(1, 3)):
                m = r.choice([b"all", b"all", b"leading", b"first", b"trailing", b"characters"])
                rest += [sh.loc(r.choice(ints)), t(m), None if m == b"characters" else pattern(r), limit(r), limit(r)]
            out.append(("inspect_tally", sh.loc(area) if r.random() < 0.7 else source(r), *rest))
        elif x < 0.93:
            out.append(
                ("inspect_replace", sh.loc(area), *replacing(r)) if r.random() < 0.7 else ("inspect_replace_part", sh.loc(area), n(a), n(z), *replacing(r))
            )
        else:
            frm = chars(r, r.randint(1, 5))
            to = f(b" ") if r.random() < 0.2 else t(chars(r, len(frm)))
            out.append(
                ("inspect_convert", sh.loc(area), t(frm), to, limit(r), limit(r))
                if r.random() < 0.7
                else ("inspect_convert_part", sh.loc(area), n(a), n(z), t(frm), to, limit(r), limit(r))
            )
    return sh, out
