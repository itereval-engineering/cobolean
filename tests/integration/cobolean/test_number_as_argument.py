"""CALL ... USING a number written in the call."""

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
78 K VALUE 55.
PROCEDURE DIVISION.
    CALL "U" USING {argument}.
    STOP RUN.
END PROGRAM T.
IDENTIFICATION DIVISION.
PROGRAM-ID. U.
DATA DIVISION.
LINKAGE SECTION.
01 P PIC {picture}.
PROCEDURE DIVISION USING P.
    DISPLAY P.
    GOBACK.
END PROGRAM U.
"""


@pytest.mark.parametrize(
    ("argument", "picture", "options", "code", "printed"),
    [
        ("1234", "S9(9) COMP-5", (), 0, "+0000001234"),
        ("BY CONTENT 007", "S9(9) COMP-5", (), 0, "+0000000007"),
        ("K", "S9(9) COMP-5", (), 0, "+0000000055"),
        ("875770417", "9(4)", (), 0, "1234"),
        ("875770400", "9(4)", (), 0, "234"),
        ("1234", "S9(4)", (), 77, ""),
        ("1234567890", "S9(9) COMP-5", (), 2, ""),
        ("1234", "9(4)", ("--ibm", "COMPAT"), 2, ""),
    ],
)
def test_number_as_argument(
    cobolean: Command, run_python: Command, tmp_path: Path, argument: str, picture: str, options: tuple[str, ...], code: int, printed: str
) -> None:
    """GnuCOBOL passes a native integer of four bytes, not the digits; IBM Enterprise COBOL takes no number there."""
    # GIVEN a call with a number
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(argument=argument, picture=picture), encoding="utf-8")
    # WHEN the program is translated, and runs if it is accepted
    result = cobolean(source, "--free", *options, "-o", tmp_path / "out")
    if result.returncode == 0:
        result = run_python(tmp_path / "out" / "t.py")
        assert result.stdout.strip() == printed
    # THEN the program called reads the integer, or stops
    assert result.returncode == code, result.stdout + result.stderr
