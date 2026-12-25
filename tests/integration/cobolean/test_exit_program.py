"""EXIT PROGRAM in a main program, compared with what GnuCOBOL 3.1.2 prints."""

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
01 A PIC X(3).
PROCEDURE DIVISION{using}.
    DISPLAY "1".
    {statement}.
P2.
    DISPLAY "2".
    STOP RUN.
"""


@pytest.mark.parametrize("using", ["", " CHAINING A"])
@pytest.mark.parametrize(("statement", "printed"), [("EXIT PROGRAM", "1\n2\n"), ("GOBACK", "1\n")])
def test_exit_program_of_the_main_program(cobolean: Command, run_python: Command, tmp_path: Path, using: str, statement: str, printed: str) -> None:
    """A program with CHAINING is the main one: EXIT PROGRAM does nothing there."""
    # GIVEN a main program
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(using=using, statement=statement), encoding="utf-8")
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    # WHEN it runs
    result = run_python(tmp_path / "out" / "t.py")
    # THEN it goes on after EXIT PROGRAM, and not after GOBACK
    assert result.stdout == printed
