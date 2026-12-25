"""Statements that change the subscript of what they read next. GnuCOBOL 3.1.2 does not find it again in the same way each time."""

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
01 G VALUE "431424411".
   02 T PIC 9 OCCURS 9.
01 H VALUE "322124123".
   02 W PIC X OCCURS 9.
01 I PIC 9 VALUE 2.
01 IR REDEFINES I PIC 9.
01 K PIC 9 VALUE 0.
PROCEDURE DIVISION.
    {statement}.
    DISPLAY I K.
    STOP RUN.
"""


@pytest.mark.parametrize(
    "statement",
    [
        "MOVE T(T(I)) TO I K",
        "MOVE T(T(IR)) TO I K",
        "MOVE H(T(I):1) TO I K",
        "MOVE FUNCTION MOD(T(I) 5) TO I K",
        "MOVE FUNCTION TRIM(W(I)) TO I K",
        "COMPUTE I K = T(T(IR))",
        'INSPECT H TALLYING I FOR ALL "3" K FOR ALL W(I)',
        'INSPECT H TALLYING I FOR ALL "3" K FOR ALL W(T(I))',
        'INSPECT H TALLYING I FOR ALL "3" K FOR CHARACTERS AFTER W(T(I))',
    ],
)
def test_a_subscript_that_the_statement_changes_is_refused(cobolean: Command, tmp_path: Path, statement: str) -> None:
    """The subscript may be inside another one, or in the argument of a function."""
    # GIVEN a statement that writes I, then reads an element whose place depends on I
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(statement=statement), encoding="utf-8")
    # WHEN it is translated
    result = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN the program is refused, with the reason
    assert result.returncode != 0
    assert "overlapping fields" in result.stdout + result.stderr


@pytest.mark.parametrize(
    ("statement", "shown"),
    [
        ("MOVE T(T(I)) TO K I", "11"),
        ("MOVE T(T(IR)) TO I", "10"),
        ("MOVE T(T(1)) TO I K", "44"),
        ("INSPECT H TALLYING K FOR ALL W(T(I))", "24"),
    ],
)
def test_a_subscript_that_stays_is_accepted(cobolean: Command, run_python: Command, tmp_path: Path, statement: str, shown: str) -> None:
    """The last target may be the subscript: nothing is read after it."""
    # GIVEN a statement that reads nothing after it changes the subscript
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(statement=statement), encoding="utf-8")
    # WHEN it is translated and run
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    result = run_python(tmp_path / "out" / "t.py")
    # THEN it shows what GnuCOBOL shows
    assert result.stdout.split() == [shown]
