"""Forms that GnuCOBOL 3.1.2 knows: where their effect is not established, or in IBM mode, they are refused."""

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
01 V PIC X(16).
{data}
PROCEDURE DIVISION.
P1.
    {statement}.
    STOP RUN.
P2.
    EXIT.
"""


def translate(cobolean: Command, folder: Path, data: str, statement: str, *options: str) -> subprocess.CompletedProcess[str]:
    source = folder / "T.cbl"
    source.write_text(PROGRAM.format(data=data, statement=statement), encoding="utf-8")
    return cobolean(source, "--free", *options, "-o", folder / "out")


@pytest.mark.parametrize(
    ("data", "statement"),
    [
        # as many bytes as no other binary field: 3, and 5 to 7
        ("01 A PIC 9(6) COMP-X.", "DISPLAY A"),
        ("01 A PIC X(3) COMP-X.", "DISPLAY A"),
        ("01 A PIC 9(12) COMP-X.", "DISPLAY A"),
        # bytes added inside or between the occurrences of a table
        ("01 T. 03 R OCCURS 2. 05 A PIC X. 05 B PIC 9(4) COMP SYNC.", "DISPLAY LENGTH OF T"),
        ("01 T. 03 R OCCURS 2. 05 B PIC 9(9) COMP SYNC. 05 A PIC X.", "DISPLAY LENGTH OF T"),
        # variables that change how GnuCOBOL runs, and values that GnuCOBOL does not compile
        ("", "SET ENVIRONMENT 'COB_FILE_PATH' TO 'x'"),
        ("", "SET ENVIRONMENT 'TZ' TO 'UTC'"),
        ("01 C PIC 9(4) COMP.", "SET ENVIRONMENT 'A' TO C"),
        ("", "SET ENVIRONMENT 'A' TO ALL 'xy'"),
        ("", "SET ENVIRONMENT 'A' TO ALL 'x'"),
        ("", "SET ENVIRONMENT ALL 'A' TO 'x'"),
        ("", "ACCEPT V FROM ENVIRONMENT ALL SPACES"),
        ("", "DISPLAY 'A' UPON ENVIRONMENT-NAME DISPLAY ALL 'x' UPON ENVIRONMENT-VALUE"),
        ("", "DISPLAY ALL 'A' UPON ENVIRONMENT-NAME ACCEPT V FROM ENVIRONMENT-VALUE"),
        # a value without the name just before it
        ("", "DISPLAY 'x' UPON ENVIRONMENT-VALUE"),
        # GnuCOBOL looks for the delimiter again in the bytes that it wrote
        ("", "UNSTRING V DELIMITED BY ALL ' ' INTO V"),
        # GnuCOBOL loses the digits that it moves onto themselves
        ("01 N PIC 9(5).", "UNSTRING N DELIMITED BY '5' INTO V N"),
        # an area too short: GnuCOBOL stops
        ("01 A PIC X(15).", "CALL 'CBL_CHECK_FILE_EXIST' USING V A"),
        ("", "CALL 'CBL_CHECK_FILE_EXIST' USING V"),
    ],
)
def test_effect_that_is_not_established_is_refused(cobolean: Command, tmp_path: Path, data: str, statement: str) -> None:
    # GIVEN a program with this form
    # WHEN it is translated
    translation = translate(cobolean, tmp_path, data, statement)
    # THEN nothing is written
    assert translation.returncode == 2, translation.stdout + translation.stderr


@pytest.mark.parametrize(
    ("data", "statement"),
    [
        ("01 A PIC X(4) COMP-X.", "DISPLAY A"),
        ("01 A BINARY-INT.", "DISPLAY A"),
        ("", "SET ENVIRONMENT 'A' TO 'x'"),
        ("", "DISPLAY FUNCTION DAY-OF-INTEGER(1)"),
        ("01 A PIC X(16).", "CALL 'CBL_CHECK_FILE_EXIST' USING V A"),
        ("01 A PIC 9.", "IF A NOT IS NUMERIC DISPLAY 'NO'"),
    ],
)
def test_form_of_gnucobol_is_refused_in_ibm_mode(cobolean: Command, tmp_path: Path, data: str, statement: str) -> None:
    # GIVEN a form that no IBM page describes
    # WHEN it is translated for the mainframe
    translation = translate(cobolean, tmp_path, data, statement, "--ibm", "COMPAT")
    # THEN nothing is written
    assert translation.returncode == 2, translation.stdout + translation.stderr


def test_unsigned_comp_x_of_8_bytes_is_not_compared_from_2_63(cobolean: Command, run_python: Command, tmp_path: Path) -> None:
    """GnuCOBOL takes some of these numbers for negative ones."""
    # GIVEN a COMP-X number that has more than 18 digits
    translation = translate(cobolean, tmp_path, "01 A PIC X(8) COMP-X.", "SUBTRACT 1 FROM A. IF A > 5 DISPLAY 'MORE'")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    # WHEN the program compares it
    # THEN it stops out of caution
    assert run_python(tmp_path / "out" / "t.py").returncode == 77
