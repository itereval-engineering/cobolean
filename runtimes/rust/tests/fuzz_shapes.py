"""Random fields, files and arguments, for the scripts of fuzz.py."""

from fuzz_reference import rt

GNU = ["disp", "disp", "disp", "lead", "sepT", "sepL", "comp3", "comp3", "comp", "comp", "comp5", "index"]


IBM = ["zdisp", "zdisp", "zdisp", "zlead", "sepT", "sepL", "zcomp3", "zcomp3", "zcomp", "zcomp5"]


BINARY = ("comp", "comp5", "index", "zcomp", "zcomp5")


# -- arguments: ("n", coefficient, scale), ("t", bytes), ("f", bytes), None, ("l", field, subscripts), ("r", field), ("d", file)
def n(c, s=0):
    return "n", c, s


def t(b):
    return "t", b if isinstance(b, bytes) else b.encode("latin-1")


def f(b):
    return "f", b


def trimmed(c, s):
    while s > 0 and c % 10 == 0:
        c, s = c // 10, s - 1
    return c, s


def write(a):
    if a is None:
        return "-"
    k = a[0]
    return f"n:{a[1]}:{a[2]}" if k == "n" else f"{k}:{a[1].hex()}" if k in "tf" else f"l:{a[1]}:{','.join(map(str, a[2]))}" if k == "l" else f"{k}:{a[1]}"


class Shape:
    """Fields and files of a script: what the generators need to know, and the two ways to write them."""

    def __init__(self, r, ibm=False, comma=False):
        self.r, self.ibm, self.comma = r, ibm, comma
        self.items, self.linkage, self.files, self.lines, self.names = [], [], [], [], []
        self.kinds, self.dims, self.sizes = [], [], []
        self.link = False

    def _add(self, depth, kind, words, occurs, dims):
        i = len(self.names)
        self.names.append(f"f{i}")
        self.kinds.append(kind)
        self.dims.append(dims + ([occurs] if occurs else []))
        self.lines.append(["link" if self.link else "item", str(depth), f"f{i}", *words] + ([f"occurs={occurs}"] if occurs else []))
        return i

    def leaf(self, kind, depth=0, dims=(), occurs=0, redefines=None, value=None, filler=False):
        dims = list(dims)
        if isinstance(kind, rt.Num):
            w = [f"num/{kind.digits}/{kind.scale}"] + ["signed"] * kind.signed + [f"usage={kind.usage}"]
        elif isinstance(kind, rt.Text):
            w = [("textj/" if kind.right else "text/") + str(kind.size)]
        else:
            w = ["edited/" + kind.pic.encode().hex()] + ["bwz"] * kind.bwz + ["comma"] * kind.comma
        i = self._add(depth, kind, w, occurs, dims)
        if filler:
            self.names[i] = self.lines[-1][2] = f"filler_{i}"
        v = None
        if redefines is not None:
            self.lines[-1].append(f"redefines={self.names[redefines]}")
        if value is not None:
            if value[0] == "n":
                v = rt._dec(value[1], value[2])
                c = str(abs(value[1])).rjust(value[2] + 1, "0")
                self.lines[-1].append("number=" + "-" * (value[1] < 0) + c[: len(c) - value[2]] + ("." + c[len(c) - value[2] :] if value[2] else ""))
            else:
                v = value[1].decode("latin-1")
                v = rt.ALL(v) if value[0] == "f" else v
                self.lines[-1].append(("all=" if value[0] == "f" else "chars=") + value[1].hex())
        return i, rt.Item(self.names[i], kind, occurs=occurs, redefines=self.names[redefines] if redefines is not None else None, value=v)

    def group(self, depth, make, occurs=0, dims=(), redefines=None):
        dims = list(dims)
        i = self._add(depth, None, ["group"], occurs, dims)
        if redefines is not None:
            self.lines[-1].append(f"redefines={self.names[redefines]}")
        kids = make(depth + 1, self.dims[i])
        return i, rt.Item(self.names[i], None, children=kids, occurs=occurs, redefines=self.names[redefines] if redefines is not None else None)

    def top(self, x):
        (self.linkage if self.link else self.items).append(x[1])
        return x[0]

    def ix(self, i, bad=0.02):
        return [self.r.choice([0, d + 1, -1]) if self.r.random() < bad else self.r.randint(1, d) for d in self.dims[i]]

    def loc(self, i, bad=0.0):
        return "l", i, self.ix(i, bad)

    def of(self, *classes):
        return [i for i, k in enumerate(self.kinds) if isinstance(k, classes)]


def num_kind(r, ibm, big=0.05, integer=False):
    u = r.choice(IBM if ibm else GNU)
    if u in BINARY:
        d = r.randint(1, 18)
    else:
        d = r.randint(19, 38) if r.random() < big else r.choice([1, 2, 3, 4, 5, 7, 9, 10, 11, 15, 18])
    if u == "index":
        return rt.Num(9, 0, True, u)
    s = 0 if integer or r.random() < 0.4 else r.randint(0, min(d, 9))
    return rt.Num(d, s, r.random() < 0.6 or u in ("sepT", "sepL"), u)


def insertion(r, p):
    """An insertion character of a picture, sometimes, with probability `p`."""
    return r.choice(["", "", "", "B", "0", "/", ","]) if r.random() < p else ""


def picture(r):
    """A random numeric edited picture."""
    head, tail = "", ""
    style = r.random()
    body = ""
    nd = r.randint(1, 9)
    if style < 0.35:
        c = r.choice("Z*")
        k = r.randint(0, nd)
        body = "".join(c + insertion(r, 0.4) for _ in range(k)) + "".join("9" + insertion(r, 0.3) for _ in range(nd - k))
        floats = ""
    elif style < 0.7:
        c = floats = r.choice("+-$")
        k = r.randint(2, nd + 1)
        body = "".join(c + insertion(r, 0.4) for _ in range(k)) + "".join("9" + insertion(r, 0.3) for _ in range(nd + 1 - k))
    else:
        floats = ""
        body = "".join("9" + insertion(r, 0.4) for _ in range(nd))
    if r.random() < 0.5:
        k = r.randint(1, 4)
        last = body.rstrip("B0/,")[-1:]
        c = last if last in tuple("Z*+-$") and last and r.random() < 0.5 else "9"
        body = body + r.choice(".V") + "".join(c + insertion(r, 0.1) for _ in range(k))
    if floats != "$" and r.random() < 0.25:
        head = "$"
    if floats not in ("+", "-") or not floats:
        x = r.random()
        if x < 0.2:
            head = r.choice("+-") + head if r.random() < 0.8 else head + r.choice("+-")
        elif x < 0.4:
            tail = r.choice(["+", "-", "CR", "DB"])
    p = head + body + tail
    p = p.rstrip(",.") if p[-1] in ",." else p
    return p


def coefficient(r):
    x = r.random()
    if x < 0.12:
        return r.choice([0, 0, 1, -1, 5, -5, 9, 10, -10, 45, 50, -50, 99, 100, 999, 1000, -1000])
    v = r.randrange(10 ** r.choice([1, 2, 3, 4, 5, 7, 9, 11, 15, 18, 19, 22, 30, 38, 45] if x > 0.6 else [1, 2, 3, 4, 5, 6, 8]))
    if r.random() < 0.15:
        v = 10 ** len(str(v)) - r.choice([0, 1, 1, 5])
    if r.random() < 0.15:
        v *= 10 ** r.randint(1, 6)
    return -v if r.random() < 0.4 else v


def number(r):
    return n(coefficient(r), r.choice([0, 0, 0, 1, 2, 2, 3, 4, 5, 6, 9, 12, 20, 38]))


def near(r, k):
    """A number that suits the field."""
    s = k.scale if isinstance(k, rt.Num) else r.randint(0, 3)
    d = k.digits if isinstance(k, rt.Num) else 9
    s2 = max(0, s + r.choice([0, 0, 0, 1, 2, -1, -2, 5]))
    v = r.choice([0, r.randrange(10**d), r.randrange(10**d), 10**d - 1, 10**d, r.randrange(10 ** max(1, d // 2)), r.randrange(10 ** (d + 2))])
    if isinstance(k, rt.Num) and k.usage in BINARY and r.random() < 0.3:
        b = 8 * k.size
        v = r.choice([2**b, 2**b - 1, 2 ** (b - 1), 2 ** (b - 1) - 1, 2 ** (b - 1) + 1, 2**b + 5, 3 * 2**b + 77])
    v = v * 10 ** (s2 - s) + r.choice([0, 5 * 10 ** max(0, s2 - s - 1), r.randrange(10 ** max(0, s2 - s))]) if s2 > s else v
    return n(-v if r.random() < 0.4 else v, s2)


def integer_field(sh, signed=True):
    """A level 01 integer field for counters and pointers."""
    u = sh.r.choice(["zdisp", "zcomp", "zcomp3"] if sh.ibm else ["disp", "comp", "comp3", "comp5"])
    return sh.top(sh.leaf(rt.Num(sh.r.choice([1, 1, 2, 3, 4, 6, 12]), 0, signed, u), value=n(sh.r.choice([1, 1, 2, 3, 5, 8, 9]))))


WORDS = [b"HELLO", b"abc", b"A", b"", b" ", b"  ", b"AB AB", b"0012", b"12.50", b"-3", b"a,b,c", b"xx--yy", b"00", b"\xe9t\xe9", b"ZZTOP", b"."]


def chars(r, size=None, alphabet=b"AB ab01,. "):
    size = r.choice([0, 1, 2, 3, 5, 8, 13, 20]) if size is None else size
    x = r.random()
    if x < 0.15:
        return bytes(r.randrange(256) for _ in range(size))
    if x < 0.4:
        b = b"".join(r.choice(WORDS) + b" " * r.choice([0, 0, 1, 3]) for _ in range(6))
        return b[:size].ljust(size)
    return bytes(r.choice(alphabet) for _ in range(size))
