"""The COBOL stays on its mainframe: the translation is compared with the files that it wrote there. No COBOL compiler is needed."""

from pathlib import Path

import pytest

from .conftest import Migration


@pytest.fixture
def recorded(empty_migration: Migration) -> Migration:
    """The files of one step, in EBCDIC, as a transfer in binary gives them."""
    empty_migration.register("--ibm", "COMPAT")
    empty_migration.decide("both")
    for name, files in {
        "before": {"INFILE": "K00100100".ljust(80), "TOTALS": "K0010000000K0020000050"},
        "after": {"TOTALS": "K0010000100K0020000050"},
    }.items():
        (empty_migration.folder / name).mkdir()
        for dd, text in files.items():
            (empty_migration.folder / name / dd).write_bytes(text.encode("cp037"))
    return empty_migration


def record(migration: Migration, *options: str):
    """The command that a user types."""
    folders = ("--before", migration.folder / "before", "--after", migration.folder / "after")
    return migration.ask("record", "ADDS", *folders, "--source", "written by hand for this test", *options)


def test_files_that_agree_and_files_that_do_not(recorded: Migration) -> None:
    """Every byte is compared, unless a column is named, and the report says which."""
    # GIVEN the files of a night WHEN they are compared THEN they are the same
    done = record(recorded)
    assert done.returncode == 0 and ": same" in done.stdout, done.stdout + done.stderr
    # WHEN one byte is not the one expected
    file: Path = recorded.folder / "after" / "TOTALS"
    file.write_bytes(file.read_bytes().replace("0000100".encode("cp037"), "0000101".encode("cp037")))
    # THEN it is found
    done = record(recorded)
    assert done.returncode == 1 and "TOTALS: record 1, column 11, field T-AMOUNT" in done.stdout
    # AND a column can be left out, which the report shows, with the origin of the files
    assert record(recorded, "--ignore", "TOTALS:11,1").returncode == 0
    report = recorded.ask("report").stdout
    assert "Not compared: TOTALS columns 11-11" in report and "written by hand for this test" in report and "Screen not compared" in report


def test_the_job_does_not_run_without_its_mainframe(recorded: Migration) -> None:
    """Here the COBOL cannot take over, so the translation works only once it was accepted."""
    # GIVEN a program that is still in COBOL
    folder = recorded.folder
    (folder / "data").mkdir()
    (folder / "data" / "PAY.TOTALS").write_bytes((folder / "before" / "TOTALS").read_bytes())
    entries = '{"encoding": "EBCDIC", "entries": {"PAY.TOTALS": {"kind": "indexed", "lrecl": 11, "key": [0, 4], "reuse": false}}}'
    (folder / "data" / ".catalog.json").write_text(entries, encoding="utf-8")
    (folder / "data" / "PAY.IN").write_bytes((folder / "before" / "INFILE").read_bytes())
    # WHEN its job is started here
    script = folder / "migration" / "jobs" / "NIGHT" / "job.py"
    done = recorded.python(script, "--data", folder / "data", "--sysout", folder / "spool", "--describe", "PAY.IN=FB,80")
    # THEN nothing is written
    assert done.returncode == 77 and "runs in COBOL on your mainframe" in done.stderr
    assert (folder / "data" / "PAY.TOTALS").read_bytes() == (folder / "before" / "TOTALS").read_bytes()
