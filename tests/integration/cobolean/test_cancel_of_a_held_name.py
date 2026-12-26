"""CANCEL of a name held in a field that a figurative constant fills."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

HELD = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN1.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 P PIC X(4){value}.
PROCEDURE DIVISION.
    CALL "SSSS".
    {change}.
    CANCEL P.
    CALL "SSSS".
    STOP RUN.
END PROGRAM MAIN1.
IDENTIFICATION DIVISION.
PROGRAM-ID. SSSS.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 N PIC 9 VALUE 0.
PROCEDURE DIVISION.
    ADD 1 TO N.
    DISPLAY N.
END PROGRAM SSSS.
"""


@pytest.mark.parametrize(
    ("value", "change", "printed"),
    [
        (" VALUE SPACES", "CONTINUE", "1\n2\n"),
        ("", "MOVE LOW-VALUE TO P", "1\n2\n"),
        (' VALUE ALL "S"', "CONTINUE", "1\n1\n"),
        ("", 'MOVE ALL "S" TO P', "1\n1\n"),
        ("", 'MOVE ALL "T" TO P', None),
    ],
)
def test_cancel_of_a_name_repeated_in_a_field(cobolean: Command, run_python: Command, tmp_path: Path, value: str, change: str, printed: str | None) -> None:
    """GnuCOBOL does nothing for a blank name; a name made of a repeated character is a name like another."""
    # GIVEN a field that a figurative constant fills
    source = tmp_path / "MAIN1.cbl"
    source.write_text(HELD.format(value=value, change=change), encoding="utf-8")
    # WHEN the program of that name is cancelled
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN it has its initial values again, and a name that is not a known program is refused
    assert translation.returncode == (0 if printed else 2), translation.stdout + translation.stderr
    if printed:
        assert run_python(tmp_path / "out" / "main1.py").stdout == printed
