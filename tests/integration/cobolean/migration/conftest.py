"""A job of one program that works in COBOL and in its translation."""

import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import pytest

from cobolean.migration.ledger import Ledger, fingerprint

from .office import Office

Command = Callable[..., subprocess.CompletedProcess[str]]
#: adds the amounts of INFILE, updates TOTALS, and returns the number of records. An amount of 99999 abends, 88888 returns 3000
ADDS = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. ADDS.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT F-IN ASSIGN TO INFILE.
           SELECT F-TOT ASSIGN TO TOTALS ORGANIZATION INDEXED
               ACCESS RANDOM RECORD KEY T-KEY.
       DATA DIVISION.
       FILE SECTION.
       FD  F-IN.
       01  IN-REC.
           05  IN-KEY    PIC X(4).
           05  IN-AMOUNT PIC S9(5).
           05  FILLER    PIC X(71).
       FD  F-TOT.
       01  T-REC.
           05  T-KEY     PIC X(4).
           05  T-AMOUNT  PIC 9(7).
       WORKING-STORAGE SECTION.
       01  N    PIC 9(4) VALUE 0.
       01  DONE PIC X VALUE 'N'.
       PROCEDURE DIVISION.
       MAIN-P.
           OPEN INPUT F-IN I-O F-TOT.
           PERFORM UNTIL DONE = 'Y'
               READ F-IN AT END MOVE 'Y' TO DONE
               NOT AT END PERFORM ONE-P
               END-READ
           END-PERFORM.
           CLOSE F-IN F-TOT.
           DISPLAY 'RECORDS ' N.
           STOP RUN.
       ONE-P.
           ADD 1 TO N.
           MOVE IN-KEY TO T-KEY.
           READ F-TOT.
           ADD IN-AMOUNT TO T-AMOUNT.
           REWRITE T-REC.
           IF IN-AMOUNT = 99999 CALL 'NOTHERE' END-IF.
           IF IN-AMOUNT = 88888 MOVE 3000 TO RETURN-CODE END-IF.
"""
JOB = """//NIGHT JOB 1
//ADD    EXEC PGM=ADDS
//INFILE DD DSN=PAY.IN,DISP=SHR
//TOTALS DD DSN=PAY.TOTALS,DISP=SHR
"""
LOAD = """//LOAD JOB 1
//A EXEC PGM=IDCAMS
//IN DD DSN=PAY.START,DISP=SHR
//SYSIN DD *
  DEFINE CLUSTER (NAME(PAY.TOTALS) INDEXED KEYS(4 0) RECORDSIZE(11 11))
  REPRO INFILE(IN) OUTDATASET(PAY.TOTALS)
/*
"""


@dataclass
class Migration:
    """The migration, the data sets, and the commands that a user types."""

    folder: Path
    python: Command

    @property
    def ledger(self) -> Ledger:
        """What the journal says now."""
        return Ledger(self.folder / "migration")

    def ask(self, command: str, *options: str | Path) -> subprocess.CompletedProcess[str]:
        """`cobolean-migrate`."""
        return self.python("-m", "cobolean.migration.cli", command, self.folder / "migration", *options)

    def decide(self, command: str, program: str = "ADDS") -> subprocess.CompletedProcess[str]:
        """Who works from now on."""
        return self.ask(command, program, "--by", "Ada", "--because", "a test")

    def register(self, *options: str, proved: bool = True) -> None:
        """Without Lean, a test says itself that the proof was accepted."""
        done = self.ask("add", self.folder / "NIGHT.jcl", *options)
        assert done.returncode == 0, done.stdout + done.stderr
        if proved:
            self.forge()

    def forge(self, name: str = "", right: str = "", wrong: str = "") -> None:
        """Register the translation as proved, after a change that nobody noticed."""
        ledger = self.ledger
        old = ledger.builds("ADDS")[0]
        place = ledger.folder / "jobs" / "NIGHT" / "programs" / "adds"
        if name:
            text = (place / name).read_text(encoding="utf-8")
            assert text.count(right) == 1
            (place / name).write_text(text.replace(right, wrong), encoding="utf-8", newline="\n")
        from cobolean.migration.registering import executed

        build = {**old, "proved": True, "translation": executed(place, "python", "adds")}
        build["id"] = fingerprint({k: v for k, v in build.items() if k not in ("id", "binary", "origins")})
        table = ledger.folder / "jobs" / "NIGHT" / "programs.json"
        table.write_text(table.read_text(encoding="utf-8").replace(old["id"], build["id"]), encoding="utf-8")
        ledger.add("registered", job="NIGHT", builds=[build], jcl="")

    def night(self, *amounts: str) -> subprocess.CompletedProcess[str]:
        """Run the job on these amounts, all for the same key. The totals follow from night to night."""
        (self.folder / "data" / "PAY.IN").write_text("".join(f"K001{a}".ljust(80) for a in amounts), encoding="ascii")
        script = self.folder / "migration" / "jobs" / "NIGHT" / "job.py"
        return self.python(script, "--data", self.folder / "data", "--sysout", self.folder / "spool")

    @property
    def total(self) -> str:
        """The total of the first key."""
        return (self.folder / "data" / "PAY.TOTALS").read_text(encoding="ascii")[4:11]


@pytest.fixture
def empty_migration(run_python: Command, tmp_path: Path) -> Migration:
    """A program, its job, and a migration that asks for two nights."""
    (tmp_path / "ADDS.cbl").write_text(ADDS, encoding="ascii")
    (tmp_path / "NIGHT.jcl").write_text(JOB, encoding="ascii")
    migration = Migration(tmp_path, run_python)
    assert migration.ask("create", "--runs", "2").returncode == 0
    return migration


@pytest.fixture
def migration(empty_migration: Migration) -> Migration:
    """The program is registered, and two totals are loaded."""
    folder = empty_migration.folder
    (folder / "LOAD.jcl").write_text(LOAD, encoding="ascii")
    (folder / "data").mkdir()
    (folder / "data" / "PAY.START").write_text("K0010000000K0020000050", encoding="ascii")
    done = empty_migration.python("-m", "cobolean.jcl.cli", folder / "LOAD.jcl", "-o", folder / "load")
    assert done.returncode == 0, done.stderr
    done = empty_migration.python(folder / "load" / "job.py", "--data", folder / "data", "--sysout", folder / "spool", "--describe", "PAY.START=FB,11")
    assert done.returncode == 0, done.stdout + done.stderr
    empty_migration.register()
    return empty_migration


@pytest.fixture
def office(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Office:
    """A program with EXEC SQL and its database. Nothing is registered yet."""
    return Office(tmp_path, monkeypatch)
