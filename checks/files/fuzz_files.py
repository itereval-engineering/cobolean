"""Random sequences of file and sort statements, for files_driver.py, FilesDriver.java and FilesLean.lean.

python3 fuzz_files.py seed cases ibm(0/1) > script"""

import random
import sys

R = random.Random(int(sys.argv[1]))
N, IBM = int(sys.argv[2]), int(sys.argv[3])
GNU = len(sys.argv) > 4  # only what a COBOL program can say, with a FILE STATUS everywhere
STATUS = 1.1 if GNU else R.choice([0.8, 1, 1])


def hexa(b):
    return b.hex() or "."


FORMATS = "TTTDSBP"
TEXT = b"ABab019 .-\xe9\x00\xff[~"


def value(k, n, wild=False):
    """Bytes of a field: valid digits, few different values so that keys collide."""
    if k == "T":
        r = R.random()
        if r < 0.1:
            return b" " * n
        if r < 0.2:
            return bytes(R.choice(TEXT) for _ in range(n))
        return (bytes(R.choice(b"ABa1") for _ in range(min(n, 2))) + b"  " * n)[:n]
    v = R.choice([0, 1, 2, 12, 95, R.randrange(10**n)]) % 10**n
    neg = R.random() < 0.3 and v and k != "D"
    if wild and R.random() < 0.5:
        return bytes(R.choice(b"0 1A\x00\xff") for _ in range(size(k, n)))
    if k == "B":
        return (-v if neg else v).to_bytes(size(k, n), "big", signed=True)
    if k == "P":
        return bytes.fromhex("0" * (1 - n % 2) + str(v).rjust(n, "0") + "CD"[bool(neg)])
    b = bytearray(str(v).rjust(n, "0").encode())
    if neg:
        b[-1] += 0x40
        if IBM:
            b[-1] = b"}JKLMNOPQR"[b[-1] - 0x70]
    elif IBM and k == "S":
        b[-1] = b"{ABCDEFGHI"[b[-1] - 48]
    return bytes(b)


def size(k, n):
    if k == "P":
        return n // 2 + 1
    if k == "B":
        return (2 if n <= 4 else 4) if IBM else 1 if n <= 2 else 2 if n <= 4 else 4
    return n


def cp037(b):
    return b.decode("latin-1").encode("cp037") if IBM else b


class F:
    pass


def make(i, kind, d):
    f = F()
    f.i, f.name, f.rec, f.kind = i, f"f{i}", f"r{i}", kind
    fmt = "TTTDS" if IBM else FORMATS
    f.fields = [(k := R.choice(fmt), R.randint(1, 4)) for _ in range(R.randint(2, 5))]
    if kind == "sd":
        f.fields = list(SHAPE)
    if R.random() < 0.5:
        f.fields[0] = ("T", R.choice([1, 2, 3, 5]))
    f.size = sum(size(*x) for x in f.fields)
    f.org = "sequential" if kind == "sd" else kind
    f.access, f.key, f.alts, f.varying, f.dep = "sequential", "-", [], 0, 0
    f.status = int(R.random() < STATUS)
    f.optional, f.declared = int(R.random() < 0.4), int(R.random() < 0.1)
    f.to = int(R.random() < 0.15)
    f.path = f"{d}/" + R.choice([f"p{i}", f"p{i}", f"p{i}", "p0", f"./sub//p{i}", "nodir/x"])
    if kind == "sd":
        f.path, f.to, f.declared, f.optional = "SORTWK", 0, 0, 0
    if kind == "indexed":
        f.access = R.choice(["sequential", "random", "dynamic", "dynamic"])
        ks = list(range(len(f.fields)))
        R.shuffle(ks)
        f.key = f"r{i}_{ks[0]}"
        f.keys = [ks[0]]
        f.off, f.keysize = sum(size(*x) for x in f.fields[: ks[0]]), size(*f.fields[ks[0]])
        for k in ks[1 : 1 + R.choice([0, 0, 1, 2, 3])]:
            f.keys.append(k)
            f.alts.append(f"r{i}_{k}:{int(R.random() < 0.7)}")
    elif kind == "sequential" and R.random() < 0.4:
        f.varying = R.randint(1, max(1, f.size - GNU))
        f.dep = int(R.random() < 0.5)
    elif kind == "line" and R.random() < 0.2:
        f.dep = 1
    if GNU:
        f.declared = 0
        if SORTING:
            f.varying = f.dep = 0
        if kind == "line":
            f.dep = 0
    if kind == "line" and R.random() < 0.12 and not GNU:
        f.path = R.choice(["<stdout>", "<stdin>"])
        f.to = 0
    return f


def record(f, wild=False):
    return b"".join(value(k, n, wild and R.random() < 0.2) for k, n in f.fields)


def content(f):
    n = R.choice([0, 1, 3, 8, 20])
    if f.org == "line":
        b = b"".join(R.choice([record(f), b"", b"xy", record(f) + b"zz", b"a\rb\t"]).replace(b"\n", b"") + b"\n" for _ in range(n))
        return b[:-1] if R.random() < 0.3 else b
    if f.org == "sequential":
        out = b""
        for _ in range(n):
            r = record(f)
            if f.varying:
                r = r[: R.randint(f.varying, f.size)]
                if R.random() < 0.01:
                    r += b"q" * f.size
                out += (len(r) + 4 * IBM).to_bytes(2, "big") + b"\0\0"
            out += cp037(r)
        return out[: -R.randint(1, f.size)] if R.random() < 0.15 else out
    # indexed: sorted, distinct keys, sometimes with ranks
    off = [sum(size(*x) for x in f.fields[:j]) for j in range(len(f.fields))]
    k = f.keys[0]

    def key(r):
        return cp037(r[off[k] : off[k] + size(*f.fields[k])])

    recs = {key(r): r for r in (record(f) for _ in range(n))}
    unique = [j for j, a in zip(f.keys[1:], f.alts, strict=False) if a[-1] == "0"]
    if R.random() < 0.9:
        for j in unique:
            recs = {r[off[j] : off[j] + size(*f.fields[j])]: r for r in recs.values()}
            recs = {key(r): r for r in recs.values()}
    recs = [recs[x] for x in sorted(recs)]
    if R.random() < 0.03:
        R.shuffle(recs)
    b = b"".join(recs)
    alts = len(f.alts) if R.random() < 0.93 else R.randint(1, 3)
    if alts and recs and R.random() < 0.7:
        ranks = list(range(1, len(recs) * alts + 1))
        R.shuffle(ranks)
        b += b"".join(x.to_bytes(4, "big") for x in ranks) + alts.to_bytes(4, "big") + b"COBOLEAN"
    return b + b"?" if R.random() < 0.02 else b


SHAPE = []


def case(c):
    global SHAPE
    d = f"c{c}"
    print("CASE", c, IBM)
    print("DIR", d + "/sub")
    SHAPE = [(R.choice("TTDS" if IBM else FORMATS), R.randint(1, 4)) for _ in range(R.randint(2, 4))]
    kinds = R.choice(
        [
            ["indexed"],
            ["indexed"],
            ["indexed", "indexed"],
            ["line"],
            ["sequential"],
            ["line", "sequential"],
            ["sd", "line", "sequential"],
            ["sd", "sequential", "sequential", "line"],
        ]
    )
    global SORTING
    SORTING = kinds[0] == "sd"
    fs = [make(i, k, d) for i, k in enumerate(kinds)]
    table = R.random() < 0.1
    for f in fs:
        print("R", f.rec, *(f"{k}:{n}" for k, n in f.fields))
        print("X", f.i)
    if table:
        print("T")
    for f in fs:
        print(
            "F", f.name, hexa(f.path.encode()), f.rec, f.org, f.access, f.key, ",".join(f.alts) or "-", f.varying, f.dep, f.status, f.optional, f.declared, f.to
        )
    seen = set()
    for f in fs:
        if f.kind != "sd" and f.path[0] != "<":
            p = f.path.replace("./", "").replace("//", "/")
            if p not in seen:
                seen.add(p)
                if R.random() < 0.6 and "nodir" not in p and not (GNU and f.org == "indexed"):
                    print("I", p, hexa(content(f)))
                print("P", p)
    for f in fs:
        if f.to:
            print(
                "V",
                f"nm{f.i}",
                hexa(R.choice([f.path.encode(), f.path.encode(), *[f.path.encode()] * 12, f.path.encode() + b"\0", b".", b" ", b"$X/a", b"a/../b"])),
            )
        if f.dep:
            print("V", f"dp{f.i}", hexa(str(f.size).rjust(4, "0").encode()))
    files = [f for f in fs if f.kind != "sd"]
    n = R.choice([5, 15, 40])

    def h():
        return f"n:{int(R.random() < 0.6)}"

    def C(name, f, *a):
        if GNU and (
            name == "read_key"
            and f.access == "sequential"
            or name in ("start", "read", "read_at_end", "read_previous")
            and f.access == "random"
            or name == "rewrite"
            and f.org == "indexed"
            and f.access == "sequential"
            and any(a[-1] == "0" for a in f.alts)  # always 22 in GnuCOBOL: refused
            or name == "close_unit"
            and f.org == "indexed"
        ):
            return
        print("C", name, "s:" + f.name, *a)

    def put(f, wild=False):
        print("V", f.rec, hexa(record(f, wild)))

    def rec(f):
        n = f.size
        if f.dep and R.random() < 0.8:
            print("V", f"dp{f.i}", hexa(str(R.randint(0 if R.random() < 0.1 else f.varying, f.size)).rjust(4, "0").encode()))
        elif f.varying and not f.dep:
            n = R.randint(f.varying, f.size)
        elif f.org == "line" and R.random() < 0.3:
            n = R.randint(1, f.size)
        return f"rec:{f.rec}:{n}"

    def sort(sd):
        C("sort_begin", sd)
        if R.random() < 0.5:
            C("sort_using", sd, *("s:" + R.choice(files).name for _ in range(1 if GNU or IBM and any(g.path == "<stdin>" for g in files) else R.randint(1, 2))))
        else:
            for _ in range(R.choice([0, 1, 5, 20])):
                put(sd, R.random() < 0.02 and not GNU)
                C("release", sd, f"rec:{sd.rec}:{sd.size}")
        ks = []
        for k in R.sample(range(len(sd.fields)), R.randint(1, min(2, len(sd.fields)))):
            ks += [R.choice(["s:asc", "s:desc"]), f"loc:{sd.rec}_{k}"]
        C("sort_file", sd, *ks)
        if R.random() < 0.5:
            C("sort_giving", sd, *("s:" + g.name for g in R.sample(files, R.randint(1, len(files)))))
        else:
            for _ in range(R.choice([0, 3] if GNU else [0, 3, 25])):
                C("return_", sd)
                if R.random() < 0.03:
                    break
            C("sort_end", sd)

    def one(f):
        r = R.random()
        if f.mode and R.random() < 0.85:
            if f.kind == "indexed":
                if f.mode == "output" or f.mode == "extend":
                    r = 0.1
                elif f.mode == "input":
                    r = R.uniform(0.3, 0.82)
                elif f.access == "sequential":
                    r = R.uniform(0.3, 1)
            elif f.mode in ("output", "extend"):
                r = 0.6
            elif f.mode == "input" or R.random() < 0.6:
                r = 0.1
            else:
                r = 0.95
        if f.kind == "indexed":
            if r < 0.3:
                put(f)
                C(R.choice(["write", "write_or"]), f, f"rec:{f.rec}:{f.size}")
            elif r < 0.5:
                C("read_at_end", f) if R.random() < 0.7 else C("read", f)
            elif r < 0.6:
                C("read_previous", f, h())
            elif r < 0.7:
                put(f)
                C("read_key", f, f"n:{R.randrange(len(f.keys))}", h())
            elif r < 0.82:
                put(f)
                k = R.randrange(len(f.keys))
                z = size(*f.fields[f.keys[k]])
                C("start", f, "s:" + R.choice(["eq", "lt", "le", "gt", "ge"]), f"n:{k}", f"n:{R.choice([z, R.randint(1, z)])}", h())
            elif r < 0.91:
                if R.random() < 0.5:
                    put(f)
                elif R.random() < 0.7:
                    k = R.randrange(len(f.fields))  # changes one field of the record that was read
                    if k != f.keys[0]:
                        print("V", f"{f.rec}_{k}", hexa(value(*f.fields[k])))
                C("rewrite", f, f"rec:{f.rec}:{f.size}", h())
            else:
                if R.random() < 0.5:
                    put(f)
                C("delete", f, h())
        elif r < 0.5:
            C(R.choice(["read_at_end", "read_at_end", "read"]), f)
        elif r < 0.8 or f.org == "line":
            put(f)
            w = R.random()
            if w < 0.6:
                C("write", f, rec(f))
            else:
                C(R.choice(["write_after", "write_before"]), f, rec(f), R.choice(["n:0", "n:1", "n:1", "n:2", "s:PAGE"]))
        elif f.org == "sequential":
            put(f)
            if R.random() < 0.8:
                C("read_at_end", f)
                print("V", f"{f.rec}_0", hexa(value(*f.fields[0])))
            C("rewrite", f, f"rec:{f.rec}:{f.size}" if R.random() < 0.7 else rec(f), "n:0")

    openings = ["input", "output", "io", "extend"]

    if GNU:
        for f in files:
            if f.org == "indexed" and R.random() < 0.8:
                C("open_output", f, "n:1")
                for r in sorted((record(f) for _ in range(R.choice([0, 3, 10, 20]))), key=lambda r: r[f.off : f.off + f.keysize]):
                    print("V", f.rec, hexa(r))
                    C("write", f, f"rec:{f.rec}:{f.size}")
                C("close", f, "n:1")

    def opening(f):
        m = R.choice((openings if not GNU or f.org != "line" else ["input", "output", "extend"]) + ["io"] * 4 * (f.org != "line"))
        C("open_" + m, f, f"n:{int(R.random() < 0.95)}")
        f.mode = m

    for f in files:
        opening(f)
    for _ in range(n):
        r = R.random()
        f = R.choice(files)
        if fs[0].kind == "sd" and r < 0.1:
            sort(fs[0])
        elif table and r < 0.13:
            print("V", "tab", hexa(b"".join(value("T", 2) + value("S", 2) + value("P", 3) for _ in range(6))))
            ks = [x for k in R.sample(["ea", "eb", "ec"][: 3 - IBM], R.randint(1, 3 - IBM)) for x in (R.choice(["s:asc", "s:desc"]), "loc:" + k)]
            print("C sort_table loc:el", f"n:{6 if GNU else R.choice([6, 6, 4])}", *ks)
        elif r < 0.15:
            C(R.choice(["close"] * 8 + ["close_no_rewind", "close_unit"] + ["close_lock"] * (R.random() < 0.3)), f, f"n:{int(R.random() < 0.9)}")
            if R.random() < 0.9:
                opening(f)
        else:
            one(f)
    if GNU:
        for f in files:
            C("close", f, "n:1")
            if f.org == "indexed" and f.access != "random":
                C("open_input", f, "n:1")
                for k in range(len(f.keys)):
                    print("V", f.rec, "00" * f.size)
                    if k or f.access == "dynamic":
                        C("start", f, "s:ge", f"n:{k}", f"n:{size(*f.fields[f.keys[k]])}", "n:0")
                    for _ in range(30):
                        C("read_at_end", f)
                C("close", f, "n:1")
    print("END")


for c in range(N):
    case(c)
