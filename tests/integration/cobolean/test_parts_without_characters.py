"""Reference modification with the length 0. The expected lines are those of GnuCOBOL 3.1.2."""

import subprocess
from collections.abc import Callable

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]
HEAD = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 L PIC 99 VALUE 0.
01 X PIC X(4) VALUE "abcd".
01 T PIC X(3) VALUE "ttt".
01 U PIC X(3) VALUE "uuu".
01 N PIC 9(3) VALUE 456.
PROCEDURE DIVISION.
"""
STATEMENTS = """\
    DISPLAY "[" X(1:L) "]".
    MOVE X(2:L) TO T. DISPLAY "[" T "]".
    MOVE "z" TO X(2:L). DISPLAY X.
    IF X(1:L) = SPACES DISPLAY "spaces" ELSE DISPLAY "other".
    IF X(1:L) = "a" DISPLAY "equal" ELSE DISPLAY "other".
    IF X(1:L) NUMERIC DISPLAY "number" ELSE DISPLAY "other".
    COMPUTE N = FUNCTION LENGTH(X(1:L)). DISPLAY N.
    STRING X(1:L) "s" DELIMITED BY SIZE INTO T. DISPLAY "[" T "]".
    UNSTRING X(1:L) DELIMITED BY "," INTO T U. DISPLAY "[" T U "]".
    INSPECT X(1:L) REPLACING ALL "a" BY "b". DISPLAY X.
    MOVE X(1:L) TO N. DISPLAY N.
"""
EXPECTED = ["[]", "[   ]", "abcd", "spaces", "other", "number", "000", "[s  ]", "[s  uuu]", "abcd", "000"]
STOPS = [
    "COMPUTE N = FUNCTION ORD(X(1:L))",  # GnuCOBOL reads the memory after it
    "INSPECT X TALLYING N FOR ALL X(1:L)",  # and never ends here
    'STRING "z" DELIMITED BY SIZE INTO X(1:L)',
    "UNSTRING X DELIMITED BY X(1:L) INTO T U",
]


def test_nothing_is_read_and_nothing_is_written(run_translated: Command) -> None:
    """A length computed from an empty text is 0, and GnuCOBOL goes on unless it is asked to check."""
    # GIVEN statements with a part of no character, WHEN they run
    result = run_translated(f"{HEAD}{STATEMENTS}    STOP RUN.\n")
    # THEN they do what they do in GnuCOBOL
    assert result.stdout.splitlines() == EXPECTED, result.stderr
    assert result.returncode == 0


@pytest.mark.parametrize("statement", STOPS)
def test_the_program_stops_where_gnucobol_has_no_answer(run_translated: Command, statement: str) -> None:
    """These are written in one program each."""
    # GIVEN a statement that has no result in GnuCOBOL, WHEN it runs
    result = run_translated(f"{HEAD}    {statement}.\n    STOP RUN.\n")
    # THEN the program stops
    assert result.returncode == 77, result.stdout + result.stderr
