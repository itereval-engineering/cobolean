"""Figurative constants where GnuCOBOL 3.1.2 has its own rules, and the literal -0."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

PROGRAM = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
ENVIRONMENT DIVISION.
CONFIGURATION SECTION.
SPECIAL-NAMES.
    CLASS LETTER IS {letters}.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 A PIC X(5) VALUE "AB".
01 F PIC S9(3).
01 N PIC S9(4) COMP VALUE 0.
01 P PIC S9(3) COMP-3 VALUE 0.
PROCEDURE DIVISION.
    {statement}.
    STOP RUN.
"""
IS_LETTER = 'IF A IS LETTER DISPLAY "YES" ELSE DISPLAY "NO" END-IF'
IS_LOW = 'IF {field} {operator} LOW-VALUES DISPLAY "YES" ELSE DISPLAY "NO" END-IF'


@pytest.mark.parametrize(
    ("letters", "statement", "printed"),
    [
        ('"A" THRU "Z"', IS_LETTER, "NO\n"),
        ('"A" THRU "Z" SPACE', IS_LETTER, "YES\n"),
        ('SPACE THRU "Z" ZERO', IS_LETTER, "YES\n"),
        ('"A" THRU "Z" NULL', IS_LETTER, None),
        ('"A"', IS_LOW.format(field="N", operator="="), None),
        ('"A"', IS_LOW.format(field="N", operator="NOT ="), None),
        ('"A"', IS_LOW.format(field="P", operator="="), "NO\n"),
        ('"A"', "DISPLAY -0", None),
        ('"A"', "MOVE -0 TO F", None),
        ('"A"', "INITIALIZE F REPLACING NUMERIC BY -0.0", None),
        ('"A"', "MOVE -1 TO F DISPLAY F", "-001\n"),
    ],
)
def test_figurative_constants(cobolean: Command, run_python: Command, tmp_path: Path, letters: str, statement: str, printed: str | None) -> None:
    """The bytes of a binary number are compared, and -0 keeps its sign: refused."""
    # GIVEN a program that uses a figurative constant or the literal -0
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(letters=letters, statement=statement), encoding="utf-8")
    # WHEN it is translated
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN it prints what GnuCOBOL prints, or it is refused
    assert translation.returncode == (0 if printed else 2), translation.stdout + translation.stderr
    if printed:
        assert run_python(tmp_path / "out" / "t.py").stdout == printed
