"""A program with EXEC SQL fails: nothing is lost, and nothing is done twice."""

import shutil
from pathlib import Path

import pytest

from cobolean.migration.ledger import MigrationError

from .bills import TABLES
from .office import Office

pytestmark = pytest.mark.skipif(shutil.which("cobc") is None, reason="GnuCOBOL is not installed")
LOST = "raise RuntimeError('a crash')"


def crash(office: Office, at: str) -> None:
    """The translation dies just before this statement."""
    place = office.ledger.folder / "jobs" / "PAY" / "programs" / "bills" / "bills.py"
    line = next(x for x in place.read_text(encoding="utf-8").splitlines() if at in x)
    office.plant(line, line[: len(line) - len(line.lstrip())] + LOST + "\n" + line)


def test_a_translation_that_dies_leaves_nothing_in_the_database(office: Office) -> None:
    """The COBOL then works on the database as it was."""
    office.add()
    ((screen, file, expected),) = office.nights("cobol")
    office.base.unlink()
    office.sql(TABLES)
    office.decide("translated")
    crash(office, "SQL COMMIT")
    chosen, said, new = office.night()
    assert "DIFFERENT" in said and (chosen.screen, new, office.rows()) == (screen, file, expected)
    assert office.ledger.mode("BILLS") == "cobol"


def test_what_the_translation_committed_is_not_done_twice(office: Office) -> None:
    """The COBOL receives the answers up to the COMMIT, then goes on with the database."""
    # GIVEN a COMMIT once the cursor is closed, and a crash after it
    office.change("BILLS.cbl", "           IF WS-SEEN = 2\n              EXEC SQL COMMIT END-EXEC.\n", "")
    office.change(
        "BILLS.cbl",
        "           EXEC SQL CLOSE C1 END-EXEC.\n",
        "           EXEC SQL CLOSE C1 END-EXEC.\n           EXEC SQL COMMIT END-EXEC.\n           EXEC SQL DELETE FROM NOTE WHERE NUMBER = 4 END-EXEC.\n",
    )
    office.add()
    ((screen, file, expected),) = office.nights("cobol")
    office.base.unlink()
    office.sql(TABLES)
    office.decide("translated")
    crash(office, "SQL SELECT SUM")
    chosen, _, new = office.night()
    # THEN each amount was raised once
    assert (chosen.screen, new, office.rows()) == (screen, file, expected)


def test_a_cursor_held_over_a_commit_needs_somebody(office: Office) -> None:
    """Nobody can put a cursor back where it was: no guess is made."""
    office.add("translated")
    crash(office, "SQL CLOSE C1")
    with pytest.raises(MigrationError, match="start it again by hand"):
        office.night()
    assert office.ledger.mode("BILLS") == "cobol"


def test_an_abend_leaves_the_database_as_it_was(office: Office) -> None:
    """As on z/OS: no COMMIT, no change."""
    office.change("BILLS.cbl", "IF WS-SEEN = 2", "IF WS-SEEN = 200")
    office.sql("DROP TABLE NOTE;")
    office.add()
    before = office.rows()
    for mode in ("cobol", "both", "translated"):
        office.decide(mode)
        assert office.night()[0].ending == "abend" and office.rows() == before


def test_an_error_without_a_known_sqlcode_stops_the_run(office: Office) -> None:
    """A code is never made up."""
    office.sql("DROP TABLE NOTE; CREATE VIEW NOTE AS SELECT NUMBER, OWNER, 0 RANK FROM BILL;")
    office.change("BILLS.cbl", "IF WS-SEEN = 2", "IF WS-SEEN = 200")
    for mode in ("cobol", "both", "translated"):
        office.add(mode)
        before = office.rows()
        with pytest.raises(MigrationError, match="Its SQLCODE is not known"):
            office.night()
        assert office.rows() == before


@pytest.mark.parametrize("mode", ["cobol", "translated"])
def test_a_refused_commit_keeps_no_result(office: Office, mode: str) -> None:
    """The last COMMIT comes before the files are replaced."""
    office.change("BILLS.cbl", "IF WS-SEEN = 2", "IF WS-SEEN = 200")
    office.sql("CREATE TABLE MOTHER (N INTEGER PRIMARY KEY);")
    office.sql("DROP TABLE NOTE; CREATE TABLE NOTE (NUMBER INTEGER REFERENCES MOTHER (N) DEFERRABLE INITIALLY DEFERRED, WHAT TEXT, RANK INTEGER);")
    module = office.folder / "ours.py"
    module.write_text(
        f"import sqlite3\n\n\ndef connect():\n    db = sqlite3.connect({str(office.base)!r})\n    db.execute('PRAGMA foreign_keys = ON')\n    return db\n",
        encoding="utf-8",
    )
    office.add(mode)
    before = office.rows()
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("COBOLEAN_DATABASE", f"{module}:connect")
        with pytest.raises(MigrationError, match="refused the last COMMIT, SQLCODE -530"):
            office.night()
    assert office.rows() == before and not (office.folder / "box" / "OUTFILE").exists()


def test_files_that_cannot_take_their_place_after_the_commit_are_told(office: Office, monkeypatch: pytest.MonkeyPatch) -> None:
    """The results are not lost: they are beside, under a name that the message gives."""
    office.add()

    def full(self: Path, target: Path) -> None:
        raise OSError("no")

    monkeypatch.setattr(Path, "replace", full)
    with pytest.raises(MigrationError, match="the database is committed: no. Rename .*new to OUTFILE"):
        office.night()
    assert len(list((office.folder / "box").glob(".OUTFILE*.new"))) == 1


def test_what_was_committed_is_told_when_the_run_is_dropped(office: Office) -> None:
    """Nobody can undo it."""
    office.sql("CREATE TRIGGER T BEFORE INSERT ON NOTE WHEN NEW.NUMBER = 4 BEGIN SELECT RAISE(ABORT, 'a rule of the house'); END;")
    office.add()
    with pytest.raises(MigrationError, match="a rule of the house.*What was committed during the run stays"):
        office.night()
    assert [r[3] for r in office.rows()[0]] == [11.75, 81.25, -45.5, 7]
