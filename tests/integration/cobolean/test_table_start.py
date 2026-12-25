"""A table declared at level 01 or 77 starts with the bytes that GnuCOBOL 3.1.2 puts there."""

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
{entry}
PROCEDURE DIVISION.
    DISPLAY {shown}.
    STOP RUN.
"""


@pytest.mark.parametrize(
    ("entry", "size", "expected"),
    [
        ("77 F PIC X OCCURS 3.", 1, "   "),
        ("77 F PIC X(2) OCCURS 3.", 2, "   \0\0\0"),
        ('77 F PIC X(2) OCCURS 3 VALUE "ab".', 2, "aba\0\0\0"),
        ("77 F PIC 99 OCCURS 3.", 2, "000\0\0\0"),
        ("77 F PIC 99 OCCURS 3 VALUE 7.", 2, "070707"),
        ("77 F PIC S9 SIGN LEADING SEPARATE OCCURS 2.", 2, "+0\0\0"),
        ("01 F OCCURS 2. 05 A PIC X(2).", 2, "  \0\0"),
        ("01 F OCCURS 2. 05 A PIC X. 05 B PIC 9.", 2, " 0 0"),
        ("01 F OCCURS 2. 05 A PIC 9(2). 05 B PIC 9 VALUE 0.", 3, "000000"),
    ],
)
def test_first_level_table_starts_like_gnucobol(cobolean: Command, run_python: Command, tmp_path: Path, entry: str, size: int, expected: str) -> None:
    """The expected bytes were read in the output of the compiled COBOL program."""
    # GIVEN a program that shows its table before any MOVE
    shown = " ".join(f"F({k})(1:{size})" for k in range(1, len(expected) // size + 1))
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(entry=entry, shown=shown), encoding="utf-8")
    # WHEN it is translated and run
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    result = run_python(tmp_path / "out" / "t.py")
    # THEN it shows the bytes of the COBOL program
    assert result.stdout == expected + "\n"
