"""Compare random reports of the Report Writer with GnuCOBOL: pages, controls, totals and GROUP INDICATE.

    uv run python checks/reports.py 0:400                  # 400 random programs, translated to Python
    uv run python checks/reports.py 0:40 --target rust     # the same for Rust, or for Java
    uv run python checks/reports.py 17:18 --keep FOLDER    # keep the program and both outputs

A number gives always the same program. A refusal is counted, a difference is shown and gives exit code 1. The program can also stop where
GnuCOBOL does not: after NEXT GROUP at LAST DETAIL. `cobc` must be in the PATH."""

import argparse
import collections
import itertools
import multiprocessing
import random
import shlex
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path

WIDTHS = {"n": 3, "kn": 3, "kt": 4, "ks": 4, "amt": 9, "page-counter": 3, "line-counter": 3, "tx": 6, "text": 3}
PICTURES = {"n": "999", "kn": "zz9", "kt": "x(4)", "ks": "-999", "page-counter": "zz9", "line-counter": "999", "tx": "x(6)", "text": "x(3)"}
AMOUNTS = ("-(5)9.99", "z(5)9.99", "$(6).99", "9(7)v99", "s9(9)")
TOTALS = ("-(6)9.99", "z(6)9.99", "9(10)", "s9(8)v99", "-(9)9")
PROGRAM = """identification division.
program-id. a.
environment division.
input-output section.
file-control.
    select r assign "a.out"{organization}.
data division.
file section.
fd r report is rep.
working-storage section.
01 kn pic 9(3) value 0.
01 kt pic x(4) value 'q'.
01 ks pic s9(3) value -2.
01 n pic 9(3) value 0.
01 cp pic s9(5) comp-3 value 0.
01 tx pic x(6) value 'txt'.
01 amt pic s9(5)v99 value 0.
report section.
rd rep {clauses}.
{groups}
procedure division.
    open output r
{statements}
    display kn ' ' kt ' ' ks
    close r
    stop run.
"""


class RandomReport:
    """A program that prints one report."""

    def __init__(self, seed: int, form: str = "") -> None:
        self.endless, self.short = form == "endless", form == "short"  # without a PAGE clause; without FIRST DETAIL
        self.joined = form == "joined"  # LINE and COLUMN in one entry
        self.unknown = ("page-counter",) if self.endless else ()
        self.draw = random.Random(seed)
        self.groups: list[str] = []
        self.totals: list[tuple[str, int]] = []  # name of a total, and the level of its control
        self.count = itertools.count(1)
        self.limit = self.draw.randint(12, 30)
        self.first = self.draw.choice([1, 2, 2, 3, 3, 4, 5, 6])
        self.last = self.draw.randint(min(self.first + 3, self.limit - 2), self.limit - 2)
        self.foot = self.draw.choice([0, self.draw.randint(self.last, self.limit - 1)])
        if self.chance(0.1):
            self.last, self.foot = self.limit, 0
        self.heading = self.draw.randint(1, self.first) if self.chance(0.2) else 1
        self.controls = self.draw.sample(["kn", "kt", "ks"], self.draw.choice([0, 1, 1, 2, 3]))
        self.final = self.chance(0.6)

    def chance(self, p: float) -> bool:
        return self.draw.random() < p

    def text(self) -> str:
        self.headings()
        details = self.draw.choice([1, 1, 2])
        for d in range(details):
            self.group(f"d{d}", self.draw.choice(["detail", "de"]), self.draw.choice([1, 1, 2, 3]))
        self.footings()
        names = (["final"] if self.final else []) + self.controls
        clauses = f"controls are {' '.join(names)} " if names else ""
        clauses += self.page_clause()
        organization = self.draw.choice(["", " organization line sequential", " organization is sequential access mode is sequential"])
        statements = "\n".join(self.statements(details))
        return PROGRAM.format(organization=organization, clauses=clauses, groups="\n".join(self.groups), statements=statements)

    def page_clause(self) -> str:
        if self.endless:
            return ""
        clause = f"page limit {self.limit}{self.draw.choice(['', ' lines'])}"
        clause += f" heading {self.heading}" if self.heading > 1 or self.chance(0.6) else ""
        clause += "" if self.short else f" first detail {self.first}"
        return clause + f" last detail {self.last}" + (f" footing {self.foot}" if self.foot else "")

    # -- the groups ------------------------------------------------------------------------
    def headings(self) -> None:
        at = self.heading
        if self.chance(0.35) and self.first > at + 1:
            self.group("rh1", "report heading", 1, self.fixed(at))
            at += 1
        if self.chance(0.75) and self.first > at and not self.endless:
            self.group("", "page heading", 2 if self.first > at + 1 and self.chance(0.4) else 1, self.fixed(at))
        self.headed = self.draw.randint(1, len(self.controls)) if self.controls and self.chance(0.5) else 0
        if self.headed:
            self.group("ch1", f"control heading {self.controls[self.headed - 1]}", self.draw.randint(1, 2))

    def fixed(self, at: int) -> str:
        return f"plus {self.draw.randint(1, 3) if self.endless else 1}" if self.chance(0.15) else str(at)

    def footings(self) -> None:
        for level in range(len(self.controls), 0, -1):
            if self.chance(0.8) or level != self.headed:
                after = f" next group plus {self.draw.randint(1, 3)}" if self.chance(0.15) else ""
                self.group(f"c{level}", f"control footing {self.controls[level - 1]}{after}", self.draw.choice([1, 1, 2]), level=level)
        if self.final and self.chance(0.8):
            self.group("", "control footing final", self.draw.choice([1, 2]), level=0)
        if self.last < self.limit and self.chance(0.45) and not self.endless:
            self.group("", "page footing", 1, str(self.draw.randint(min(max(self.last, self.foot) + 1, self.limit), self.limit)))
        if self.chance(0.25):
            self.group("", "report footing", self.draw.choice([1, 2]))

    def group(self, name: str, kind: str, lines: int, start: str = "", level: int = -1) -> None:
        entries, named = [f"01 {name} type {kind}."], []
        for line in range(lines):
            number = start if start and not line else f"plus {1 if start else self.plus()}"
            if self.joined and self.chance(0.3):
                entries.append(f"  02 line {number} column 2 pic x(6) value '{(name or kind)[:2]}+{line}'.")
                continue
            entries.append(f"  02 line {number}.\n    03 column 1 pic x(6) value '{(name or kind)[:2]}.{line}'.")
            column = 8
            for item, end in self.items(kind):
                entries.append(f"    03 {item}.")
                column = end
            for _ in range(self.draw.randint(0, 2) if level >= 0 else 0):
                total = f"s{next(self.count)}"
                entries.append(f"    03 {total} column {column + 1} pic {self.draw.choice(TOTALS)} sum {self.added(level)}.")
                named.append((total, level))
                column += 11
        self.totals += named
        self.groups.append("\n".join(entries))

    def plus(self) -> int:
        if self.short:
            return 1
        return self.draw.randint(3, 14) if self.chance(0.02) else self.draw.choice([1, 1, 1, 2, 3])

    def items(self, kind: str) -> Iterator[tuple[str, int]]:
        """Some items, each with the column where it ends."""
        column = 8
        for _ in range(self.draw.randint(1, 4)):
            what = self.draw.choice([w for w in WIDTHS if w not in self.unknown and (w != "line-counter" or kind != "report footing")])
            gap = self.draw.randint(0, 3)
            place = f"column {column + gap}" if self.chance(0.7) else f"column plus {gap + 1}"
            picture = self.draw.choice(AMOUNTS) if what == "amt" else PICTURES[what]
            shown = "value " + self.draw.choice(["'abc'", "'a'", "' '", "all '-'"]) if what == "text" else f"source {what}"
            shown += " blank when zero" if what == "n" and self.chance(0.3) else ""
            shown += " group indicate" if kind in ("detail", "de") and self.chance(0.25) else ""
            column += gap + WIDTHS[what]
            yield f"{place} pic {picture} {shown}", column

    def added(self, level: int) -> str:
        below = [name for name, of in self.totals if of > level]
        return self.draw.choice(below) if below and self.chance(0.4) else self.draw.choice(["amt", "amt n", "n", "cp"])

    # -- the statements --------------------------------------------------------------------
    def statements(self, details: int) -> Iterator[str]:
        for _ in range(self.draw.choice([1, 1, 1, 2])):
            yield "    initiate rep"
            for _ in range(self.draw.choice([0, 1, 2, 3, 8, 20, 50])):
                yield "    add 1 to n cp"
                yield from self.changes()
                yield f"    generate d{self.draw.randrange(details)}"
                if self.chance(0.5):
                    yield f"    display line-counter ' ' {'n' if self.endless else 'page-counter'}"
            if self.chance(0.3):
                yield "    move 77 to kn move 'zz' to kt move 9 to ks"
            yield "    terminate rep"

    def changes(self) -> Iterator[str]:
        if self.chance(0.1):
            yield "    add 1 to ks"
        if self.chance(0.2):
            yield f"    move '{self.draw.choice('abc')}' to kt"
        if self.chance(0.3):
            yield f"    move {self.draw.randint(1, 2)} to kn"
        if self.chance(0.8):
            yield f"    move {self.draw.choice(['', '-'])}{self.draw.randint(0, 9999)}.{self.draw.randint(0, 99):02d} to amt"
        yield f"    move '{self.draw.choice(['x', 'yy y', '  z'])}' to tx"


def outcome(command: list[str], folder: Path) -> tuple[int, bytes, bytes]:
    """The exit code, the screen and the report."""
    folder.mkdir()
    done = subprocess.run(command, cwd=folder, capture_output=True, timeout=120)
    report = folder / "a.out"
    return done.returncode, done.stdout, report.read_bytes() if report.exists() else b""


def compare(job: tuple[int, str, Path | None, str]) -> tuple[int, str]:
    """The verdict on a program."""
    seed, target, keep, form = job
    with tempfile.TemporaryDirectory() as work:
        here = keep or Path(work)
        source = here / "REPORT.cob"
        source.write_text(RandomReport(seed, form).text())
        subprocess.run(["cobc", "-x", "-w", "-free", "-o", str(here / "reference"), str(source)], check=True, capture_output=True)
        command = [sys.executable, "-m", "cobolean", "--free", str(source), "-o", str(here / "out"), "--target", target]
        written = subprocess.run(command, capture_output=True, text=True)
        if written.returncode:
            return seed, "refused: " + written.stderr.splitlines()[1].partition("report: ")[2].partition(").")[0]
        run = written.stdout.partition("To run it: ")[2].splitlines()[0] if target != "python" else f"{sys.executable} {here}/out/report.py"
        ours = outcome(shlex.split(run), here / "ours")
        if ours == outcome([str(here / "reference")], here / "theirs"):
            return seed, "identical"
        return seed, "stopped" if ours[0] == 77 else "DIFFERENT"


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("numbers", help="FIRST:END")
    a.add_argument("--target", choices=("python", "java", "rust"), default="python")
    a.add_argument("--keep", type=Path)
    a.add_argument(
        "--form", choices=("", "endless", "short", "joined"), default="", help="without a PAGE clause; without FIRST DETAIL; LINE and COLUMN in one entry"
    )
    args = a.parse_args()
    if args.keep:
        args.keep.mkdir(parents=True)
    jobs = [(seed, args.target, args.keep, args.form) for seed in range(*map(int, args.numbers.split(":")))]
    found: dict[str, list[int]] = collections.defaultdict(list)
    with multiprocessing.Pool() as pool:
        for seed, verdict in pool.imap_unordered(compare, jobs):
            found[verdict].append(seed)
    for verdict, seeds in sorted(found.items(), key=lambda x: -len(x[1])):
        print(len(seeds), verdict, *(sorted(seeds)[:20] if verdict in ("DIFFERENT", "stopped") else []))
    return int("DIFFERENT" in found)


if __name__ == "__main__":
    sys.exit(main())
