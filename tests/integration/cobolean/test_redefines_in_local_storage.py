"""REDEFINES of a record of LOCAL-STORAGE by a longer one, that IBM accepts at level 01 as in WORKING-STORAGE."""

import subprocess
from collections.abc import Callable
from pathlib import Path

Command = Callable[..., subprocess.CompletedProcess[str]]

TEXT = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
LOCAL-STORAGE SECTION.
01 A PIC X(4) VALUE "ABCD".
01 B REDEFINES A PIC X(8).
01 C PIC X(2) VALUE "YZ".
PROCEDURE DIVISION.
    MOVE "12345678" TO B
    DISPLAY A B C.
    STOP RUN.
"""


def test_the_record_takes_the_size_of_the_longest(cobolean: Command, run_python: Command, tmp_path: Path) -> None:
    """The next record must not be overwritten."""
    # GIVEN a record redefined by a longer one
    (tmp_path / "T.cbl").write_text(TEXT, encoding="utf-8")
    result = cobolean(tmp_path / "T.cbl", "--free", "--ibm", "EXTEND", "-o", tmp_path / "out")
    assert result.returncode == 0, result.stdout + result.stderr
    # WHEN the program fills it
    # THEN the next one keeps its value
    assert run_python(tmp_path / "out" / "t.py").stdout == "123412345678YZ\n"
