"""The numbers of the Java library against GnuCOBOL 3.1.2: bytes of the fields, DISPLAY, IS NUMERIC and comparisons.

uv run python checks/numbers_vs_cobol.py [programs] [cases per program] [seed]

A case where the library stops (code 77) is counted, not compared."""

import collections
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numbers_cobol_program
from java_library import compiled
from numbers_cases import rnd

from cobolean.targets import JAVA_ENVIRONMENT


def cobol(p, folder):
    """The answer of GnuCOBOL to each case."""
    Path(folder, "t.cbl").write_text(p.text())
    c = subprocess.run(["cobc", "-x", "-w", "-free", "-o", "t", "t.cbl"], capture_output=True, text=True, cwd=folder)
    if c.returncode:
        sys.exit("cobc: " + c.stderr[:1500])
    return subprocess.run([f"{folder}/t"], capture_output=True).stdout.decode("latin-1").split("~~#")


def one(p, classes):
    """The answers of GnuCOBOL and of Java to the cases of a program."""
    with tempfile.TemporaryDirectory() as folder:
        c = cobol(p, folder)
        Path(folder, "in").write_text("\n".join(j for j, _ in p.cases) + "\n")
        command = ["java", "-Xshare:auto", "-cp", str(classes), "cobol.NumbersRun", f"{folder}/in", f"{folder}/out"]
        subprocess.run(command, check=True, stderr=subprocess.DEVNULL, env=JAVA_ENVIRONMENT)
        return c, Path(folder, "out").read_text("latin-1").split("\n")


def compare_load(case, x, y):
    """(what differs, whether Java stops) for a field read in several ways."""
    f = case.split(" ")
    value, shown, digits, numeric, *_ = y.split("|")
    shown, digits = (t if t == "model" else bytes.fromhex(t).decode("latin-1") for t in (shown, digits))
    value, scale, parts = value.split("/")[0], int(f[3]), {}
    if numeric != "model":
        parts["numeric"] = x[:1] == ("Y" if numeric == "true" else "N")
    if shown != "model":
        parts["show"] = x[1:].startswith(f"<{shown}>")
    if "[" in x and digits != "model":
        parts["digits"] = x.split("[", 1)[1][:40] == digits.ljust(40)
    if value != "model" and value[0] not in "rR":  # "r": bytes that are no digits, that texts_vs_python.py compares
        v, e = map(int, value.split("e"))
        v *= 10 ** (scale - e)
        w = str(abs(v)).rjust(38, "0")
        parts["value"] = x.endswith(("-" if v < 0 else "+") + w[: 38 - scale] + ("." + w[38 - scale :] if scale else ""))
    return ",".join(a for a, same in parts.items() if not same), "model" in (value, shown, numeric) or digits == "model" and f[5] != "comp5"


def same(kind, mode, x, y):
    """Does GnuCOBOL (x) agree with Java (y)?"""
    if kind == "text":
        return x == y
    if kind == "cmp":
        return [t == "T" for t in x] == [b == "true" for b in re.findall("true|false", y)]
    if kind == "calc" and y == "size":
        return x[0] == ("!" if "checked" in mode else ".")  # without ON SIZE ERROR, nothing changes
    if y == "size":
        return False
    return x == ("." if kind == "calc" else "") + bytes.fromhex(y).decode("latin-1")


def main():
    programs, cases, seed = (int(a) for a in [*sys.argv[1:], *["40", "250", "1"][len(sys.argv) - 1 :]])
    rnd.seed(seed)
    numbers_cobol_program.prepare(programs)
    classes = compiled(Path(__file__).with_name("NumbersRun.java"))
    count, stop, gaps = collections.Counter(), collections.Counter(), collections.defaultdict(list)
    built = [numbers_cobol_program.build(cases) for _ in range(programs)]
    with ThreadPoolExecutor(4) as pool:
        for p, (c, j) in zip(built, pool.map(lambda p: one(p, classes), built), strict=True):
            if len(c) != len(p.cases) + 1:
                sys.exit(f"{len(c)} answers for {len(p.cases)} cases")
            for (case, (kind, _)), x, y in zip(p.cases, c, j, strict=False):
                f = case.split(" ")
                name = f[0] + (" " + f[6] if f[0] == "G" else "")
                count[name] += 1
                if kind == "load":
                    differs, stopped = compare_load(case, x, y)
                    stop[name] += stopped
                    if differs:
                        gaps[f"{name} {differs}"].append((case, x, y))
                elif y == "model" or kind == "text" and y == "size":  # a division by zero in an IF stops too
                    stop[name] += 1
                elif not same(kind, f[1], x, y):
                    gaps[name].append((case, x, y))
    for name, found in gaps.items():
        print("DIFFERENT", name, len(found))
        for case, x, y in found[:8]:
            print(f"   {case}\n      GnuCOBOL {x!r}\n      Java     {y}")
    print(f"{sum(count.values())} cases, {sum(stop.values())} stops, differences: {sum(map(len, gaps.values()))}")
    print("  " + ", ".join(f"{k} {n}" + (f" ({stop[k]} stops)" if stop[k] else "") for k, n in sorted(count.items())))
    return bool(gaps)


if __name__ == "__main__":
    sys.exit(main())
