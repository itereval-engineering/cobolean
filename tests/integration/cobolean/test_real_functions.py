"""EXP, LOG and the functions of an angle: programs/exp_log_and_angles.cob holds what is translated, and this file what is refused."""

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
01 N PIC S9(5)V9(4) VALUE 1.
PROCEDURE DIVISION.
    {statement}.
    DISPLAY N.
    STOP RUN.
"""


@pytest.mark.parametrize("target", ["python", "java", "rust"])
@pytest.mark.parametrize(
    ("statement", "options", "status"),
    [
        ("COMPUTE N = FUNCTION EXP(N)", (), 0),
        ("COMPUTE N = FUNCTION EXP(N)", ("--ibm", "COMPAT"), 2),  # floating point on a mainframe
        ("DISPLAY FUNCTION EXP(N)", (), 2),  # GnuCOBOL shows 10 ** 9 as 0
        ("COMPUTE N = FUNCTION LOG(N 2)", (), 2),
        ("COMPUTE N = FUNCTION FACTORIAL(N)", (), 2),
    ],
)
def test_a_function_is_translated_only_where_it_was_compared(
    cobolean: Command, tmp_path: Path, target: str, statement: str, options: tuple[str, ...], status: int
) -> None:
    # GIVEN a program with this statement
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(statement=statement), encoding="utf-8")
    # WHEN it is translated
    result = cobolean(source, "--free", *options, "--target", target, "-o", tmp_path / "out")
    # THEN it is refused, or not
    assert result.returncode == status, result.stdout + result.stderr


@pytest.mark.parametrize(("value", "status"), [("5.2", 0), ("999", 77)])
def test_a_result_too_large_to_be_sure_stops_the_program(cobolean: Command, run_python: Command, tmp_path: Path, value: str, status: int) -> None:
    # GIVEN a translated program that calculates e ** N
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(statement=f"MOVE {value} TO N COMPUTE N = FUNCTION EXP(N)"), encoding="utf-8")
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stderr
    # WHEN it runs
    result = run_python(tmp_path / "out" / "t.py")
    # THEN it answers as GnuCOBOL, or stops
    assert result.returncode == status, result.stdout + result.stderr
