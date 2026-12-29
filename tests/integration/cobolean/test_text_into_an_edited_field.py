"""ACCEPT, UNSTRING and MOVE of a text to an edited number. The expected lines are those of GnuCOBOL 3.1.2."""

import subprocess
from collections.abc import Callable
from pathlib import Path

Command = Callable[..., subprocess.CompletedProcess[str]]
PROGRAM = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 X PIC X(20).
01 E PIC -(4)9.99.
01 S PIC ZZ9.
PROCEDURE DIVISION.
    PERFORM 6 TIMES
        ACCEPT E ACCEPT X
        DISPLAY "[" E "]" WITH NO ADVANCING
        UNSTRING X DELIMITED BY "/" INTO S E
        DISPLAY "[" S "][" E "]"
    END-PERFORM
    STOP RUN.
"""
EXPECTED = [
    "[   12.50][  7][    8.25]",
    "[   -3.00][ 12][   -4.00]",
    "[  123.00][ 12][   15.00]",
    "[    0.00][  0][    0.00]",
    "[    0.00][  0][    0.00]",
    "[    0.00][234][ 9999.99]",
]
TYPED = ["12.5", "7/8.25", "-3", "12/-4", "1,2 3", " 1 2/1,5", "12a", "x/3-", "1.2.3", "/", "-0", "1234/99999.999"]


def test_a_plain_number_is_edited_and_another_text_is_zero(run_translated: Command) -> None:
    """The spaces and the commas of the text do not count."""
    # GIVEN lines with numbers, and lines that are none
    typed = "".join(f"{line}\n" for line in TYPED)
    # WHEN the translated program takes them
    result = run_translated(PROGRAM, typed)
    # THEN it shows what GnuCOBOL shows
    assert result.stdout.splitlines() == EXPECTED, result.stderr
    assert result.returncode == 0


def test_unstring_into_an_edited_field_is_refused_for_ibm(cobolean: Command, tmp_path: Path) -> None:
    """No public page of IBM says what a text that is not a number gives."""
    # GIVEN the same program, WHEN it is translated for IBM
    (tmp_path / "t.cbl").write_text(PROGRAM, encoding="utf-8")
    result = cobolean(tmp_path / "t.cbl", "--free", "--ibm", "-o", tmp_path / "out")
    # THEN it is refused
    assert result.returncode == 2, result.stdout + result.stderr
