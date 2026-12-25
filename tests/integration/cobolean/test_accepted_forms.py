"""Rare forms that are accepted: each expected line is what GnuCOBOL 3.1.2 prints."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

PROGRAM = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 N PIC S9(3)V99.
01 X PIC X(3) VALUE "000".
01 T. 05 E PIC 9 OCCURS 5 VALUE 7.
PROCEDURE DIVISION.
    {statement}.
    STOP RUN.
"""


@pytest.mark.parametrize(
    ("statement", "printed"),
    [
        ("COMPUTE N = 1.5 * 3 DISPLAY N", "+004.50"),
        ("COMPUTE N ROUNDED = 10 / 3 DISPLAY N", "+003.33"),
        ('IF "ab" = "ab " DISPLAY "yes"', "yes"),
        ("IF X IS ZERO DISPLAY X", "000"),
        ("MOVE 3 TO E(+2) DISPLAY E(+2) UPON PRINTER", "3"),
        ('STOP "wait" DISPLAY "on"', "wait\non"),
        ("IF FUNCTION MAX(1 2) = 2 DISPLAY 3", "3"),
    ],
)
def test_statement_prints_what_gnucobol_prints(cobolean: Command, run_python: Command, tmp_path: Path, statement: str, printed: str) -> None:
    """These forms were refused as long as nothing had compared them with the compiler."""
    # GIVEN a program with this statement
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(statement=statement), encoding="utf-8")
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    # WHEN it runs
    result = run_python(tmp_path / "out" / "t.py")
    # THEN it prints the same line
    assert result.stdout == printed + "\n", result.stderr
