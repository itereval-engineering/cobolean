"""A job written in a test, translated and run the way a user does it."""

import subprocess
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]
PROGRAMS = {
    # gives the return code that PARM asks for; over 4095 it abends
    "ENDS": """       IDENTIFICATION DIVISION.
       PROGRAM-ID. ENDS.
       DATA DIVISION.
       LINKAGE SECTION.
       01  P.
           05  P-LENGTH PIC S9(4) COMP.
           05  P-CODE   PIC 9(4).
       PROCEDURE DIVISION USING P.
           IF P-CODE = 9999
               CALL 'NOTHERE'
           END-IF.
           MOVE P-CODE TO RETURN-CODE.
           GOBACK.
""",
    # copies INPUT to OUTPUT, counts, and shows what SYSIN and PARM hold
    "COPIES": """       IDENTIFICATION DIVISION.
       PROGRAM-ID. COPIES.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT F-IN ASSIGN TO UT-S-INFILE.
           SELECT F-OUT ASSIGN TO OUTFILE.
       DATA DIVISION.
       FILE SECTION.
       FD  F-IN.
       01  IN-REC PIC X(80).
       FD  F-OUT.
       01  OUT-REC PIC X(80).
       WORKING-STORAGE SECTION.
       01  N PIC 9(3) VALUE 0.
       01  DONE PIC X VALUE 'N'.
       01  TYPED PIC X(10).
       PROCEDURE DIVISION.
       MAIN-P.
           ACCEPT TYPED.
           OPEN INPUT F-IN OUTPUT F-OUT.
           PERFORM UNTIL DONE = 'Y'
               READ F-IN AT END MOVE 'Y' TO DONE
               NOT AT END ADD 1 TO N WRITE OUT-REC FROM IN-REC
               END-READ
           END-PERFORM.
           CLOSE F-IN F-OUT.
           DISPLAY TYPED N.
           STOP RUN.
""",
}


@dataclass
class Jobs:
    """A folder with programs, a job, and the data sets that it leaves."""

    folder: Path
    python: Command
    options: list[str] = field(default_factory=list)

    def translate(self, jcl: str, *options: str | Path, **members: str) -> subprocess.CompletedProcess[str]:
        """`members`: what the folder of procedures holds."""
        (self.folder / "T.jcl").write_text(jcl, encoding="latin-1")
        procs = self.folder / "procs"
        procs.mkdir(exist_ok=True)
        for name, text in members.items():
            (procs / f"{name}.jcl").write_text(text, encoding="latin-1")
        return self.python(
            "-m", "cobolean.jcl.cli", self.folder / "T.jcl", "-o", self.folder / "out", "--programs", self.folder / "cobol", "--procs", procs, *options
        )

    def run(self, *options: str) -> subprocess.CompletedProcess[str]:
        """The script, on the data sets of the folder `data`."""
        return self.python(self.folder / "out" / "job.py", "--data", self.folder / "data", "--sysout", self.folder / "spool", *options)

    def steps(self, jcl: str, **members: str) -> list[str]:
        """How the steps ended, then the job."""
        done = self.translate("//T JOB 1\n" + jcl, **members)
        assert done.returncode == 0, done.stderr
        return self.run().stdout.splitlines()

    def refusal(self, jcl: str) -> str:
        """Why the job is refused; nothing must be written."""
        done = self.translate("//T JOB 1\n" + jcl)
        assert done.returncode == 2, done.stdout + done.stderr
        assert not (self.folder / "out").exists()
        return done.stderr

    def data(self, name: str) -> bytes:
        """The content of a data set."""
        return (self.folder / "data" / name).read_bytes()

    def put(self, name: str, *records: str) -> None:
        """A data set of 80-byte records."""
        (self.folder / "data" / name).write_text("".join(r.ljust(80) for r in records), encoding="latin-1")

    def names(self) -> list[str]:
        """The data sets that exist."""
        return sorted(p.name for p in (self.folder / "data").iterdir() if p.name != ".catalog.json")


@pytest.fixture
def jobs(run_python: Command, tmp_path: Path) -> Jobs:
    """An empty catalog, and two programs."""
    (tmp_path / "cobol").mkdir()
    (tmp_path / "data").mkdir()
    for name, text in PROGRAMS.items():
        (tmp_path / "cobol" / f"{name}.cbl").write_text(text, encoding="ascii")
    return Jobs(tmp_path, partial(run_python))
