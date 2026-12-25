"""Test of the tests: small bugs put in Texts.java and Dates.java; texts_vs_python.py must see them.

uv run python checks/texts/texts_mutants.py [number] [seed]     (the mutants that survive are printed, to be read)"""

import os
import random
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import texts_vs_python as tp

SRC = tp.paths.JAVA_RUNTIME / "cobol"
SWAPS = [
    (" < ", " <= "),
    (" <= ", " < "),
    (" > ", " >= "),
    (" >= ", " > "),
    (" == ", " != "),
    (" != ", " == "),
    (" && ", " || "),
    (" || ", " && "),
    (" + 1", ""),
    (" - 1", ""),
    (" + ", " - "),
    (" - ", " + "),
    ("true", "false"),
    ("false", "true"),
    ("++", "--"),
    ("i--", "i++"),
    ("' '", "'0'"),
    ("'.'", "','"),
    (" += ", " -= "),
]


def places():
    for f in ("Texts.java", "Dates.java"):
        text = (SRC / f).read_text()
        for m in re.finditer(r"[^\n]+", text):
            line = m[0]
            if line.lstrip()[:2] in ("//", "/*", "* ", "*/") or "differs(" in line or "import" in line:
                continue
            code = line.split("//")[0]
            for a, b in SWAPS:
                for h in re.finditer(re.escape(a), code):
                    yield f, m.start() + h.start(), a, b


def javac(out, *files, cp=""):
    return subprocess.run(["javac", "-nowarn", "-XDuseUnsharedTable", "-cp", cp, "-d", out, *files], env=tp.JAVA_ENVIRONMENT, capture_output=True).returncode


def one(p):
    """Only the changed file is compiled again; its classes come before the others."""
    f, at, a, b = p
    with tempfile.TemporaryDirectory() as w:
        w = Path(w)
        t = (SRC / f).read_text()
        (w / f).write_text(t[:at] + b + t[at + len(a) :])
        where = (
            f"{f}:{t[:at].count(chr(10)) + 1}  {a.strip()} -> {b.strip() or '(nothing)'}   {t[t.rfind(chr(10), 0, at) + 1 : t.find(chr(10), at)].strip()[:110]}"
        )
        if javac(w / "lib", w / f, cp=str(BASE)):
            return "invalid", where
        try:
            n, bad = tp.compare(LINES, WANT, f"{w / 'lib'}:{BASE}", 8)
        except subprocess.TimeoutExpired:
            return "seen", where  # an endless loop
        # a stop that the original does not make counts as seen: nothing else in the tests would tell
        return ("seen" if bad or sum(v for k, v in n.items() if k[1] == "refused") != REFUSED else "SURVIVES"), where


if __name__ == "__main__":
    number, seed = int((sys.argv + ["80"])[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 1
    BASE = tp.compiled(tp.HERE / "TextsProbe.java")
    LINES, WANT = tp.prepare(500, 30000)
    n, bad = tp.compare(LINES, WANT, str(BASE))
    assert not bad
    REFUSED = sum(v for k, v in n.items() if k[1] == "refused")
    ps = list(places())
    random.Random(seed).shuffle(ps)
    print(len(ps), "possible bugs,", min(number, len(ps)), "tried")
    with ThreadPoolExecutor(os.cpu_count()) as ex:
        out = list(ex.map(one, ps[:number]))
    for k in ("seen", "invalid", "SURVIVES"):
        print(k, sum(o[0] == k for o in out))
    for o in out:
        if o[0] == "SURVIVES":
            print("  ", o[1])
