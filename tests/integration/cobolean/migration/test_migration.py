"""A program that moves from COBOL to its translation, and back. GnuCOBOL runs the original."""

import hashlib
import shutil
from pathlib import Path

import pytest

from cobolean.migration.ledger import held

from .conftest import Migration

pytestmark = pytest.mark.skipif(shutil.which("cobc") is None, reason="GnuCOBOL is not installed")


def moved(migration: Migration) -> None:
    """Two identical nights, then the translation alone."""
    assert migration.decide("both").returncode == 0
    for amount in ("00100", "00200"):
        assert "identical" in migration.night(amount).stderr
    done = migration.decide("move")
    assert done.returncode == 0, done.stderr


def test_a_program_moves_and_comes_back(migration: Migration) -> None:
    """The totals go on from one side to the other."""
    # GIVEN a night in COBOL alone
    done = migration.night("00001")
    assert done.returncode == 0 and "MIGRATION" not in done.stderr and migration.total == "0000001"
    assert migration.decide("move").returncode == 2
    # WHEN the program moves, works, is checked, and comes back
    moved(migration)
    assert "translated, not checked yet" in migration.night("00300").stderr
    assert migration.total == "0000601"
    assert "identical" in migration.ask("check").stdout
    assert migration.decide("back").returncode == 0
    migration.night("00400")
    # THEN nothing was lost on the way
    assert migration.total == "0001001"
    assert (migration.folder / "spool" / "ADD.SYSOUT").read_text(encoding="ascii") == "RECORDS 0001\n"


def test_the_cobol_takes_over_when_the_translation_has_no_answer(migration: Migration) -> None:
    """Exit code 77 in the middle of the night, after a first record was already added."""
    # GIVEN a program that has moved
    moved(migration)
    # WHEN an amount holds a letter
    done = migration.night("00010", "0A020")
    # THEN the COBOL has done the whole night, once, on the files as they were
    assert done.returncode == 0 and "the results of COBOL are kept" in done.stderr
    alone = migration.total
    assert migration.ledger.mode("ADDS") == "cobol"
    run = migration.ledger.of("run")[-1]
    assert run["cobol"]["ending"] == "code 0" and run["translated"]["ending"] == "stopped"
    assert migration.ledger.kept(run["given"]["TOTALS"][0])[4:11] == b"0000300" and int(alone) >= 310


def test_a_late_check_finds_what_three_nights_did_not_show(migration: Migration) -> None:
    """The part of the risk that is left, and what limits it."""
    # GIVEN a fault that only large amounts show, and that nobody noticed
    program = (migration.ledger.folder / "jobs" / "NIGHT" / "programs" / "adds" / "adds.py").read_text(encoding="utf-8")
    line = next(x for x in program.splitlines() if "t_amount" in x and "=" in x and "in_amount" in x)
    migration.forge("adds.py", line, line + "\n" + line[: len(line) - len(line.lstrip())] + "ws.t_amount += 1 if ws.in_amount > 5000 else 0")
    moved(migration)
    # WHEN a large amount comes
    migration.night("06000")
    assert migration.total == "0006301"
    done = migration.ask("check")
    # THEN the check sends the program back, and gives the right files
    assert done.returncode == 1 and "TOTALS: record 1, column 11, field T-AMOUNT" in done.stdout
    assert migration.ledger.mode("ADDS") == "cobol"
    run = migration.ledger.of("checked")[-1]["run"]
    assert migration.ask("extract", run, "-o", migration.folder / "again").returncode == 0
    assert (migration.folder / "again" / "cobol" / "TOTALS").read_text(encoding="ascii")[:11] == "K0010006300"


def test_a_translation_changed_after_the_comparison_is_not_run(migration: Migration) -> None:
    """What works is what was compared, to the byte."""
    # GIVEN a program that has moved
    moved(migration)
    # WHEN somebody edits it
    with open(migration.ledger.folder / "jobs" / "NIGHT" / "programs" / "adds" / "cobolrt.py", "a", encoding="utf-8") as h:
        h.write("# a harmless line\n")
    done = migration.night("00001")
    # THEN the COBOL works
    assert "cobolrt.py was changed after it was registered" in done.stderr
    assert migration.total == "0000301" and migration.ledger.mode("ADDS") == "cobol"


@pytest.mark.parametrize(("amount", "ending"), [("88888", "code 3000"), ("99999", "abend")])
def test_the_whole_ending_is_compared(migration: Migration, amount: str, ending: str) -> None:
    """A process returns 8 bits, and a job looks at the whole return code, and at abends."""
    # GIVEN both programs WHEN they end in an unusual way
    migration.decide("both")
    done = migration.night(amount)
    # THEN both endings are known, and the job receives them
    run = migration.ledger.of("run")[-1]
    assert run["cobol"]["ending"] == run["translated"]["ending"] == ending and run["verdict"] == "same"
    assert f"ADD                {ending}" in done.stdout


def test_files_in_use_or_changed_meanwhile_stop_the_step(migration: Migration) -> None:
    """Two jobs that write the same file at the same time have already corrupted real migrations."""
    # GIVEN another run that holds the totals
    place = migration.folder / "data" / "PAY.TOTALS"
    locks = migration.ledger.folder / "locks"
    locks.mkdir()
    with open(locks / hashlib.sha256(str(place.resolve()).encode()).hexdigest(), "w", encoding="ascii") as lock:
        assert held(lock, True, False)
        # WHEN the job runs
        done = migration.night("00001")
    # THEN it stops before it starts anything
    assert done.returncode == 77 and "PAY.TOTALS is used by another run" in done.stderr
    assert migration.total == "0000000"


def test_a_corrected_version_is_tried_on_the_nights_of_the_past(migration: Migration) -> None:
    """A night that went wrong is a test for ever."""
    # GIVEN a night where the translation had no answer
    migration.decide("both")
    migration.night("0A020")
    migration.night("00100")
    # WHEN another version is registered
    migration.forge("cobolrt.py", "import os\n", "import os  # another version\n")
    assert migration.ledger.mode("ADDS") == "both"
    done = migration.ask("replay", "ADDS")
    # THEN both nights are run again, and the first one still differs
    assert done.returncode == 1 and done.stdout.count("ADDS, run") == 2 and done.stdout.count(": same") == 1


def test_the_report_names_what_is_assumed_and_hides_the_data(migration: Migration) -> None:
    """An auditor needs the place of a difference; the values are the data of customers."""
    # GIVEN a night that went wrong
    migration.forge("adds.py", 'display("RECORDS "', 'display("SECRET "')
    migration.decide("both")
    migration.night("00100")
    # WHEN the report is written
    hidden, shown = migration.ask("report").stdout, migration.ask("report", "--values").stdout
    # THEN it says what is missing, what is assumed, and shows values only when asked
    for text in ("screen: byte 1", "nobody has explained why", "## What is assumed", "The risk is reduced, not zero", migration.ledger.last):
        assert text in hidden
    assert "SECRET" not in hidden and "SECRET" in shown


def test_the_sources_are_those_that_were_translated(migration: Migration) -> None:
    """COBOL goes on changing during a migration."""
    # GIVEN a program that may move
    migration.decide("both")
    for amount in ("00100", "00200"):
        migration.night(amount)
    # WHEN its source changes
    source: Path = migration.folder / "ADDS.cbl"
    source.write_text(source.read_text(encoding="ascii").replace("ADD 1 TO N", "ADD 2 TO N"), encoding="ascii")
    # THEN the translation of the old one cannot take its place
    done = migration.decide("move")
    assert done.returncode == 2 and "ADDS.cbl was changed since it was translated" in done.stderr
