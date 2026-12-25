"""SAME RECORD AREA, compared with what GnuCOBOL 3.1.2 prints."""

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
    SELECT F ASSIGN TO "F".
    SELECT G ASSIGN TO "G"{organization}.
I-O-CONTROL.
    SAME RECORD AREA FOR F G.
DATA DIVISION.
FILE SECTION.
FD F.
01 R PIC X(3).
FD G.
01 S PIC X({size}).
PROCEDURE DIVISION.
    OPEN OUTPUT F G.
    MOVE "abc" TO R.
    DISPLAY S.
    CLOSE F G.
    STOP RUN.
"""


@pytest.mark.parametrize(("organization", "size", "status", "printed"), [("", 3, 0, "abc\n"), ("", 5, 2, ""), (" LINE SEQUENTIAL", 3, 2, "")])
def test_records_share_their_bytes(
    cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, organization: str, size: int, status: int, printed: str
) -> None:
    """With records of several sizes, GnuCOBOL writes and reads the wrong lengths; a short line shortens the other record."""
    # GIVEN two files with one record area
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(size=size, organization=organization), encoding="utf-8")
    # WHEN the program is translated, and runs if it is accepted
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN the records are the same bytes, or the program is refused
    assert translation.returncode == status, translation.stdout + translation.stderr
    monkeypatch.chdir(tmp_path)
    if not status:
        assert run_python(tmp_path / "out" / "t.py").stdout == printed
