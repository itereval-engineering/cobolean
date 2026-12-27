"""A copybook is read apart from the program: its debugging lines and its WITH DEBUGGING MODE are refused, not ignored."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]
CLAUSE = "       SOURCE-COMPUTER. PC WITH DEBUGGING MODE.\n"
LINES = '      D    DISPLAY "debug".\n           DISPLAY "x".\n'
PROGRAM = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. T.
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
{computer}       PROCEDURE DIVISION.
{lines}           STOP RUN.
"""


@pytest.mark.parametrize(
    ("computer", "lines", "copybook", "status"),
    [
        (CLAUSE, "           COPY C.\n", LINES, 2),
        ("       COPY C.\n", LINES, CLAUSE, 2),
        ("", "           COPY C.\n", LINES, 0),
        (CLAUSE, "           COPY C.\n", '           DISPLAY "x".\n', 0),
    ],
)
def test_debugging_in_a_copybook(cobolean: Command, tmp_path: Path, computer: str, lines: str, copybook: str, status: int) -> None:
    # GIVEN a program and its copybook, one with the clause and the other with a debugging line, or not
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(computer=computer, lines=lines))
    (tmp_path / "C.cpy").write_text(copybook)
    # WHEN the program is translated
    result = cobolean("--fixed", source, "-o", tmp_path / "out")
    # THEN it is refused when GnuCOBOL would compile the line
    assert result.returncode == status, result.stderr
    assert ("debugging lines" in result.stderr) == (status == 2)
