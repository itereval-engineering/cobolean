"""Compares the numbers of the Rust library with GnuCOBOL 3.1.2: bytes of the fields, DISPLAY, IS NUMERIC, comparisons.

    cargo build --release --example numbers
    python3 tests/numbers_gnucobol.py [programs] [cases per program] [seed]        (cobc must be installed; SHOWN=20 shows more)

A case that the library refuses (77) is counted, not compared.
"""

import collections
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from numbers_cases import PICTURES, Prog, picture, rnd

BIN = os.environ.get("NUMBERS_BIN", str(Path(__file__).resolve().parent.parent / "target/release/examples/numbers"))


def pictures(ps):
    """The edited PICTUREs that cobc accepts."""
    with tempfile.TemporaryDirectory() as w:
        Path(w, "t.cbl").write_text(
            "\n".join(
                ["IDENTIFICATION DIVISION.", "PROGRAM-ID. T.", "DATA DIVISION.", "WORKING-STORAGE SECTION."]
                + [f"01 E{i} PIC {p}." for i, p in enumerate(ps)]
                + ["PROCEDURE DIVISION.", *[f"MOVE 1 TO E{i}" for i in range(len(ps))], "STOP RUN."]
            )
            + "\n"
        )
        e = subprocess.run(["cobc", "-x", "-w", "-free", "-fsyntax-only", "t.cbl"], capture_output=True, text=True, cwd=w).stderr
    bad = {int(x) - 5 for x in re.findall(r"t\.cbl:(\d+): error", e)}
    bad |= {int(x) for x in re.findall(r"'E(\d+)'", e)}
    return [p for i, p in enumerate(ps) if i not in bad]


def build(cases):
    """A program with this number of cases."""
    p = Prog()
    make = [p.store] * 5 + [p.function] * 5 + [p.load] * 4 + [p.compare] + [p.remainder] + [p.edited] * 5
    while len(p.cases) < cases:
        rnd.choice(make)()
        p.code.append("DISPLAY '~~#' WITH NO ADVANCING")
    return p


def cobol(p, w):
    """The answer of GnuCOBOL to each case."""
    f = Path(w, "t.cbl")
    f.write_text(p.text())
    c = subprocess.run(["cobc", "-x", "-w", "-free", "-o", w + "/t", w + "/t.cbl"], capture_output=True, text=True, cwd=w)
    if c.returncode:
        sys.exit("cobc: " + c.stderr[:1500])
    return subprocess.run([w + "/t"], capture_output=True).stdout.decode("latin-1").split("~~#")


def one(p):
    """The answers of both sides to the cases of a program."""
    with tempfile.TemporaryDirectory() as w:
        c = cobol(p, w)
        Path(w, "in").write_text("\n".join(j for j, _ in p.cases) + "\n")
        subprocess.run([BIN, w + "/in", w + "/out"], check=True)
        return c, Path(w, "out").read_text("latin-1").replace("model*", "model").split("\n")


def judge_load(f, x, y):
    """What is wrong in the reading of raw bytes: IS NUMERIC, DISPLAY, digits, value."""
    value, show, digits, num = y.split("|")
    s = int(f[3])
    parts = {}
    if num != "model":
        parts["numeric"] = x[:1] == ("Y" if num == "true" else "N")
    if show != "model":
        parts["show"] = x[1:].startswith(f"<{show}>")
    if "[" in x and digits != "model":
        parts["digits"] = x.split("[")[1][:40] == digits.ljust(40)
    if value != "model":
        v, e = map(int, value.rstrip("i").split("e"))
        v *= 10 ** (s - e)
        w = str(abs(v)).rjust(38, "0")
        w = ("-" if v < 0 else "+") + w[: 38 - s] + ("." + w[38 - s :] if s else "")
        parts["value"] = x.endswith(w)
    return ",".join(a for a, right in parts.items() if not right)


def judge(f, kind, x, y):
    """Is the answer `y` of the library that of GnuCOBOL, `x`?"""
    if kind == "calc" and y == "size":
        return x[0] == ("!" if "checked" in f[1] else ".")  # without ON SIZE ERROR nothing changes
    if kind == "calc":
        return (x[0], x[1:]) == (".", bytes.fromhex(y).decode("latin-1"))
    if kind == "cmp":
        return [t == "T" for t in x] == [b == "true" for b in re.findall("true|false", y)]
    return y != "size" and x == bytes.fromhex(y).decode("latin-1")


def main():
    """Prints the differences, and fails if there are any."""
    programs, cases, seed = (int(a) for a in sys.argv[1:] + ["40", "250", "1"][len(sys.argv) - 1 :])
    rnd.seed(seed)
    PICTURES.extend(p.rstrip(",") for _ in range(1 + programs // 4) for p in pictures(pictures([picture() for _ in range(200)])))
    ps = [build(cases) for _ in range(programs)]
    count, stop, wrong = collections.Counter(), collections.Counter(), collections.defaultdict(list)
    with ThreadPoolExecutor(4) as pool:
        for p, (c, j) in zip(ps, pool.map(one, ps), strict=True):
            if len(c) != len(p.cases) + 1:
                sys.exit(f"{len(c)} answers for {len(p.cases)} cases")
            for (case, (kind, _)), x, y in zip(p.cases, c, j, strict=False):
                f = case.split(" ")
                name = f[0] + (" " + f[6] if f[0] == "G" else "")
                count[name] += 1
                if kind == "load":
                    stop[name] += "model" in (y.replace(y.split("|")[2], "") if f[5] == "comp5" else y)
                    if parts := judge_load(f, x, y):
                        wrong[f"{name} {parts}"].append((case, x, y))
                elif y == "model":
                    stop[name] += 1
                elif not judge(f, kind, x, y):
                    wrong[name].append((case, x, y))
    for name, examples in wrong.items():
        print("DIFFERENT", name, len(examples))
        for case, x, y in examples[: int(os.environ.get("SHOWN", "8"))]:
            print(f"   {case}\n      GnuCOBOL {x!r}\n      Rust     {y}")
    print(f"{sum(count.values())} cases, {sum(stop.values())} refused, different: {sum(map(len, wrong.values()))}")
    print("  " + ", ".join(f"{k} {n}" + (f" ({stop[k]} refused)" if stop[k] else "") for k, n in sorted(count.items())))
    return int(bool(wrong))


if __name__ == "__main__":
    sys.exit(main())
