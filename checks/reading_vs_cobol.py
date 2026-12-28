"""How the source is read: GnuCOBOL against the translated programs.

    uv run python checks/reading_vs_cobol.py [--kind lines|directives|copybooks] [--programs N] [--seed S] [--jobs J]

The two readings of a source can share a wrong rule, and then they agree. Only the compiler says what the rule is. Each program is made
at random from the forms where reading is delicate: `lines` cuts statements between two lines, at any column, among comments;
`directives` mixes >>IF, >>DEFINE and changes of format; `copybooks` uses COPY REPLACING and REPLACE. The translated program must show what
the compiled one shows, or be refused."""

import argparse
import collections
import random
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from cobolean.loading import ReadOptions, load
from cobolean.targets import TARGETS, TargetError

DATA = """IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 A PIC S9(4) VALUE 12.
01 B PIC S9(4)V99 VALUE -3.25.
01 AB PIC 9(4) VALUE 7.
01 A-B PIC 9(4) VALUE 8.
01 X PIC X(9) VALUE "AB".
01 T PIC 99 VALUE 42.
01 WS-A PIC 9(5) VALUE 31.
01 WS-T PIC 99 VALUE 45.
01 T-A PIC X(5) VALUE "TA".
01 G. 05 E PIC 9(3) OCCURS 5 VALUE 4.
PROCEDURE DIVISION.
"""
SHOW = 'DISPLAY A "," B "," AB "," X "," T "," WS-A.'
Files = dict[str, str]


class Case:
    """The files of one program."""

    def __init__(self, seed: int) -> None:
        r = self.random = random.Random(seed)
        self.choose = r.choice
        self.free = r.random() < 0.35
        self.margin = "" if self.free else " " * 7

    def one_in(self, n: int) -> bool:
        return self.random.randrange(n) == 0

    def program(self, body: list[str]) -> str:
        head = [self.margin + x for x in DATA.splitlines()]
        return "\n".join([*head, *body, self.margin + "    " + SHOW, self.margin + "    STOP RUN."]) + "\n"

    # lines ------------------------------------------------------------------------------------------
    def literal(self) -> str:
        quote = self.choose("\"'")
        parts = ["a", "B", " ", "  ", "1", ".", ",", "*>", "-", "==", "*", "/", "y", "'", '"', quote * 2, ">>D", "END-IF", "&"]
        text = "".join(self.choose(parts) for _ in range(self.random.randrange(self.choose((4, 12, 40)))))
        return quote + text.replace(quote * 2, "\0").replace(quote, "").replace("\0", quote * 2) + quote

    def statement(self) -> list[str]:
        number = self.choose(["0", "1", "2", "07", "12", "1.5", ".5", "+3", "-4", "-1.25", "+ 2", "- 3"])
        forms = [
            ["MOVE", self.literal(), "TO", "X"],
            ["ADD", number, "TO", "A"],
            ["COMPUTE", "B", "=", "A", self.choose("+-*/"), number],
            ["COMPUTE", "B", "=", "A", "*", "*", "2"],
            ["COMPUTE", "B", "=", self.choose(["A-B", "A -B", "A - B"]), "+", "E(2)"],
            ["DISPLAY", self.literal(), self.literal(), "A"],
            ["IF", "A", self.choose(["=", ">", "<", ">=", "<=", "<>"]), number, "DISPLAY", self.literal(), "END-IF"],
            ["MOVE", "E(", self.choose(["1", "AB - 4", "+2"]), ")", "TO", "A"],
        ]
        words = self.choose(forms)
        return [*words[:-1], words[-1] + "."]

    def comment(self) -> str:
        if self.free:
            return self.choose(["*> note \" ' x", "      *> it's", ""] * 9 + ["* 2"])
        return self.choose(["      * it's a \"note", "      / page", "      *", "", '          *> inline "', "123456* seq", '      D    DISPLAY "D".'])

    def laid_out(self, words: list[str]) -> list[str]:
        """The words on lines; in fixed format, some are cut and go on with a hyphen in column 7."""
        out, start = [], " " * self.choose((0, 1, 4) if self.free else (11, 11, 12, 30))
        line = start
        for w in words:
            if line.strip():
                line += self.choose([" "] * 9 + ["  ", ", ", "\t"])
            if line.strip() and self.one_in(8) or not self.free and len(line) > 71:
                out.append(line)
                out += [self.comment() for _ in range(self.random.randrange(3))]
                line = start
            line += w
            while not self.free and (len(line) > 72 or self.one_in(15) and len(w) > 1):
                literal = w[0] in "\"'"
                cut = 72 if literal else min(72, len(line) - self.random.randrange(1, max(2, len(w))))
                line, rest = line[:cut], line[cut:]
                out.append(line.ljust(72) if literal else line)
                line = "      -" + " " * self.choose((4, 0, 5)) + (w[0] if literal else "") + rest
                if len(line) <= 72:
                    break
        return [*out, line]

    def lines(self) -> Files:
        return {"T.cob": self.program([x for _ in range(4) for x in self.laid_out(self.statement())])}

    # directives -------------------------------------------------------------------------------------
    def directive(self, text: str) -> str:
        mark = self.choose([">>"] * 9 + ["$", ">> "])
        column = self.choose([0, 0, 3, 7, 11] if self.free else [7] * 9 + [0, 3, 6, 11])
        return " " * column + mark + (text.lower() if self.one_in(7) else text)

    def condition(self) -> str:
        name, value = self.choose(["V", "W", "X-Y", "A"]), self.choose(["1", "2", "-1", '"1"', "'a'", '"A"'])
        relation = self.choose(["=", ">", "<", ">=", "<=", "NOT =", "IS EQUAL TO", "GREATER THAN", "IS NOT LESS THAN"])
        return self.choose([f"{name} {relation} {value}", f"{value} {relation} {value}", f"{name} IS DEFINED", f"{name} NOT DEFINED"])

    def branches(self, depth: int = 0) -> list[str]:
        """Statements that say which lines are compiled, among directives."""
        out = []
        for _ in range(self.random.randrange(1, 4)):
            kind = self.random.random()
            if kind < 0.4:
                out.append(self.margin + f'    DISPLAY "{self.random.randrange(1000)}".')
            elif kind < 0.6:
                value = self.choose(["1", "2", "OFF", '"A"'])
                out.append(self.directive(f"DEFINE {self.choose(('V', 'W', 'X-Y'))} AS {value}"))
            elif kind < 0.9 and depth < 3:
                out += [self.directive("IF " + self.condition()), *self.branches(depth + 1)]
                for _ in range(self.choose((0, 0, 1))):
                    out += [self.directive("ELIF " + self.condition()), *self.branches(depth + 1)]
                if self.one_in(2):
                    out += [self.directive("ELSE"), *self.branches(depth + 1)]
                out += [self.directive(self.choose(["END-IF"] * 9 + ["END"]))] * (not self.one_in(40))
            elif depth == 0:
                self.free = not self.free
                out.append(" " * 7 + ">>SOURCE FORMAT IS " + ("FREE" if self.free else "FIXED"))
                self.margin = "" if self.free else " " * 7
        return out

    def directives(self) -> Files:
        free, margin = self.free, self.margin
        body = self.branches()
        end = [self.margin + "    " + SHOW, self.margin + "    STOP RUN."]
        self.free, self.margin = free, margin
        return {"T.cob": "\n".join([*(margin + x for x in DATA.splitlines()), *body, *end]) + "\n"}

    # copybooks --------------------------------------------------------------------------------------
    TEXTS = ("ADD 1,2 TO A, B.", "MOVE -1 TO A.", "COMPUTE A = B - 1+12.", 'DISPLAY A,B,1,12 "A""A".', "DISPLAY X(1:2), WS-A.", 'DISPLAY "A" X \'A\' "AB".')
    MARKS = ("DISPLAY :T:-A.", "DISPLAY WS-:T:.", "MOVE :T: TO B.", 'DISPLAY ":T:" (T).')
    OLD = ("A", "B", "WS-A", "1", "2", '"A"', '"AB"', "A B", "ADD 1", "TO A", ".", "-", "-1", ",", "(1", "(T)", "DISPLAY A", "A,B", "1,2")
    NEW = ("A", "B", "WS-A", "T", "2", "12", '"Z"', "B A", "ADD 2", "TO B", "", "X", "A(1:1)", ". DISPLAY X.")

    def pairs(self) -> str:
        found = []
        for _ in range(self.choose((1, 1, 2))):
            if self.one_in(5):
                way, old, new = self.choose([("LEADING", "WS-", "T-"), ("LEADING", "WS", "T"), ("TRAILING", "-A", "-T"), ("TRAILING", "A", "B")])
                found.append(f"{way} =={old}== BY =={new}==")
            else:
                found.append(f"=={self.choose(['', ' '])}{self.choose(self.OLD)}== BY =={self.choose(self.NEW)}{self.choose(['', ' '])}==")
        return " ".join(found)

    def copy(self, name: str, marked: bool = False) -> str:
        mark = f"==:T:== BY =={self.choose(('A', 'T', 'WS'))}== " if marked else ""
        asked = mark + (self.pairs() if self.random.random() < 0.7 else "")
        return f"COPY {name}{' REPLACING ' * bool(asked)}{asked}."

    def copybooks(self) -> Files:
        files: Files = {}
        marked = self.one_in(3)
        for k, name in enumerate(["C1", "C2"]):
            texts = [self.choose(self.TEXTS + self.MARKS * (marked and k == 0)) for _ in range(self.random.randrange(1, 4))]
            texts += [self.copy("C1", marked)] if k and self.one_in(2) else []
            texts += [f"REPLACE {self.pairs()}."] if self.one_in(9) else []
            files[name + ".cpy"] = "".join(f"{self.margin}    {x}\n" for x in texts)
        body = [f"REPLACE {self.pairs()}."] if self.one_in(3) else []
        body += [self.copy("C2"), self.choose(self.TEXTS), *(["REPLACE OFF."] if body and self.one_in(2) else []), self.copy("C1", marked)]
        files["T.cob"] = self.program([self.margin + "    " + x for x in body])
        return files


KINDS: dict[str, Callable[[Case], Files]] = {"lines": Case.lines, "directives": Case.directives, "copybooks": Case.copybooks}


def shown(command: list[str], folder: Path) -> tuple[int, bytes]:
    try:
        done = subprocess.run(command, cwd=folder, capture_output=True, stdin=subprocess.DEVNULL, timeout=10, check=False)
    except subprocess.TimeoutExpired:
        return -1, b""
    return done.returncode, done.stdout


def compared(files: Files, free: bool) -> str:
    """What became of one program. Only `differs` is an error."""
    folder = Path(tempfile.mkdtemp())
    try:
        for name, text in files.items():
            (folder / name).write_text(text, encoding="latin-1")
        subprocess.run(["cobc", "-x", "-w", *["-free"] * free, "T.cob"], cwd=folder, capture_output=True, check=False)
        if not (folder / "T").exists():
            return "refused by cobc"
        program, refusals = load(folder / "T.cob", ReadOptions(free or None))
        if program is None or refusals:
            return "refused"
        target = TARGETS["python"](program, folder / "T.cob", folder / "out")
        try:
            target.check_free()
            (folder / "out").mkdir()
            target.write()
        except TargetError:
            return "refused"
        status, theirs = shown(["./T"], folder)
        ours = shown([sys.executable, str(next((folder / "out").glob("t.py")))], folder)
        if status < 0:
            return "crash of the COBOL program"
        return "stopped" if ours[0] == 77 else "same" if ours == (status, theirs) else "differs"
    finally:
        shutil.rmtree(folder)


def tried(kind: str, seed: int) -> str:
    case = Case(seed)
    free = case.free
    return compared(KINDS[kind](case), free)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--kind", choices=KINDS, help="all of them by default")
    parser.add_argument("--programs", type=int, default=2000, help="of each kind")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--jobs", type=int, default=4)
    options = parser.parse_args()
    wrong = 0
    for kind in [options.kind] if options.kind else KINDS:
        seeds = range(options.seed, options.seed + options.programs)
        with ProcessPoolExecutor(options.jobs) as pool:
            outcomes = list(pool.map(tried, [kind] * len(seeds), seeds, chunksize=8))
        counts = collections.Counter(outcomes)
        print(f"{kind}: " + ", ".join(f"{n} {what}" for what, n in counts.most_common()))
        for seed in [s for s, x in zip(seeds, outcomes, strict=True) if x == "differs"][:10]:
            case = Case(seed)
            print(f"--kind {kind} --programs 1 --seed {seed}")
            for name, text in KINDS[kind](case).items():
                print(f"---- {name}\n{text}")
        wrong += counts["differs"]
    sys.exit(wrong > 0)


if __name__ == "__main__":
    main()
