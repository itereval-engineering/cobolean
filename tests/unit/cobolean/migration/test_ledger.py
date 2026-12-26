"""The journal of a migration: what was written cannot be changed without being seen, and it alone says who works."""

from pathlib import Path

import pytest

from cobolean.migration.ledger import AUTOMATIC, Ledger, MigrationError
from cobolean.migration.rules import missing

BUILD = {"id": "one", "program": "PAY", "job": "NIGHT", "proved": True, "origins": {}, "cobol": "PAY-1"}


@pytest.fixture
def ledger(tmp_path: Path) -> Ledger:
    """One proved program, in both, that needs two identical runs, one of them for the end of a month."""
    ledger = Ledger.create(tmp_path / "migration", 2, ["month-end"])
    ledger.add("registered", job="NIGHT", builds=[BUILD])
    ledger.move("PAY", "both", "Ada", "first nights")
    return ledger


def ran(ledger: Ledger, entry: str, verdict: str = "same", cycle: str = "", build: str = "one") -> str:
    """A run in the journal."""
    name = f"run-{len(ledger.entries)}"
    ledger.add("run", run=name, program="PAY", job="NIGHT", build=build, entry=entry, verdict=verdict, cycle=cycle)
    return name


@pytest.mark.parametrize("change", ["edit", "remove", "swap"])
def test_a_journal_changed_afterwards_is_refused(ledger: Ledger, change: str) -> None:
    """An auditor must be able to rely on what is written."""
    # GIVEN a journal of several entries
    ran(ledger, "a", "different")
    lines = ledger.journal.read_text(encoding="utf-8").splitlines()
    # WHEN somebody changes it by hand
    if change == "edit":
        lines[-1] = lines[-1].replace('"different"', '"same"')
    elif change == "remove":
        del lines[1]
    else:
        lines[1], lines[2] = lines[2], lines[1]
    ledger.journal.write_text("\n".join(lines) + "\n", encoding="utf-8")
    # THEN nothing can be done with it
    with pytest.raises(MigrationError, match="line"):
        Ledger(ledger.folder)


def test_a_move_needs_different_data_and_every_cycle(ledger: Ledger) -> None:
    """The same night ten times proves nothing more than once."""
    # GIVEN two identical runs on the same data
    ran(ledger, "a")
    ran(ledger, "a")
    assert [x.partition(": ")[2] for x in missing(ledger, "PAY")] == ["1 of the 2 identical runs on different data", "no identical run for month-end"]
    # WHEN another night comes, at the end of the month
    ran(ledger, "b", cycle="month-end")
    # THEN the program may move
    assert missing(ledger, "PAY") == []


def test_a_difference_starts_the_count_again_and_wants_a_reason(ledger: Ledger) -> None:
    """Good nights do not make up for a bad one."""
    # GIVEN a program that may move
    ran(ledger, "a")
    ran(ledger, "b", cycle="month-end")
    # WHEN a run differs, then two are identical again
    bad = ran(ledger, "c", "different")
    ran(ledger, "a")
    assert "1 of the 2 identical runs on different data" in missing(ledger, "PAY")[1]
    ran(ledger, "b", cycle="month-end")
    # THEN somebody has to say why
    assert len(missing(ledger, "PAY")) == 1 and "nobody has explained why" in missing(ledger, "PAY")[0]
    ledger.add("explained", run=bad, cause="environment", by="Ada", because="a disk was full")
    assert missing(ledger, "PAY") == []


def test_a_fault_of_the_translation_needs_another_one_tried_on_the_same_data(ledger: Ledger) -> None:
    """An explanation does not correct a program."""
    # GIVEN a run that was wrong because of the translation
    bad = ran(ledger, "c", "different")
    ledger.add("explained", run=bad, cause="translation", by="Ada", because="a wrong rounding")
    ran(ledger, "a")
    ran(ledger, "b", cycle="month-end")
    assert "register a corrected one" in missing(ledger, "PAY")[0]
    # WHEN a corrected one is registered, and passes other nights
    ledger.add("registered", job="NIGHT", builds=[{**BUILD, "id": "two"}])
    ran(ledger, "a", build="two")
    ran(ledger, "b", cycle="month-end", build="two")
    # THEN the night that went wrong has to be tried again
    assert "cobolean-migrate replay" in missing(ledger, "PAY")[0]
    ran(ledger, "c", build="two")
    assert missing(ledger, "PAY") == []


def test_a_new_version_puts_the_program_back_in_cobol(ledger: Ledger) -> None:
    """What was decided for one translation says nothing of another."""
    # GIVEN a program that works in its translation
    ledger.move("PAY", "translated", "Ada", "identical")
    assert ledger.mode("PAY") == "translated"
    # WHEN another translation is registered
    ledger.add("registered", job="NIGHT", builds=[{**BUILD, "id": "two"}])
    # THEN the COBOL works, and going back needs no rule
    assert ledger.mode("PAY") == "cobol"
    ledger.move("PAY", "cobol", AUTOMATIC, "a difference")
    assert Ledger(ledger.folder).mode("PAY") == "cobol"


def test_a_content_changed_on_the_disk_is_not_given_back(ledger: Ledger) -> None:
    """A run done again must receive what it received."""
    # GIVEN a content that was kept
    name = ledger.keep(b"100.00")
    assert ledger.kept(name) == b"100.00"
    # WHEN its file changes
    (ledger.folder / "store" / name[:2] / name).write_bytes(b"900.00")
    # THEN it is refused
    with pytest.raises(MigrationError, match="was changed"):
        ledger.kept(name)
