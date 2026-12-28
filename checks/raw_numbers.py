"""Unsigned DISPLAY numbers whose bytes are not digits: GnuCOBOL against the translated programs.

    uv run python checks/raw_numbers.py [--programs N] [--seed S] [--jobs J] [--target python|java|rust]

Each program reads records of random bytes into a number and does one statement with it: ADD, COMPUTE, MOVE, DISPLAY, IF, SORT, a
subscript... The translated program may stop, never answer otherwise than GnuCOBOL. The last lines count the stops of each statement."""

import argparse
import collections
import os
import random
import shutil
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from numbers_cases import rt

BUILT = Path(tempfile.gettempdir()) / f"raw_numbers-{os.getpid()}"  # the compiled library, removed at the end
LIBRARY = threading.Lock()
RECORDS = 60
STOPS = 6  # the program starts again after the record where it stopped, up to this number of times
ALPHABETS = (
    b"0123456789",
    b" ",
    b" 0123456789",
    b" 0123456789",
    b"0123456789",
    b"ABCDabcd 012",
    b".,-+/:;",
    bytes(range(32, 127)),
    b"\0",
    b"\xff",
    b"pqrstuvwxy",
)
NAMES = {
    "": "disp",
    "SIGN LEADING": "lead",
    "SIGN TRAILING SEPARATE": "sepT",
    "SIGN LEADING SEPARATE": "sepL",
    "COMP": "comp",
    "COMP-3": "comp3",
    "COMP-5": "comp5",
}
TARGETS = ("", "", "", "SIGN LEADING", "SIGN TRAILING SEPARATE", "SIGN LEADING SEPARATE", "COMP", "COMP-3", "COMP-3", "COMP-5")
PICTURES = (
    *("ZZZ9", "Z(5)", "ZZ,ZZ9.99", "Z,ZZZ.ZZ", "****9.99", "*(6)", "$$$,$$9.99", "$ZZ9.99", "+++9", "---,--9.9", "-ZZ9.99", "ZZ9.99-", "ZZ9CR"),
    *("9(4)", "99/99/99", "9B999", "0999", "ZZZ.99DB", "$***9.99", "999,999", "+$$$9.99", "Z9V99", "9(3)-", "BZZ9"),
)

HEADER = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. RAW.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT F ASSIGN TO "in.dat" ORGANIZATION SEQUENTIAL.
           SELECT S ASSIGN TO "sort.tmp".
       DATA DIVISION.
       FILE SECTION.
       FD F.
       01 FR PIC X({size}).
       SD S.
       01 SR.
          05 SK {a}.
          05 SX PIC 9(4).
       WORKING-STORAGE SECTION.
       01 G.
          05 A {a}.
          05 B {b}.
       01 N PIC S9(4) COMP-5 VALUE 0.
       01 W {w}.
       01 WX REDEFINES W PIC X({bytes}).
       01 D {d} VALUE {v}.
       01 E PIC {e}.
       01 Z PIC -(20)9.9(6).
       01 T.
          05 TE PIC 9(5) OCCURS 1200.
       01 K PIC S9(9) COMP-5.
       PROCEDURE DIVISION.
           PERFORM VARYING K FROM 1 BY 1 UNTIL K > 1200
               MOVE K TO TE(K)
           END-PERFORM.
           OPEN INPUT F.
"""


def picture(digits: int, scale: int, signed: bool = False) -> str:
    whole = f"9({digits - scale})" if digits > scale else ""
    return "PIC " + "S" * signed + whole + (f"V9({scale})" if scale else "")


class Case:
    """The program and its records, from a number."""

    def __init__(self, seed: int) -> None:
        r = self.random = random.Random(seed)
        self.digits = r.choice((1, 2, 3, 4, 5, 6, 8, 9, 10, 14, 18))
        self.scale = 0 if r.random() < 0.6 else r.randrange(self.digits + 1)
        self.other = (self.digits, self.scale) if r.random() < 0.4 else (r.randrange(1, 12), r.choice((0, 0, 0, 1, 2)))
        if self.other[1] > self.other[0]:
            self.other = (self.other[0], 0)
        usage = r.choice(TARGETS)
        d = r.randrange(1, 19)
        s = 0 if r.random() < 0.5 else r.randrange(d + 1)
        if r.random() < 0.3:
            d, s, usage = self.digits, self.scale, ""
        signed = "SIGN" in usage or r.random() < 0.5
        size = rt.Num(d, s, signed, NAMES[usage]).size
        edited = r.choice(PICTURES)
        self.name, statement = self.statement()
        self.source = (
            HEADER.format(
                size=self.digits + self.other[0],
                a=picture(self.digits, self.scale),
                b=picture(*self.other),
                w=picture(d, s, signed) + " " + usage,
                bytes=size,
                d=picture(r.choice((3, 7, 9)), r.choice((0, 0, 2)), signed=r.random() < 0.5),
                e=edited + (" BLANK WHEN ZERO" if r.random() < 0.15 and "*" not in edited else ""),
                v=r.choice((0, 7, 35, 210)),
            )
            + statement
        )

    def bytes_of(self, size: int) -> bytes:
        r = self.random
        if r.random() < 0.15:
            return b" " * size
        cut, a, b = r.randrange(size + 1), r.choice(ALPHABETS), r.choice(ALPHABETS)
        return bytes(r.choice(a) for _ in range(cut)) + bytes(r.choice(b) for _ in range(size - cut))

    def records(self) -> list[bytes]:
        return [
            self.bytes_of(self.digits) + (self.bytes_of(self.other[0]) if k % 2 else b"%0*d" % (self.other[0], self.random.randrange(10 ** self.other[0])))
            for k in range(RECORDS)
        ]

    def statement(self) -> tuple[str, str]:
        """Its kind, and the rest of the program."""
        r, start, shown = self.random, self.random.choice(("5", "0", "12", "B")), 'DISPLAY "<" WX ">"'
        number = str(r.choice((0, 1, 5, 12, 100, 99999, 1234567, -1, -20))) + r.choice(("", "", ".5", ".25"))
        sign, x = r.choice(("=", ">", "<", ">=", "<=", "NOT =")), r.choice(("B", "D", number, "ZERO", "B + 0", "D * 2", "W"))
        test = 'IF {} DISPLAY "T" ELSE DISPLAY "F" END-IF'
        kinds = {
            "ADD": f"MOVE {start} TO W ADD A TO W {shown}",
            "ADD to a raw": f"ADD {r.choice(('1', 'D', 'B'))} TO A DISPLAY A",
            "ADD B": f"MOVE 1 TO W ADD A B TO W {shown}",
            "SUBTRACT": f"MOVE {start} TO W SUBTRACT A FROM W {shown}",
            "ADD ROUNDED": f"MOVE 5 TO W ADD A TO W ROUNDED {shown}",
            "ADD SIZE": f'MOVE 5 TO W ADD A TO W ON SIZE ERROR DISPLAY "S" END-ADD {shown}',
            "ADD GIVING": f"ADD A 1 GIVING W {shown}",
            "ADD GIVING 1": f"ADD A GIVING W {shown}" if r.random() < 0.5 else f"SUBTRACT A FROM B GIVING W {shown}",
            "COMPUTE": f"COMPUTE W = A {shown}",
            "COMPUTE +": f"COMPUTE W = {r.choice(('A + 1', 'A * B', 'B - A', '- A', '(A + B) * 2'))} {shown}",
            "DIVIDE": f"DIVIDE A BY {r.choice(('3', '7', '100'))} GIVING W {shown}",
            "REMAINDER": f"DIVIDE A BY 7 GIVING D REMAINDER W {shown} DISPLAY D",
            "MULTIPLY": f"MULTIPLY A BY 3 GIVING W {shown}",
            "MOVE": f"MOVE A TO W {shown}",
            "MOVE edited": 'MOVE A TO E DISPLAY "<" E ">"',
            "COMPUTE edited": 'COMPUTE E = A + 1 DISPLAY "<" E ">"',
            "DISPLAY": 'DISPLAY A "<" B ">"',
            "IF": test.format(f"A {sign} {x}"),
            "IF reversed": test.format(f"{x} {sign} A"),
            "IF sign": test.format(f"A IS {r.choice(('POSITIVE', 'NEGATIVE', 'ZERO', 'NUMERIC'))}"),
            "subscript": "IF A > 0 DISPLAY TE(A + 1) END-IF" if self.scale == 0 and self.digits <= 3 else "DISPLAY A",
            "part": "DISPLAY T(A + 1:B + 1)" if self.scale == 0 == self.other[1] and self.digits <= 3 and self.other[0] <= 2 else "DISPLAY A",
            "TIMES": 'PERFORM A TIMES DISPLAY "." END-PERFORM' if self.scale == 0 and self.digits <= 2 else "DISPLAY B",
            "VARYING": f"MOVE 0 TO N PERFORM VARYING W FROM 1 BY A UNTIL W > 3 OR N > 5 ADD 1 TO N {shown} END-PERFORM",
            "MOD": "COMPUTE W = FUNCTION MOD(A + 1, 7) " + shown if self.scale == 0 else "DISPLAY A",
        }
        if r.random() < 0.06:
            return "SORT", self.sort()
        name = r.choice(sorted(kinds))
        loop = "       P1.\n           READ F AT END STOP RUN END-READ.\n           MOVE FR TO G.\n"
        body = "".join(f"           {line}\n" for line in split(kinds[name]))
        return name, loop + body.rstrip("\n") + '.\n           DISPLAY "@@".\n           GO TO P1.\n'

    def sort(self) -> str:
        order = self.random.choice(("ASCENDING", "DESCENDING"))
        return f"""           SORT S ON {order} KEY SK
               INPUT PROCEDURE P2 THRU P3 OUTPUT PROCEDURE P4 THRU P5.
           STOP RUN.
       P2.
           READ F AT END GO TO P3 END-READ.
           ADD 1 TO N. MOVE FR TO G. MOVE G TO SR. MOVE N TO SX.
           RELEASE SR.
           GO TO P2.
       P3.
           EXIT.
       P4.
           RETURN S AT END GO TO P5 END-RETURN.
           DISPLAY SX.
           GO TO P4.
       P5.
           EXIT.
"""


def split(text: str) -> list[str]:
    """The words on lines of 60 characters at most."""
    lines = [""]
    for word in text.split(" "):
        if len(lines[-1]) + len(word) > 58:
            lines.append("")
        lines[-1] += word + " "
    return lines


def run(command: list[str], folder: Path) -> tuple[int, bytes]:
    p = subprocess.run(command, cwd=folder, capture_output=True, timeout=30)
    return p.returncode, p.stdout if p.returncode in (0, 77) else p.stdout + p.stderr


def translated(folder: Path, target: str) -> list[str] | None:
    """The command that runs the translation; None when it is refused. The library is compiled once for all the programs:
    without cargo, the translation to Rust does not compile it."""
    out = folder / "out"
    command = [sys.executable, "-m", "cobolean", "raw.cob", "--target", target, "-o", "out"]
    p = subprocess.run(command, cwd=folder, capture_output=True, text=True, env=os.environ | ({"PATH": ""} if target == "rust" else {}))
    if p.returncode == 2:
        return None
    if p.returncode:
        raise SystemExit(p.stdout + p.stderr)
    if target == "python":
        return [sys.executable, "out/raw.py"]
    with LIBRARY:
        if not BUILT.exists():
            shutil.copytree(out, BUILT)
            if target == "java":
                subprocess.run(["javac", "-nowarn", "-d", "classes", *map(str, BUILT.glob("cobol/*.java"))], cwd=BUILT, capture_output=True, check=True)
        if target == "rust":
            shutil.copy(out / "src" / "main.rs", BUILT / "src" / "main.rs")
            (BUILT / "src" / "main.rs").touch()
            subprocess.run(["cargo", "build", "--quiet", "--offline"], cwd=BUILT, capture_output=True, check=True)
            return [str(shutil.copy(BUILT / "target" / "debug" / "raw", folder / "raw_rust"))]
    main = next(out.glob("*.java"))
    subprocess.run(["javac", "-nowarn", "-d", "classes", "-cp", str(BUILT / "classes"), str(main)], cwd=folder, capture_output=True, check=True)
    return ["java", "-cp", f"classes:{BUILT / 'classes'}", main.stem]


def one(seed: int, target: str) -> tuple[str, int, int, str]:
    """(statement, records compared, stops, what differs)"""
    case = Case(seed)
    with tempfile.TemporaryDirectory() as place:
        folder = Path(place)
        (folder / "raw.cob").write_text(case.source)
        if p := subprocess.run(["cobc", "-x", "-w", "raw.cob"], cwd=folder, capture_output=True, text=True).returncode:
            return case.name, 0, 0, f"cobc {p}"
        command = translated(folder, target)
        if command is None:
            return case.name + " (refused)", 0, 0, ""
        records, compared, stops = case.records(), 0, 0
        while records and stops < STOPS:
            (folder / "in.dat").write_bytes(b"".join(records))
            _, expected = run(["./raw"], folder)
            code, found = run(command, folder)
            if code not in (0, 77):
                return case.name, compared, stops, found.decode("latin-1")
            answers, done = expected.split(b"@@\n"), found.split(b"@@\n")
            if case.name == "SORT":
                return case.name, len(records) * (code == 0), int(code == 77), "" if code == 77 or found == expected else "order"
            for record, x, y in zip(records, answers, done[:-1], strict=False):
                if x != y:
                    return case.name, compared, stops, f"{record!r}: GnuCOBOL {x!r}, translated {y!r}"
            compared += len(done) - 1
            stops += code == 77
            records = records[len(done) :] if code == 77 else []
        return case.name, compared, stops, ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--programs", type=int, default=200)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--target", choices=["python", "java", "rust"], default="python")
    options = parser.parse_args()
    seeds = range(options.seed, options.seed + options.programs)
    total: collections.Counter[str] = collections.Counter()
    stopped: collections.Counter[str] = collections.Counter()
    wrong = 0
    with ThreadPoolExecutor(options.jobs) as pool:
        for seed, (name, compared, stops, why) in zip(seeds, pool.map(lambda s: one(s, options.target), seeds), strict=True):
            total[name] += compared
            stopped[name] += stops
            if why:
                wrong += 1
                print(f"seed {seed}, {name}: {why[:600]}")
    shutil.rmtree(BUILT, ignore_errors=True)
    for name in sorted(total):
        print(f"{name:24} {total[name]:6} records, {stopped[name]:4} stops")
    print(f"{sum(total.values())} records in {options.programs} programs, {wrong} programs that differ")
    return int(wrong > 0)


if __name__ == "__main__":
    sys.exit(main())
