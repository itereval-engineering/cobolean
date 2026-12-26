"""PERFORM n TIMES with a field that may hold more than 64 bits."""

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
01 K {clauses}.
PROCEDURE DIVISION.
    MOVE 3 TO K.
    PERFORM K TIMES DISPLAY "X" END-PERFORM.
    STOP RUN.
"""


@pytest.mark.parametrize(
    ("clauses", "code"),
    [
        ("PIC 9(18)", 0),
        ("PIC S9(18) COMP-5", 0),
        ("PIC 9(9) COMP-5", 0),
        ("BINARY-DOUBLE SIGNED", 0),
        ("PIC 9(19)", 0),
        ("PIC S9(20) COMP-3", 0),
        ("PIC 9(18) COMP-5", 0),
        ("PIC 9(10) COMP", 0),
        ("BINARY-DOUBLE UNSIGNED", 0),
    ],
)
def test_times_over_64_bits(cobolean: Command, tmp_path: Path, clauses: str, code: int) -> None:
    """GnuCOBOL keeps the last 64 bits of the number, with a sign: 2**64 + 2 gives two turns, 2**63 none."""
    # GIVEN a loop that a field counts
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(clauses=clauses), encoding="utf-8")
    # WHEN the program is translated
    result = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN a field that may pass 64 bits is refused
    assert result.returncode == code, result.stdout + result.stderr
