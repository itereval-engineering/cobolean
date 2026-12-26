"""REPLACE and COPY REPLACING of a mark that is the repeat factor of a PICTURE."""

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
REPLACE ==:SZ:== BY ==12==.
01 A PIC X(:SZ:).
REPLACE OFF.
COPY "sizes.cpy" REPLACING ==:SZ:== BY ==3== ==:T:== BY ==C==.
PROCEDURE DIVISION.
    MOVE ALL "x" TO A C-A.
    DISPLAY A "|" C-A "|" C-B "|".
    STOP RUN.
"""


def test_mark_in_a_picture(cobolean: Command, tmp_path: Path) -> None:
    # GIVEN fields whose size is a mark that REPLACE or COPY REPLACING gives
    (tmp_path / "T.cbl").write_text(PROGRAM, encoding="utf-8")
    (tmp_path / "sizes.cpy").write_text("01 :T:-A PIC X(:SZ:).\n01 :T:-B PIC 9(:SZ:)V9(2) VALUE :SZ:.\n", encoding="utf-8")
    # WHEN the program is translated and run
    result = cobolean(tmp_path / "T.cbl", "--free", "-o", tmp_path / "out")
    assert result.returncode == 0, result.stdout + result.stderr
    run = subprocess.run([sys.executable, tmp_path / "out" / "t.py"], capture_output=True, text=True, check=False)
    # THEN the fields have these sizes
    assert (run.returncode, run.stdout) == (0, "xxxxxxxxxxxx|xxx|003.00|\n")
