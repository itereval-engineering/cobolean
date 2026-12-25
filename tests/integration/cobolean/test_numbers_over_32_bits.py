"""GO TO ... DEPENDING ON and FUNCTION CHAR with a number that may pass 32 bits."""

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
01 K PIC {picture} VALUE {value}.
PROCEDURE DIVISION.
P1.
    {statement}.
    STOP RUN.
P2.
    DISPLAY "2".
P3.
    DISPLAY "3".
"""


@pytest.mark.parametrize("statement", ["GO TO P2 P3 DEPENDING ON K", "DISPLAY FUNCTION CHAR(K)", "DISPLAY FUNCTION CHAR(K + 0)"])
@pytest.mark.parametrize(
    ("picture", "value", "code"),
    [
        ("9(9)", 3, 0),
        ("S9(4) COMP-5", 3, 0),
        ("9(9) COMP", 3, 0),
        ("9(10)", 3, 0),
        ("9(10)", 2**32 + 2, 77),
        ("S9(12) COMP-3", -(2**32) + 2, 77),
        ("9(18) COMP-5", 2**32 + 2, 77),
    ],
)
def test_numbers_over_32_bits(cobolean: Command, run_python: Command, tmp_path: Path, statement: str, picture: str, value: int, code: int) -> None:
    """GnuCOBOL keeps the last 32 bits of the number: 2**32 + 2 goes to the second paragraph."""
    # GIVEN a jump or a character that depends on a field
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(picture=picture, value=value, statement=statement), encoding="utf-8")
    # WHEN the program is translated, and runs
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    result = run_python(tmp_path / "out" / "t.py")
    # THEN a number over 9 digits stops it
    assert result.returncode == code, result.stderr
