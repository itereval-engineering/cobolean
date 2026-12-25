"""Clauses with an effect that is easy to miss, compared with what GnuCOBOL 3.1.2 does."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

PROGRAM = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
{environment}
DATA DIVISION.
WORKING-STORAGE SECTION.
{data}
PROCEDURE DIVISION.
    {statement}.
    STOP RUN.
"""


@pytest.mark.parametrize(
    ("environment", "data", "statement", "code"),
    [
        # INITIALIZE and the first values also set FILLER and REDEFINES when the signs of the group are separate
        ("", "01 G SIGN LEADING SEPARATE. 05 A PIC 9. 05 FILLER PIC X.", "INITIALIZE G", 2),
        ("", "01 G SIGN LEADING SEPARATE. 05 A PIC 9. 05 FILLER PIC X.", "DISPLAY G", 0),
        ("", "01 G SIGN LEADING. 05 A PIC 9. 05 FILLER PIC X.", "INITIALIZE G", 0),
        ("", "01 G SIGN TRAILING SEPARATE. 05 A PIC 9. 05 B REDEFINES A PIC X.", "DISPLAY G", 2),
        ("", "01 G. 05 A PIC XX. 05 B REDEFINES A PIC S9 SIGN LEADING SEPARATE.", "DISPLAY G", 2),
        # a group may be aligned
        ("", "01 G. 05 A PIC X. 05 B COMP SYNC. 10 C PIC 9(9).", "DISPLAY LENGTH OF G", 2),
        ("", "01 G. 05 A PIC X. 05 C PIC 9(9) COMP SYNC.", "DISPLAY LENGTH OF G", 0),
        ("", "01 G SYNC. 05 A PIC X. 05 C PIC S9(9) COMP-3.", "DISPLAY LENGTH OF G", 0),
        # all the signs of the program are separate
        ("ENVIRONMENT DIVISION. CONFIGURATION SECTION. SPECIAL-NAMES. NUMERIC SIGN IS TRAILING SEPARATE.", "01 A PIC S9.", "DISPLAY A", 2),
        # the debugging lines are compiled
        ("ENVIRONMENT DIVISION. CONFIGURATION SECTION.\nSOURCE-COMPUTER. X WITH DEBUGGING MODE.", "01 A PIC 9.", "DISPLAY 1.\n>>D DISPLAY 2", 2),
        ("ENVIRONMENT DIVISION. CONFIGURATION SECTION.\nSOURCE-COMPUTER. X.", "01 A PIC 9.", "DISPLAY 1.\n>>D DISPLAY 2.\n    DISPLAY 3", 0),
        ("ENVIRONMENT DIVISION. CONFIGURATION SECTION.\nSOURCE-COMPUTER. X WITH DEBUGGING MODE.", "01 A PIC 9.", "DISPLAY 1", 0),
        # the end of a long line is lost
        ("", "01 A PIC 9.", "DISPLAY 1" + " " * 600 + "DISPLAY 2", 2),
        ("", "01 A PIC 9.", "DISPLAY 1" + " " * 400 + "DISPLAY 2", 0),
        # an option that changes the files
        ('$SET ASSIGN"EXTERNAL"', "01 A PIC 9.", "DISPLAY 1", 2),
        ('$SET ANS85 TRUNC"ANSI"', "01 A PIC 9.", "DISPLAY 1", 0),
    ],
)
def test_clause(cobolean: Command, tmp_path: Path, environment: str, data: str, statement: str, code: int) -> None:
    """A clause that the translation would ignore is refused, where it changes the result."""
    # GIVEN a program with this clause
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(environment=environment, data=data, statement=statement), encoding="utf-8")
    # WHEN it is translated
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN it is refused, or accepted when the clause changes nothing
    assert translation.returncode == code, translation.stdout + translation.stderr
