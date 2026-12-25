"""READ INTO and RETURN INTO after a record whose size depends on a field."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

READ = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
    SELECT F ASSIGN TO "{file}" ORGANIZATION SEQUENTIAL.
DATA DIVISION.
FILE SECTION.
FD F RECORD VARYING FROM 1 TO 10 DEPENDING ON L.
01 E PIC X(10).
WORKING-STORAGE SECTION.
01 L PIC 99.
01 G PIC X({size}).
PROCEDURE DIVISION.
    OPEN OUTPUT F.
    MOVE "abcdefghij" TO E. MOVE 10 TO L. WRITE E.
    MOVE "xy" TO E. MOVE 2 TO L. WRITE E.
    CLOSE F.
    OPEN INPUT F.
    PERFORM 2 TIMES
        READ F INTO G END-READ
        DISPLAY "[" G "]"
    END-PERFORM.
    STOP RUN.
"""
RETURN = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
    SELECT F ASSIGN TO "SX".
DATA DIVISION.
FILE SECTION.
SD F RECORD VARYING FROM 1 TO 10 DEPENDING ON L.
01 E PIC X(10).
WORKING-STORAGE SECTION.
01 L PIC 99.
01 G PIC X(10).
PROCEDURE DIVISION.
A.
    SORT F ASCENDING KEY E INPUT PROCEDURE B OUTPUT PROCEDURE C.
    STOP RUN.
B.
    MOVE "abcdefghij" TO E. MOVE 10 TO L. RELEASE E.
    MOVE "xy" TO E. MOVE 2 TO L. RELEASE E.
C.
    PERFORM 2 TIMES
        RETURN F INTO G AT END CONTINUE END-RETURN
        DISPLAY "[" G "]"
    END-PERFORM.
"""


@pytest.mark.parametrize(("size", "printed"), [(12, "[abcdefghij  ]\n[xy          ]\n"), (10, None), (5, None)])
def test_read_into(cobolean: Command, run_python: Command, tmp_path: Path, size: int, printed: str | None) -> None:
    """GnuCOBOL moves the characters left by the last record into a field that is not longer than the record: [xycdefghij]."""
    # GIVEN a short record after a long one
    source = tmp_path / "T.cbl"
    source.write_text(READ.format(size=size, file=tmp_path / "FX"), encoding="utf-8")
    # WHEN the program is translated
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN it is refused, unless the field is longer
    assert translation.returncode == (0 if printed else 2), translation.stdout + translation.stderr
    if printed:
        assert run_python(tmp_path / "out" / "t.py").stdout == printed


def test_return_into(cobolean: Command, run_python: Command, tmp_path: Path) -> None:
    """GnuCOBOL does not set the size when it returns a record, and moves all of it."""
    # GIVEN a sort whose last record is short
    source = tmp_path / "T.cbl"
    source.write_text(RETURN, encoding="utf-8")
    # WHEN the program is translated, and runs
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    # THEN the first record is whole
    assert run_python(tmp_path / "out" / "t.py").stdout == "[abcdefghij]\n[xy        ]\n"
    # AND the IBM dialect, where RETURN sets the size, refuses it
    assert cobolean(source, "--free", "--ibm", "COMPAT", "-o", tmp_path / "ibm").returncode == 2
