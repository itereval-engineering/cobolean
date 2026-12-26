"""PIC X ANY LENGTH: a parameter that has the size of its argument."""

import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

PROGRAM = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. BB.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 T. 02 E PIC X(6) OCCURS 3.
01 I PIC 9 VALUE 2.
01 R PIC 9(4).
01 C7 PIC X(7) VALUE 'a b c d'.
PROCEDURE DIVISION.
    MOVE 'oneeeetwoooothreee' TO T.
    CALL 'OUTER' USING E(I) R. DISPLAY T ' ' R.
    ADD 1 TO I. CALL 'OUTER' USING E(I) R. DISPLAY T ' ' R.
    CALL 'OUTER' USING T R. DISPLAY T ' ' R.
    CALL 'OUTER' USING C7(I:4) R. DISPLAY C7 ' ' R.
    CALL 'OUTER' USING BY CONTENT C7 BY REFERENCE R. DISPLAY C7 ' ' R.
    CALL 'OUTER' USING BY CONTENT FUNCTION TRIM(C7) BY REFERENCE R.
    DISPLAY R.
    STOP RUN.
END PROGRAM BB.
IDENTIFICATION DIVISION.
PROGRAM-ID. OUTER.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 K PIC 9(3).
LINKAGE SECTION.
01 P PIC X ANY LENGTH.
01 R PIC 9(4).
PROCEDURE DIVISION USING P R.
    MOVE FUNCTION LENGTH(P) TO R.
    COMPUTE R = R * 10 + LENGTH OF P.
    CALL 'INNER' USING P.
    DISPLAY '<' P '>'.
    PERFORM VARYING K FROM 1 BY 1 UNTIL K > LENGTH OF P
      IF P(K:1) = 'e' MOVE 'E' TO P(K:1) END-IF
    END-PERFORM.
    IF P = SPACES DISPLAY 'BLANK' END-IF.
    IF P(1:1) = 'o' MOVE FUNCTION UPPER-CASE(P) TO P END-IF.
    EXIT PROGRAM.
END PROGRAM OUTER.
IDENTIFICATION DIVISION.
PROGRAM-ID. INNER.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 W PIC X(9).
01 CT PIC 99.
LINKAGE SECTION.
01 Q PIC X ANY LENGTH.
PROCEDURE DIVISION USING Q.
    MOVE Q TO W. MOVE 0 TO CT.
    INSPECT Q TALLYING CT FOR ALL 'e'.
    DISPLAY W CT ' ' FUNCTION TRIM(Q) '.' FUNCTION REVERSE(Q).
    MOVE '#' TO Q(LENGTH OF Q:1).
    EXIT PROGRAM.
END PROGRAM INNER.
"""

EXPECTED = """\
twoooo   00 twoooo.oooowt
<twooo#>
oneeeetwooo#threee 0066
threee   03 threee.eeerht
<three#>
oneeeetwooo#thrEE# 0066
oneeeetwo04 oneeeetwooo#thrEE#.#EErht#ooowteeeeno
<oneeeetwooo#thrEE#>
ONEEEETWOOO#THREE# 0198
b c      00 b c. c b
<b c#>
a b c#d 0044
a b c#d  00 a b c#d.d#c b a
<a b c##>
a b c#d 0077
a b c#d  00 a b c#d.d#c b a
<a b c##>
0077
"""  # what GnuCOBOL 3.2 displays

CALLER = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 G. 05 A PIC X(4) VALUE "abcd". 05 I PIC 9 VALUE 2.
01 B PIC X(9) VALUE "123456789".
PROCEDURE DIVISION.
    CALL "S" USING {arguments}.
    DISPLAY G B.
    STOP RUN.
END PROGRAM T.
IDENTIFICATION DIVISION.
PROGRAM-ID. S.
DATA DIVISION.
LINKAGE SECTION.
01 P PIC X ANY LENGTH.
01 Q PIC X ANY LENGTH.
PROCEDURE DIVISION USING P Q.
    MOVE "z" TO {target}.
    EXIT PROGRAM.
END PROGRAM S.
"""


def translated(cobolean: Command, folder: Path, text: str, *options: str) -> subprocess.CompletedProcess[str]:
    source = folder / "T.cbl"
    source.write_text(text, encoding="utf-8")
    return cobolean(source, "--free", *options, "-o", folder / "out")


def test_same_output_as_gnucobol(cobolean: Command, tmp_path: Path) -> None:
    # GIVEN fields, elements of a table, parts of a field and texts given to a parameter ANY LENGTH, passed on to another
    # WHEN the program is translated and run
    result = translated(cobolean, tmp_path, PROGRAM)
    assert result.returncode == 0, result.stdout + result.stderr
    run = subprocess.run([sys.executable, tmp_path / "out" / "t.py"], capture_output=True, text=True, check=False)
    # THEN each call works on the size of its argument, and the argument gets the bytes written
    assert (run.returncode, run.stdout) == (0, EXPECTED)


@pytest.mark.parametrize(
    ("arguments", "target", "cause"),
    [
        ("A", "P", "CALL with fewer arguments"),
        ("G A", "P", "CALL with arguments that overlap"),
        ("G B(I:2)", "P", "CALL with an argument placed by another"),
    ],
)
def test_refused_arguments(cobolean: Command, tmp_path: Path, arguments: str, target: str, cause: str) -> None:
    # GIVEN a call where a copy of the argument would not do what the argument does
    # WHEN the program is translated
    result = translated(cobolean, tmp_path, CALLER.format(arguments=arguments, target=target))
    # THEN it is refused
    assert result.returncode == 2
    assert cause in result.stdout + result.stderr


def test_part_that_leaves_the_argument(cobolean: Command, tmp_path: Path) -> None:
    # GIVEN a program that writes the 5th byte of an argument of 4
    result = translated(cobolean, tmp_path, CALLER.format(arguments="A B", target="P(5:1)"))
    assert result.returncode == 0, result.stdout + result.stderr
    # WHEN it runs
    run = subprocess.run([sys.executable, tmp_path / "out" / "t.py"], capture_output=True, text=True, check=False)
    # THEN it stops: GnuCOBOL writes in the field that follows
    assert run.returncode == 77
