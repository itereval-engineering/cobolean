"""A program with EXEC SQL moves: the database works once, and the other program receives the same answers."""

import shutil
from typing import Any

import pytest

from cobolean.migration import checking, rules
from cobolean.migration.ledger import MigrationError

from .bills import KINDS, TABLES
from .office import Office

pytestmark = pytest.mark.skipif(shutil.which("cobc") is None, reason="GnuCOBOL is not installed")


@pytest.mark.parametrize("target", ["python", "java"])
def test_the_database_is_the_same_whoever_works(office: Office, target: str) -> None:
    """A cursor, NULL, VARCHAR, a duplicate key, a COMMIT, and a second program in the same transaction."""
    if target == "java" and not shutil.which("javac"):
        pytest.skip("no JDK")
    # GIVEN a registered program
    office.add(target=target)
    before = office.rows()
    # WHEN each side works, from the same database
    cobol, both, moved = office.nights("cobol", "both", "translated")
    # THEN nothing differs, and the database was changed once
    assert cobol == both == moved
    assert cobol[2][0] == [(1, "DURAND", "LYON", 11.75), (2, "MARTIN", None, 81.25), (3, "PETIT", "LILLE", -44.25), (4, "ROUX", "PARIS", 8.25)] != before[0]
    assert b"NOTED BEFORE" in cobol[0] and b"(NONE)" in cobol[1] and b"TOTAL        101.25" in cobol[0]
    assert [r["verdict"] for r in office.ledger.of("run")] == ["same", "unchecked"]
    # AND the check of the next morning does not need the database
    office.base.unlink()
    assert checking.check(office.ledger, checking.unchecked(office.ledger)[0]) == []


@pytest.mark.parametrize("target", ["python", "java"])
def test_every_kind_of_field_and_every_error(office: Office, target: str) -> None:
    """Structures, tables, indicators, texts that are cut, errors, ROLLBACK, two statements on a line."""
    if target == "java" and not shutil.which("javac"):
        pytest.skip("no JDK")
    (office.folder / "BILLS.cbl").write_text(KINDS, encoding="ascii")
    office.add(target=target)
    cobol, both, moved = office.nights("cobol", "both", "translated")
    assert cobol == both == moved
    lines = cobol[0].decode("ascii").splitlines()
    assert [int(x.split()[0]) for x in lines] == [0, -305, -811, -304, 0, 0, 0, -501, -502, 0, 0, 100, 0]
    assert " MAR " in lines[0] and lines[0].split()[-1] == "+000000005" == lines[-1].split()[-1]
    assert [r[2] for r in cobol[2][0]] == ["NICE", None, "NICE", "NICE"]


@pytest.mark.parametrize(
    ("right", "wrong", "where"),
    [
        ("AMOUNT + 1.25", "AMOUNT + 1.26", "SQL statement 3: UPDATE BILL"),
        ("ws.notes_ws_count + 1", "ws.notes_ws_count + 2", "SQL statement 4, value"),
        ('exchange("SQL COMMIT', 'None and exchange("SQL COMMIT', "SQL statement 8: COMMIT"),
    ],
)
def test_a_fault_never_reaches_the_database_in_both(office: Office, right: str, wrong: str, where: str) -> None:
    """The first statement that differs is named, and only the COBOL has worked."""
    office.add()
    ((_, _, expected),) = office.nights("cobol")
    office.base.unlink()
    office.sql(TABLES)
    office.plant(right, wrong)
    office.decide("both")
    _, said, _ = office.night()
    assert "DIFFERENT" in said and where in said
    assert office.rows() == expected


def test_a_value_wrong_after_the_move_sends_the_program_back(office: Office) -> None:
    """What was written stays to be corrected: the check says which statement was wrong."""
    office.add("translated")
    office.plant("ws.notes_ws_count + 1", "ws.notes_ws_count + 2")
    assert "not checked yet" in office.night()[1]
    found = checking.check(office.ledger, checking.unchecked(office.ledger)[0])
    assert found[0]["where"].startswith("SQL statement 4, value 3 of INSERT INTO NOTE")
    assert office.ledger.mode("BILLS") == "cobol"


def test_a_past_night_is_done_again_without_the_database(office: Office) -> None:
    """The answers were kept. Another COBOL would ask other things: that night is no longer asked of it."""
    office.add("both")
    office.plant("ws.notes_ws_count + 1", "ws.notes_ws_count + 2")
    office.night()
    office.base.unlink()
    office.add("both")
    build = office.ledger.builds("BILLS")[0]
    (past,) = checking.recorded(office.ledger, build)
    assert checking.replay(office.ledger, build, past)["verdict"] == "same"
    office.change("BILLS.cbl", "AMOUNT + 1.25", "AMOUNT + 1.5")
    office.add("both")
    assert checking.recorded(office.ledger, office.ledger.builds("BILLS")[0]) == []
    assert not [x for x in rules.missing(office.ledger, "BILLS") if "not tried again" in x]


def test_nights_with_other_answers_are_other_data(office: Office) -> None:
    """The rule of a move counts nights on different data, and here the data are in the database."""
    office.add("both")
    office.night()
    office.night()
    assert len({r["entry"] for r in office.ledger.of("run")}) == 2


@pytest.mark.parametrize(
    ("old", "new", "options", "why"),
    [
        ("", "", {"target": "rust"}, "neither --ibm nor --target rust"),
        ("", "", {"in_cobol": ["NOTES"]}, "--in-cobol does not go with it"),
        ("EXEC SQL COMMIT", "EXEC SQL CALL PROC(:WS-SEEN)", {}, "EXEC SQL CALL in a program that moves"),
        ("UPDATE BILL SET", "UPDATE BILL SET TOWN = :NOBODY,", {}, "nothing is registered"),
    ],
)
def test_what_cannot_move_is_refused(office: Office, old: str, new: str, options: dict[str, Any], why: str) -> None:
    """Before anything runs."""
    if old:
        office.change("BILLS.cbl", old, new)
    with pytest.raises(MigrationError, match=why):
        office.add(**options)
    assert not office.ledger.builds()


def test_the_database_must_be_named(office: Office, monkeypatch: pytest.MonkeyPatch) -> None:
    """A connection of any Python module will do."""
    office.add()
    monkeypatch.delenv("COBOLEAN_DATABASE")
    with pytest.raises(MigrationError, match="set COBOLEAN_DATABASE"):
        office.night()
    module = office.folder / "ours.py"
    module.write_text(f"import sqlite3\n\n\ndef connect():\n    return sqlite3.connect({str(office.base)!r})\n", encoding="utf-8")
    monkeypatch.setenv("COBOLEAN_DATABASE", f"{module}:connect")
    assert office.night()[0].ending == "code 0"


def test_a_connection_that_keeps_nothing_to_undo_is_refused(office: Office, monkeypatch: pytest.MonkeyPatch) -> None:
    """With autocommit, a program that fails would leave half of its work."""
    office.add()
    module = office.folder / "ours.py"
    module.write_text(f"import sqlite3\n\n\ndef connect():\n    return sqlite3.connect({str(office.base)!r}, isolation_level=None)\n", encoding="utf-8")
    monkeypatch.setenv("COBOLEAN_DATABASE", f"{module}:connect")
    with pytest.raises(MigrationError, match="Turn its autocommit off"):
        office.night()


def test_files_alone_do_not_check_a_program_with_sql(office: Office) -> None:
    """`record` compares with the files of a mainframe."""
    office.add()
    with pytest.raises(MigrationError, match="files alone"):
        checking.record(office.ledger, office.ledger.builds("BILLS")[0], office.folder, office.folder, {})


@pytest.mark.skipif(shutil.which("lake") is None, reason="Lean is not installed")
def test_a_proved_program_may_move_after_nights_with_other_answers(office: Office) -> None:
    """The same rule as for the programs without SQL."""
    # GIVEN a proved translation, whose amounts were raised by the first night
    office.add("both", prove=True)
    office.night()
    assert rules.missing(office.ledger, "BILLS")
    # WHEN a second night is identical
    office.night()
    # THEN nothing is missing
    assert rules.missing(office.ledger, "BILLS") == []


def test_the_whole_way_with_the_commands(office: Office, run_python: Any) -> None:
    """The script of the job, the check of the next morning and the report, as somebody types them."""
    # GIVEN a program that works alone
    office.add("translated")
    here, script = office.ledger.folder, office.ledger.folder / "jobs" / "PAY" / "job.py"
    (office.folder / "data").mkdir()
    # WHEN the job runs
    done = run_python(script, "--data", office.folder / "data", "--sysout", office.folder / "spool")
    # THEN its results are in the files and in the database
    assert done.returncode == 0, done.stdout + done.stderr
    assert (office.folder / "data" / "PAY.OUT").read_bytes().startswith(b"LYON") and office.rows()[0][0][3] == 11.75
    assert run_python("-m", "cobolean.migration.cli", "check", here).returncode == 0
    assert "7 SQL statements" in run_python("-m", "cobolean.migration.cli", "report", here).stdout


def test_a_connection_that_fails_is_told(office: Office, monkeypatch: pytest.MonkeyPatch) -> None:
    """Whatever the function of the user raises."""
    office.add()
    (office.folder / "ours.py").write_text("def connect():\n    raise OSError('no server')\n", encoding="utf-8")
    monkeypatch.setenv("COBOLEAN_DATABASE", f"{office.folder / 'ours.py'}:connect")
    with pytest.raises(MigrationError, match="no connection from .*: no server"):
        office.night()
