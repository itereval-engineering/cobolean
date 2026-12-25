"""Unsigned native fields of 4 and 8 bytes next to signed numbers, compared with what GnuCOBOL 3.1.2 prints."""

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
01 A BINARY-DOUBLE UNSIGNED VALUE 12.
01 F BINARY-LONG UNSIGNED VALUE {four}.
01 B PIC S9(4) VALUE -3.
01 X PIC S9(12) VALUE 5.
01 T. 05 O PIC 9 OCCURS 3 INDEXED BY I.
PROCEDURE DIVISION.
    MOVE {eight} TO A.
    {statement}.
    STOP RUN.
"""


@pytest.mark.parametrize(
    ("eight", "four", "statement", "code", "printed"),
    [
        # on the left, the sign of the other number is lost
        (12, 1, "IF A > B DISPLAY 1 ELSE DISPLAY 2", 0, "2"),
        (12, 1, "IF A > -3 DISPLAY 1 ELSE DISPLAY 2", 0, "2"),
        (12, 1, "IF A > 3 DISPLAY 1 ELSE DISPLAY 2", 0, "1"),
        # on the right, the field has a sign
        (12, 1, "IF B < A DISPLAY 1 ELSE DISPLAY 2", 0, "1"),
        (2**63, 1, "IF B < A DISPLAY 1 ELSE DISPLAY 2", 0, "2"),
        (2**63, 1, "IF B + 0 < A DISPLAY 1 ELSE DISPLAY 2", 0, "1"),
        (2, 1, "EVALUATE A WHEN -5 THRU 3 DISPLAY 1 WHEN OTHER DISPLAY 2 END-EVALUATE", 0, "1"),
        (12, 1, "IF A > I DISPLAY 1", 2, ""),
        (12, 1, "EVALUATE B WHEN -5 THRU A DISPLAY 1 END-EVALUATE", 2, ""),
        # 4 bytes, read with a sign
        (12, 7, "ADD F TO X DISPLAY X", 0, "+000000000012"),
        (12, 3000000000, "ADD F TO X DISPLAY X", 77, ""),
        (12, 3000000000, "ADD F TO X ROUNDED DISPLAY X", 0, "+003000000005"),
    ],
)
def test_unsigned_native_field(cobolean: Command, run_python: Command, tmp_path: Path, eight: int, four: int, statement: str, code: int, printed: str) -> None:
    """GnuCOBOL has a short way for these fields, that forgets a sign or invents one."""
    # GIVEN a program that compares or adds such a field
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(eight=eight, four=four, statement=statement), encoding="utf-8")
    # WHEN it is translated, and runs
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    if code == 2:
        assert translation.returncode == 2, translation.stdout + translation.stderr
        return
    assert translation.returncode == 0, translation.stdout + translation.stderr
    result = run_python(tmp_path / "out" / "t.py")
    # THEN it prints what the compiled COBOL program prints, or stops
    assert result.returncode == code, result.stderr
    assert result.stdout.strip() == printed
