"""Bugs planted in the Java that Cobolean writes: javac, the reader or Lean must refuse each one.

uv run python checks/java_mutants.py NUMBER OUTPUT...     (OUTPUT: a folder written by cobolean --target java --prove)"""

import collections
import random
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from cobolean import paths
from cobolean.targets import JAVA_ENVIRONMENT

READER = Path(tempfile.gettempdir()) / "cobolean-java2lean"
RULES = [
    (r"\.plus\(", ".minus("),
    (r"\.le\(", ".lt("),
    (r"\.gt\(", ".ge("),
    (r" == 0\b", " != 0"),
    (r" > 0\b", " >= 0"),
    (r"\.eq\(", ".ne("),
    (r"\.setRounded\(", ".set("),
    (r"\.set\(", ".setRounded("),
    (r"\.setCheckedRounded\(", ".setChecked("),
    (r"\.setChecked\(", ".set("),
    (r"fits\(\(\) -> (.*)\);", r"\1;"),
    (r"\((\d+)\)", lambda m: f"({int(m[1]) + 1})"),
    (r", (\d+)\)", lambda m: f", {int(m[1]) + 1})"),
    (r"signed\(\)\.", ""),
    (r'\("(\w+)", (\d+)', lambda m: f'("{m[1]}", {int(m[2]) + 1}'),
    (r"\.text\(", ".digits("),
    (r"\.show\(", ".text("),
    (r"&&", "||"),
    (r"\|\|", "&&"),
    (r"!(\w)", r"\1"),
    (r"SPACES", "ZEROS"),
    (r"\.comp3\(\)", ".comp()"),
    (r"\.comp\(\)", ""),
    (r"\.separateLeading\(\)", ".separateTrailing()"),
    (r"\.right\(\)", ""),
    (r"\.blankWhenZero\(\)", ""),
    (r"\.decimalComma\(\)", ""),
    (r"\.ibm\(\)", ""),
    (r"\.value\([^()]*\)", ""),
    (r"byAll\(", "by("),
    (r"\bby\(", "byAll("),
    (r'"leading"', '"all"'),
    (r"ascending\(", "descending("),
    (r"descending\(", "ascending("),
    (r"into\((\w+\.ref\(\)), [^,]*, ", r"into(\1, null, "),
    (r"WithDuplicates\(", "("),
    (r"\.optional\(\)", ""),
    (r"\.dynamic\(\)", ".random()"),
    (r"\.line\(\)", ""),
    (r"writeAfter\(", "writeBefore("),
    (r"sortUsing\(", "sortGiving("),
    (r"throw goBack\(\)", "throw stopRun()"),
    (r"throw goTo\(P_\w+\);", "return;"),
    (r"\bbreak;", "continue;"),
    (r"\bcontinue;", "break;"),
    (r"perform\((\w+), (\w+)\)", r"perform(\1, \1)"),
    (r'"(\w+)([^"\w]*)"', lambda m: f'"{m[1][:-1]}{m[2]}"'),
    (r"\.compareEbcdic\(", ".compare("),
    (r"\b(floor|intpart)\(", lambda m: {"floor": "intpart", "intpart": "floor"}[m[1]] + "("),
]


def lines(t, r):
    """Delete a simple statement, or exchange it with the next one."""
    content = t.split("\n")
    k = [i for i, x in enumerate(content) if re.match(r"\s+\w[\w.]*\(.*\);$", x) and "para(" not in x and "run(" not in x]
    i = r.choice(k)
    if i + 1 in k and content[i] != content[i + 1] and r.random() < 0.5:
        content[i], content[i + 1] = content[i + 1], content[i]
    else:
        del content[i]
    return "\n".join(content)


def attempt(a):
    """Who refuses the bug number k, and which rule made it."""
    k, src = a
    r, t = random.Random(k), src.read_text()
    n = t
    while n == t:
        if r.random() < 0.2:
            n, rule = lines(t, r), "statement"
        else:
            p, q = r.choice(RULES)
            if m := list(re.finditer(p, t)):
                m, rule = r.choice(m), p
                n = t[: m.start()] + re.sub(p, q, m[0], count=1) + t[m.end() :]
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / src.name
        f.write_text(n)
        x = subprocess.run(
            ["java", "-XX:TieredStopAtLevel=1", "-Xss64m", "-cp", READER, "Java2Lean", f, paths.JAVA_RUNTIME],
            capture_output=True,
            text=True,
            env=JAVA_ENVIRONMENT,
        )
        if x.returncode:
            return "javac" if "javac:" in x.stderr else "reader", rule
        content = src.with_suffix(".lean").read_text()
        i, j = content.rindex("/--", 0, content.index("def Prog.j0 ")), content.index("\ntheorem Prog.check")
        g = Path(d) / "M.lean"
        if content[i:j].strip() == x.stdout.strip():
            return "SAME PROGRAM", rule
        g.write_text(content[:i] + x.stdout + content[j:])
        y = subprocess.run(["lake", "env", "lean", g], cwd=paths.LEAN, capture_output=True, text=True)
        if y.returncode == 0:
            return "ACCEPTED", rule
        return "Lean" if "kernel_rfl" in y.stdout or "Prog.check" in y.stdout or "mismatch" in y.stdout or "error" in y.stdout else "other " + y.stdout[
            :100
        ], rule


if __name__ == "__main__":
    subprocess.run(["javac", "-d", READER, paths.READERS / "Java2Lean.java"], check=True, env=JAVA_ENVIRONMENT)
    progs = [next(Path(d).glob("*.java")) for d in sys.argv[2:]]
    n = int(sys.argv[1])
    with ThreadPoolExecutor(4) as ex:
        v = list(ex.map(attempt, [(k, progs[k % len(progs)]) for k in range(n)]))
    print(dict(collections.Counter(x for x, _ in v)))
    for k, (x, rule) in enumerate(v):
        if x not in ("javac", "reader", "Lean"):
            print(k, progs[k % len(progs)].name, x, rule)
