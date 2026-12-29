"""A minus sign without a number, typed on the keyboard. The expected lines are those of GnuCOBOL 3.1.2."""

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
01 A PIC 9(3).
01 S PIC S9(3).
01 SX REDEFINES S PIC X(3).
01 P PIC S9(4) COMP.
01 K PIC S9(3) SIGN LEADING SEPARATE.
01 X PIC X(6) VALUE "-0 -00".
PROCEDURE DIVISION.
    ACCEPT A. DISPLAY A.
    ACCEPT S. DISPLAY S SPACE SX. IF S = 0 DISPLAY "zero".
    ACCEPT P. DISPLAY P.
    ACCEPT K. DISPLAY K.
    ACCEPT A. DISPLAY A.
    UNSTRING X DELIMITED BY SPACE INTO K S. DISPLAY K SPACE SX.
    ACCEPT S.
    STOP RUN.
"""
EXPECTED = ["000", "+000 00p", "zero", "+0000", "+000", "000", "+000 00p"]
TARGETS = [
    ("python", [sys.executable, "t.py"]),
    pytest.param("java", ["java", "-cp", "classes", "T"], marks=pytest.mark.skipif(not shutil.which("javac"), reason="needs a JDK")),
    pytest.param("rust", ["target/release/t"], marks=pytest.mark.skipif(not shutil.which("cargo"), reason="needs Rust")),
]


@pytest.mark.parametrize(("target", "command"), TARGETS)
def test_a_zero_keeps_the_minus_sign(cobolean: Command, tmp_path: Path, target: str, command: list[str]) -> None:
    # GIVEN fields that can hold a sign and fields that cannot
    (tmp_path / "T.cbl").write_text(PROGRAM, encoding="utf-8")
    translation = cobolean(tmp_path / "T.cbl", "--free", "-o", tmp_path / "out", "--target", target)
    assert translation.returncode == 0, translation.stdout + translation.stderr
    found = shutil.which(tmp_path / "out" / command[0]) or command[0]
    # WHEN the text has a minus sign and no digit but 0
    typed = "-\n-0\n-\n - 0\n-x\n-x\n"
    result = subprocess.run([found, *command[1:]], cwd=tmp_path / "out", input=typed, capture_output=True, text=True, check=False)
    # THEN the zero is that of GnuCOBOL, and a letter in a field with a sign stops the program
    assert result.stdout.splitlines() == EXPECTED, result.stderr
    assert result.returncode == 77
