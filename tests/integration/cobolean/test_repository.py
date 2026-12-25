"""PROGRAM in the REPOSITORY paragraph, compared with what GnuCOBOL 3.1.2 prints."""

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
REPOSITORY.
    PROGRAM {program}
    FUNCTION ALL INTRINSIC.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 A PIC 9 VALUE 3.
PROCEDURE DIVISION.
    DISPLAY "A".
    CALL {call}.
    DISPLAY "B".
    STOP RUN.
END PROGRAM T.
IDENTIFICATION DIVISION.
PROGRAM-ID. libFoo.
DATA DIVISION.
LINKAGE SECTION.
01 A PIC 9.
PROCEDURE DIVISION USING A.
    DISPLAY "IN " A.
"""


@pytest.mark.parametrize(
    ("program", "call", "printed"),
    [
        ("libFoo", "libFoo USING A", "A\nIN 3\nB\n"),
        ("libFoo", "LIBFOO USING A", "A\nIN 3\nB\n"),
        ('X AS "libFoo"', "X USING A", "A\nIN 3\nB\n"),
        ("libBar", 'LIBBAR ON EXCEPTION DISPLAY "E" END-CALL', "A\nE\nB\n"),
        ("libBar", "libBar", "A\n"),
    ],
)
def test_call_of_a_program_of_the_repository(cobolean: Command, run_python: Command, tmp_path: Path, program: str, call: str, printed: str) -> None:
    """The name stands for the module, in the case of the REPOSITORY paragraph."""
    # GIVEN a program that names a module in its REPOSITORY paragraph
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(program=program, call=call), encoding="utf-8")
    # WHEN the translation calls this name
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    # THEN the module runs, or it is missing
    result = run_python(tmp_path / "out" / "t.py")
    assert result.stdout == printed
    assert ("program 'libBar' not found" in result.stderr) == (printed == "A\n")


def test_call_of_an_unknown_name_is_refused(cobolean: Command, tmp_path: Path) -> None:
    """GnuCOBOL refuses to compile the CALL of a name that nothing declares."""
    # GIVEN a CALL of a name that is not in the REPOSITORY paragraph
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(program="libFoo", call="libBar"), encoding="utf-8")
    # WHEN the program is translated
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN it is refused
    assert translation.returncode == 2
