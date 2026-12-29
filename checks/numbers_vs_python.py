"""The numbers of the Java library against cobolrt.py, and against the Lean model with --lean, on random inputs.

uv run python checks/numbers_vs_python.py [cases] [seed] [--lean]"""

import argparse
import collections
import subprocess
import sys
import tempfile
from decimal import Decimal
from functools import partial
from pathlib import Path

import numbers_cases
from java_library import compiled
from numbers_cases import rt

from cobolean import paths
from cobolean.targets import JAVA_ENVIRONMENT


def val(s):
    if s[0] in "rR":
        scale, content = s[1:].split(":")
        return rt.Raw(int(scale), bytes.fromhex(content), s[0] == "R")
    v, e = map(int, s.split("e"))
    return Decimal(v).scaleb(-e) if e else v


def text(v):
    if isinstance(v, rt.Raw):
        return f"{'R' if v.signed else 'r'}{v.scale}:{v.b.hex()}"
    n, s = rt._tidy(*rt._num(v))
    return f"{n}e{s}" + f"/{rt._num(v)[1]}"


def tried(f):
    try:
        return f()
    except rt.SizeError:
        return "size"
    except (rt.CobolError, IndexError):
        return "model"  # IndexError: an edited PICTURE outside the model


def content(s):
    return s.encode("latin-1").hex()


def read(ws, usage):
    """What the statements of a program can see of the field."""
    shown = [tried(lambda: text(ws.x)), tried(lambda: content(ws.show.x)), tried(lambda: content(ws.digits.x)), str(rt.is_numeric_field(ws.ref.x)).lower()]
    own = [lambda: content(ws.zoned.x)] if usage[0] == "z" else [lambda: text(ws.filled.x), lambda: text(ws.calculated.x)]
    return "|".join(shown + [tried(x) for x in own])


def order(x, y):
    return str((x > y) - (x < y))


REALS = {name: partial(rt.real_function, name=name) for name in numbers_cases.REALS}


def python(line):
    """The answer of cobolrt.py to a case, in the form of NumbersRun.java."""
    f = line.split(" ")
    if f[0] in "SL":
        d, s, g, u = f[2:6]
        ws = rt.W.ws = rt.Storage([rt.Item("x", rt.Num(int(d), int(s), g == "1", u))], comma=f[0] == "L" and f[1] == "1", ibm=u[0] == "z")
        if f[0] == "S":
            (ws if f[1] == "value" else getattr(ws, f[1])).x = val(f[6])
            return ws._mem.hex()
        ws._mem[:] = bytes.fromhex(f[6])
        return read(ws, u)
    if f[0] == "E":
        ws = rt.W.ws = rt.Storage([rt.Item("x", rt.Edited(f[4], f[2] == "1", f[3] == "1"))], comma=f[3] == "1")
        (ws.rounded if f[1] == "1" else ws).x = val(f[5])
        return ws._mem.hex()
    if "tree" in f[0] or f[0] in ("round_to", "as_picture", "as_picture_rounded", "within"):
        i = iter(f[1 if "tree" in f[0] else 3 :])

        def go():
            t = next(i)
            if t not in "+-*/~q":
                return val(t)
            x = go()
            if t in "~q":
                return -x if t == "~" else rt.sqrt(x)
            y = go()
            return x + y if t == "+" else x - y if t == "-" else x * y if t == "*" else rt.div(x, y)

        if f[0] == "round_to":
            return text(rt.round_to(go(), int(f[1]), f[2]))
        if f[0] == "within":
            return text(rt.within(go(), int(f[1])))
        if f[0][:2] == "as":
            return text(getattr(rt, f[0])(go(), int(f[1]), int(f[2])))
        return text(go()) if f[0] == "tree" else order(go(), go())
    a = [val(x) for x in f[1:]]
    if f[0] == "draw":
        ws = rt.W.ws = rt.Storage([rt.Item("x", rt.Num(18))])
        out = ""
        rt.draw(ws.ref.x, a[0])
        for _ in range(40):
            out += text(ws.x) + " "
            rt.draw(ws.ref.x, None)
        return out
    if f[0] == "cmp":
        x, y = a
        return order(x, y) + "".join(str(b).lower() for b in (x == y, x != y, x < y, x <= y, x > y, x >= y))
    own = dict(
        add=lambda x, y: x + y, sub=lambda x, y: x - y, mul=lambda x, y: x * y, neg=lambda x: -x, chain=lambda p, q, r, s: rt.div(p + q, r) * s - rt.div(q, p)
    )
    if f[0] == "drawn" and f[1] == "2147483647e0":
        return "1e0/0"  # a Decimal in Python, a whole number in the model, which decides
    return text((own.get(f[0]) or REALS.get(f[0]) or getattr(rt, f[0]))(*a))


def answers(cases, lean):
    """The answers of each side, in the order of the cases."""
    classes = compiled(Path(__file__).with_name("NumbersRun.java"))
    with tempfile.TemporaryDirectory() as folder:
        given = Path(folder, "in")
        given.write_text("\n".join(cases) + "\n", "latin-1", newline="\n")
        commands = {"Java": ["java", "-cp", str(classes), "cobol.NumbersRun", str(given), f"{folder}/Java"]}
        if lean:
            subprocess.run(["lake", "build", "numbersrun"], cwd=paths.LEAN, check=True, stdout=subprocess.DEVNULL)
            commands["Lean"] = [str(paths.LEAN / ".lake/build/bin/numbersrun"), str(given), f"{folder}/Lean"]
        running = [subprocess.Popen(c, stderr=subprocess.PIPE, text=True, env=JAVA_ENVIRONMENT) for c in commands.values()]
        wanted = [tried(lambda c=c: python(c)) for c in cases]
        for p in running:
            errors = p.communicate()[1]
            if p.returncode:
                sys.exit(f"A side failed: {errors}")
        return wanted, {who: Path(folder, who).read_text("latin-1").split("\n")[:-1] for who in commands}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cases", type=int, nargs="?", default=20000)
    parser.add_argument("seed", type=int, nargs="?", default=1)
    parser.add_argument("--lean", action="store_true")
    options = parser.parse_args()
    rnd = numbers_cases.rnd
    rnd.seed(options.seed)
    cases = [rnd.choice(numbers_cases.MAKERS)() for _ in range(options.cases)] + [numbers_cases.draw() for _ in range(options.cases // 1000)]
    wanted, got = answers(cases, options.lean)
    count = collections.Counter(c.split(" ")[0] for c in cases)
    bad = collections.Counter()
    for who, lines in got.items():
        for case, x, y in zip(cases, wanted, lines, strict=True):
            if x != y:
                bad[f"{who} {case.split(' ')[0]}"] += 1
                if bad[f"{who} {case.split(' ')[0]}"] <= 6:
                    print(f"DIFFERENT {who}: {case}\n   Python {x}\n   {who:6} {y}")
    print(f"{len(cases)} cases, {sum('model' in x for x in wanted)} outside the model, differences with Python: {dict(bad) or 0}")
    print(" ", ", ".join(f"{k} {n}" for k, n in sorted(count.items())))
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
