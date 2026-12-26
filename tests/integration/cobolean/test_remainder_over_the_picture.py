"""DIVIDE ... GIVING the dividend itself, REMAINDER, when a COMP field holds more digits than its PICTURE."""

import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

Command = Callable[..., subprocess.CompletedProcess[str]]

PROGRAM = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 G. 05 A PIC S9(3) COMP.
01 R PIC S9(5).
PROCEDURE DIVISION.
    MOVE SPACES TO G.
    DIVIDE A BY 9 GIVING A REMAINDER R.
    DISPLAY R.
    STOP RUN.
"""


def test_remainder_of_all_the_digits(cobolean: Command, tmp_path: Path) -> None:
    # GIVEN a field of three digits that holds 8224, from spaces
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM, encoding="utf-8")
    # WHEN it is divided by 9 into itself
    result = cobolean(source, "--free", "-o", tmp_path / "out")
    assert result.returncode == 0, result.stdout + result.stderr
    run = subprocess.run([sys.executable, tmp_path / "out" / "t.py"], capture_output=True, text=True, check=False)
    # THEN the remainder is the one of GnuCOBOL
    assert (run.returncode, run.stdout) == (0, "+00007\n")
