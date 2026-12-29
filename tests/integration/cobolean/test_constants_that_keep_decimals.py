"""GnuCOBOL 3.1.2 keeps in a constant the decimals of the numbers it was added to: a later quotient by it is shorter."""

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
01 A PIC 9V9(9) VALUE 1.
01 C PIC 9V99 VALUE 1.
01 W PIC S9V9(6) VALUE 1.
01 L PIC 9(18) VALUE 1.
01 B PIC S9(5)V9(6).
PROCEDURE DIVISION.
    COMPUTE B = {before}.
    {then}.
    STOP RUN.
"""


@pytest.mark.parametrize("target", ["python", "java", "rust"])
@pytest.mark.parametrize(
    ("before", "then", "status"),
    [
        ("W * W + 3", "IF A / 3 = C / 3 DISPLAY B", 2),  # true for GnuCOBOL, and false without the line before
        ("W + 3", "COMPUTE B = A / 3 * L * L", 2),
        ("W + 3", "COMPUTE B = (C + 3) / 7 * L * L", 2),
        ("W + 3", "COMPUTE B = 2 * (A / 3 * W - 1) + W", 0),  # cut long before the digits that change
        ("W + 3", "COMPUTE B ROUNDED = A / 3", 0),
        ("W + 100", "IF A / 100 = C / 100 DISPLAY B", 0),  # this quotient ends
        ("3 + W", "IF A / 3 = C / 3 DISPLAY B", 0),  # only the constant on the right keeps them
        ("W + 3.0", "IF A / 3 = C / 3 DISPLAY B", 0),  # another constant
        ("C + 3", "IF C / 3 = 1 DISPLAY B", 2),
        ("W * W + 3", "IF FUNCTION ABS(A / 3) = FUNCTION ABS(C / 3) DISPLAY B", 0),  # the arguments of a function are apart
        ("FUNCTION ABS(W * W + 3)", "IF A / 3 = C / 3 DISPLAY B", 0),
    ],
)
def test_a_quotient_that_depends_on_what_ran_before_is_refused(cobolean: Command, tmp_path: Path, target: str, before: str, then: str, status: int) -> None:
    """The same statement would give two answers in one run."""
    # GIVEN a constant added to a number, then used to divide
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(before=before, then=then), encoding="utf-8")
    # WHEN the program is translated
    result = cobolean(source, "--free", "--target", target, "-o", tmp_path / "out")
    # THEN it is refused where the last digits can show
    assert result.returncode == status, result.stdout + result.stderr
