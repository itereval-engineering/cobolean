"""RECORD CONTAINS of a sort file, compared with what GnuCOBOL 3.1.2 prints."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

PROGRAM = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
    SELECT O ASSIGN TO "o.dat" ORGANIZATION SEQUENTIAL.
    SELECT T ASSIGN TO "t.tmp".
DATA DIVISION.
FILE SECTION.
FD O.
01 RO PIC X(20).
SD T RECORD CONTAINS {size} CHARACTERS.
01 S PIC X(10).
WORKING-STORAGE SECTION.
01 W PIC X(20).
PROCEDURE DIVISION.
    SORT T ASCENDING KEY S INPUT PROCEDURE P1 {output}.
    STOP RUN.
P1.
    MOVE "B" TO S. RELEASE S. MOVE "A" TO S. RELEASE S.
P2.
    PERFORM 2 TIMES RETURN T {into} AT END CONTINUE END-RETURN DISPLAY S END-PERFORM.
"""


@pytest.mark.parametrize(
    ("size", "output", "into", "accepted"),
    [
        (10, "OUTPUT PROCEDURE P2", "INTO W", True),
        (10, "GIVING O", "", True),
        (20, "OUTPUT PROCEDURE P2", "", True),
        (20, "OUTPUT PROCEDURE P2", "INTO W", False),
        (20, "GIVING O", "", False),
    ],
)
def test_record_of_a_sort_larger_than_its_description(
    cobolean: Command, run_python: Command, tmp_path: Path, size: int, output: str, into: str, accepted: bool
) -> None:
    """GnuCOBOL copies null bytes from the end of the record, that no field describes."""
    # GIVEN a sort file that announces the size of its records
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(size=size, output=output, into=into), encoding="utf-8")
    # WHEN the program is translated
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN it is refused if it copies more bytes than the fields hold
    assert translation.returncode == (0 if accepted else 2), translation.stdout + translation.stderr
    if accepted and "P2" in output:
        assert run_python(tmp_path / "out" / "t.py").stdout == "A         \nB         \n"
