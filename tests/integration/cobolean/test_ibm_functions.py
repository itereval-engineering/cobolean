"""Functions inside an expression, for the IBM dialect."""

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
       01 A PIC 9(5) VALUE 1000.
       01 S PIC S9(4) COMP VALUE -7.
       01 D PIC 9(3)V99 VALUE 1.25.
       01 L PIC S9(15) COMP-3 VALUE 1.
       01 R PIC S9(7) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
           COMPUTE R = {expression}.
           DISPLAY R.
           STOP RUN.
"""


@pytest.mark.parametrize(
    ("expression", "printed"),
    [
        ("FUNCTION INTEGER(A / 256) + 1", "+0000004"),
        ("A + FUNCTION ABS(S) * 2", "+0001014"),
        ("FUNCTION MIN(A, S) - FUNCTION MAX(3, S)", "-0000010"),
        ("FUNCTION INTEGER(S / 2)", None),
        ("FUNCTION ABS(D) + 1", None),
        ("FUNCTION ABS(L) * 10", None),
        ("FUNCTION NUMVAL('12') / 100", None),
    ],
)
def test_function_of_whole_numbers(cobolean: Command, run_python: Command, tmp_path: Path, expression: str, printed: str | None) -> None:
    """IBM does not publish the precision of every function: only a result that does not depend on it is accepted."""
    # GIVEN a calculation with a function
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(expression=expression), encoding="utf-8")
    # WHEN it is translated for IBM
    translation = cobolean(source, "--ibm", "COMPAT", "-o", tmp_path / "out")
    # THEN it is refused, or gives the exact result
    assert translation.returncode == (0 if printed else 2), translation.stdout + translation.stderr
    if printed:
        assert run_python(tmp_path / "out" / "t.py").stdout == printed + "\n"
