"""FUNCTION RANDOM, that the world outside computes in IBM mode."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

RANDOM = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 S PIC 9(9) BINARY VALUE 7.
01 A PIC 9(4).
01 B PIC S9(3)V99 COMP-3.
PROCEDURE DIVISION.
    {statement}
    STOP RUN.
"""
DRAWS = """\
COMPUTE A = ((999 - 1) * FUNCTION RANDOM(S)) + 1
    IF A < 1 OR A > 999 DISPLAY "WRONG" A.
    PERFORM 20 TIMES
      COMPUTE B = 1.5 * (FUNCTION RANDOM - 0.5)
      IF B > 0.75 OR B < -0.75 DISPLAY "WRONG" B END-IF
    END-PERFORM
    COMPUTE A = FUNCTION INTEGER((FUNCTION RANDOM * (9 - 4)) + 4)
    IF A < 4 OR A > 9 DISPLAY "WRONG" A.
    DISPLAY "END"."""


def translate(cobolean: Command, folder: Path, text: str) -> subprocess.CompletedProcess[str]:
    """Translate one program into `folder/out`."""
    (folder / "MAINP.cbl").write_text(text, encoding="utf-8")
    return cobolean(folder / "MAINP.cbl", "--free", "--ibm", "EXTEND", "-o", folder / "out")


def test_random_numbers_come_from_outside(cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """IBM does not say how it draws them: region.py answers with those of Python."""
    # GIVEN formulas with FUNCTION RANDOM
    translation = translate(cobolean, tmp_path, RANDOM.format(statement=DRAWS))
    assert translation.returncode == 0, translation.stdout + translation.stderr
    assert "FUNCTION RANDOM in IBM mode is left to the world outside" in translation.stdout + translation.stderr
    (tmp_path / "region.json").write_text('{"programs": "out"}', encoding="utf-8")
    monkeypatch.setenv("COBOLEAN_OUTSIDE", "region:from_file")
    monkeypatch.setenv("COBOLEAN_REGION", str(tmp_path / "region.json"))
    # WHEN the program runs
    # THEN each result is in its range
    assert run_python(tmp_path / "out" / "mainp.py").stdout == "END\n"


def test_a_division_by_zero_stops_the_program(cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """IBM gives no result for it without ON SIZE ERROR."""
    # GIVEN a formula that divides by zero
    assert translate(cobolean, tmp_path, RANDOM.format(statement="COMPUTE A = FUNCTION RANDOM / 0.")).returncode == 0
    (tmp_path / "region.json").write_text('{"programs": "out"}', encoding="utf-8")
    monkeypatch.setenv("COBOLEAN_OUTSIDE", "region:from_file")
    monkeypatch.setenv("COBOLEAN_REGION", str(tmp_path / "region.json"))
    # WHEN the program runs
    run = run_python(tmp_path / "out" / "mainp.py")
    # THEN it stops with a message, not with the trace of an exception
    assert run.returncode != 0
    assert "division by zero in a formula" in run.stderr
    assert "Traceback" not in run.stderr


@pytest.mark.parametrize(
    "statement",
    [
        "COMPUTE A B = FUNCTION RANDOM * 5.",
        "COMPUTE A ROUNDED = FUNCTION RANDOM * 5.",
        "COMPUTE A = FUNCTION RANDOM * 5 ON SIZE ERROR DISPLAY 1.",
        "COMPUTE A = FUNCTION RANDOM ** 2.",
        "COMPUTE A = FUNCTION SQRT(FUNCTION RANDOM).",
        "IF FUNCTION RANDOM > 0.5 DISPLAY 1.",
    ],
)
def test_other_forms_of_random_are_refused(cobolean: Command, tmp_path: Path, statement: str) -> None:
    """The formula sent would not say enough."""
    # GIVEN a form that the command does not describe
    # WHEN it is translated
    # THEN it is refused
    assert translate(cobolean, tmp_path, RANDOM.format(statement=statement)).returncode == 2
