"""PERFORM LENGTH OF a field TIMES."""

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
01 G.
   05 E PIC X(3) OCCURS 3.
   05 H OCCURS 2.
      10 K PIC X(2).
01 N PIC 99 VALUE 0.
PROCEDURE DIVISION.
    PERFORM {number} TIMES ADD 1 TO N END-PERFORM.
    DISPLAY N.
    STOP RUN.
"""


@pytest.mark.parametrize(
    ("number", "printed"),
    [("LENGTH OF E", ""), ("LENGTH OF E(2)", ""), ("LENGTH OF H", ""), ("LENGTH OF K(1)", "02"), ("LENGTH OF G", "13"), ("LENGTH OF N", "02")],
)
def test_times_with_length_of(cobolean: Command, run_python: Command, tmp_path: Path, number: str, printed: str) -> None:
    """GnuCOBOL counts the bytes of all the elements of a table here, while LENGTH OF gives one element elsewhere."""
    # GIVEN a loop that the length of a field counts
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(number=number), encoding="utf-8")
    # WHEN the program is translated
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN the length of a table is refused, and any other gives as many turns
    assert translation.returncode == (0 if printed else 2), translation.stdout + translation.stderr
    if printed:
        assert run_python(tmp_path / "out" / "t.py").stdout.strip() == printed
