"""COMP-3 numbers whose last half byte is not the sign of their PICTURE. The expected lines are those of GnuCOBOL 3.1.2."""

import subprocess
from collections.abc import Callable

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]
HEAD = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 G.
    05 A PIC S9(3) COMP-3.
    05 B PIC 9(3)V99 COMP-3.
01 N PIC S9(5)V99 VALUE 5.
PROCEDURE DIVISION.
"""
STOPS = ["ADD B TO N", "IF B > 0 CONTINUE", "MOVE B TO N"]


@pytest.mark.parametrize("statement", STOPS)
def test_a_minus_without_s_stops_the_program(run_translated: Command, statement: str) -> None:
    """GnuCOBOL takes it for a negative number in ADD and in IF, and for a positive one in MOVE."""
    # GIVEN a field without S that holds a negative number, WHEN a statement reads it
    result = run_translated(f"{HEAD}    MOVE X'00100D' TO G(3:3). {statement}.\n    STOP RUN.\n")
    # THEN the program stops
    assert result.returncode == 77, result.stdout + result.stderr
