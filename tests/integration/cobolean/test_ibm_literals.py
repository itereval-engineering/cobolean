"""IBM documents no way to count the zeros of a literal: a result that depends on it must not be guessed."""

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
01 A PIC S9(9)V9({decimals}) VALUE 1.
01 B PIC S9(5)V9(5) VALUE 1.
01 R PIC S9(9)V9(2).
PROCEDURE DIVISION.
    COMPUTE R = A * B * {literal}.
    STOP RUN.
"""


@pytest.mark.parametrize(
    ("literal", "decimals", "status"),
    [("0.01", 9, 2), (".01", 9, 2), ("0.01", 2, 0), (".01", 2, 0), ("1.01", 9, 0)],
)
def test_literal_whose_zeros_matter_is_refused(cobolean: Command, tmp_path: Path, literal: str, decimals: int, status: int) -> None:
    """Only a product close to 30 digits depends on it."""
    # GIVEN a product with this literal
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(literal=literal, decimals=decimals), encoding="utf-8")
    # WHEN it is translated in IBM mode
    result = cobolean(source, "--free", "--ibm", "COMPAT", "-o", tmp_path / "out")
    # THEN it is refused only when both ways of counting give different digits
    assert result.returncode == status, result.stdout + result.stderr
