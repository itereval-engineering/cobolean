"""What stands beside the program: the number of a line after its options, and names of CICS that COBOL also has as verbs."""

from pathlib import Path

import pytest

from cobolean import python_writer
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


@pytest.mark.parametrize(
    ("condition", "expected"),
    [
        ("S = DFHVALUE(OPEN) OR DFHVALUE(CLOSED)", "S = DFHVALUE(OPEN) OR S = DFHVALUE(CLOSED)"),
        ("S = DFHVALUE(OPEN) OR DFHVALUE(CLOSED) OR DFHVALUE(CLOSING)", "S = DFHVALUE(OPEN) OR S = DFHVALUE(CLOSED) OR S = DFHVALUE(CLOSING)"),
        ("S NOT = DFHVALUE(OPEN) AND DFHVALUE(CLOSED)", "S NOT = DFHVALUE(OPEN) AND S NOT = DFHVALUE(CLOSED)"),
    ],
)
def test_a_relation_without_its_subject_takes_the_one_before(tmp_path: Path, condition: str, expected: str) -> None:
    """COBOL lets a condition leave out what it repeats, also before the numbers of CICS."""
    texts = []
    for name, x in (("short", condition), ("long", expected)):
        # GIVEN a status compared with several values
        source = tmp_path / name / "X.cbl"
        source.parent.mkdir()
        lines = x.replace(" OR ", "\n               OR ").replace(" AND ", "\n               AND ")
        source.write_text(PROGRAM.replace("IF S = {name}", f"IF {lines}").format(name="1"), encoding="utf-8")
        # WHEN it is translated
        program, issues = load(source, ReadOptions(copybooks=[], ibm="EXTEND", quote="double"))
        assert not issues and program is not None
        texts.append(python_writer.generate(program, "X"))
    # THEN it does the same as the condition written in full
    assert texts[0].splitlines()[5:] == texts[1].splitlines()[5:]


def test_a_value_of_cics_beside_another_type_stays_refused(tmp_path: Path) -> None:
    """Only a fullword treats the literal of CICS and a field alike, whichever form the condition has."""
    # GIVEN a text compared with two values
    text = PROGRAM.replace("IF S = {name}", "IF D = DFHVALUE(OPEN) OR DFHVALUE(CLOSED)").format(name="1")
    # WHEN the program is read
    # THEN it is refused
    assert any("DFHVALUE" in x for x in refusals(tmp_path, text))
