"""The statements that Java does in a short way, compared with what Python does."""

import shutil
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

from cobolean.installed import installed
from cobolean.targets import JAVA_ENVIRONMENT

Command = Callable[..., subprocess.CompletedProcess[str]]

PROGRAM = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
    SELECT W ASSIGN TO "W1".
    SELECT L ASSIGN TO "L1" ORGANIZATION LINE SEQUENTIAL.
DATA DIVISION.
FILE SECTION.
SD W.
01 W-R.
   05 W-A PIC S9(3).
   05 W-B PIC X(4).
   05 W-C PIC S9(5) COMP-3.
FD L.
01 L-R PIC X(700).
WORKING-STORAGE SECTION.
01 SEED PIC 9(9) VALUE 12345.
01 I PIC 9(5).
01 N PIC S9(11)V9(4).
01 BIG PIC S9(16)V99.
01 E1 PIC ZZ,ZZ9.99.
01 E2 PIC $$,$$9.99-.
01 E3 PIC -(6)9.99.
01 E4 PIC ***,**9.99CR.
01 E5 PIC 99/99/9999.
01 E6 PIC Z(5) BLANK WHEN ZERO.
01 E7 PIC +(20)9.99.
01 E8 PIC B9B9.9.
01 S PIC X(30).
01 P1 PIC X(6).
01 P2 PIC X(6).
01 P3 PIC X(6).
01 D1 PIC X(3).
01 C1 PIC 99.
01 Q PIC 99.
01 T PIC 99.
01 V PIC S9(9)V99.
01 X PIC X(12).
01 DONE PIC X VALUE "N".
PROCEDURE DIVISION.
MAIN-P.
    PERFORM VARYING I FROM 1 BY 1 UNTIL I > 400
        PERFORM NEXT-NUMBER
        MOVE N TO E1 E2 E3 E4 E5 E6 E7 E8
        DISPLAY E1 "|" E2 "|" E3 "|" E4 "|" E5 "|" E6 "|" E7 "|" E8 "|"
        MULTIPLY N BY 9973 GIVING BIG
        DISPLAY BIG "|" N
        MOVE BIG TO E7
        PERFORM CUT-TEXT
        MOVE E3 TO X
        COMPUTE V = FUNCTION NUMVAL(X)
        DISPLAY V
    END-PERFORM.
    SORT W ON ASCENDING KEY W-A DESCENDING KEY W-B W-C
        INPUT PROCEDURE GIVE-ALL OUTPUT PROCEDURE TAKE-ALL.
    PERFORM LONG-LINES.
    STOP RUN.
NEXT-NUMBER.
    COMPUTE SEED = FUNCTION MOD(SEED * 7621 + 1, 32768).
    DIVIDE SEED BY 7 GIVING N.
    IF FUNCTION MOD(SEED, 3) = 0 SUBTRACT 3000 FROM N.
    IF FUNCTION MOD(SEED, 5) = 0 MULTIPLY 1234 BY N.
    IF FUNCTION MOD(SEED, 17) = 0 MOVE 0 TO N.
CUT-TEXT.
    MOVE E2 TO S.
    MOVE E7 TO S(11:20).
    INSPECT S REPLACING ALL " " BY "," FIRST "0" BY ";".
    MOVE 1 TO Q. MOVE 0 TO T.
    MOVE SPACES TO P1 P2 P3 D1.
    UNSTRING S DELIMITED BY ALL "," OR ";" OR "--"
        INTO P1 DELIMITER IN D1 COUNT IN C1 P2 P3
        WITH POINTER Q TALLYING IN T
        ON OVERFLOW DISPLAY "MORE"
    END-UNSTRING.
    DISPLAY P1 "|" P2 "|" P3 "|" D1 "|" C1 "|" Q "|" T.
GIVE-ALL.
    PERFORM VARYING I FROM 1 BY 1 UNTIL I > 200
        PERFORM NEXT-NUMBER
        COMPUTE W-A = FUNCTION MOD(SEED, 7) - 3
        MOVE N TO W-C
        MOVE E2 TO W-B
        IF FUNCTION MOD(SEED, 2) = 0 MOVE "AB" TO W-B END-IF
        RELEASE W-R
    END-PERFORM.
TAKE-ALL.
    PERFORM UNTIL DONE = "Y"
        RETURN W AT END MOVE "Y" TO DONE
            NOT AT END DISPLAY W-A "|" W-B "|" W-C
        END-RETURN
    END-PERFORM.
LONG-LINES.
    OPEN OUTPUT L.
    PERFORM VARYING I FROM 1 BY 1 UNTIL I > 700
        MOVE SPACES TO L-R
        MOVE "X" TO L-R(I:1)
        WRITE L-R
    END-PERFORM.
    MOVE SPACES TO L-R.
    WRITE L-R.
    CLOSE L.
"""


def test_java_shows_what_python_shows(cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Editing, UNSTRING, SORT, NUMVAL, DISPLAY and the trailing spaces of a line have a short way in Java."""
    if not installed("javac"):
        pytest.skip("Java is not installed")
    # GIVEN a program that uses them on many numbers, translated to both languages
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM, encoding="utf-8")
    outputs = []
    for target in ("python", "java"):
        folder = tmp_path / target
        translation = cobolean(source, "--free", "--target", target, "-o", folder)
        assert translation.returncode == 0, translation.stdout + translation.stderr
        monkeypatch.chdir(folder)
        # WHEN each translation runs
        if target == "python":
            result = run_python(folder / "t.py")
        else:
            java = shutil.which("java") or "java"
            subprocess.run(["javac", "-nowarn", "-d", folder, *folder.rglob("*.java")], check=True, env=JAVA_ENVIRONMENT, capture_output=True)
            result = subprocess.run([java, "-cp", folder, "T"], capture_output=True, text=True, encoding="utf-8", env=JAVA_ENVIRONMENT)
        assert result.returncode == 0, result.stderr
        outputs.append((result.stdout, (folder / "L1").read_bytes()))
    # THEN both show the same lines and write the same file
    assert outputs[0][0].splitlines() == outputs[1][0].splitlines()
    assert outputs[0][1] == outputs[1][1]
    assert len(outputs[0][0].splitlines()) > 1500
