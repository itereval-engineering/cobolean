"""COMP-1 and COMP-2: what was not compared with GnuCOBOL 3.1.2 is refused, in the three languages. programs/floating_point*.cob holds
what is translated."""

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
01 D COMP-2 VALUE 2.
01 F COMP-1 VALUE 2.
01 N PIC 9(5)V99 VALUE 1.
01 X PIC X(9) VALUE SPACE.
01 L PIC X(20) VALUE "1".
01 K COMP-2 OCCURS 3 INDEXED BY I.
01 B PIC S9(9) COMP.
PROCEDURE DIVISION.
    {statement}.
    STOP RUN.
"""


@pytest.mark.parametrize("target", ["python", "java", "rust"])
@pytest.mark.parametrize(
    ("statement", "status"),
    [
        ("COMPUTE D = F * N / 3", 0),
        ("STRING D DELIMITED BY SIZE INTO X", 2),
        ("IF D IS NUMERIC DISPLAY N", 2),
        ("IF D = X DISPLAY N", 2),
        ("ACCEPT D", 2),
        ("DIVIDE D BY 3 GIVING N REMAINDER F", 2),
        ("COMPUTE N = FUNCTION MOD(D 2)", 2),
        ("COMPUTE D ROUNDED MODE IS NEAREST-EVEN = N / 3", 2),
        ('UNSTRING X DELIMITED BY "," INTO D N', 2),
        ("MOVE L TO D", 2),
        ("MOVE X TO D", 0),
        ("ADD 0 TO D", 2),
        ("ADD FUNCTION ABS(N) TO D", 2),
        ("ADD N TO D", 0),
        ("ADD 1.5 TO D ROUNDED", 2),
        ("COMPUTE D ROUNDED = N * 1.5", 0),
        ("DISPLAY 1.000E3", 2),
        ("MOVE 1.0E3 TO X", 2),
        ("MOVE 1.0E3 TO D", 0),
        ("IF D < 1.0E3 DISPLAY N", 2),
        ("IF D < 1.000E3 DISPLAY N", 0),
        ("COMPUTE D = 1.0E3 * N", 2),
        ("MOVE 1.0E-39 TO D", 2),
        ("MOVE 9.5E-1 TO B", 0),
        ("MOVE 9.5E-2 TO B", 2),  # GnuCOBOL never ends it
        ("MOVE -9.5E-20 TO B", 2),
        ("MOVE 0.00095 TO B", 0),
        ("MOVE 9.5E-2 TO N", 0),
        ("ADD 1 TO I", 0),
    ],
)
def test_only_the_uses_that_were_compared_are_translated(cobolean: Command, tmp_path: Path, target: str, statement: str, status: int) -> None:
    """GnuCOBOL has its own rules for almost every one of them."""
    # GIVEN a program with this statement
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(statement=statement), encoding="utf-8")
    # WHEN it is translated
    result = cobolean(source, "--free", "--target", target, "-o", tmp_path / "out")
    # THEN it is refused, or not
    assert result.returncode == status, result.stdout + result.stderr


@pytest.mark.parametrize("field", ["01 D COMP-2.", "01 D COMP-1.", "01 N PIC 9(4) VALUE 1.5E3."])
def test_the_ibm_mode_refuses_floating_point(cobolean: Command, tmp_path: Path, field: str) -> None:
    """On a mainframe, the calculation itself is in floating point."""
    # GIVEN a program with such a field
    source = tmp_path / "T.cbl"
    source.write_text(f"IDENTIFICATION DIVISION.\nPROGRAM-ID. T.\nDATA DIVISION.\nWORKING-STORAGE SECTION.\n{field}\nPROCEDURE DIVISION.\n    GOBACK.\n")
    # WHEN it is translated in IBM mode
    result = cobolean(source, "--free", "--ibm", "COMPAT", "-o", tmp_path / "out")
    # THEN it is refused, with the reason
    assert result.returncode == 2
    assert "floating-point numbers are not modelled in the IBM mode" in result.stderr + result.stdout


@pytest.mark.parametrize("target", ["python", "java", "rust"])
@pytest.mark.parametrize(("statement", "status"), [("ADD C TO N", 2), ("IF N = C DISPLAY N", 2), ("DISPLAY C", 2), ("MOVE C TO N", 0)])
def test_a_constant_like_1_0e3_is_only_moved(cobolean: Command, tmp_path: Path, target: str, statement: str, status: int) -> None:
    """GnuCOBOL takes 10 where the constant is compared or added."""
    # GIVEN a constant with an exponent
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(statement=statement).replace("01 D COMP-2", "78 C VALUE 1.0E3.\n01 D COMP-2"), encoding="utf-8")
    # WHEN the program is translated
    result = cobolean(source, "--free", "--target", target, "-o", tmp_path / "out")
    # THEN it is refused, unless the constant is moved
    assert result.returncode == status, result.stdout + result.stderr
