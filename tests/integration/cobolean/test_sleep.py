"""RETURN-CODE after the routines that wait, compared with what GnuCOBOL 3.1.2 prints."""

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
01 N PIC 9(4) VALUE 1000.
PROCEDURE DIVISION.
    MOVE 4 TO RETURN-CODE.
    {statement}.
    STOP RUN.
"""


@pytest.mark.parametrize(
    ("statement", "code"),
    [
        ('CALL "C$SLEEP" USING 0', 0),
        ('IF N > 0 CALL "CBL_OC_NANOSLEEP" USING N END-IF', 0),
        ('CALL "C$SLEEP" USING 0 ADD 3 TO RETURN-CODE', 3),
        ("CONTINUE", 4),
    ],
)
def test_waiting_resets_the_return_code(cobolean: Command, run_python: Command, tmp_path: Path, statement: str, code: int) -> None:
    """A routine that waits is a program: it leaves 0."""
    # GIVEN a program that waits after it has set RETURN-CODE
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(statement=statement), encoding="utf-8")
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    # WHEN it runs
    result = run_python(tmp_path / "out" / "t.py")
    # THEN it ends with the code of the last program called
    assert result.returncode == code, result.stderr
