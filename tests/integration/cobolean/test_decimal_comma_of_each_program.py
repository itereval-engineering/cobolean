"""DECIMAL-POINT IS COMMA belongs to one program and to those that it contains, not to the others that it calls."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]
COMMA = "ENVIRONMENT DIVISION.\nCONFIGURATION SECTION.\nSPECIAL-NAMES. DECIMAL-POINT IS COMMA.\n"
MAIN = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
{clause}DATA DIVISION.
WORKING-STORAGE SECTION.
01 A PIC X(4) VALUE "12.5".
01 B PIC 9(4).
PROCEDURE DIVISION.
    CALL "SUBP" USING A B. DISPLAY B.
    STOP RUN.
"""
CALLED = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. SUBP.
{clause}DATA DIVISION.
LINKAGE SECTION.
01 A PIC X(4).
01 B PIC 9(4).
PROCEDURE DIVISION USING A B.
    MOVE A TO B.
    GOBACK.
"""

ALONE = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
{names}DATA DIVISION.
WORKING-STORAGE SECTION.
01 W PIC 9V9 VALUE 0.
PROCEDURE DIVISION.
    ADD 1,5 TO W. DISPLAY W.
    STOP RUN.
"""


@pytest.mark.parametrize(("main", "called"), [(COMMA, ""), ("", COMMA)])
@pytest.mark.parametrize("contained", [False, True])
def test_two_programs_that_differ_are_refused(cobolean: Command, tmp_path: Path, main: str, called: str, contained: bool) -> None:
    """The translation has one decimal point: the text 12.5 gave 0125 in both programs, where GnuCOBOL gives 0012 in one."""
    # GIVEN a program with the clause that calls one without it, or the contrary
    source = tmp_path / "t.cbl"
    end = "END PROGRAM SUBP.\nEND PROGRAM T.\n" if contained else ""
    source.write_text(MAIN.format(clause=main) + (CALLED.format(clause=called) + end) * contained, encoding="utf-8")
    if not contained:
        (tmp_path / "subp.cbl").write_text(CALLED.format(clause=called), encoding="utf-8")
    # WHEN it is translated
    result = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN it is refused
    assert result.returncode == 2, result.stdout + result.stderr
    assert "DECIMAL-POINT IS COMMA in one program and not in another" in result.stdout + result.stderr


def test_two_programs_with_the_same_clause_are_accepted(cobolean: Command, run_python: Command, tmp_path: Path) -> None:
    """The point of the text is then not a decimal point in either of them."""
    # GIVEN the clause in both programs
    (tmp_path / "t.cbl").write_text(MAIN.format(clause=COMMA), encoding="utf-8")
    (tmp_path / "subp.cbl").write_text(CALLED.format(clause=COMMA), encoding="utf-8")
    # WHEN the translation runs
    assert cobolean(tmp_path / "t.cbl", "--free", "-o", tmp_path / "out").returncode == 0
    # THEN it prints what GnuCOBOL prints
    assert run_python(tmp_path / "out" / "t.py").stdout == "0125\n"


def test_a_file_that_mixes_the_two_is_refused(cobolean: Command, tmp_path: Path) -> None:
    """The numbers of a file are cut one way: ADD 1,5 TO W added 1.5 and not 1 then 5 to the program without the clause."""
    # GIVEN a file whose second program, which no CALL reaches, has the clause
    source = tmp_path / "t.cbl"
    source.write_text(ALONE.format(names="") + "END PROGRAM T.\n" + CALLED.format(clause=COMMA) + "END PROGRAM SUBP.\n", encoding="utf-8")
    # WHEN it is translated
    result = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN it is refused
    assert result.returncode == 2, result.stdout + result.stderr
    assert "DECIMAL-POINT IS COMMA in another program of the same source" in result.stdout + result.stderr


def test_the_clause_in_a_copybook_is_refused(cobolean: Command, tmp_path: Path) -> None:
    """The numbers were cut before the copybook was read: ADD 1,5 TO W added 1 then 5, where GnuCOBOL adds 1.5."""
    # GIVEN a program that takes the clause from a copybook
    (tmp_path / "SN.cpy").write_text("    DECIMAL-POINT IS COMMA.\n", encoding="utf-8")
    source = tmp_path / "t.cbl"
    source.write_text(ALONE.format(names="ENVIRONMENT DIVISION.\nCONFIGURATION SECTION.\nSPECIAL-NAMES.\nCOPY SN.\n"), encoding="utf-8")
    # WHEN it is translated
    result = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN it is refused
    assert result.returncode == 2, result.stdout + result.stderr
    assert "DECIMAL-POINT IS COMMA in a copybook" in result.stdout + result.stderr
