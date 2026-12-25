"""CURRENCY SIGN with a PICTURE SYMBOL, compared with what GnuCOBOL 3.1.2 prints."""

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
SPECIAL-NAMES.
    CURRENCY SIGN IS "R$ "{symbol}
    DECIMAL-POINT IS COMMA.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 A PIC $$.$$9,99.
PROCEDURE DIVISION.
    MOVE 1234,5 TO A.
    DISPLAY A.
    STOP RUN.
"""


@pytest.mark.parametrize(("symbol", "printed"), [(' WITH PICTURE SYMBOL "$"', "$1.234,50\n"), (' WITH PICTURE SYMBOL "U"', None), ("", None)])
def test_currency_sign_is_the_picture_symbol(cobolean: Command, run_python: Command, tmp_path: Path, symbol: str, printed: str | None) -> None:
    """GnuCOBOL warns that it does not know the sign, and edits with the symbol."""
    # GIVEN a program that gives a sign to its amounts
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(symbol=symbol), encoding="utf-8")
    # WHEN the program is translated
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN it prints the usual symbol, or it is refused
    assert translation.returncode == (0 if printed else 2), translation.stdout + translation.stderr
    if printed:
        assert run_python(tmp_path / "out" / "t.py").stdout == printed
