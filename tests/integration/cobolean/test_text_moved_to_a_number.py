"""MOVE of a text literal that is no whole number to a number, compared with what GnuCOBOL 3.1.2 prints."""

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
01 WHOLE PIC 9(5).
01 WITH-SIGN PIC S9(3).
01 AMOUNT PIC S9(4)V99.
01 SEPARATED PIC S9(3) SIGN TRAILING SEPARATE.
01 LEADING-SIGN PIC S9(3) SIGN LEADING.
01 PACKED PIC 9(3) COMP-3.
01 BINARY-NUMBER PIC 9(3) COMP.
PROCEDURE DIVISION.
    MOVE {move}.
    DISPLAY {shown}.
    STOP RUN.
"""


@pytest.mark.parametrize(
    ("move", "shown"),
    [
        ('"NAME" TO WHOLE', "0NAME"),
        ('"3.5" TO WHOLE', "003.5"),
        ('"LONG NAME" TO WHOLE', " NAME"),
        ('" 12" TO WHOLE', "00 12"),
        ('"15000.75" TO AMOUNT', "+5000.75"),
        ('"-12.5 " TO AMOUNT', "-0012.50"),
        ('"-12.5 " TO SEPARATED', "012-"),
    ],
)
def test_the_characters_are_copied_as_gnucobol_does(cobolean: Command, run_python: Command, tmp_path: Path, move: str, shown: str) -> None:
    """GnuCOBOL copies the characters to a whole number, and reads the value for a number with decimals or a separate sign."""
    # GIVEN a program that moves a text to a number
    source = tmp_path / "t.cob"
    source.write_text(PROGRAM.format(move=move, shown=move.split()[-1]))
    # WHEN it is translated and run
    result = cobolean("--free", source, "-o", tmp_path)
    assert result.returncode == 0, result.stderr
    # THEN it shows what GnuCOBOL shows
    assert run_python(tmp_path / "t.py").stdout == shown + "\n"


@pytest.mark.parametrize(
    "move",
    ['"$5" TO WHOLE', '"  " TO WHOLE', '"     " TO AMOUNT', '"6.0" TO LEADING-SIGN', '"A" TO PACKED', '"A" TO BINARY-NUMBER', f'"{"A" * 19}" TO WHOLE'],
)
def test_the_other_texts_are_refused(cobolean: Command, tmp_path: Path, move: str) -> None:
    """GnuCOBOL does nothing for a text that begins with $, and fills the field with odd bytes in the other cases."""
    # GIVEN such a program
    source = tmp_path / "t.cob"
    source.write_text(PROGRAM.format(move=move, shown='"END"'))
    # WHEN it is translated, THEN it is refused
    result = cobolean("--free", source, "-o", tmp_path / "out")
    assert result.returncode == 2
    assert "MOVE text literal to numeric" in result.stderr + result.stdout


def test_ibm_mode_refuses_the_text(cobolean: Command, tmp_path: Path) -> None:
    # GIVEN a text that is no whole number
    source = tmp_path / "t.cob"
    source.write_text(PROGRAM.format(move='"3.5" TO WHOLE', shown="WHOLE"))
    # WHEN it is translated for IBM, THEN it is refused
    assert cobolean("--free", "--ibm", source, "-o", tmp_path / "out").returncode == 2


def test_initialize_sets_an_index(cobolean: Command, run_python: Command, tmp_path: Path) -> None:
    """An index is a number for INITIALIZE REPLACING NUMERIC."""
    # GIVEN an index that INITIALIZE sets
    source = tmp_path / "t.cob"
    table = "01 T VALUE 'ABC'.\n 05 E PIC X OCCURS 3 INDEXED BY K.\nPROCEDURE DIVISION."
    program = PROGRAM.replace("PROCEDURE DIVISION.", table).format(move="1 TO WHOLE", shown="E(K)")
    source.write_text(program.replace("MOVE 1 TO WHOLE", "INITIALIZE K REPLACING NUMERIC BY 3"))
    # WHEN it is translated and run
    result = cobolean("--free", source, "-o", tmp_path)
    assert result.returncode == 0, result.stderr
    # THEN the index has this value
    assert run_python(tmp_path / "t.py").stdout == "C\n"


def test_a_sign_copied_in_a_signed_number_stops_the_program(cobolean: Command, run_python: Command, tmp_path: Path) -> None:
    """GnuCOBOL goes on with the character: the translated program stops where the number is used, instead of guessing."""
    # GIVEN a text with a sign, moved to a signed number
    source = tmp_path / "t.cob"
    source.write_text(PROGRAM.format(move='"-7" TO WITH-SIGN', shown="WITH-SIGN"))
    assert cobolean("--free", source, "-o", tmp_path).returncode == 0
    # WHEN the program shows this number, THEN it stops out of caution
    assert run_python(tmp_path / "t.py").returncode == 77
