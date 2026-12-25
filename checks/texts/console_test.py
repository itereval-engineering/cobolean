"""DISPLAY, ACCEPT, clock, environment and arguments: one program in COBOL, Python and Java, on random inputs and a frozen clock.
Where Java stops (code 77), COBOL may do anything.

uv run python checks/texts/console_test.py [runs]     (needs GnuCOBOL 3.1.2 and libfaketime)"""

import collections
import os
import random
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from java_library import compiled

from cobolean import paths
from cobolean.targets import JAVA_ENVIRONMENT

RUNS = int((sys.argv + ["200"])[1])
FAKE = Path("/usr/lib/x86_64-linux-gnu/faketime/libfaketime.so.1")
FIELDS = [
    ("X5", "PIC X(5)", "Text(5)", 'text("X5", 5)'),
    ("J5", "PIC X(5) JUSTIFIED RIGHT", "Text(5, right=True)", 'text("J5", 5).right()'),
    ("N4", "PIC 9(4)", "Num(4)", 'num("N4", 4)'),
    ("S5", "PIC S9(3)V99", "Num(5, 2, signed=True)", 'num("S5", 5, 2).signed()'),
    ("P5", "PIC S9(5) COMP-3", 'Num(5, 0, signed=True, usage="comp3")', 'num("P5", 5).signed().comp3()'),
    ("B4", "PIC 9(4) COMP", 'Num(4, 0, usage="comp")', 'num("B4", 4).comp()'),
    ("T3", "PIC S9(3) SIGN TRAILING SEPARATE", 'Num(3, 0, signed=True, usage="sepT")', 'num("T3", 3).signed().separateTrailing()'),
]
CLOCKS = [
    ("DATE8", "DATE YYYYMMDD", 8),
    ("DATE6", "DATE", 6),
    ("DAY7", "DAY YYYYDDD", 7),
    ("DAY5", "DAY", 5),
    ("DAY-OF-WEEK", "DAY-OF-WEEK", 1),
    ("TIME", "TIME", 8),
]


def sources():
    cob = ["IDENTIFICATION DIVISION.", "PROGRAM-ID. P.", "DATA DIVISION.", "WORKING-STORAGE SECTION."] + [f"01 {n} {p}." for n, p, _, _ in FIELDS]
    cob += (
        ["01 E PIC X(20).", "01 C PIC X(30).", "01 A PIC X(6).", "01 K PIC 9(3).", "01 D PIC X(21)."]
        + [f"01 C{i} PIC X({n})." for i, (_, _, n) in enumerate(CLOCKS)]
        + ["PROCEDURE DIVISION."]
    )
    py = [
        "from cobolrt import *",
        "ws = Storage(["
        + ", ".join(
            [f'Item("{n}", {k})' for n, _, k, _ in FIELDS]
            + ['Item("E", Text(20)), Item("C", Text(30)), Item("A", Text(6)), Item("K", Num(3)), Item("D", Text(21))']
        )
        + "])",
        "def main():",
    ]
    ja = [f"static final {'Text' if n in ('X5', 'J5') else 'Num'} {n} = ws.{j};" for n, _, _, j in FIELDS]
    ja += [f'static final Text {n} = ws.text("{n}", {k});' for n, k in (("E", 20), ("C", 30), ("A", 6), ("D", 21))] + [
        'static final Num K = ws.num("K", 3);',
        "static void program() {",
    ]
    for n, *_ in FIELDS * 2:
        sh = "text" if n in ("X5", "J5") else "show"
        cob += [f"ACCEPT {n}", f'DISPLAY "{n} [" {n} "]"']
        py += [f"accept(ws.ref.{n})", f'display("{n} [", ws.{sh}.{n}, "]")']
        ja += [f"accept({n}.ref());", f'display("{n} [", {n}.{sh}(), "]");']
    cob += ["ACCEPT OMITTED", 'DISPLAY "a" NO ADVANCING', 'DISPLAY "b" X5 UPON SYSERR']
    py += ["accept_omitted()", 'display_no_advancing("a")', 'display_error("b", ws.text.X5)']
    ja += ["acceptOmitted();", 'displayNoAdvancing("a");', 'displayError("b", X5.text());']
    cob += ['ACCEPT E FROM ENVIRONMENT "COBTEST"', "ACCEPT C FROM COMMAND-LINE", "ACCEPT K FROM ARGUMENT-NUMBER", 'DISPLAY E "|" C "|" K']
    py += ['ws.E = environment("COBTEST  ")', "ws.C = command_line()", "ws.K = argument_count()", 'display(ws.text.E, "|", ws.text.C, "|", ws.show.K)']
    ja += ['E.set(environment("COBTEST  "));', "C.set(commandLine());", "K.set(argumentCount());", 'display(E.text(), "|", C.text(), "|", K.show());']
    for k in (0, 0, 2, 9, 1):
        if k:
            cob += [f"DISPLAY {k} UPON ARGUMENT-NUMBER"]
            py += [f"argument_position({k})"]
            ja += [f"argumentPosition(dec({k}));"]
        cob += ["ACCEPT A FROM ARGUMENT-VALUE", 'DISPLAY "<" A ">"']
        py += ["accept_argument(ws.ref.A)", 'display("<", ws.text.A, ">")']
        ja += ["acceptArgument(A.ref());", 'display("<", A.text(), ">");']
    for i, (c, w, _) in enumerate(CLOCKS):
        cob += [f"ACCEPT C{i} FROM {w}"] + ([f"DISPLAY C{i}(1:6)"] if c == "TIME" else [f"DISPLAY C{i}"])
        py += [f'display(clock("{c}")' + "[:6])" * (c == "TIME") + ")" * (c != "TIME")]
        ja += [f'display(clock("{c}")' + ".substring(0, 6)" * (c == "TIME") + ");"]
    cob += ["MOVE FUNCTION CURRENT-DATE TO D", "DISPLAY D(1:14) D(17:5)", "STOP RUN."]
    py += [
        "ws.D = current_date()",
        "display(part(ws.text.D, 1, 14), part(ws.text.D, 17, 5))",
    ]
    ja += ["D.set(currentDate());", "display(part(D.text(), 1, 14), part(D.text(), 17, 5));", "}"]
    py = [py[0], py[1], py[2]] + ["    " + line for line in py[3:]] + ["run(ws, [main], main)"]
    ja = (
        [
            "import cobol.*;",
            "import static cobol.Console.*;",
            "import static cobol.Texts.*;",
            "import static cobol.Numbers.*;",
            "import static cobol.Control.*;",
            "public final class P {",
            "static final Storage ws = new Storage();",
        ]
        + ja
        + ["public static void main(String[] args) { run(args, ws, P::program, para(P::program)); }", "}"]
    )
    return "\n".join(cob) + "\n", "\n".join(py) + "\n", "\n".join(ja) + "\n"


POOL = [
    "",
    "A",
    "abc",
    "hello world",
    "1",
    "12",
    "00042",
    "12345678",
    "-5",
    "+7",
    "3.14",
    " 12",
    "12 ",
    "1,5",
    "-0012.5",
    "12a",
    "\xe9t\xe9",
    "x\r",
    "\t9",
    "99999",
    "4 2",
    "1.2.3",
    "-12.345",
]
if __name__ == "__main__":
    if not FAKE.exists():  # the loader only warns, and the three clocks would differ
        sys.exit(f"{FAKE} is missing: install libfaketime.")
    LIB = compiled()
    with tempfile.TemporaryDirectory() as w:
        w = Path(w)
        cob, py, ja = sources()
        (w / "p.cob").write_text(cob)
        (w / "p.py").write_text(py)
        (w / "P.java").write_text(ja)
        subprocess.run(["cobc", "-x", "-free", "-w", "-o", w / "p", w / "p.cob"], check=True)
        subprocess.run(["javac", "-nowarn", "-cp", LIB, "-d", w, w / "P.java"], check=True)

        def one(seed):
            r = random.Random(seed)
            pool = r.choice([POOL, [t for t in POOL if t[-1:] != "a" and t != "1.2.3"]])
            text = "\n".join(r.choice(pool) for _ in range(r.choice([3, 10, 15, 20])))
            if r.random() < 0.7:
                text += "\n"
            args = [r.choice(["a", "bb", "x y", "", "1234567890", "-v"]) for _ in range(r.choice([0, 0, 1, 2, 3]))]
            env = JAVA_ENVIRONMENT | {
                "TZ": r.choice(["UTC", "Europe/Paris", "America/New_York", "Asia/Kolkata"]),
                "PYTHONPATH": str(paths.PYTHON_RUNTIME),
            }
            if r.random() < 0.7:
                env["COBTEST"] = r.choice(["", "value", "a longer value than the field", " x"])
            env |= {
                "LD_PRELOAD": str(FAKE),
                "DONT_FAKE_MONOTONIC": "1",
                "FAKETIME": r.choice(["2024-02-29 23:59:58", "2026-12-31 12:00:00", "2023-01-01 00:00:01", "2025-07-14 08:05:09"]),
            }

            # the instant is frozen, so that the three programs read the same one
            def go(*c):
                return (lambda p: (p.returncode, p.stdout, p.stderr if p.returncode != 77 else b""))(
                    subprocess.run([*c, *args], input=text.encode("latin-1"), env=env, capture_output=True)
                )

            return seed, text, args, go(w / "p"), go("python3", w / "p.py"), go("java", "-Xshare:auto", "-XX:TieredStopAtLevel=1", "-cp", f"{LIB}:{w}", "P")

        n, shown = collections.Counter(), 0
        with ThreadPoolExecutor(os.cpu_count()) as ex:
            for seed, text, args, c, p, j in ex.map(one, range(RUNS)):
                k = "stop" if j[0] == 77 and c[1].startswith(j[1]) else "same" if c == p == j else "DIFFERENT"
                n[k] += 1
                if k == "DIFFERENT" and (shown := shown + 1) <= 3:
                    print(seed, repr(text), args, *(x for x in (c, p, j)), sep="\n  ")
        print(dict(n))
        sys.exit(n["DIFFERENT"] > 0)
