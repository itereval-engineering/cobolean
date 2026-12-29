"""DISPLAY numbers whose bytes are not all digits. The expected lines are those of GnuCOBOL 3.1.2."""

import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

HEAD = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 G.
    05 X PIC X(5) VALUE " 12 3".
    05 A REDEFINES X PIC 9(5).
    05 B REDEFINES X PIC 9(3)V99.
    05 V REDEFINES X PIC S9(5).
    05 W REDEFINES X PIC S9(3)V99.
01 S PIC X(2) VALUE " 3".
01 I REDEFINES S PIC 99.
01 J REDEFINES S PIC S99.
01 T PIC 9(7) VALUE 5.
01 C PIC S9(9) COMP VALUE 5.
01 P PIC S9(7)V99 COMP-3.
01 L.
    05 E PIC 99 VALUE 77 OCCURS 20.
01 Z PIC ZZ,ZZ9.99.
01 D PIC $$$,$$9.99.
01 F PIC $ZZZZ9.
01 K PIC ***,**9.
01 N PIC S9(4) VALUE -3.
01 U PIC 9(18) COMP-5 VALUE 9.
PROCEDURE DIVISION.
"""

ANSWERS = [
    # ADD of one field counts 0 for each byte that is not a digit; any other calculation reads c - 48 for each byte
    ("ADD A TO T C. DISPLAY T SPACE C", "0001208 +000001048"),
    ("ADD A TO T ROUNDED. DISPLAY T", "0001048"),
    ("COMPUTE T = A. DISPLAY T", "0001043"),
    ("DIVIDE A BY 3 GIVING T. DISPLAY T", "0000347"),
    ("ADD 1 TO A. DISPLAY A", "01044"),
    ('MOVE " 0" TO S. COMPUTE A = A - I. DISPLAY A', "01043"),
    ("MOVE LOW-VALUES TO X. ADD A 7 GIVING C. DISPLAY C", "-000099993"),
    # MOVE copies the bytes, or takes the spaces for zeros
    ("MOVE A TO T. DISPLAY T", "0001203"),
    ("MOVE A TO P. DISPLAY P", "+0001203.00"),
    ("DISPLAY A SPACE B", " 12 3  12.03"),
    ('MOVE "a,-B/" TO X. DISPLAY B', "a,-. /"),
    ("MOVE A TO Z. DISPLAY Z", " 1,2 3.00"),
    ("MOVE A TO D. DISPLAY D", "  1,2$3.00"),
    ("MOVE SPACES TO X. MOVE A TO F. DISPLAY F", "$     "),
    ('MOVE "ABC 1" TO X. MOVE A TO Z. DISPLAY Z', "A ,C 1.00"),
    ('MOVE "xA,?-" TO X. MOVE B TO Z. DISPLAY Z', "   xA,.0-"),
    # comparisons
    ('IF A > 99999 DISPLAY "more" ELSE DISPLAY "less"', "less"),
    ('IF A = ZERO DISPLAY "zero" ELSE DISPLAY "other"', "other"),
    ('MOVE SPACES TO X. IF A < 3 DISPLAY "less" ELSE DISPLAY "more"', "less"),
    ('MOVE SPACES TO X S. IF A < I DISPLAY "less" ELSE DISPLAY "more"', "more"),
    # a subscript and a step count 0 for the same bytes
    ("DISPLAY E(I + 1)", "77"),
    ("PERFORM VARYING T FROM 1 BY I UNTIL T > 8 DISPLAY T END-PERFORM", "0000001\n0000004\n0000007"),
    # with a sign, ADD of one field reads c - 48 too, and a comparison counts 0 for a space in the last place of its left side
    ("ADD V TO T C. DISPLAY T SPACE C", "0158952 +000001048"),
    ("COMPUTE T = V. DISPLAY T", "0001043"),
    ("MOVE V TO N. DISPLAY N SPACE V SPACE W", "+1203 + 12 3 + 12.03"),
    ("MOVE V TO P. MOVE V TO Z. DISPLAY P SPACE Z", "+0001203.00  1,2 3.00"),
    ('MOVE "0 " TO S. IF V > J DISPLAY "more" ELSE DISPLAY "less"', "less"),
    ('MOVE SPACES TO X. IF W > 3 DISPLAY "more" ELSE DISPLAY "less"', "more"),
]
STOPS = [
    "ADD 0 TO A",  # GnuCOBOL leaves the bytes as they are
    "MOVE SPACES TO X. IF A < N CONTINUE",  # its two ways to compare have two answers
    "IF U < A CONTINUE",
    'MOVE "0 " TO S. IF J = 0 CONTINUE',
    "COMPUTE C = FUNCTION MAX(A, 1)",
    "DISPLAY E(I)",
    'MOVE "12A" TO X. COMPUTE T = V',  # GnuCOBOL then writes a 0 over the letter
    'MOVE "00B12" TO X. MOVE A TO K',  # an asterisk or a space, according to the place of the B
]
TARGETS = [
    ("python", [sys.executable, "t.py"]),
    pytest.param("java", ["java", "-cp", "classes", "T"], marks=pytest.mark.skipif(not shutil.which("javac"), reason="needs a JDK")),
    pytest.param("rust", ["target/release/t"], marks=pytest.mark.skipif(not shutil.which("cargo"), reason="needs Rust")),
]


def answer(cobolean: Command, folder: Path, body: str, target: str, command: list[str]) -> subprocess.CompletedProcess[str]:
    """Translate the program and run it."""
    folder.mkdir(exist_ok=True)
    (folder / "T.cbl").write_text(HEAD + body, encoding="utf-8")
    translation = cobolean(folder / "T.cbl", "--free", "-o", folder / "out", "--target", target)
    assert translation.returncode == 0, translation.stdout + translation.stderr
    found = shutil.which(folder / "out" / command[0]) or command[0]
    return subprocess.run([found, *command[1:]], cwd=folder / "out", capture_output=True, text=True, encoding="latin-1", check=False)


@pytest.mark.parametrize(("target", "command"), TARGETS)
def test_the_program_goes_on_as_gnucobol(cobolean: Command, tmp_path: Path, target: str, command: list[str]) -> None:
    """A field of spaces is common in real files, and GnuCOBOL does not stop on it."""
    # GIVEN one program with every statement, each one on the fields as they were
    start = 'MOVE " 12 3" TO X. MOVE " 3" TO S. MOVE 5 TO T C.\n'
    body = "".join(f"    {start}    {statement}.\n" for statement, _ in ANSWERS) + "    STOP RUN.\n"
    # WHEN its translation runs
    result = answer(cobolean, tmp_path, body, target, command)
    # THEN it prints what GnuCOBOL prints
    assert result.stdout.splitlines() == [line for _, lines in ANSWERS for line in lines.split("\n")], result.stderr
    assert result.returncode == 0


@pytest.mark.parametrize("statement", STOPS)
def test_the_program_stops_where_gnucobol_is_not_followed(cobolean: Command, tmp_path: Path, statement: str) -> None:
    """A guess would be a wrong result with a valid proof."""
    # GIVEN a statement whose effect in GnuCOBOL is not in the model, WHEN it runs
    result = answer(cobolean, tmp_path, f"    {statement}.\n    STOP RUN.\n", "python", [sys.executable, "t.py"])
    # THEN the program stops
    assert result.returncode == 77, result.stdout + result.stderr
    assert "OUT OF MODEL" in result.stderr
