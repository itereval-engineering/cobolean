"""A form of the Report Writer that GnuCOBOL lays out in another way, or ignores, is refused, with its line."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

PROGRAM = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
    SELECT F ASSIGN TO "F.TXT".
DATA DIVISION.
FILE SECTION.
FD  F REPORT IS R.
WORKING-STORAGE SECTION.
01  K PIC 9 VALUE 1.
01  A PIC 9(3) VALUE 5.
REPORT SECTION.
RD  R CONTROL IS K PAGE LIMIT 20 HEADING 1 FIRST DETAIL 4 LAST DETAIL 15.
01  TYPE PAGE HEADING LINE 1.
    05  COLUMN 1 PIC X(5) VALUE "Title".
01  D TYPE DETAIL LINE PLUS 1.
    05  COLUMN 1 PIC ZZ9 SOURCE A.
    05  COLUMN 5 PIC X(3) VALUE "abc".
01  TYPE CONTROL FOOTING K LINE PLUS 2.
    05  TOTAL COLUMN 1 PIC ZZZ9 SUM A.
PROCEDURE DIVISION.
    OPEN OUTPUT F.
    INITIATE R.
    GENERATE D.
    TERMINATE R.
    CLOSE F.
    STOP RUN.
"""


def translate(cobolean: Command, folder: Path, old: str, new: str, *options: str) -> subprocess.CompletedProcess[str]:
    """Translate the program with one change."""
    assert old in PROGRAM
    source = folder / "T.cbl"
    source.write_text(PROGRAM.replace(old, new), encoding="utf-8")
    return cobolean(source, "--free", "-o", folder / "out", *options)


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("PAGE LIMIT 20 HEADING 1 FIRST DETAIL 4 LAST DETAIL 15", "", "line 14: the report is not one that was compared with GnuCOBOL"),
        ("PAGE LIMIT 20 HEADING 1 FIRST DETAIL 4 LAST DETAIL 15", "", "PAGE HEADING or PAGE FOOTING without a PAGE clause"),
        ("FIRST DETAIL 4 ", "", "LINE PLUS 2 or more without FIRST DETAIL"),
        ("K LINE PLUS 2.", "K LINE PLUS 2 COLUMN 1.", "COLUMN in a 01 entry"),
        ("DETAIL LINE PLUS 1", "DETAIL LINE 6", "body group at a line number"),
        ("DETAIL LINE PLUS 1", "DETAIL LINE NEXT PAGE", "clause: NEXT"),
        ("HEADING LINE 1", "HEADING LINE 4", "heading that reaches FIRST DETAIL"),
        ("COLUMN 5 PIC X(3)", "COLUMN 3 PIC X(3)", "items that overlap"),
        ('PIC X(3) VALUE "abc"', "PIC X(3) VALUE SPACES", "VALUE that is not a text"),
        ("SUM A", "SUM A UPON D", "SUM with UPON"),
        ("CONTROL FOOTING K LINE PLUS 2", "CONTROL FOOTING K LINE PLUS 13", "group that does not fit in a page"),
        ("TYPE CONTROL FOOTING K", "TYPE REPORT FOOTING", "control without a heading or a footing"),
        ("GENERATE D", "GENERATE R", "GENERATE of what is not a DETAIL"),
        ("GENERATE D", "DISPLAY TOTAL", "entry of the report used elsewhere: TOTAL"),
    ],
)
def test_a_report_outside_what_was_compared(cobolean: Command, tmp_path: Path, old: str, new: str, message: str) -> None:
    """The other lines of the program are not blamed for it."""
    # GIVEN a report with one form that is not followed
    # WHEN the program is translated
    result = translate(cobolean, tmp_path, old, new)
    # THEN the refusal names this form only
    assert result.returncode == 2
    assert message in result.stderr
    assert len(result.stderr.strip().splitlines()) <= 3, result.stderr


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("SOURCE A", "SOURCE PAGE-COUNTER", "PAGE-COUNTER without a PAGE clause"),
        ("GENERATE D", "DISPLAY PAGE-COUNTER", "PAGE-COUNTER without a PAGE clause"),
        ("FOOTING K LINE PLUS 2", "FOOTING K NEXT GROUP PLUS 2 LINE PLUS 2", "NEXT GROUP without a PAGE clause"),
        ("DETAIL LINE PLUS 1", "DETAIL LINE 6", "body group at a line number"),
        ("LINE PLUS 2.\n    05  TOTAL", ".\n    05  TOTAL LINE PLUS 2", "LINE and COLUMN in one entry without a PAGE clause"),
    ],
)
def test_a_report_without_pages(cobolean: Command, tmp_path: Path, monkeypatch, old: str, new: str, message: str) -> None:
    """GnuCOBOL starts a new page before each line, or fails at INITIATE."""
    # GIVEN a report without a PAGE clause, and one form that is not followed there
    start, end = PROGRAM.index(" PAGE LIMIT"), PROGRAM.index("01  D TYPE")
    monkeypatch.setitem(globals(), "PROGRAM", PROGRAM[:start] + ".\n" + PROGRAM[end:])
    # WHEN the program is translated
    result = translate(cobolean, tmp_path, old, new)
    # THEN the refusal names this form
    assert result.returncode == 2
    assert message in result.stderr


def test_a_report_in_ibm_mode(cobolean: Command, tmp_path: Path) -> None:
    """The pages were compared with GnuCOBOL only."""
    # GIVEN a report that is translated in the default mode
    assert translate(cobolean, tmp_path, "RD  R", "RD  R").returncode == 0
    # WHEN it is translated in IBM mode
    result = translate(cobolean, tmp_path, "RD  R", "RD  R", "--ibm", "COMPAT")
    # THEN it is refused
    assert result.returncode == 2
    assert "what IBM does exactly is not established for this form: Report Writer" in result.stderr


def test_an_empty_report_section(cobolean: Command, tmp_path: Path) -> None:
    """It changes nothing."""
    # GIVEN a program with the header of the section, and no report
    source = tmp_path / "T.cbl"
    source.write_text('IDENTIFICATION DIVISION.\nPROGRAM-ID. T.\nDATA DIVISION.\nREPORT SECTION.\nPROCEDURE DIVISION.\n    DISPLAY "A".\n    STOP RUN.\n')
    # WHEN it is translated
    result = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN it is accepted
    assert result.returncode == 0, result.stderr


def test_a_number_that_is_not_made_of_digits(cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """GnuCOBOL prints 00 for the two spaces, where MOVE would copy them, and copies the letters."""
    # GIVEN a report that prints a number, then the same one when it holds spaces, then letters
    source = tmp_path / "t.cbl"
    source.write_text(
        'IDENTIFICATION DIVISION.\nPROGRAM-ID. T.\nENVIRONMENT DIVISION.\nINPUT-OUTPUT SECTION.\nFILE-CONTROL.\n    SELECT F ASSIGN TO "f.txt".\n'
        "DATA DIVISION.\nFILE SECTION.\nFD F REPORT IS R.\nWORKING-STORAGE SECTION.\n01 G.\n    05 N PIC 99 VALUE 42.\nREPORT SECTION.\n"
        "RD R PAGE LIMIT 9 FIRST DETAIL 2.\n01 D TYPE DETAIL LINE PLUS 1.\n    05 COLUMN 1 PIC 99 SOURCE N.\nPROCEDURE DIVISION.\n"
        '    OPEN OUTPUT F. INITIATE R. GENERATE D. DISPLAY "one".\n    MOVE SPACES TO G. GENERATE D. DISPLAY "two".\n    MOVE "AB" TO G. GENERATE D. DISPLAY "three".\n    TERMINATE R. CLOSE F. STOP RUN.\n'
    )
    assert cobolean(source, "--free", "-o", tmp_path / "out").returncode == 0
    monkeypatch.chdir(tmp_path)
    # WHEN it runs
    result = run_python(tmp_path / "out/t.py")
    # THEN it stops at the letters out of caution
    assert (result.returncode, result.stdout) == (77, "one\ntwo\n"), result.stderr
    assert (tmp_path / "f.txt").read_text().split() == ["42", "00"]
