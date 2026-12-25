"""Build the kit: COBOL programs, results expected by the Lean model, JCL.

    python3 tools/generate.py [--cobolean REPOSITORY] [--output KIT_FOLDER]

The expected value is what the Lean semantics gives when it runs; the Python library must give the same, otherwise we stop.
A test that the model refuses or stops is "recorded": run by IBM, without an expected value."""

import argparse
import collections
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROLOGUE = """IDENTIFICATION DIVISION.
PROGRAM-ID. {name}.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 HXI PIC X(16).
01 HXT PIC X(7).
01 HXN PIC 9(4).
01 HXK PIC 9(4).
01 HXO PIC 9(4).
01 HXQ PIC 9(4).
01 HXR PIC 9(4).
01 HXD PIC X(16) VALUE '0123456789ABCDEF'.
01 HXS PIC X(32)."""

HEX_PARAGRAPH = """HEXA.
MOVE SPACES TO HXS
PERFORM VARYING HXK FROM 1 BY 1 UNTIL HXK > HXN
MOVE FUNCTION ORD(HXI(HXK:1)) TO HXO
SUBTRACT 1 FROM HXO
DIVIDE HXO BY 16 GIVING HXQ REMAINDER HXR
ADD 1 TO HXQ
ADD 1 TO HXR
COMPUTE HXO = HXK * 2
MOVE HXD(HXR:1) TO HXS(HXO:1)
SUBTRACT 1 FROM HXO
MOVE HXD(HXQ:1) TO HXS(HXO:1)
END-PERFORM
DISPLAY HXT ' ' HXS."""


def fixed_format(line, area_a):
    """Fixed format, columns 8 to 72; cuts between two words, never inside a literal."""
    margin = 7 if area_a else 11
    out, current = [], ""
    for m in re.findall(r"(?:'[^']*'|[^\s'])+", line):
        if current and margin + len(current) + 1 + len(m) > 72:
            out.append(" " * margin + current)
            current, margin = m, 15
        else:
            current = f"{current} {m}" if current else m
    out.append(" " * margin + current)
    assert all(len(x) <= 72 for x in out), out
    return out


def program_text(name, tests):
    src = []
    area_a = r"(01|IDENT|PROGRAM|DATA|WORKING|PROCEDURE|ENVIR|INPUT-O|FILE|FD|SD |LINKAGE|LOCAL-S|END PROGRAM|MAIN\.|PAR-\d\.$|HEXA\.)"
    A = lambda t: [src.extend(fixed_format(x, bool(re.match(area_a, x)))) for x in t]
    if tests[0].source:
        A(tests[0].source.strip().split("\n"))
        return "\n".join(src) + "\n"
    A(PROLOGUE.format(name=name).split("\n"))
    for k, t in enumerate(tests):
        A([x.replace("@", f"-{k}") for x in t.data])
    A(["PROCEDURE DIVISION.", "MAIN."])
    A([f"DISPLAY '*START {name}'."])
    for k, t in enumerate(tests):
        src.append(f"      *TEST {t.ident}")  # mark that run.sh uses to remove a test that ends the program
        # in a statement, # only stands for the identifier of the test
        A([x.replace("@", f"-{k}").replace("'#", "'" + t.ident) for x in t.code[:-1] + [t.code[-1] + "."]])
    src.append("      *ENDTESTS")
    A([f"DISPLAY '*END {name}'" + "." * tests[0].no_stop] + ["STOP RUN."] * (not tests[0].no_stop))
    if any("PERFORM HEXA" in t.code for t in tests):
        A(HEX_PARAGRAPH.split("\n"))
    return "\n".join(src) + "\n"


class Model:
    """`digits` replaces the limit of 30 or 31 digits, to choose the tests that see it."""

    def __init__(self, repository, arith, digits=None):
        self.arith, self.repository, self.digits = arith, repository, digits

    def analyze(self, src, guess=True):
        """(program, refused lines, message). `guess`: also keep the cases the translator refuses for lack of a source on z/OS, that a mainframe will settle."""
        from cobolean import dialect, lexer, parser, source

        d = type("Limited", (dialect.Ibm,), {"carried": self.digits})(self.arith, guess=guess) if self.digits else dialect.Ibm(self.arith, guess=guess)
        try:
            p = parser.parse(lexer.tokenize(src, False), None, d)
        except source.Unsupported as e:
            return None, [(e.line, str(e))]
        return p, [(i.line, str(i)) for i in p.issues]

    def translate(self, p):
        from cobolean import python_writer

        return python_writer.generate(p)

    def python(self, p, folder, typed="", prelude=""):
        """`prelude`: code run first, to change the cobolrt library."""
        f = Path(folder) / "p.py"
        f.write_text(prelude + self.translate(p))
        r = subprocess.run(
            [sys.executable, str(f)],
            capture_output=True,
            env={**os.environ, "PYTHONPATH": str(self.repository / "runtimes/python")},
            input=typed.encode(),
            cwd=folder,
        )
        return r.returncode, r.stdout.decode("latin-1"), r.stderr.decode("latin-1")


def sort_out(tests, models, name="TRIAL"):
    """Separate the tests that every model accepts (COMPAT and EXTEND) from the others."""
    kept, rejected = list(tests), []
    for mod in models:
        while kept:
            src = program_text(name, kept)
            p, refusal = mod.analyze(src)
            if refusal:
                names = src.split("\n")
                bad = set()
                for li, msg in refusal:
                    # the -k suffix of the names, or the closest identifier, tells which test it is
                    k = None
                    for j in list(range(li - 1, -1, -1))[:40] + list(range(li, min(li + 8, len(names)))):
                        c = re.search(r"\b[A-Z]\d?-(\d+)\b", names[j]) if 0 <= j < len(names) else None
                        if c:
                            k = int(c[1])
                            break
                    if k is None:
                        raise SystemExit(f"unexpected refusal: {msg}\n{names[li - 1]}")
                    if k not in bad:
                        kept[k].refusal = msg.split(": ", 1)[1]
                    bad.add(k)
                rejected += [kept[k] for k in bad]
                kept = [t for k, t in enumerate(kept) if k not in bad]
                continue
            with tempfile.TemporaryDirectory() as w:
                code, out, err = mod.python(p, w)
            if code == 0:
                break
            if code != 77:
                raise SystemExit(f"code {code} : {err[-500:]}")
            done = {x.split()[0] for x in out.split("\n") if x.strip()}
            k = max((i for i, t in enumerate(kept) if t.ident in done), default=-1) + 1
            with tempfile.TemporaryDirectory() as w:  # alone, the test at fault must fail too
                if mod.python(mod.analyze(program_text(name, [kept[k]]))[0], w)[0] != 77:
                    raise SystemExit(f"{kept[k - 1].ident} disturbs {kept[k].ident} : {err}")
            kept[k].refusal = "at run time, " + err.strip().split("OUT OF MODEL: ")[-1].split("\n")[0]
            rejected.append(kept.pop(k))
    return kept, rejected


def select_tests(tests, count, repository):
    """Among `tests` (accepted), first those whose result changes between 30 digits, 31 and no limit."""

    def screen(x):
        i, n = x
        m = Model(repository, "COMPAT", n)
        with tempfile.TemporaryDirectory() as w:
            code, out, err = m.python(m.analyze(program_text("TRIAL", tests[i : i + 100]))[0], w)
        return n, dict((l[:7], l) for l in out.split("\n"))

    v = {30: {}, 31: {}, 400: {}}
    with ThreadPoolExecutor(4) as pool:
        for n, d in pool.map(screen, [(i, n) for n in v for i in range(0, len(tests), 100)]):
            v[n].update(d)
    g = lambda t: [v[n].get(t.ident) for n in v]
    a = [t for t in tests if len(set(g(t))) == 3]
    b = [t for t in tests if g(t)[0] != g(t)[1] and t not in a]
    c = [t for t in tests if t not in a and t not in b and g(t)[1] != g(t)[2]]
    d = [t for t in tests if t not in a and t not in b and t not in c]
    print(f"    {len(a) + len(b)} tests tell 30 and 31 digits apart, {len(c)} a limit from no limit")
    return sorted((a + b + c + d)[:count], key=lambda t: t.ident)


def undecided_literals(programs, repository):
    """{test: reason} for the tests whose result depends on how the digits of a literal are counted, which no public source settles.
    They stay in their program, without an expected value. The translator refuses their statement when it does not guess."""
    found = {}
    for arith in ("COMPAT", "EXTEND"):
        for _, src in programs:
            marks = [(i, l.split()[1]) for i, l in enumerate(src.split("\n"), 1) if l.startswith("      *TEST ")]
            for line, message in Model(repository, arith).analyze(src, guess=False)[1]:
                if "literal" in message and marks:
                    found[max(m for m in marks if m[0] < line)[1]] = message.split(": ", 1)[1]
    return found


def workshop():
    """The folder where Lean compiles its sources."""
    from cobolean import proving

    return proving.workshop()


def lean(programs, mod):
    """Run the Lean semantics. programs: [(name, source, input)] -> {name: screen}"""
    from cobolean import lean_writer

    env = {**os.environ}
    env["LEAN_PATH"] = subprocess.run(["lake", "env", "printenv", "LEAN_PATH"], cwd=workshop(), capture_output=True, text=True, check=True).stdout.strip()
    out = {}
    with tempfile.TemporaryDirectory() as w:
        w = Path(w)

        def one(x):
            name, src, typed = x
            d = w / name
            d.mkdir()
            for f, x in (("stdin", typed), ("dirs", ""), ("lib", "")):
                (d / f).write_text(x)
            p, refusal = mod.analyze(src)
            assert not refusal, refusal
            (d / "p.lean").write_text(
                "import LeanRun\nset_option maxRecDepth 100000\nset_option maxHeartbeats 0\n\n"
                + lean_writer.Emit(p).program("P")
                + f'\n\n#eval LeanRun.go P.cob "{d}" []\n'
            )
            r = subprocess.run(["lean", "--tstack=1000000", str(d / "p.lean")], capture_output=True, text=True, env=env)
            s = (d / "status").read_text() if (d / "status").exists() else r.stdout + r.stderr
            if s != "ok 0":
                raise SystemExit(f"Lean, {name}: {s[:600]}")
            return name, (d / "screen").read_bytes().decode("latin-1")

        with ThreadPoolExecutor(4) as pool:
            out = dict(pool.map(one, programs))
    return out


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--cobolean", type=Path, default=HERE.parent.parent, help="folder of the Cobolean repository (by default, the one that contains this kit)")
    a.add_argument("--output", type=Path, default=HERE.parent)
    o = a.parse_args()
    repository = o.cobolean.resolve()
    sys.path[:0] = [str(HERE), str(HERE.parent), str(repository)]
    import families
    import whole_programs

    import compare
    import jcl

    models = [Model(repository, x) for x in ("COMPAT", "EXTEND")]
    subprocess.run(["lake", "build", "LeanRun"], cwd=workshop(), check=True, stdout=subprocess.DEVNULL)
    batches, recorded = [], []

    def prepare(R):
        ts = families.draw(R)
        for k, t in enumerate(ts, 1):
            t.ident = f"{R.code}{k:04d}"
        good, rejected = [], []
        for i in range(0, len(ts), R.batch):
            g, s = sort_out(ts[i : i + R.batch], models)
            good += g
            rejected += s
        if R.draws:  # frozen choice: a change to the model must not change the tests, otherwise the IBM results already obtained are lost
            fixes = json.loads((HERE / "selected.json").read_text()) if (HERE / "selected.json").exists() else {}
            good = [t for t in good if t.ident in set(fixes[R.code])] if R.code in fixes else select_tests(good, R.count, repository)
        return R, good, rejected

    with ThreadPoolExecutor(4) as pool:
        drawn = list(pool.map(prepare, families.RULES))
    for R, good, rejected in drawn:
        for i in range(0, len(good), R.batch):
            batches.append((f"K{R.code}{i // R.batch + 1:02d}", good[i : i + R.batch]))
        for t in rejected[:12]:
            recorded.append(t)
        print(
            f"{R.code} {len(good):5d} tests, {len(rejected):4d} outside the model",
            collections.Counter(re.sub(r"\d+", "n", t.refusal) for t in rejected).most_common(3),
            flush=True,
        )
    inputs = {n: e for n, _, e in families.specials()}
    batches = [(n, t) for n, t, _ in families.specials()] + batches
    G = whole_programs.every_program()
    files = {p.name: [vars(f) for f in p.files] for p in G if p.files}
    refused = {p.name: models[0].analyze(program_text(p.name, p.tests))[1] for p in G}
    batches += [(p.name, p.tests) for p in G if not refused[p.name]]
    for n, x in refused.items():
        if x:
            print(n, "outside the model, run without an expected value:", x[0][1])
    # only the tests whose answer depends on the order of the keys need EBCDIC: the others can be judged on an ASCII system too
    for p in G:
        if refused[p.name] or not any(t.needs for t in p.tests):
            continue
        with tempfile.TemporaryDirectory() as w, tempfile.TemporaryDirectory() as v:
            q = models[0].analyze(program_text(p.name, p.tests))[0]
            a, b = (
                compare.parse_results(models[0].python(q, d, prelude=x)[1].split("\n"))[0][p.name]
                for d, x in ((w, ""), (v, "import cobolrt\ncobolrt._order = bytes\n"))
            )
        for t in p.tests:
            t.needs = ("ebcdic", "order", "status") if a[t.ident] != b.get(t.ident) else ()
        print(p.name, sum(bool(t.needs) for t in p.tests), "tests depend on the EBCDIC order out of", len(p.tests))
    ex = families.explorations()
    for k, t in enumerate(ex, 1):
        t.ident, t.rule = f"XPL{k:04d}", "XPL"
    ri = families.risks()
    for k, t in enumerate(ri, 1):
        t.ident, t.rule = f"RIS{k:04d}", "RIS"
    lx = [(f"KXPL{i // 10 + 1:02d}", ex[i : i + 10]) for i in range(0, len(ex), 10)]
    lx += [(f"KREL{i // 20 + 1:02d}", recorded[i : i + 20]) for i in range(0, len(recorded), 20)]
    lx += [(f"KRIS{k:02d}", [t]) for k, t in enumerate(ri, 1)]
    safe, isolated = families.measurements()
    for k, t in enumerate(safe, 1):
        t.ident, t.rule = f"MES{k:04d}", "MES"
    for k, t in enumerate(isolated, 501):
        t.ident, t.rule = f"MES{k:04d}", "MES"
    lx += [(f"KMES{i // 10 + 1:02d}", safe[i : i + 10]) for i in range(0, len(safe), 10)] + [(f"KMSI{k:02d}", [t]) for k, t in enumerate(isolated, 1)]
    for n, t, f in families.lengths(900) + families.names():
        lx.append((n, [t]))
        files[n] = f
    invalid = families.invalid_numbers()
    for k, t in enumerate(invalid, 1):
        t.ident, t.rule = f"INV{k:04d}", "INV"
    lx += [(f"KINV{k:02d}", [t]) for k, t in enumerate(invalid, 1)]
    for p in G:
        for t in p.tests:
            t.refusal = refused[p.name][0][1] if refused[p.name] else ""
    lx += [(p.name, p.tests) for p in G if refused[p.name]]
    src = {n: program_text(n, ts) for n, ts in batches + lx}
    expected = {}
    for mod in models:
        L = lean([(n, src[n], inputs.get(n, "")) for n, _ in batches], mod)

        def py(n):
            with tempfile.TemporaryDirectory() as w:
                return n, mod.python(mod.analyze(src[n])[0], w, inputs.get(n, ""))

        with ThreadPoolExecutor(4) as pool:
            P = dict(pool.map(py, [n for n, _ in batches]))
        for n, _ in batches:
            if P[n][1] != L[n] or P[n][0]:
                raise SystemExit(f"Python and Lean differ: {n} {[x for x in zip(P[n][1].split(chr(10)), L[n].split(chr(10))) if x[0] != x[1]][:5]}")
        expected[mod.arith] = L
        print(f"ARITH({mod.arith}): Lean and Python agree on {len(batches)} programs", flush=True)
    K = o.output
    for d in ("programs", "expected", "zos"):
        shutil.rmtree(K / d, ignore_errors=True)
        (K / d).mkdir(parents=True)
    for n, s in src.items():
        s.encode("ascii")
        (K / "programs" / f"{n}.cbl").write_text(s)
    for n, e in inputs.items():
        if e:
            (K / "programs" / f"{n}.in").write_text(e)
    silenced = undecided_literals([(n, src[n]) for n, _ in batches], repository)
    for t in (t for _, ts in batches for t in ts):
        t.refusal = silenced.get(t.ident, "")
    for x, L in expected.items():
        (K / "expected" / f"{x}.txt").write_text(
            "\n".join(l for l in "".join(L[n] for n, _ in batches).split("\n") if l[:7] not in silenced), encoding="latin-1"
        )
    fingerprint = hashlib.sha256(
        "".join(
            p.read_text(encoding="latin-1")
            for p in [repository / "cobolean" / f"{x}.py" for x in ("conditional", "copying", "dialect", "lean_writer", "lexer", "lines", "python_writer", "source", "source_format")]
            + sorted(repository.glob("cobolean/parser/*.py"))
            + sorted(repository.glob("lean/Cobol/*.lean"))
            + [repository / "runtimes/python/cobolrt.py"]
        ).encode()
    ).hexdigest()[:12]
    json.dump(
        {
            "model": fingerprint,
            "rules": {
                "SON": "Data representation (probe)",
                "ACC": "ACCEPT",
                "VAL": "Real IBM values already published",
                "FIC": "Sequential file and FILE STATUS codes",
                **{R.code: R.name for R in families.RULES},
                **{c: x[0] for c, x in whole_programs.RULES.items()},
            },
            "tests": {t.ident: {"program": n, "title": t.title, "needs": t.needs} for n, ts in batches for t in ts if t.ident not in silenced},
            "recorded": {
                t.ident: {"program": n, "title": t.title, "refusal": getattr(t, "refusal", "")}
                for n, ts in lx + batches
                for t in ts
                if n in dict(lx) or t.ident in silenced
            },
            "files": {"KFIC01": [{"dd": "FICA", "length": 20, "key": (), "alternate": ()}], **files},
            "programs": [n for n, _ in batches + lx],
        },
        open(K / "catalog.json", "w"),
        ensure_ascii=False,
        indent=0,
    )
    jobs = jcl.write_jobs(jcl.Settings())
    import mutants

    d = {
        "@N@": f"{sum(len(t) for _, t in batches) - len(silenced):,}",
        "@X@": str(sum(len(t) for _, t in lx) + len(silenced)),
        "@T@": "\n".join(f"| `{f}` | {t} | {n} | {x} |" for f, t, n, x in jobs),
        "@M@": str(len(mutants.MUTANTS)),
    }
    t = (HERE / "README.template.md").read_text(encoding="utf-8")
    for x, y in d.items():
        t = t.replace(x, y)
    (K / "README.md").write_text(t, encoding="utf-8")
    print(
        sum(len(t) for _, t in batches) - len(silenced),
        "tests compared,",
        sum(len(t) for _, t in lx) + len(silenced),
        "recorded,",
        len(src),
        "programs, model",
        fingerprint,
    )


if __name__ == "__main__":
    main()
