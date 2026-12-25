"""Random calls on files and SORT, for fuzz.py."""

import re

from fuzz_reference import rt
from fuzz_shapes import Shape, chars, n, num_kind, t


class Files:
    """The files of a script and what they contain at the beginning."""

    def __init__(self, sh):
        self.sh, self.r, self.initial, self.meta = sh, sh.r, {}, []

    def record(self, size, keys=()):
        """An FD record -> (record, key fields)"""
        sh, got = self.sh, []

        def make(depth, dims):
            out, used = [], 0
            for z in keys:
                i, it = sh.leaf(rt.Text(z), depth, dims)
                got.append(i)
                out.append(it)
                used += z
            if size > used:
                out.append(sh.leaf(rt.Text(size - used), depth, dims)[1])
            return out

        return sh.top(sh.group(0, make)), got

    def add(self, org, name, size, keys=(), dups=(), **o):
        sh = self.sh
        rec, ks = self.record(size, keys)
        w = ["file", f"F{len(self.meta)}", name.encode().hex(), sh.names[rec]] + [org] * (org != "sequential")
        for k in ("status", "depending", "assign_to"):
            if o.get(k) is not None:
                w.append(f"{k}={sh.names[o[k]]}")
        if o.get("access", "sequential") != "sequential":
            w.append(o["access"])
        w += [k for k in ("optional", "declared") if o.get(k)]
        if o.get("varying"):
            w.append(f"varying={o['varying']}")
        if ks:
            w.append(f"key={sh.names[ks[0]]}")
            w += [("altdup=" if d else "alt=") + sh.names[k] for k, d in zip(ks[1:], dups, strict=False)]
        sh.lines.append(w)
        names = {k: sh.names[o[k]] for k in ("status", "depending", "assign_to") if o.get(k) is not None}
        sh.files.append(
            rt.File(
                w[1],
                name,
                sh.names[rec],
                org=org,
                access=o.get("access", "sequential"),
                key=sh.names[ks[0]] if ks else None,
                alt=[(sh.names[k], bool(d)) for k, d in zip(ks[1:], dups, strict=False)],
                varying=o.get("varying", 0),
                optional=bool(o.get("optional")),
                declared=bool(o.get("declared")),
                **names,
            )
        )
        self.meta.append(dict(org=org, name=name, size=size, rec=rec, keys=ks, dups=dups, **o))
        return len(self.meta) - 1


def encoded(sh, b):
    """The bytes on disk: EBCDIC in the IBM mode."""
    return b.translate(rt._TO_EBCDIC) if sh.ibm else b


def key_bytes(r, z):
    """A key with frequent duplicates."""
    return bytes(r.choice(b"AB1a ") for _ in range(z))


def gen_files(r):
    sh = Shape(r, ibm=r.random() < 0.35)
    status = [sh.top(sh.leaf(rt.Text(2))) for _ in range(2)]
    dep = sh.top(sh.leaf(rt.Num(3, 0, False, "zcomp" if sh.ibm else "comp"), value=n(r.randint(1, 12))))
    path = sh.top(sh.leaf(rt.Text(12), value=t(r.choice([b"vianame", b"./a//vianame", b"nodir/x", b" ", b"..\\v", b"$X"]))))
    fs = Files(sh)
    for k in range(r.randint(1, 3)):
        org = r.choice(["line", "sequential", "indexed", "indexed", "indexed"])
        name = f"data{k}" if r.random() < 0.95 else r.choice(["nodir/x", "../up", "$V/x", "-x", "a/", "dev"])
        o = dict(status=r.choice(status) if r.random() < 0.85 else None, optional=r.random() < 0.3, declared=r.random() < 0.05)
        if r.random() < 0.06:
            o["assign_to"] = path
        size = r.randint(3, 12)
        if org == "indexed":
            keys = [r.randint(1, 3)] + [r.randint(1, 2) for _ in range(r.choice([0, 1, 1, 2]))]
            dups = [r.random() < 0.6 for _ in keys[1:]]
            size = sum(keys) + r.randint(0, 4)
            fs.add(org, name, size, keys, dups, access=r.choice(["sequential", "random", "dynamic", "dynamic"]), **o)
            data = b""
            if r.random() < 0.3 and not dups:  # loaded from elsewhere
                recs = {}
                for _ in range(r.randint(0, 6)):
                    b = b"".join(key_bytes(r, z) for z in keys).ljust(size, b".")
                    recs[encoded(sh, b[: keys[0]])] = b
                data = b"".join(encoded(sh, recs[k]) for k in sorted(recs))
        elif org == "sequential":
            if r.random() < 0.4:
                o["varying"] = r.randint(1, size)
                o["depending"] = dep if r.random() < 0.7 else None
            fs.add(org, name, size, **o)
            data = b""
            for _ in range(r.randint(0, 5)):
                if o.get("varying"):
                    z = r.randint(o["varying"], size) if r.random() < 0.97 else size + 2
                    data += (z + 4 * sh.ibm).to_bytes(2, "big") + b"\0\0"
                    data += encoded(sh, chars(r, z))
                else:
                    data += encoded(sh, chars(r, size))
            if r.random() < 0.05:
                data += b"xy"
        else:
            if r.random() < 0.15 and not sh.ibm:
                name = r.choice(["<stdin>", "<stdout>"])
                o.pop("assign_to", None)
            fs.add(org, name, size, **o)
            data = b"".join(chars(r, r.randint(0, size + 3), b"AB \r\x00c").replace(b"\n", b"") + b"\n" for _ in range(r.randint(0, 5)))
            data = data[:-1] if r.random() < 0.3 else data
        if r.random() < 0.7 and re.fullmatch(r"data\d", name) and (org != "indexed" or data):
            fs.initial[name] = data
    out = []
    mode = {}
    for _ in range(50):
        k = r.randrange(len(fs.meta))
        m, d = fs.meta[k], ("d", k)
        h = n(int(r.random() < 0.85))
        x = r.random()
        rec = ("raw", ("l", m["rec"], []), t((b"".join(key_bytes(r, sh.kinds[i].size) for i in m["keys"]) + chars(r, 12))[: m["size"]]))
        if mode.get(k) is None and x < 0.7 or x < 0.05:
            op = r.choice(["open_input", "open_output", "open_io", "open_io", "open_extend"])
            out.append((op, d, n(int(r.random() < 0.9))))
            mode.setdefault(k, op)
        elif x < 0.12:
            out.append(
                (
                    r.choice(["close_checked"] * 8 + ["close_unit_checked", "close_no_rewind_checked"] + ["close_lock_checked"] * (r.random() < 0.2)),
                    d,
                    n(int(r.random() < 0.9)),
                )
            )
            if out[-1][0] != "close_unit_checked":
                mode[k] = None
        elif x < 0.17:
            out.append(r.choice([("at_end", d), ("invalid_key", d), ("failed", d), ("opened_as", d, t("input")), ("opened_as", d, t("io"))]))
        elif x < 0.4:
            out.append(
                r.choice([("read_at_end", d), ("read_at_end", d), ("read_at_end", d), ("read", d)] + [("read_previous", d, h)] * 2 * (m["org"] == "indexed"))
            )
            out.append(("text", ("l", m["rec"], [])))
        elif m["org"] == "indexed" and x < 0.6:
            q = r.randrange(len(m["keys"]))
            out.append(rec)
            if r.random() < 0.5:
                out.append(("read_key", d, n(q), h))
                out.append(("text", ("l", m["rec"], [])))
            else:
                out.append(("start", d, t(r.choice([b"eq", b"lt", b"le", b"gt", b"ge"])), n(q), n(r.randint(1, sh.kinds[m["keys"][q]].size)), h))
        elif m["org"] == "indexed" and x < 0.7:
            if r.random() < 0.7:
                out.append(rec)
            out.append(("delete", d, h))
        elif m["org"] != "line" and x < 0.8:
            b = t(rec[2][1][: len(rec[2][1]) - (r.random() < 0.05 and m["org"] != "indexed")])
            out.append(("rewrite", d, b, h))
        else:
            b = rec[2]
            if m["org"] == "indexed":
                out.append(("write_or", d, b))
            elif m["org"] == "line" or r.random() < 0.1:
                out.append(
                    r.choice(
                        [
                            ("write", d, b),
                            ("write_after", d, b, r.choice([n(1), n(0), n(3), t("PAGE")])),
                            ("write_before", d, b, r.choice([n(1), n(2), t("PAGE")])),
                        ]
                    )
                )
            else:
                if m.get("depending") is not None and r.random() < 0.8:
                    out.append(("set", ("l", m["depending"], []), n(r.randint(0, m["size"] + 1))))
                out.append(("write", d, b))
    sh.initial = fs.initial
    return sh, out


def sort_row(r, kinds, small):
    """A record to sort."""
    return b"".join(k_bytes(r, k, small) for k in kinds) + chars(r, 3)


def sort_keys(r, fields, ix):
    """The KEY phrases of SORT."""
    return sum(([t(r.choice([b"asc", b"desc"])), ("l", i, ix)] for i in r.sample(fields[:4], r.randint(1, 3))), [])


def gen_sorts(r):
    sh = Shape(r, ibm=r.random() < 0.35)
    kinds = [rt.Text(r.randint(1, 3)), num_kind(r, sh.ibm), num_kind(r, sh.ibm)]
    fields = []

    def make(depth, dims):
        out = []
        for k in kinds + [rt.Text(3)]:
            i, it = sh.leaf(k, depth, dims)
            fields.append(i)
            out.append(it)
        return out

    rec = sh.top(sh.group(0, make))
    table = sh.top(sh.group(0, lambda d, m: [sh.group(d, make, 6, m)[1]]))
    tf = fields[4:]
    status = sh.top(sh.leaf(rt.Text(2)))
    size = sum(sh.kinds[i].size for i in fields[:4])
    fs = Files(sh)
    sh.lines.append(["file", "S", b"sortwork".hex(), sh.names[rec]])
    sh.files.append(rt.File("S", "sortwork", sh.names[rec], org="sequential"))
    fs.meta.append(None)
    small = r.random() < 0.5
    for j in range(3):
        org = r.choice(["line", "sequential"])
        z = size + r.choice([0, 0, 0, 2, -1])
        fs.add(org, f"data{j}", z, status=status if r.random() < 0.5 else None)
        if j < 2 and r.random() < 0.9:
            rows = [(sort_row(r, kinds, small)[:z]).ljust(z) for _ in range(r.randint(0, 7))]
            fs.initial[f"data{j}"] = b"".join(encoded(sh, b) if org == "sequential" else b.replace(b"\n", b" ") + b"\n" for b in rows)
    out = []
    for i in range(1, 7):
        for j, k in enumerate(kinds):
            out.append(
                ("raw", ("l", tf[j], [i]), t(k_bytes(r, k, small))) if isinstance(k, rt.Num) else ("set", ("l", tf[j], [i]), t(chars(r, k.size, b"ABab1")))
            )
        out.append(("set", ("l", tf[3], [i]), t(str(i))))
    out.append(("sort_table", ("l", table + 1, [1]), n(r.randint(0, 6)), *sort_keys(r, tf, [1])))
    s = ("d", 0)
    for _ in range(2):
        out.append(("sort_begin", s))
        if r.random() < 0.6:
            out.append(("sort_using", s, *[("d", j) for j in r.sample([1, 2], r.randint(1, 2))]))
        for _ in range(r.randint(0, 8)):
            out.append(("release", s, t(sort_row(r, kinds, small)[: size - r.choice([0, 0, 0, 2])])))
        out.append(("sort_file", s, *sort_keys(r, fields, [])))
        if r.random() < 0.5:
            out.append(("sort_giving", s, *[("d", j) for j in r.sample([1, 2, 3], r.randint(1, 2))]))
        else:
            for _ in range(r.randint(0, 10)):
                out.append(("return_", s))
                if out[-1] and r.random() < 0.8:
                    out.append(("text", ("l", rec, [])))
            out.append(("sort_end", s))
    if r.random() < 0.05:
        out.append(("sort_begin", s))
    sh.initial = fs.initial
    return sh, out


def k_bytes(r, k, small):
    if isinstance(k, rt.Num):
        if r.random() < 0.004:
            return b"\0" * k.size
        v = r.randrange(3) if small else r.randrange(10**k.digits)
        return rt._put_num(k, -v if r.random() < 0.4 and k.signed else v)
    return bytes(r.choice(b"ABab1 ") for _ in range(k.size))
