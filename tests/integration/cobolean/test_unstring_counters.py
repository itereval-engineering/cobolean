"""UNSTRING with a counter that is not a whole number."""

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
01 S PIC X(8) VALUE "ab cde".
01 A PIC X(4).
01 N PIC {picture} VALUE 1.
PROCEDURE DIVISION.
    UNSTRING S DELIMITED BY SPACE INTO A {phrase}.
    DISPLAY A N.
    STOP RUN.
"""


@pytest.mark.parametrize("phrase", ["COUNT IN N", "TALLYING IN N", "WITH POINTER N"])
@pytest.mark.parametrize(("picture", "code"), [("9(2)", 0), ("9(2) BLANK WHEN ZERO", 2), ("Z9", 2), ("9V9", 2), ("X(2)", 2)])
def test_counter_of_unstring(cobolean: Command, tmp_path: Path, phrase: str, picture: str, code: int) -> None:
    """COBOL wants a whole number there; the translated program could not write into another field."""
    # GIVEN an UNSTRING that counts in N
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(picture=picture, phrase=phrase), encoding="utf-8")
    # WHEN it is translated
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN only a whole number is accepted
    assert translation.returncode == code, translation.stdout + translation.stderr
