"""Survey CardDemo, translate and prove its programs, and compile the original COBOL."""

import csv
import os
import shutil
import subprocess
import sys
import time
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

from engines import LANGUAGES

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
CARDDEMO = HERE / "carddemo"
GNUCOBOL: list[str] = []
IBM = ["--ibm", "COMPAT", "--quote", "single"]

#: the programs that are run -> their sources, the main program first
PROGRAMS = {
    "CBTRN01C": ["carddemo/cbl/CBTRN01C.cbl"],
    "CBTRN02C": ["carddemo/cbl/CBTRN02C.cbl"],
    "INTDRV": ["glue/INTDRV.cbl", "carddemo/cbl/CBACT04C.cbl"],
    "CBTRN03C": ["carddemo/cbl/CBTRN03C.cbl"],
    "CBSTM03A": ["repaired/CBSTM03A.cbl", "carddemo/cbl/CBSTM03B.CBL"],
    "CBACT01C": ["carddemo/cbl/CBACT01C.cbl", "glue/COBDATFT.cbl"],
    "CBACT02C": ["carddemo/cbl/CBACT02C.cbl"],
    "CBACT03C": ["carddemo/cbl/CBACT03C.cbl"],
    "CBCUS01C": ["carddemo/cbl/CBCUS01C.cbl"],
    "COBSWAIT": ["carddemo/cbl/COBSWAIT.cbl"],
}

#: Lean is asked about a Python file that was changed by hand after the translation
ASK_LEAN = """
import sys
from pathlib import Path
from cobolean import proving, python_reader
from cobolean.loading import ReadOptions, load
source, translated, copybooks = map(Path, sys.argv[1:])
program, _ = load(source, ReadOptions(copybooks=[copybooks]))
lean = translated.with_suffix(".lean")
lean.write_text(proving.statement(program, python_reader.Reader(translated.read_text()).program(proving.NAMESPACE), "Proof", "py"))
try:
    proving.check(lean, "Proof")
    print("accepted")
except proving.ProofError:
    print("refused")
"""


@dataclass
class Outcome:
    """What the translator and Lean answered for one program in one language."""

    program: str
    language: str
    code: int
    proved: bool
    message: str = field(repr=False)


class Workshop:
    """Everything is written to one work folder. The repository only receives what Lean compiles."""

    def __init__(self, work: Path, prove: bool, jobs: int) -> None:
        self.work, self.prove, self.jobs = work, prove, jobs
        self.environment = {**os.environ, "CARGO_TARGET_DIR": str(work / "cargo")}  # the Rust library is compiled once

    def _python(self, *arguments: str | Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, *map(str, arguments)], cwd=ROOT, env=self.environment, capture_output=True, text=True, check=False)

    def copybooks(self) -> list[Path]:
        """All the copybooks of CardDemo. Its Db2 declarations end in .dcl, a name the translator does not look for."""
        renamed = self.work / "dcl"
        renamed.mkdir(parents=True, exist_ok=True)
        for f in CARDDEMO.glob("*/dcl/*.dcl"):
            shutil.copy(f, renamed / f"{f.stem}.cpy")
        return [renamed, *sorted(d for d in CARDDEMO.rglob("*") if d.is_dir() and d.name in ("cpy", "cpy-bms", "bms"))]

    def survey(self) -> list[tuple[Path, list[str]]]:
        """Every program of CardDemo with the reasons to refuse it, none when it is accepted."""
        table = self.work / "survey.csv"
        done = self._python("-m", "cobolean", CARDDEMO, "--survey", table, *IBM, *_include(self.copybooks()))
        if done.returncode:
            sys.exit(f"The survey failed:\n{done.stderr[-3000:]}")
        with open(table, newline="", encoding="utf-8") as f:
            return [(CARDDEMO / row["program"], [c for c in row["causes"].split(" | ") if c]) for row in csv.DictReader(f)]

    def translate(self, source: Path, language: str, output: Path, options: list[str], copybooks: Iterable[Path]) -> Outcome:
        """Translate one program, and prove it unless told otherwise."""
        prove = ["--prove"] if self.prove else []
        done = self._python("-m", "cobolean", source, "-o", output, "--target", language, *options, *prove, *_include(copybooks))
        if language == "rust" and done.returncode == 0:
            name = source.stem.lower()
            shutil.copy(self.work / "cargo" / "release" / name, output / name)
        proved = done.returncode == 0 and "Equivalence proved by Lean." in done.stdout
        return Outcome(source.stem.upper(), language, done.returncode, proved, (done.stdout + done.stderr)[-1500:])

    def translate_all(self, sources: Iterable[Path], folder: str, options: list[str], copybooks: list[Path]) -> list[Outcome]:
        """The same dialect for all: two Rust programs of one name would share a file of Cargo."""
        tasks = [(source, language) for source in sources for language in LANGUAGES]
        first, rest = tasks[: len(LANGUAGES)], tasks[len(LANGUAGES) :]  # the first of each language compiles what the others share

        def one(task: tuple[Path, str]) -> Outcome:
            source, language = task
            return self.translate(source, language, self.work / folder / language / source.stem.upper(), options, copybooks)

        done = [one(task) for task in first]
        with ThreadPoolExecutor(self.jobs) as pool:
            return done + list(pool.map(one, rest))

    def gather(self) -> list[Path]:
        """Put each program beside those it calls, which is where the translator looks for them."""
        shutil.rmtree(self.work / "source", ignore_errors=True)
        for program, files in PROGRAMS.items():
            folder = self.work / "source" / program
            folder.mkdir(parents=True)
            for f in files:
                shutil.copy(HERE / f, folder / f"{Path(f).stem}.cbl")
        return [self.work / "source" / program / f"{program}.cbl" for program in PROGRAMS]

    def compile_cobol(self, sources: Iterable[Path], folder: str, *options: str) -> None:
        """Compile the original programs with GnuCOBOL."""
        for main in sources:
            output = self.work / folder / main.stem
            output.mkdir(parents=True, exist_ok=True)
            called = [f for f in sorted(main.parent.iterdir()) if f != main]
            command = ["cobc", "-x", "-w", "-O2", *options, *_include(run_copybooks()), "-o", output / main.stem.lower(), main, *called]
            done = subprocess.run([str(c) for c in command], capture_output=True, text=True)
            if done.returncode:
                sys.exit(f"GnuCOBOL refuses {main.stem}:\n{done.stderr}")

    def lean_on(self, source: Path, translated: Path) -> str:
        """The answer of Lean about a Python file that may no longer be the translation of `source`."""
        done = self._python("-c", ASK_LEAN, source, translated, CARDDEMO / "cpy")
        return done.stdout.strip() or f"no answer: {done.stderr[-500:]}"


def run_copybooks() -> list[Path]:
    """The repaired copybook hides the original of the same name."""
    return [HERE / "repaired", CARDDEMO / "cpy"]


def _include(folders: Iterable[Path]) -> list[str]:
    return [x for folder in folders for x in ("-I", str(folder))]


def seconds_since(start: float) -> str:
    """A readable duration."""
    return f"{time.perf_counter() - start:.0f} s"
