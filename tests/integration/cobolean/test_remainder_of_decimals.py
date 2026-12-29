"""FUNCTION MOD and FUNCTION REM of numbers with decimals. The expected lines are those of GnuCOBOL 3.1.2."""

import re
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
01 A PIC S9(3)V99 VALUE -7.25.
01 B PIC S9V9 VALUE 2.5.
01 N PIC S9(3)V9(5) VALUE 0.05.
01 W PIC 9 VALUE 1.
01 S PIC 9 VALUE 7.
01 T PIC 9(18) VALUE 100000000000000000.
01 K PIC 9(38) VALUE 71428571428571428571428571428571428571.
01 R PIC S9(3)V9(4).
01 L PIC 9(38).
PROCEDURE DIVISION.
"""
#: the remainder has no zeros after its last decimal, so the quotient by S stops earlier than that of the field N
KEPT = "COMPUTE L = ({} / S * T * T * 1000000 - K) * 100000000. DISPLAY L"

ANSWERS = [
    ("COMPUTE R = FUNCTION MOD(A, B). DISPLAY R", "+000.2500"),
    ("COMPUTE R = FUNCTION REM(A, B). DISPLAY R", "-002.2500"),
    ("COMPUTE R = FUNCTION MOD(A, W). DISPLAY R", "+000.7500"),
    ("COMPUTE R = FUNCTION REM(A / S, B). DISPLAY R", "-001.0357"),
    ('IF FUNCTION MOD(A, 0.25) = 0 DISPLAY "whole" ELSE DISPLAY "not"', "whole"),
    (KEPT.format("N"), "42800000".zfill(38)),
    (KEPT.format("FUNCTION MOD(N, W)"), "0" * 38),
    (KEPT.format("FUNCTION REM(N, W)"), "0" * 38),
]
TARGETS = [
    ("python", [sys.executable, "t.py"]),
    pytest.param("java", ["java", "-cp", "classes", "T"], marks=pytest.mark.skipif(not shutil.which("javac"), reason="needs a JDK")),
    pytest.param("rust", ["target/release/t"], marks=pytest.mark.skipif(not shutil.which("cargo"), reason="needs Rust")),
]


@pytest.mark.parametrize(("target", "command"), TARGETS)
def test_the_remainder_is_exact(cobolean: Command, tmp_path: Path, target: str, command: list[str]) -> None:
    # GIVEN remainders of numbers with decimals, some of them in a longer calculation
    body = "".join(f"    {statement}.\n" for statement, _ in ANSWERS) + "    STOP RUN.\n"
    (tmp_path / "T.cbl").write_text(PROGRAM + body, encoding="utf-8")
    # WHEN the program is translated and runs
    translation = cobolean(tmp_path / "T.cbl", "--free", "-o", tmp_path / "out", "--target", target)
    assert translation.returncode == 0, translation.stdout + translation.stderr
    found = shutil.which(tmp_path / "out" / command[0]) or command[0]
    result = subprocess.run([found, *command[1:]], cwd=tmp_path / "out", capture_output=True, text=True, check=False)
    # THEN it prints what GnuCOBOL prints
    assert result.stdout.splitlines() == [line for _, line in ANSWERS], result.stderr


@pytest.mark.parametrize("function", ["MOD", "REM"])
def test_ibm_mode_refuses_a_field_with_decimals(cobolean: Command, tmp_path: Path, function: str) -> None:
    # GIVEN a remainder of whole numbers, then one of a number with decimals
    for divisor, code in (("W", 0), ("B", 2)):
        statement = f"    COMPUTE R = FUNCTION {function}(S, {divisor}).\n    STOP RUN.\n"
        (tmp_path / "T.cbl").write_text(re.sub(r"01 [KL] .*\n", "", PROGRAM) + statement, encoding="utf-8")
        # WHEN the program is translated for IBM
        translation = cobolean(tmp_path / "T.cbl", "--free", "--ibm", "COMPAT", "-o", tmp_path / "out")
        # THEN only the first is accepted
        assert translation.returncode == code, translation.stdout + translation.stderr


@pytest.mark.parametrize(("target", "command"), TARGETS)
def test_a_quotient_of_ibm_must_be_whole_at_the_run(cobolean: Command, tmp_path: Path, target: str, command: list[str]) -> None:
    """YYYYMMDD / 100 is a common way to take the month: IBM documents MOD for whole numbers, and only the date says whether it is one."""
    # GIVEN remainders of calculations, whole for the first date and not for the second one
    body = """\
    COMPUTE L = FUNCTION MOD(D / 100, 100). DISPLAY L.
    IF FUNCTION REM(FUNCTION NUMVAL(X), 2) = 1 DISPLAY "odd".
    MOVE 19790315 TO D.
    COMPUTE L = FUNCTION MOD(D / 100, 100). DISPLAY L.
    STOP RUN.
"""
    data = '01 D PIC 9(8) VALUE 19790300.\n01 X PIC X(4) VALUE "0131".\n01 L PIC 9(3).\n'
    (tmp_path / "T.cbl").write_text(re.sub(r"01 .*\n", "", PROGRAM).replace("PROCEDURE", data + "PROCEDURE") + body, encoding="utf-8")
    # WHEN the program is translated for IBM and runs
    translation = cobolean(tmp_path / "T.cbl", "--free", "--ibm", "EXTEND", "-o", tmp_path / "out", "--target", target)
    assert translation.returncode == 0, translation.stdout + translation.stderr
    found = shutil.which(tmp_path / "out" / command[0]) or command[0]
    result = subprocess.run([found, *command[1:]], cwd=tmp_path / "out", capture_output=True, text=True, check=False)
    # THEN it gives the first remainders, and stops at the last one
    assert result.stdout.splitlines() == ["003", "odd"], result.stderr
    assert result.returncode
    assert "could round" in result.stderr
