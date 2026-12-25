"""The record of a file that the program never opens, compared with what GnuCOBOL 3.1.2 prints."""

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
    SELECT F ASSIGN TO "F".
DATA DIVISION.
FILE SECTION.
FD F.
01 R.
   05 A PIC X(3).
      88 BLANK-A VALUE SPACES.
01 S PIC X(3).
WORKING-STORAGE SECTION.
01 W PIC X VALUE "w".
PROCEDURE DIVISION.
    {statement}
    STOP RUN.
"""


@pytest.mark.parametrize(
    ("statement", "code", "printed"),
    [
        ('IF A = SPACES DISPLAY "blank" ELSE DISPLAY "zeros"', 2, ""),
        ('IF BLANK-A DISPLAY "blank"', 2, ""),
        ("DISPLAY S", 2, ""),
        ("MOVE W TO R", 2, ""),
        ("DISPLAY W", 0, "w"),
        ('OPEN OUTPUT F IF A = SPACES DISPLAY "blank" ELSE DISPLAY "zeros" END-IF CLOSE F', 0, "zeros"),
    ],
)
def test_record_of_a_file_that_is_never_opened(
    cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, statement: str, code: int, printed: str
) -> None:
    """GnuCOBOL gives no initial value to the records of files: they hold binary zeros."""
    # GIVEN a program with a file, whose record it may use without opening it
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(statement=statement), encoding="utf-8")
    # WHEN it is translated
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN it is refused if the record matters, and otherwise prints the same
    assert translation.returncode == code, translation.stdout + translation.stderr
    if code:
        assert "never opens" in translation.stderr
        return
    monkeypatch.chdir(tmp_path)
    assert run_python(tmp_path / "out" / "t.py").stdout.strip() == printed
