"""ALPHABET: the native order is accepted wherever it is named; any other order is refused."""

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
OBJECT-COMPUTER. X PROGRAM COLLATING SEQUENCE IS ORDER-1.
SPECIAL-NAMES. ALPHABET ORDER-1 IS {order}.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
    SELECT S ASSIGN TO "S".
DATA DIVISION.
FILE SECTION.
SD S.
01 R PIC X.
WORKING-STORAGE SECTION.
01 E PIC 9 VALUE 0.
PROCEDURE DIVISION.
MAIN-1.
    SORT S ON ASCENDING KEY R COLLATING SEQUENCE IS ORDER-1
        INPUT PROCEDURE IS P1 OUTPUT PROCEDURE IS P2.
    STOP RUN.
P1.
    MOVE "a" TO R. RELEASE R.
    MOVE "B" TO R. RELEASE R.
    MOVE "1" TO R. RELEASE R.
P2.
    PERFORM UNTIL E = 1
        RETURN S AT END MOVE 1 TO E NOT AT END DISPLAY R END-RETURN
    END-PERFORM.
"""


@pytest.mark.parametrize(("order", "status"), [("NATIVE", 0), ("STANDARD-1", 0), ("STANDARD-2", 0), ("EBCDIC", 2), ('"Z" THRU "A"', 2)])
def test_only_the_native_order_is_accepted(cobolean: Command, run_python: Command, tmp_path: Path, order: str, status: int) -> None:
    # GIVEN a program and a SORT that name an order
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(order=order), encoding="utf-8")
    # WHEN the program is translated
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN the native order sorts as usual, and another one is refused
    assert translation.returncode == status, translation.stdout + translation.stderr
    if not status:
        assert run_python(tmp_path / "out" / "t.py").stdout == "1\nB\na\n"
