"""Statements that GnuCOBOL 3.1.2 computes wrongly are refused, not translated to the expected result."""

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
01 T. 05 E PIC 9(3) OCCURS 5 INDEXED BY I.
01 N PIC 9(3)V9.
01 Q PIC X(5) VALUE "5.5".
01 Z PIC ZZ9.
01 M. 05 L OCCURS 2. 07 L1 PIC X. 07 FILLER PIC X.
01 C PIC 9(4) COMP-5.
01 P PIC X(5). 01 X REDEFINES P PIC XX/XX.
01 G. 05 G1 PIC 9(2). 05 FILLER PIC S9 SIGN TRAILING SEPARATE. 05 G2 PIC S9 SIGN TRAILING SEPARATE.
01 A. 05 A1 OCCURS 2. 07 A2 USAGE INDEX. 07 FILLER PIC X.
01 B. 05 B1 OCCURS 2. 07 B2 USAGE INDEX. 07 B3 PIC X.
01 G2-VIEW REDEFINES G. 05 G3 PIC 9(2). 05 FILLER PIC X(4).
01 J PIC X(3) JUST RIGHT.
PROCEDURE DIVISION.
    {statement}.
    STOP RUN.
"""


@pytest.mark.parametrize(
    ("statement", "status"),
    [
        ("MOVE 1.9 TO RETURN-CODE", 2),
        ("ADD 1.5 TO I", 2),
        ("IF I = 5.0 DISPLAY N", 2),
        ("MOVE Q TO RETURN-CODE", 2),
        ("IF I NUMERIC DISPLAY N", 2),
        ("MOVE FUNCTION TRIM(Z) TO N", 2),
        ("MOVE FUNCTION TRIM(C) TO Q", 2),
        ("DISPLAY FUNCTION TRIM(N)", 0),
        ("COMPUTE N = FUNCTION SQRT(N / E(1))", 0),
        ("COMPUTE N = FUNCTION SQRT(N / E(1)) ON SIZE ERROR DISPLAY N END-COMPUTE", 2),
        ("INITIALIZE G", 2),
        ("INITIALIZE A", 2),
        ("INITIALIZE B", 0),
        ("MOVE E(C) TO C N", 2),
        ("MOVE E(C) TO N C", 0),
        ("UNSTRING Q INTO C L1(C)", 2),
        ("UNSTRING Q INTO L1(C) C", 0),
        ("UNSTRING Q INTO C TALLYING IN E(C)", 2),
        ('UNSTRING Q DELIMITED BY "5" INTO P Q', 2),
        ("MOVE CORRESPONDING L(2) TO L(1)", 2),
        ('STRING "T" DELIMITED BY SIZE FUNCTION TRIM(Q) DELIMITED BY SIZE INTO Q', 2),
        ('STRING "T" DELIMITED BY SIZE FUNCTION TRIM(P) DELIMITED BY SIZE INTO Q', 0),
        ("MOVE P(2:3) TO X", 2),
        ("DIVIDE C BY 7 GIVING C REMAINDER N NOT ON SIZE ERROR DISPLAY N END-DIVIDE", 2),
        ("MOVE 1 TO RETURN-CODE", 0),
        ("COMPUTE N = E(I) * 1.5", 0),
        ("MOVE N TO RETURN-CODE", 2),
        ("MOVE RETURN-CODE TO N", 0),
        ("SET I UP BY N", 2),
        ("PERFORM VARYING I FROM 1 BY 1 UNTIL I > N DISPLAY I END-PERFORM", 2),
        ("COMPUTE N = I * N", 0),
        ("IF N + 1 > I DISPLAY I", 2),
        ("IF I + 1 > N DISPLAY I", 0),
        ("SET C DOWN BY 1", 2),
        ("SET C UP BY 1", 0),
        ("SUBTRACT I FROM C", 2),
        ("SUBTRACT 1 FROM C", 0),
        ("DIVIDE RETURN-CODE INTO RETURN-CODE", 2),
        ("DIVIDE C INTO RETURN-CODE", 0),
        ("COMPUTE G3 N = G1 + 1", 2),
        ("COMPUTE N G3 = G1 + 1", 0),
        ("DIVIDE G1 BY 7 GIVING G3 REMAINDER N", 2),
        ("SET G3 N TO G1", 2),
        ("MOVE J(1:2) TO J", 2),
        ("MOVE J TO J", 0),
        ("DISPLAY FUNCTION PI", 2),
        ("DISPLAY FUNCTION SUM(5)", 2),
        ("COMPUTE N = FUNCTION SUM(N 5)", 0),
        ("COMPUTE N = 2 * FUNCTION PI", 0),
        ('CALL "SYSTEM" USING "exit 3" NOT ON EXCEPTION DISPLAY N END-CALL', 2),
        ('CALL "SYSTEM" USING "exit 3" ON EXCEPTION DISPLAY N END-CALL', 0),
        ("COMPUTE N = 0.3333333 + 12345678901234", 2),
        ("COMPUTE N = (0.3333333 * 3.14159) - (-1 - 123456789)", 2),
        ("COMPUTE N = 0.3333333 + 1234", 0),
    ],
)
def test_decimal_literal_with_an_index_is_refused(cobolean: Command, tmp_path: Path, statement: str, status: int) -> None:
    """GnuCOBOL drops the point: MOVE 1.9 TO RETURN-CODE gives 19."""
    # GIVEN a program with this statement
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(statement=statement), encoding="utf-8")
    # WHEN it is translated
    result = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN it is refused when the literal has decimals and meets the index itself
    assert result.returncode == status, result.stdout + result.stderr


MOVE_OCCURRENCE = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 G.
   05 T PIC S9(3) OCCURS 2.
   05 B PIC S9(3).
   05 C PIC S9(3).
01 GX REDEFINES G PIC X(12).
PROCEDURE DIVISION.
    MOVE "{digits}" TO GX.
    MOVE T(1) TO {targets}.
    DISPLAY GX.
    STOP RUN.
"""


@pytest.mark.parametrize(
    ("digits", "targets", "printed"),
    [("12p", "B C", "12p   12p12p\n"), ("00p", "B C", "00p   00p00p\n"), (" 12", "B", " 12    12   \n"), (" 12", "B C", None)],
)
def test_move_of_an_occurrence_to_several_numbers(
    cobolean: Command, run_python: Command, tmp_path: Path, digits: str, targets: str, printed: str | None
) -> None:
    """GnuCOBOL copies the bytes to one number, but reads the digits first when there are several."""
    # GIVEN a table of numbers that may hold spaces
    source = tmp_path / "T.cbl"
    source.write_text(MOVE_OCCURRENCE.format(digits=digits, targets=targets), encoding="utf-8")
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    # WHEN an occurrence is moved
    result = run_python(tmp_path / "out" / "t.py")
    # THEN the bytes are the same, or the program stops
    assert (result.stdout, result.returncode) == ((printed, 0) if printed else ("", 77)), result.stderr


MOVE_SUBSCRIPT = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 G.
   05 T PIC 9 OCCURS 4.
   05 I PIC 9.
   05 K PIC 9.
PROCEDURE DIVISION.
    MOVE "432130" TO G.
    MOVE T(I) TO K I.
    DISPLAY I K.
    STOP RUN.
"""


def test_move_to_the_subscript_of_the_source(cobolean: Command, run_python: Command, tmp_path: Path) -> None:
    """The check of the digits changes nothing: both targets get the same occurrence."""
    # GIVEN a MOVE whose last target is the subscript of its source
    source = tmp_path / "T.cbl"
    source.write_text(MOVE_SUBSCRIPT, encoding="utf-8")
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    # WHEN it runs
    result = run_python(tmp_path / "out" / "t.py")
    # THEN the occurrence is found once
    assert result.stdout == "22\n", result.stderr


@pytest.mark.parametrize(
    ("picture", "code"), [("-(4)9", 2), ("ZZ9CR", 2), ("ZZ9", 2), ("S9(3) COMP-3", 2), ("S9(4) COMP", 2), ("9(4) COMP", 0), ("X", 0), ("S9(3)", 0)]
)
def test_fields_of_a_group_with_separate_signs(cobolean: Command, tmp_path: Path, picture: str, code: int) -> None:
    """GnuCOBOL applies the clause of the group to fields that it should leave alone."""
    # GIVEN a group whose signs are separate
    source = tmp_path / "T.cbl"
    lines = ["IDENTIFICATION DIVISION.", "PROGRAM-ID. T.", "DATA DIVISION.", "WORKING-STORAGE SECTION.", f"01 G SIGN LEADING SEPARATE. 05 A PIC {picture}."]
    source.write_text("\n".join([*lines, "PROCEDURE DIVISION.", "    DISPLAY G.", "    STOP RUN.", ""]), encoding="utf-8")
    # WHEN it is translated
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN only the numbers in characters and the texts are accepted
    assert translation.returncode == code, translation.stdout + translation.stderr


@pytest.mark.parametrize(
    ("picture", "value", "code"),
    [("9(4) BLANK WHEN ZERO", "'ab'", 2), ("9(4) BLANK WHEN ZERO", "5", 2), ("9(4) BLANK WHEN ZERO", "SPACE", 0), ("ZZZ9 BLANK WHEN ZERO", "'ab'", 0)],
)
def test_condition_on_digits_blank_when_zero(cobolean: Command, tmp_path: Path, picture: str, value: str, code: int) -> None:
    """The mere presence of the condition changes the first value that GnuCOBOL gives to the field."""
    # GIVEN a field with a level 88 that no statement uses
    source = tmp_path / "T.cbl"
    lines = ["IDENTIFICATION DIVISION.", "PROGRAM-ID. T.", "DATA DIVISION.", "WORKING-STORAGE SECTION.", f"01 A PIC {picture}. 88 K VALUE {value}."]
    source.write_text("\n".join([*lines, "PROCEDURE DIVISION.", "    DISPLAY A.", "    STOP RUN.", ""]), encoding="utf-8")
    # WHEN it is translated
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN the digits that become blank are refused
    assert translation.returncode == code, translation.stdout + translation.stderr


@pytest.mark.parametrize(("clause", "code"), [("OCCURS 0 TIMES", 2), ("OCCURS 0 TO 3 DEPENDING ON N", 0), ("OCCURS 1 TIMES", 0)])
def test_table_without_occurrence(cobolean: Command, tmp_path: Path, clause: str, code: int) -> None:
    """GnuCOBOL gives no byte to a table of 0 occurrences."""
    # GIVEN a group with a table
    source = tmp_path / "T.cbl"
    lines = ["IDENTIFICATION DIVISION.", "PROGRAM-ID. T.", "DATA DIVISION.", "WORKING-STORAGE SECTION.", f"01 N PIC 9 VALUE 1. 01 G. 05 A PIC X {clause}."]
    source.write_text("\n".join([*lines, "PROCEDURE DIVISION.", "    DISPLAY N.", "    STOP RUN.", ""]), encoding="utf-8")
    # WHEN it is translated
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN the table of 0 occurrences is refused
    assert translation.returncode == code, translation.stdout + translation.stderr


@pytest.mark.parametrize(("option", "code"), [("ZWB", 0), ("NOZWB", 2)])
def test_ibm_option_that_keeps_the_sign_in_a_comparison(cobolean: Command, tmp_path: Path, option: str, code: int) -> None:
    """NOZWB changes how a signed number compares with a text (Programming Guide, ZWB)."""
    # GIVEN a program with this option
    source = tmp_path / "T.cbl"
    lines = [f"CBL {option}", "IDENTIFICATION DIVISION.", "PROGRAM-ID. T.", "PROCEDURE DIVISION.", "    DISPLAY 'A'.", "    STOP RUN.", ""]
    source.write_text("\n".join(" " * 7 + x for x in lines), encoding="utf-8")
    # WHEN it is translated for IBM
    translation = cobolean(source, "--fixed", "--ibm", "COMPAT", "-o", tmp_path / "out")
    # THEN only the default is accepted
    assert translation.returncode == code, translation.stdout + translation.stderr


@pytest.mark.parametrize(("digits", "printed"), [(8, "65453\n"), (9, "00083\n")])
def test_subtraction_of_a_separate_sign_below_zero(cobolean: Command, run_python: Command, tmp_path: Path, digits: int, printed: str) -> None:
    """The byte of the sign counts in the 9 characters for which GnuCOBOL takes the short way."""
    # GIVEN an unsigned native field that a subtraction takes below zero
    source = tmp_path / "T.cbl"
    data = f"01 A BINARY-SHORT UNSIGNED VALUE 12. 01 B PIC S9({digits}) SIGN LEADING SEPARATE VALUE 95."
    lines = ["IDENTIFICATION DIVISION.", "PROGRAM-ID. T.", "DATA DIVISION.", "WORKING-STORAGE SECTION.", data]
    source.write_text("\n".join([*lines, "PROCEDURE DIVISION.", "    SUBTRACT B FROM A.", "    DISPLAY A.", "    STOP RUN.", ""]), encoding="utf-8")
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    # WHEN it runs
    result = run_python(tmp_path / "out" / "t.py")
    # THEN it prints what the compiled COBOL program prints
    assert result.stdout == printed


UNSIGNED = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 G.
   05 T PIC 9(3) OCCURS 2.
   05 B PIC 9(3).
   05 C PIC 9(3).
01 GX REDEFINES G PIC X(12).
01 X PIC X(5).
01 N PIC 9(5).
PROCEDURE DIVISION.
    MOVE "1 2" TO GX.
    {statement}.
    DISPLAY GX X N.
    STOP RUN.
"""


@pytest.mark.parametrize(
    ("statement", "status"),
    [
        ("MOVE 0 TO N MOVE T(1) TO X", 0),
        ("MOVE T(1) TO B C", 77),  # GnuCOBOL writes 102 in both
        ("DISPLAY FUNCTION TRIM(T(1))", 77),
        ("MOVE FUNCTION TRIM(T(1)) TO N", 77),
        ("MOVE 0 TO N MOVE FUNCTION TRIM(T(1)) TO X", 0),
    ],
)
def test_a_number_that_holds_a_space_is_not_copied_as_it_is(cobolean: Command, run_python: Command, tmp_path: Path, statement: str, status: int) -> None:
    """In these statements GnuCOBOL makes a number again of the bytes: a copy of them would be a wrong result."""
    # GIVEN a number without a sign, with a space inside
    source = tmp_path / "T.cbl"
    source.write_text(UNSIGNED.format(statement=statement), encoding="utf-8")
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    # WHEN the statement runs, THEN the program stops unless the bytes only go to a text
    result = run_python(tmp_path / "out" / "t.py")
    assert result.returncode == status, result.stdout + result.stderr
    assert status or "1 2" in result.stdout
