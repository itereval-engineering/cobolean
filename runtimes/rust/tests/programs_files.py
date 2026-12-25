"""Random programs on files and SORT."""

from programs_base import Prog, chars, q, x


class Disk:
    """A file: its organization, its keys, how it is open."""


def record(p, r, name, sizes):
    """An FD record: groups of X fields -> place of the record, places of the fields."""
    g = len(p.items)
    p.items += [f"item 0 {name} group"] + [f"item 1 {name}_{i} text/{z}" for i, z in enumerate(sizes)]
    p.fd.append(f"01 {name.upper()}. " + " ".join(f"05 {name.upper()}-{i} PIC X({z})." for i, z in enumerate(sizes)))
    return f"l:{g}:"


def fill(p, d, full):
    """Puts the bytes `full` in the record of the file."""
    p.do(f"MOVE {q(full)} TO R{d.k}", "raw", d.rec, x(full))


def files(r):
    p = Prog(r)
    disks = []
    for k in range(r.randint(1, 2)):
        d = Disk()
        d.k, d.org = k, r.choice(["line", "sequential", "indexed", "indexed"])
        d.name, d.arg = f"F{k}", f"d:{k}"
        d.optional, d.access, d.keys, d.varying = r.random() < 0.25, "sequential", 0, 0
        sizes, words = [r.randint(3, 10)], []
        c = f"SELECT {'OPTIONAL ' if d.optional else ''}{d.name} ASSIGN TO 'data{k}' FILE STATUS ST{k}"
        if d.org == "indexed":
            d.access, d.keys = r.choice(["sequential", "random", "dynamic", "dynamic"]), r.choice([1, 1, 2, 2, 3])
            sizes = [r.randint(1, 3)] + [r.randint(1, 2) for _ in range(d.keys - 1)] + [r.randint(1, 4)]
            c += f" ORGANIZATION INDEXED ACCESS {d.access.upper()} RECORD KEY R{k}-0"
            words += ["indexed", f"key=r{k}_0"] + [d.access] * (d.access != "sequential")
            for i in range(1, d.keys):
                dup = r.random() < 0.6
                c += f" ALTERNATE RECORD KEY R{k}-{i}" + " WITH DUPLICATES" * dup
                words.append(f"alt{'dup' * dup}=r{k}_{i}")
        elif d.org == "line":
            c += " ORGANIZATION LINE SEQUENTIAL"
            words.append("line")
        else:
            c += " ORGANIZATION SEQUENTIAL"
        p.select.append(c + ".")
        d.sizes = sizes
        d.size = sum(sizes)
        fd = f"FD F{k}"
        if d.org == "sequential" and r.random() < 0.3:
            d.varying = r.randint(1, d.size - 1)
            fd += f" RECORD VARYING FROM {d.varying} TO {d.size} DEPENDING ON D{k}"
            words += [f"varying={d.varying}", f"depending=d{k}"]
        p.fd.append(fd + ".")
        d.rec = record(p, r, f"r{k}", sizes)
        d.words = words + [f"status=st{k}"] + ["optional"] * d.optional
        disks.append(d)
        data = b""
        if d.org == "line":
            data = b"".join(chars(r, r.randint(1, d.size + 3)).rstrip() + b"\n" for _ in range(r.randint(0, 5)))
        elif d.org == "sequential":
            for _ in range(r.randint(0, 5)):
                z = r.randint(d.varying, d.size) if d.varying else d.size
                data += (z.to_bytes(2, "big") + b"\0\0" if d.varying else b"") + chars(r, z)
        if d.org != "indexed":
            p.kept.append(f"data{k}")
            if r.random() < 0.7:
                p.initial[f"data{k}"] = data
    for d in disks:
        d.status = p.text(f"st{d.k}", 2)
        d.length = p.int(f"d{d.k}", d.size) if d.varying else None
        p.files.append(" ".join([f"file F{d.k} {f'data{d.k}'.encode().hex()} r{d.k}", *d.words]))
        d.mode = None
    for _ in range(50):
        d = r.choice(disks)
        k, f = r.random(), d.name
        see = [(f"ST{d.k}", d.status)]
        rec = see + [(f"R{d.k}", d.rec)]
        full = b"".join(chars(r, z, b"AB1a ") for z in d.sizes)
        h = "n:1:0"

        if d.mode is None and k < 0.75 or k < 0.04:
            m = r.choice(["input", "output", "io", "io", "extend"] if d.org != "line" else ["input", "output", "extend"])
            if d.org == "indexed" and d.access != "sequential" and m == "extend":
                m = "io"
            p.do(f"OPEN {'I-O' if m == 'io' else m.upper()} {f}", "open_" + m, d.arg, h, show=see)
            d.mode = d.mode or m
        elif k < 0.12:
            p.do(f"CLOSE {f}", "close_checked", d.arg, h, show=see)
            d.mode = None
        elif k < 0.42:
            if d.org != "indexed":
                p.do(f"READ {f} AT END CONTINUE END-READ", "read_at_end", d.arg, show=rec + ([(f"D{d.k}", d.length)] if d.varying else []))
            elif d.access != "random":
                if r.random() < 0.7:
                    p.do(f"READ {f} NEXT RECORD AT END CONTINUE END-READ", "read_at_end", d.arg, show=rec)
                else:
                    p.do(f"READ {f} PREVIOUS RECORD AT END CONTINUE END-READ", "read_previous", d.arg, h, show=rec)
        elif d.org == "indexed" and k < 0.62:
            i = r.randrange(d.keys)
            fill(p, d, full)
            if r.random() < 0.5 and d.access != "sequential":
                p.do(f"READ {f} KEY IS R{d.k}-{i} INVALID KEY CONTINUE END-READ", "read_key", d.arg, f"n:{i}:0", h, show=rec)
            elif d.access != "random":
                o, w = r.choice([("=", "eq"), ("<", "lt"), ("<=", "le"), (">", "gt"), (">=", "ge")])
                z = r.randint(1, d.sizes[i])
                p.do(
                    f"START {f} KEY IS {o} R{d.k}-{i} WITH LENGTH {z} INVALID KEY CONTINUE END-START", "start", d.arg, x(w), f"n:{i}:0", f"n:{z}:0", h, show=see
                )
        elif d.org == "indexed" and k < 0.7:
            fill(p, d, full)
            if d.access == "sequential":
                p.do(f"DELETE {f}", "delete", d.arg, "n:0:0", show=see)
            else:
                p.do(f"DELETE {f} INVALID KEY CONTINUE END-DELETE", "delete", d.arg, h, show=see)
        elif d.org != "line" and k < 0.8:
            if d.org == "indexed":
                p.do(f"REWRITE R{d.k} FROM {q(full)} INVALID KEY CONTINUE END-REWRITE", "raw", d.rec, x(full))
                p.calls.append(f"do rewrite {d.arg} {x(full)} {h}")
                p.do("CONTINUE", "at_end", d.arg, show=see)
            elif not d.varying:
                fill(p, d, full)
                p.do(f"REWRITE R{d.k}", "rewrite", d.arg, x(full), "n:0:0", show=see)
        elif d.org == "indexed":
            fill(p, d, full)
            p.do(f"WRITE R{d.k} INVALID KEY CONTINUE END-WRITE", "write_or", d.arg, x(full), show=see)
        else:
            fill(p, d, full)
            o, a, more = (
                r.choice(
                    [("", "write", [])] * 3
                    + [(f" AFTER ADVANCING {i} LINES", "write_after", [f"n:{i}:0"]) for i in (1, 2, 0)]
                    + [(f" BEFORE ADVANCING {i} LINES", "write_before", [f"n:{i}:0"]) for i in (1, 2)]
                )
                if d.org == "line"
                else ("", "write", [])
            )
            if d.varying:
                z = r.randint(d.varying, d.size)
                p.do(f"MOVE {z} TO D{d.k}", "set", d.length, f"n:{z}:0")
            p.do(f"WRITE R{d.k}{o}", a, d.arg, x(full), *more, show=see)
    for d in disks:
        p.do(f"CLOSE {d.name}", "close_checked", d.arg, "n:1:0", show=[(f"ST{d.k}", d.status)])
    return p


def sorts(r):
    p = Prog(r)
    sizes = [r.randint(1, 2), 3, 3]
    kinds = [f"X({sizes[0]})", "S9(3)", "S9(5) COMP-3"]
    specs = [f"text/{sizes[0]}", "num/3/0 signed usage=disp", "num/5/0 signed usage=comp3"]
    p.select += ["SELECT S ASSIGN TO 'sortwork'.", "SELECT F ASSIGN TO 'data1' ORGANIZATION SEQUENTIAL.", "SELECT G ASSIGN TO 'data2' ORGANIZATION SEQUENTIAL."]
    p.items += ["item 0 r group"] + [f"item 1 r_{i} {s}" for i, s in enumerate(specs)] + ["item 1 r_3 text/3"]
    p.fd += ["SD S.", "01 R. " + " ".join(f"05 R-{i} PIC {k}." for i, k in enumerate(kinds)) + " 05 R-3 PIC X(3)."]
    size = sum(sizes) + 3
    for n in "fg":
        p.items.append(f"item 0 {n}r text/{size}")
        p.fd += [f"FD {n.upper()}.", f"01 {n.upper()}R PIC X({size})."]
    p.files = ["file S " + b"sortwork".hex() + " r", "file F " + b"data1".hex() + " fr", "file G " + b"data2".hex() + " gr"]

    def row(i):
        v, w = r.randint(-3, 3), r.randint(-3, 3)
        z = bytearray(b"%03d" % abs(v))
        z[-1] += 64 * (v < 0)
        return chars(r, sizes[0], b"AB1a") + bytes(z) + bytes.fromhex(f"{abs(w):05d}{'d' if w < 0 else 'c'}") + b"%03d" % i

    p.initial["data1"] = b"".join(row(i) for i in range(r.randint(0, 12)))
    p.kept = ["data2"]
    keys = [(r.choice(["ASCENDING", "DESCENDING"]), i) for i in r.sample([0, 1, 2], r.randint(1, 3))]
    p.code += ["SORT S " + " ".join(f"ON {a} KEY R-{i}" for a, i in keys) + " WITH DUPLICATES IN ORDER USING F GIVING G"]
    p.calls += [
        "do sort_begin d:0",
        "do sort_using d:0 d:1",
        "do sort_file d:0 " + " ".join(f"{x(a[: 3 + (a[0] == 'D')].lower())} l:{i + 1}:" for a, i in keys),
        "do sort_giving d:0 d:2",
        "do sort_end d:0",
    ]
    return p
