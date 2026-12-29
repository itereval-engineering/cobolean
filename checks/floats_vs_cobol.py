"""COMP-1 and COMP-2: GnuCOBOL against the translated programs, and against the model.

    uv run python checks/floats_vs_cobol.py [--programs N] [--seed S] [--jobs J] [--target python|java|rust|model]

Each program reads records of numbers, puts them in fields of every format, and does ten statements with them: calculations, MOVE,
comparisons, DISPLAY. The numbers are often close to each other, where a comparison in floating point takes them for equal. The
translated program may stop, never answer otherwise than GnuCOBOL. `model` runs the semantics in Lean on fewer records."""

import argparse
import collections
import random
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from raw_numbers import BUILT, run, split, translated
from real_functions import call

from cobolean import lean_writer, paths
from cobolean.loading import decimal_comma, with_copies
from cobolean.parser import parse

RECORDS = {"python": 60, "java": 60, "rust": 60, "model": 12}
STOPS = 12  # the program starts again after the record where it stopped, up to this number of times
STATEMENTS = 10
FLOATS = ("D", "E", "F", "H", "T(K)")
NUMBERS = ("N", "P", "I", "J", "B", "Q", "W")
TARGETS = (*FLOATS, *FLOATS, *NUMBERS, "X1", "X2")
LITERALS = ("0", "1", "2", "3", "7", "10", "100", "-1", "0.1", "0.5", "1.0", "2.50", "-0.25", "1.1", "3.14159", "0.001", "ZERO")
EXPONENTS = ("1.000E3", "2.50E-1", "1.0E-4", "12.5E+1", "-1.5E0", "9.9843695780195716E-6", "1000.0E-3")
RELATIONS = ("=", "=", "<", ">", "<=", ">=", "NOT =")

HEADER = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. RAW.
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       {comma}
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT RECORDS-IN ASSIGN TO "in.dat" LINE SEQUENTIAL.
       DATA DIVISION.
       FILE SECTION.
       FD RECORDS-IN.
       01 R.
          05 R1 PIC S9(9)V9(9) SIGN LEADING SEPARATE.
          05 R2 PIC S9(9)V9(9) SIGN LEADING SEPARATE.
          05 R3 PIC 9. 05 R4 PIC 9.
       WORKING-STORAGE SECTION.
       01 K PIC 9 VALUE 2.
       01 G.
          05 D COMP-2 VALUE {v}.
             88 D-IS VALUE {a}.
             88 D-IN VALUE {b} THRU {c}.
          05 E COMP-2.
          05 F COMP-1 VALUE {v}.
             88 F-IS VALUE {a}.
             88 F-IN VALUE {b} THRU {c}.
          05 H USAGE COMP-1.
          05 T FLOAT-LONG OCCURS 3.
       01 G2.
          05 D2 COMP-2.
          05 E2 PIC X(8). 05 F2 COMP-1.
          05 H2 PIC X(4).
          05 T2 COMP-2 OCCURS 3.
       01 N PIC S9(9)V9(9).
       01 P PIC S9(7)V99 COMP-3.
       01 I PIC S9(9) COMP-5. 01 J PIC 9(4).
       01 B PIC S9(9) COMP. 01 Q PIC S9(4) COMP-3.
       01 W PIC S9(18).
       01 X1 PIC -(9)9.9(4). 01 X2 PIC ZZZ,ZZ9.99.
       PROCEDURE DIVISION.
           DISPLAY D " " E " " F " " H.
           OPEN INPUT RECORDS-IN.
       L.
           READ RECORDS-IN AT END STOP RUN.
           PERFORM S0.
"""
#: how a record gives its two numbers: free, near each other, far from 1, whole
VALUES = """           EVALUATE R3
           WHEN 0 MOVE R1 TO D MOVE R2 TO E
           WHEN 1 COMPUTE D = R1 / 7 COMPUTE E = R2 / 3
           WHEN 2 COMPUTE D = R1 / 7
             COMPUTE E = D + D * R2 / 10 ** 15
           WHEN 3 COMPUTE D = R1 / 7 MOVE D TO E
           WHEN 4 COMPUTE D = R1 / 3 / 10 ** R4 MOVE R2 TO E
           WHEN 5 COMPUTE D = R1 * 10 ** R4 COMPUTE E = R2 / 10 ** R4
           WHEN 6 MOVE R1 TO W MOVE W TO D MOVE R4 TO E
           WHEN 7 MOVE R4 TO D MOVE 0 TO E
           WHEN 8 MOVE R1 TO I MOVE I TO D
             COMPUTE E = D + R2 / 10 ** 11
           WHEN 9 COMPUTE D = R4 / 10 COMPUTE E = R4 / 100
           END-EVALUATE.
           MOVE D TO F. MOVE E TO H. MOVE D TO T(1).
           COMPUTE T(2) = D - E. MOVE E TO T(3).
           MOVE D TO N. MOVE D TO P. MOVE D TO I. MOVE D TO J.
           MOVE E TO B. MOVE E TO Q. MOVE D TO W.
           MOVE D TO X1. MOVE E TO X2.
"""


class Case:
    """The program and its records, from a number."""

    def __init__(self, seed: int) -> None:
        r = self.random = random.Random(seed)
        self.comma = r.random() < 0.15
        named = {k: r.choice(LITERALS[:-1]) for k in "va"}
        low, high = sorted((r.choice(LITERALS[:-1]) for _ in "bc"), key=float)
        body = "".join(
            f"S{k}.\n" + "\n".join("           " + x for x in split(s + " .")) + "\n" for k, s in enumerate((self.statement() for _ in range(STATEMENTS)), 1)
        )
        steps = "".join(f'           PERFORM S0 PERFORM S{k}.\n           DISPLAY "{k}@@".\n' for k in range(1, STATEMENTS + 1))
        text = HEADER.format(comma="SPECIAL-NAMES. DECIMAL-POINT IS COMMA." if self.comma else "", b=low, c=high, **named)
        paragraphs = "".join(("       " + x if x[:1] == "S" else x) + "\n" for x in body.splitlines())
        self.source = text + steps + "           GO TO L.\n       S0.\n" + VALUES + paragraphs
        if self.comma:
            self.source = self.with_commas(self.source)

    @staticmethod
    def with_commas(text: str) -> str:
        """The same program where the points of the numbers are commas."""
        out = []
        for i, c in enumerate(text):
            out.append("," if c == "." and text[i + 1 : i + 2].isdigit() and text[i - 1].isdigit() else c)
        return "".join(out).replace("-(9)9.9(4)", "-(9)9,9(4)").replace("ZZZ,ZZ9,99", "ZZZ.ZZ9,99")

    def operand(self, floats: float = 0.6) -> str:
        r = self.random.random()
        if r < max(floats, 0.85):
            return self.random.choice(FLOATS if r < floats else NUMBERS)
        return self.random.choice(LITERALS if r < 0.95 else EXPONENTS)

    def argument(self) -> str:
        """Of a function."""
        return self.operand(1) if self.random.random() < 0.7 else f"{self.operand()} {self.random.choice('/*/-')} {self.operand()}"

    def expression(self, depth: int = 0) -> str:
        r = self.random
        k = r.random()
        if depth > 1 or k < 0.3:
            return self.operand()
        if k < 0.45:
            name = r.choice(("ABS", "SQRT", "INTEGER", "INTEGER-PART", "MAX", "MIN"))
            second = " " + r.choice((self.operand(1), r.choice(NUMBERS), "0.5")) if name in ("MAX", "MIN") else ""
            return f"FUNCTION {name} ( {self.operand(1) if second else self.argument()}{second} )"
        if k < 0.5:
            return call(r, self.operand(), self.argument())
        if k < 0.54:
            return f"{self.operand(1)} ** {r.choice((2, 3))}"
        return f"( {self.expression(depth + 1)} {r.choice('+-*/')} {self.expression(depth + 1)} )"

    def compared(self) -> str:
        r = self.random
        if r.random() < 0.8:
            return self.operand(0.7)
        texts = [f"FUNCTION {name} ( {self.argument()} )" for name in ("ABS", "SQRT")]
        return r.choice((*texts, call(r, self.operand(), self.argument()), self.expression(1)))

    def statement(self) -> str:
        r = self.random
        kind = r.choice(("compute", "compute", "compute", "add", "multiply", "move", "move", "if", "if", "if", "evaluate", "88", "display", "group", "loop"))
        to, rounded = r.choice(TARGETS), r.choice(("", "", " ROUNDED"))
        size = r.random() < 0.25
        end = f' ON SIZE ERROR DISPLAY "SIZE" NOT ON SIZE ERROR DISPLAY "FITS" END-{kind.upper()}' if size else ""
        show = f" DISPLAY {to}"
        if kind == "compute":
            return f"COMPUTE {to}{rounded} = {self.expression()}{end}{show}"
        if to in ("X1", "X2") and kind in ("add", "multiply"):
            return f"MOVE {self.operand()} TO {to}{show}"
        if kind == "add":
            verb, way = r.choice((("ADD", "TO"), ("SUBTRACT", "FROM")))
            return f"{verb} {self.operand()} {r.choice(('', self.operand()))} {way} {to}{rounded}{end.replace('END-ADD', 'END-' + verb)}{show}"
        if kind == "multiply":
            verb, way = r.choice((("MULTIPLY", "BY"), ("DIVIDE", "INTO")))
            return f"{verb} {self.operand()} {way} {to}{rounded}{end.replace('END-MULTIPLY', 'END-' + verb)}{show}"
        if kind == "move":
            return f"MOVE {self.operand() if r.random() < 0.95 else r.choice(('1.0E3', '-1.25E4', '1.0E2'))} TO {to}{show}"
        if kind == "if":
            return f'IF {self.compared()} {r.choice(RELATIONS)} {self.compared()} DISPLAY "T" ELSE DISPLAY "F" END-IF'
        if kind == "evaluate":
            one = f"WHEN {self.compared()}" if r.random() < 0.5 else f"WHEN {self.compared()} THRU {self.compared()}"
            return f'EVALUATE {self.compared()} {one} DISPLAY "T" WHEN OTHER DISPLAY "F" END-EVALUATE'
        if kind == "88":
            return f'IF {r.choice(("D", "F"))}-{r.choice(("IS", "IN"))} DISPLAY "T" ELSE DISPLAY "F" END-IF'
        if kind == "display":
            return f'DISPLAY {self.operand(1)} " " {self.operand(1)}'
        if kind == "group":
            back = r.choice(("MOVE G TO G2", "MOVE D TO D2 MOVE F TO F2", "INITIALIZE G", "MOVE CORRESPONDING G TO G2"))
            return f'INITIALIZE G2 {back} DISPLAY D2 " " F2 " " T2(2) " " D'
        step, last = r.choice(("0.1", "0.25", "1", "0.3")), r.choice(("1", "2", "1.5"))
        return f'PERFORM VARYING {r.choice(("D", "F"))} FROM 0 BY {step} UNTIL {r.choice(("D", "F"))} >= {last} OR D > 3 OR F > 3 DISPLAY D " " F END-PERFORM'

    def records(self, count: int) -> list[bytes]:
        r = self.random

        def number() -> str:
            digits = r.choice((0, 1, 3, 6, 9))
            return f"{r.choice('+-')}{r.randrange(10**digits) if digits else 0:09}{r.choice((0, 0, r.randrange(10**9), r.randrange(100) * 10**7)):09}"

        return [f"{number()}{number()}{r.randrange(10)}{r.randrange(10)}\n".encode() for _ in range(count)]


def in_the_model(folder: Path, records: list[bytes]) -> list[bytes | None] | None:
    """The screen of each record in the Lean semantics; None where it stops, or if the program is refused."""
    source = (folder / "raw.cob").read_text()
    program = parse(with_copies(source, [], False, decimal_comma(source, False), False))
    if program.issues:
        return None
    text = "import LeanRun\nset_option maxRecDepth 100000\nset_option maxHeartbeats 0\n\n" + lean_writer.Emit(program).program("Raw") + "\n"
    for k, record in enumerate(records):
        place = folder / str(k)
        place.mkdir()
        for name, content in (("stdin", b""), ("dirs", b""), ("lib", b""), ("in0", record)):
            (place / name).write_bytes(content)
        text += f'#eval LeanRun.go Raw.cob "{place}" ["in.dat"]\n'
    (folder / "Run.lean").write_text(text)
    p = subprocess.run(["lake", "env", "lean", "--tstack=1000000", str(folder / "Run.lean")], cwd=paths.LEAN, capture_output=True, text=True, timeout=600)
    states = [(folder / str(k) / "status") for k in range(len(records))]
    if not all(x.exists() for x in states):
        raise SystemExit(p.stdout[:2000] + p.stderr[:2000])
    return [(x.parent / "screen").read_bytes() if x.read_text().startswith("ok") else None for x in states]


def against_the_model(case: Case, folder: Path) -> tuple[int, int, str]:
    records = case.records(RECORDS["model"])
    compared = stops = 0
    if (answers := in_the_model(folder, records)) is None:
        return 0, 0, "refused"
    for record, found in zip(records, answers, strict=True):
        (folder / "in.dat").write_bytes(record)
        _, expected = run(["./raw"], folder)
        if found is None:
            stops += 1
        elif found != expected:
            return compared, stops, f"{record!r}: GnuCOBOL {expected!r}, model {found!r}"
        else:
            compared += STATEMENTS
    return compared, stops, ""


def one(seed: int, target: str) -> tuple[int, int, str]:
    """(statements compared, stops, what differs)"""
    case = Case(seed)
    with tempfile.TemporaryDirectory() as place:
        folder = Path(place)
        (folder / "raw.cob").write_text(case.source)
        p = subprocess.run(["cobc", "-x", "-w", "raw.cob"], cwd=folder, capture_output=True, text=True)
        if p.returncode:
            return 0, 0, "cobc: " + p.stderr[:300]
        if target == "model":
            return against_the_model(case, folder)
        command = translated(folder, target)
        if command is None:
            return 0, 0, "refused"
        records, compared, stops = case.records(RECORDS[target]), 0, 0
        while records and stops < STOPS:
            (folder / "in.dat").write_bytes(b"".join(records))
            _, expected = run(["./raw"], folder)
            code, found = run(command, folder)
            if code not in (0, 77):
                return compared, stops, found.decode("latin-1")
            answers, done = expected.split(b"@@\n"), found.split(b"@@\n")
            for k, (x, y) in enumerate(zip(answers, done[:-1], strict=False)):
                if x != y:
                    return compared, stops, f"{records[k // STATEMENTS]!r}: GnuCOBOL {x!r}, translated {y!r}"
            compared += len(done) - 1
            stops += code == 77
            records = records[(len(done) - 1) // STATEMENTS + 1 :] if code == 77 else []
        return compared, stops, ""


def tried(seed: int, target: str) -> tuple[int, int, str]:
    try:
        return one(seed, target)
    except subprocess.TimeoutExpired as e:
        return 0, 0, f"no end: {e.cmd}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--programs", type=int, default=100)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--target", choices=list(RECORDS), default="python")
    options = parser.parse_args()
    seeds = range(options.seed, options.seed + options.programs)
    total: collections.Counter[str] = collections.Counter()
    with ThreadPoolExecutor(options.jobs) as pool:
        for seed, (compared, stops, why) in zip(seeds, pool.map(lambda s: tried(s, options.target), seeds), strict=True):
            total.update(statements=compared, stops=stops)
            if why:
                total["refused" if why == "refused" else "wrong"] += 1
            if why and why != "refused":
                print(f"seed {seed}: {why[:900]}")
    shutil.rmtree(BUILT, ignore_errors=True)
    print(f"{options.programs} programs:", ", ".join(f"{total[k]} {k}" for k in ("statements", "stops", "refused", "wrong")))
    return int(total["wrong"] > 0)


if __name__ == "__main__":
    sys.exit(main())
