"""ACCEPT FROM ENVIRONMENT with a number: GnuCOBOL looks for the name that the bytes of the field make."""

import os
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

PROGRAM = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 N PIC S9(3) VALUE -5.
01 U PIC 9(3) VALUE 7.
01 V PIC X(6).
PROCEDURE DIVISION.
    ACCEPT V FROM ENVIRONMENT N. DISPLAY V "|".
    ACCEPT V FROM ENVIRONMENT U. DISPLAY V "|".
    STOP RUN.
"""
# cobc -x -free, GnuCOBOL 3.1.2: the sign of -5 is in its last byte, "00u"
VARIABLES = {"00u": "bytes", "005": "digits", "007": "seven"}
EXPECTED = "bytes |\nseven |\n"


@pytest.mark.parametrize(
    ("target", "command"),
    [
        ("python", [sys.executable, "t.py"]),
        pytest.param("java", ["java", "-cp", "classes", "T"], marks=pytest.mark.skipif(not shutil.which("javac"), reason="needs a JDK")),
        pytest.param("rust", ["target/release/t"], marks=pytest.mark.skipif(not shutil.which("cargo"), reason="needs Rust")),
    ],
)
def test_a_negative_number_names_a_variable_by_its_bytes(cobolean: Command, tmp_path: Path, target: str, command: list[str]) -> None:
    """The digits alone would read another variable, or none, without a word."""
    # GIVEN a program that asks for variables named by a negative number and by an unsigned one
    source, output = tmp_path / "T.cbl", tmp_path / "out"
    source.write_text(PROGRAM, encoding="utf-8")
    translation = cobolean(source, "--free", "-o", output, "--target", target)
    assert translation.returncode == 0, translation.stdout + translation.stderr
    # WHEN it runs with a variable for each reading of the name
    program = [shutil.which(output / command[0]) or command[0], *command[1:]]
    result = subprocess.run(program, cwd=output, env=os.environ | VARIABLES, capture_output=True, text=True, check=False)
    # THEN it shows what GnuCOBOL shows
    assert result.stdout == EXPECTED, result.stderr[-500:]
