"""What stands beside the program: the number of a line after its options, and names of CICS that COBOL also has as verbs."""

from pathlib import Path

import pytest

from cobolean.loading import ReadOptions, load

PROGRAM = """\
       IDENTIFICATION DIVISION.
       PROGRAM-ID. X.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 S PIC S9(8) COMP.
       01 D PIC X(44).
       PROCEDURE DIVISION.
           EXEC CICS INQUIRE FILE('F') OPENSTATUS(S) DSNAME(D) END-EXEC.
           IF S = {name}
               MOVE 'A' TO D ELSE MOVE 'B' TO D END-IF.
           EVALUATE S WHEN 5 EVALUATE D WHEN 'A' MOVE 'B' TO D
               END-EVALUATE WHEN {name}
               MOVE 'C' TO D END-EVALUATE.
           EXEC CICS RETURN END-EXEC.
"""


def refusals(folder: Path, program: str) -> list[str]:
    """Return why a program is refused, if it is."""
    source = folder / "X.cbl"
    source.write_text(program, encoding="utf-8")
    return [str(i) for i in load(source, ReadOptions(copybooks=[], ibm="EXTEND", quote="double"))[1]]


@pytest.mark.parametrize("name", ["DFHVALUE(OPEN)", "DFHVALUE(CLOSED)", "DFHRESP(END)", "DFHRESP(OVERFLOW)"])
def test_a_name_of_cics_may_be_a_word_of_cobol(tmp_path: Path, name: str) -> None:
    """The second reading took OPEN for a statement and refused the program."""
    # GIVEN a program that compares a status with a value of CICS
    # WHEN it is read
    # THEN both readings agree
    assert refusals(tmp_path, PROGRAM.format(name=name)) == []


@pytest.mark.parametrize("before", ["", " ", "   "])
def test_the_number_of_a_line_is_not_an_option(tmp_path: Path, before: str) -> None:
    """Columns 73 to 80 of a line of options hold a number, as in the rest of the source."""
    # GIVEN options that end before column 73, then the number of the line
    options = f"{before}CBL DATA(24)".ljust(72) + "00000010\n"
    # WHEN the program is read
    # THEN the number is left out
    assert refusals(tmp_path, options + PROGRAM.format(name="1")) == []
