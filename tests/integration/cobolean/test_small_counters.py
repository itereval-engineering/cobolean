"""POINTER and COUNT fields that are too small. The expected lines are those of GnuCOBOL 3.1.2."""

import subprocess
from collections.abc import Callable
from pathlib import Path

Command = Callable[..., subprocess.CompletedProcess[str]]
PROGRAM = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 X PIC X(20) VALUE "abcdefghijkl,mn".
01 T PIC X(20).
01 P PIC 9 VALUE 1.
01 Q PIC S9 COMP-3 VALUE 1.
01 R PIC 99 COMP VALUE 1.
01 C PIC 9.
01 L PIC X(120) VALUE SPACES.
01 M PIC X(120).
PROCEDURE DIVISION.
    STRING X(1:9) DELIMITED BY SIZE INTO T WITH POINTER P. DISPLAY T P.
    STRING "z" DELIMITED BY SIZE INTO T WITH POINTER P ON OVERFLOW DISPLAY "overflow" END-STRING. DISPLAY P.
    STRING X(1:12) DELIMITED BY SIZE INTO T WITH POINTER Q. DISPLAY T Q.
    MOVE 1 TO R. STRING L(1:104) DELIMITED BY SIZE INTO M WITH POINTER R. DISPLAY R.
    MOVE 1 TO P.
    UNSTRING X DELIMITED BY "," INTO T COUNT IN C WITH POINTER P. DISPLAY T C P.
    STOP RUN.
"""
EXPECTED = ["abcdefghi           0", "overflow", "0", "abcdefghijkl        +3", "05", "abcdefghijkl        24"]


def test_the_high_order_digits_are_lost(run_translated: Command) -> None:
    """GnuCOBOL goes on, and the next statement starts from what is left."""
    # GIVEN counters of one or two digits for longer texts, WHEN the program runs
    result = run_translated(PROGRAM)
    # THEN they hold what they hold in GnuCOBOL
    assert result.stdout.splitlines() == EXPECTED, result.stderr
    assert result.returncode == 0


def test_the_program_stops_for_ibm(cobolean: Command, run_python: Command, tmp_path: Path) -> None:
    """No public page of IBM says what is left of the number."""
    # GIVEN the same program, translated for IBM
    (tmp_path / "t.cbl").write_text(PROGRAM, encoding="utf-8")
    assert cobolean(tmp_path / "t.cbl", "--free", "--ibm", "COMPAT", "-o", tmp_path).returncode == 0
    # WHEN it runs, THEN it stops at the first counter
    result = run_python(tmp_path / "t.py")
    assert result.returncode == 77, result.stdout + result.stderr
