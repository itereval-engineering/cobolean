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
        ("A * 10 + FUNCTION NUMVAL(' 12')", "+0010012"),
        ("FUNCTION INTEGER((A + S) / 256)", "+0000003"),
        ("FUNCTION ABS(D) + 1", "+0000002"),
        ("FUNCTION ABS(L) * 10", "+0000010"),
        ("FUNCTION NUMVAL('1260') / 100", "+0000013"),  # floating point: rounded as it is stored
        ("FUNCTION MAX(D, 0.5) * 4", "+0000005"),
        ("2 ** (S + 10) + A", "+0001008"),
        ("FUNCTION MOD(-11, -5)", "-0000001"),
        ("FUNCTION INTEGER(FUNCTION NUMVAL('0131'))", "+0000131"),
        ("FUNCTION INTEGER-OF-DATE(\n           FUNCTION NUMVAL('202401') * 100 + 1)", "+0154498"),
        ("FUNCTION ABS(D / 3) + 1", None),
        ("FUNCTION MOD(S, 10000)", None),  # the result would lose a digit
        ("D ** A", None),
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


@pytest.mark.parametrize("expression", ["FUNCTION INTEGER(S / 2)", "A + FUNCTION NUMVAL('1.5')"])
def test_the_run_stops_when_the_precision_counts(cobolean: Command, run_python: Command, tmp_path: Path, expression: str) -> None:
    # GIVEN a calculation that is exact only for some values
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(expression=expression), encoding="utf-8")
    # WHEN it is translated, and runs with another value
    translation = cobolean(source, "--ibm", "COMPAT", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    # THEN it stops before a result that nobody can vouch for
    assert run_python(tmp_path / "out" / "t.py").returncode == 77
