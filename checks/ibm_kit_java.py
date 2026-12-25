"""Run the IBM test kit on the Java library, and compare with Python and with the values the kit expects.

    uv run python checks/ibm_kit_java.py [--arith COMPAT|EXTEND] [--programs KARI,KEDI] [--keep FOLDER] [--report report.json]

For each program, the same translation is written in Python and in Java and run in two empty folders with the same input. The bytes
displayed, the return code and the content of every file written are compared. Then each test of the kit is compared with its expected
value, which comes from the model.

Nothing here ran on z/OS: agreeing with the model does not confirm anything on a mainframe.
The forms that the IBM mode refuses are translated all the same (guess=True) and counted apart.
Return code: 0 if Java and Python agree everywhere, 1 if not, 3 if a program could not be written or compiled in Java."""

import argparse
import collections
import concurrent.futures
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from java_library import compiled

from cobolean import java_writer, paths, python_writer
from cobolean.dialect import Ibm
from cobolean.loading import ReadOptions, tokens
from cobolean.parser import parse
from cobolean.targets import JAVA_ENVIRONMENT

KIT = Path(__file__).resolve().parent.parent / "ibm-kit"
IDENTICAL, DIFFERENT, ENDLESS = "identical", "different", "endless"
REFUSED, NOT_WRITTEN, NOT_COMPILED = "refused by the translator", "refused by the Java writer", "refused by javac"
STATES = (IDENTICAL, DIFFERENT, REFUSED, NOT_WRITTEN, NOT_COMPILED, ENDLESS)


def expected_values(arith):
    """{test: lines}, read by the kit itself so that both sides use the same rules."""
    spec = importlib.util.spec_from_file_location("compare", KIT / "compare.py")
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit, flat(kit.expected_values(arith))


def flat(programs):
    """The tests of all the programs together: their names are unique."""
    return {test: value for tests in programs.values() for test, value in tests.items()}


def execute(command, folder, given, env):
    """(return code, screen, files, errors), or None when the program does not end."""
    folder.mkdir()
    try:
        r = subprocess.run(command, cwd=folder, input=given, capture_output=True, env=env, timeout=120)
    except subprocess.TimeoutExpired:
        return None
    files = {str(f.relative_to(folder)): f.read_bytes() for f in sorted(folder.rglob("*")) if f.is_file()}
    return r.returncode, r.stdout, files, r.stderr.decode("latin-1").strip()


def translate(source, work, arith):
    """(state or None, detail, what the IBM mode refuses)"""

    def program(guess):
        return parse(tokens(source, ReadOptions(free=False, ibm=arith)), None, Ibm(arith, guess=guess))

    try:
        refusals = [str(i) for i in program(False).issues]
        p = program(True)
        if p.issues:
            return REFUSED, str(p.issues[0]), refusals
        (work / "py" / f"{source.stem}.py").write_text(python_writer.generate(p), encoding="utf-8")
    except Exception as e:
        return REFUSED, str(e), []
    try:
        (work / "java" / f"{source.stem}.java").write_text(java_writer.Gen(program(True), source.stem).program(source.name), encoding="utf-8")
    except Exception as e:
        return NOT_WRITTEN, f"{type(e).__name__} {e}", refusals
    return None, "", refusals


def compile_all(alive, states, work, library):
    """javac gives all the errors at once: the programs at fault are taken out and the others compiled again."""
    command = ["javac", "-nowarn", "-encoding", "UTF-8", "-J-Xss16m", "-cp", str(library), "-d", str(work / "classes")]
    while alive:
        r = subprocess.run([*command, *(str(work / "java" / f"{f.stem}.java") for f in alive)], capture_output=True, text=True, env=JAVA_ENVIRONMENT)
        if not r.returncode:
            return
        errors = {m[1]: m[2] for m in reversed(list(re.finditer(r"(\w+)\.java:\d+: error: (.*(?:\n.*)?)", r.stderr)))}
        if not errors:
            sys.exit(r.stderr[-3000:])
        for f in [f for f in alive if f.stem in errors]:
            states[f] = (NOT_COMPILED, errors[f.stem], states[f][2])
            alive.remove(f)


def play(source, work, library):
    """(state, detail, result of Java) of a program run in both languages."""
    given = source.with_suffix(".in").read_bytes() if source.with_suffix(".in").exists() else b""
    python_env = {"PYTHONPATH": str(paths.PYTHON_RUNTIME), "PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1"}
    java = ["java", "-Xss64m", "-XX:TieredStopAtLevel=1", "-cp", f"{library}:{work / 'classes'}", source.stem]
    p = execute([sys.executable, str(work / "py" / f"{source.stem}.py")], work / "a" / source.stem, given, python_env)
    j = execute(java, work / "b" / source.stem, given, JAVA_ENVIRONMENT)
    if p is None or j is None:
        return ENDLESS, "Python" if p is None else "Java", j
    if p[:3] == j[:3]:
        return IDENTICAL, "", j
    what = "return code" if p[0] != j[0] else "screen" if p[1] != j[1] else "files"
    a, b = p[1].split(b"\n"), j[1].split(b"\n")
    i = next((i for i, (x, y) in enumerate(zip(a, b, strict=False)) if x != y), min(len(a), len(b)))
    return DIFFERENT, f"{what}; Python {p[0]} {a[i : i + 1]} {p[3][-90:]!r} | Java {j[0]} {b[i : i + 1]} {j[3][-90:]!r}", j


def compare_tests(programs, results, kit, expected):
    """Count the tests of the kit by family, and list the ones where Java does not give the expected value."""
    total, gaps = collections.defaultdict(collections.Counter), []
    for f in programs:
        ours = flat(kit.parse_results(results[f][1].decode("latin-1").split("\n"))[0]) if results.get(f) else {}
        text = f.read_text(encoding="latin-1").replace("*TEST", "\n*TEST")
        names = {line.split()[1] for line in text.split("\n") if line.startswith("*TEST ")}
        for t in sorted((names | ours.keys()) & expected.keys()):
            state = "absent" if t not in ours else "as expected" if ours[t] == expected[t] else "not as expected"
            total[t[:3]][state] += 1
            total["total"][state] += 1
            if state == "not as expected":
                gaps.append((t, ours[t], expected[t]))
    return total, gaps


def show(arith, states, results, total, gaps):
    count = collections.Counter(state for state, _, _ in states.values())
    print(f"Programs, ARITH({arith}): {len(states)}; " + ", ".join(f"{count[s]} {s}" for s in STATES if count[s]))
    stops = sum(states[f][0] == IDENTICAL and r[0] == 77 for f, r in results.items() if r)
    print(f"{stops} of the identical programs stop with code 77 in both languages")
    for f, (state, detail, _) in states.items():
        if state != IDENTICAL:
            print(f"  {f.stem}: {state}, {detail}")
    print("\nTests of the kit, output of Java:")
    for family in sorted(total):
        print(f"  {family} {dict(total[family])}")
    for test, value, wanted in gaps[:40]:
        print(f"  {test} Java {value} expected {wanted}")
    return count


def run(options, work):
    kit, expected = expected_values(options.arith)
    library = compiled()
    starts = tuple(x for x in options.programs.split(",") if x)
    programs = [f for f in sorted((KIT / "programs").glob("*.cbl")) if not starts or f.stem.startswith(starts)]
    states = {f: translate(f, work, options.arith) for f in programs}
    alive = [f for f in programs if states[f][0] is None]
    compile_all(alive, states, work, library)
    results = {}
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as pool:
        for f, (state, detail, result) in zip(alive, pool.map(lambda f: play(f, work, library), alive), strict=True):
            states[f] = (state, detail, states[f][2])
            results[f] = result
    total, gaps = compare_tests(programs, results, kit, expected)
    count = show(options.arith, states, results, total, gaps)
    if options.report:
        rows = {f.stem: {"state": s, "detail": d, "refused_by_the_ibm_mode": x} for f, (s, d, x) in states.items()}
        report = {"arith": options.arith, "programs": rows, "tests": {k: dict(v) for k, v in total.items()}, "gaps": gaps}
        options.report.write_text(json.dumps(report, indent=1), encoding="utf-8")
    return 3 if count[NOT_WRITTEN] or count[NOT_COMPILED] else int(bool(count[DIFFERENT] or count[ENDLESS] or gaps))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--arith", default="COMPAT", choices=["COMPAT", "EXTEND"])
    parser.add_argument("--programs", default="", help="first letters of names, separated by commas")
    parser.add_argument("--keep", type=Path, help="a folder that must not exist yet, for the files of the run")
    parser.add_argument("--report", type=Path)
    options = parser.parse_args()
    work = options.keep.resolve() if options.keep else Path(tempfile.mkdtemp())
    if options.keep:
        work.mkdir(parents=True)
    for name in ("py", "java", "classes", "a", "b"):
        (work / name).mkdir()
    try:
        return run(options, work)
    finally:
        if not options.keep:
            shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
