"""PERFORM VARYING with a counter that goes below zero, compared with what GnuCOBOL 3.1.2 prints."""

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
01 I PIC {picture}.
01 N PIC S9(4) COMP VALUE -1.
01 C PIC 9 VALUE 0.
PROCEDURE DIVISION.
    PERFORM VARYING I FROM 1 BY {step} UNTIL C = {turns}
        ADD 1 TO C
        DISPLAY I
    END-PERFORM.
    STOP RUN.
"""


@pytest.mark.parametrize(
    ("picture", "step", "turns", "code", "printed"),
    [
        ("9(2) COMP", "-1", 2, 77, "01 00"),  # the counter moves once more: GnuCOBOL then holds 255, which it shows as 55
        ("9(4) COMP", "N", 3, 77, "0001 0000"),
        ("9(9) BINARY", "-300", 2, 77, "000000001"),
        ("9(4) COMP", "-1.5", 3, 0, "0001 0000 0001"),
        ("9(4) COMP-5", "-1", 3, 0, "00001 00000 65535"),
        ("S9(4) COMP", "-1", 3, 0, "+0001 +0000 -0001"),
        ("9(4)", "-1", 3, 0, "0001 0000 0001"),
        ("9(4) COMP", "1", 3, 0, "0001 0002 0003"),
    ],
)
def test_counter_below_zero(cobolean: Command, run_python: Command, tmp_path: Path, picture: str, step: str, turns: int, code: int, printed: str) -> None:
    """GnuCOBOL starts again from the largest number of bytes of an unsigned binary counter, over its picture."""
    # GIVEN a counter that goes down
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(picture=picture, step=step, turns=turns), encoding="utf-8")
    # WHEN the program is translated, and runs
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    result = run_python(tmp_path / "out" / "t.py")
    # THEN it prints the same, or stops
    assert result.returncode == code, result.stderr
    assert result.stdout.split() == printed.split()
