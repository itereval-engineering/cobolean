"""Arguments of a CALL that share bytes."""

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
01 X. 05 X1 PIC 9(4) VALUE 100.
01 Y PIC 9(4) VALUE 100.
01 R PIC 9(4).
01 Z EXTERNAL. 05 Z1 PIC X(4).
PROCEDURE DIVISION.
    CALL "{called}" USING {arguments}.
    DISPLAY R.
    STOP RUN.
END PROGRAM T.
IDENTIFICATION DIVISION.
PROGRAM-ID. S.
DATA DIVISION.
LINKAGE SECTION.
01 A PIC 9(4).
01 B PIC 9(4).
01 C PIC 9(4).
PROCEDURE DIVISION USING A B C.
    CALL "U" USING A B C.
END PROGRAM S.
IDENTIFICATION DIVISION.
PROGRAM-ID. U.
DATA DIVISION.
LINKAGE SECTION.
01 A PIC 9(4).
01 B PIC 9(4).
01 C PIC 9(4).
PROCEDURE DIVISION USING A B C.
    {statement}.
END PROGRAM U.
"""


@pytest.mark.parametrize(
    ("called", "arguments", "statement", "status"),
    [
        ("S", "X X1 R", "COMPUTE B C = A + 1", 2),
        ("U", "X X1 R", "COMPUTE B C = A + 1", 2),
        ("S", "X Y R", "COMPUTE B C = A + 1", 0),
        ("U", "X X1 R", "COMPUTE C = A + B", 0),
        ("U", "X Z R", "COMPUTE C = A + B", 2),
    ],
)
def test_calculation_on_shared_arguments_is_refused(cobolean: Command, tmp_path: Path, called: str, arguments: str, statement: str, status: int) -> None:
    """The program called reads A again after it writes B."""
    # GIVEN a program that gives arguments to another one, directly or through a third
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(called=called, arguments=arguments, statement=statement), encoding="utf-8")
    # WHEN the program is translated
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN it is refused only when the order of the readings matters
    assert translation.returncode == status, translation.stdout + translation.stderr
