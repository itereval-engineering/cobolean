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
01 H.
    05 C PIC S9(3) COMP-3 VALUE 1.
    05 D PIC 9(3)V99 COMP-3 VALUE 1.
01 N PIC S9(5)V99 VALUE 5.
01 E PIC ZZ9.99.
PROCEDURE DIVISION.
"""
STATEMENTS = """\
    MOVE SPACES TO G.
    DISPLAY A SPACE B.
    ADD A TO N. DISPLAY N.
    COMPUTE N = B * 2. DISPLAY N.
    MOVE B TO E. DISPLAY E.
    IF A = 202 DISPLAY "equal" ELSE DISPLAY "other".
    IF A < 0 DISPLAY "less" ELSE DISPLAY "more".
    IF A NUMERIC DISPLAY "number" ELSE DISPLAY "other".
    MOVE A TO C. IF C = 202 AND H(1:2) = SPACES DISPLAY "same bytes".
    SUBTRACT 2 FROM A. DISPLAY A.
    MOVE LOW-VALUES TO G.
    ADD 1.5 TO B. DISPLAY B.
    IF A = ZERO DISPLAY "zero" ELSE DISPLAY "other".
"""
EXPECTED = ["+202 202.02", "+00207.00", "+00404.04", "202.02", "equal", "more", "other", "same bytes", "+200", "001.50", "zero"]
STOPS = [
    "MOVE SPACES TO G. ADD 1 TO A",  # GnuCOBOL can leave the last half byte as it is
    "MOVE SPACES TO G. MOVE B TO D",  # MOVE copies the bytes, and COMPUTE does not
    'MOVE SPACES TO G. IF A = SPACES DISPLAY "spaces"',
    "MOVE X'00100D' TO G(3:3). ADD B TO N",
    "MOVE X'00100D' TO G(3:3). IF B > 0 CONTINUE",  # a number with a minus, in a PICTURE without S
]


def test_a_field_of_spaces_or_of_binary_zeros_is_a_number(run_translated: Command) -> None:
    """A record that was never filled holds them, and GnuCOBOL reads their digits."""
    # GIVEN statements on such fields, WHEN they run
    result = run_translated(f"{HEAD}{STATEMENTS}    STOP RUN.\n")
    # THEN they do what they do in GnuCOBOL
    assert result.stdout.splitlines() == EXPECTED, result.stderr
    assert result.returncode == 0


@pytest.mark.parametrize("statement", STOPS)
def test_the_program_stops_where_gnucobol_is_not_followed(run_translated: Command, statement: str) -> None:
    """GnuCOBOL takes a minus without S for a negative number in ADD, and for a positive one in MOVE."""
    # GIVEN a statement whose effect depends on the bytes, WHEN it runs
    result = run_translated(f"{HEAD}    {statement}.\n    STOP RUN.\n")
    # THEN the program stops
    assert result.returncode == 77, result.stdout + result.stderr
