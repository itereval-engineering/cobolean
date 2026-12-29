"""Copybooks and maps come from a mainframe under names and layouts that a PC changes."""

from pathlib import Path

import pytest

from cobolean.library import SUPPLIED, find_copy
from cobolean.loading import ReadOptions, load
from cobolean.screens import is_bms, symbolic
from cobolean.source import Unsupported

MAP = """\
SET1     DFHMSD TYPE=MAP,MODE=INOUT,LANG=COBOL,TIOAPFX=YES
MAP1     DFHMDI SIZE=(24,80)
NAME     DFHMDF POS=(1,1),LENGTH=20,ATTRB=UNPROT
         DFHMDF POS=(2,1),LENGTH=35,                                   X
               INITIAL='* CLR : FIN , ENTER : OK *',                   X
               ATTRB=PROT
         DFHMSD TYPE=FINAL
"""


@pytest.mark.parametrize("file", ["CUST", "CUST.cpy", "cust.CPY", "Cust.dcl", "CUST.INC", "CUST.txt", "CUST.DCLGEN"])
def test_a_copybook_is_found_under_any_extension_and_case(tmp_path: Path, file: str) -> None:
    """The members of a mainframe have neither."""
    # GIVEN a copybook as a transfer may name it
    (tmp_path / file).write_text("       01 A PIC X.\n", encoding="utf-8")
    # WHEN it is looked for
    found = find_copy("CUST", [tmp_path])
    # THEN it is found
    assert found
    assert found.samefile(tmp_path / file)  # Windows and macOS do not tell the case of names


def test_a_missing_copybook_is_not_replaced(tmp_path: Path) -> None:
    """A near match would give a wrong layout."""
    # GIVEN a folder with a copybook of another name
    (tmp_path / "CUST1.cpy").write_text("       01 A PIC X.\n", encoding="utf-8")
    # WHEN another one is looked for
    # THEN there is none, unless IBM supplies it
    assert find_copy("CUST", [tmp_path]) is None
    assert find_copy("DFHAID", [tmp_path]) == SUPPLIED / "DFHAID.cpy"


def test_a_map_is_recognised_by_its_text() -> None:
    """Many are kept among the programs, with their extension."""
    # GIVEN a map, and a copybook
    # WHEN each is examined
    # THEN only the map is one
    assert is_bms(MAP)
    assert not is_bms("       01 DFHMSD PIC X.\n      * DFHMSD TYPE=MAP\n")


def test_a_comma_inside_a_literal_does_not_end_the_operands() -> None:
    """What follows a comma and a blank is a remark, but not between quotes."""
    # GIVEN a map whose text holds a comma and a blank
    # WHEN it is assembled
    text = symbolic(MAP)
    # THEN the fields are there
    assert "NAMEL COMP PIC S9(4)." in text


def test_a_map_shifted_by_one_column_gives_the_same_fields() -> None:
    """Its labels are in column 2, where no assembler would read them."""
    # GIVEN a map with one more blank at the start of each line
    shifted = "".join(" " + line + "\n" for line in MAP.splitlines())
    # WHEN it is assembled
    # THEN nothing changes
    assert symbolic(shifted) == symbolic(MAP)


@pytest.mark.parametrize("column", [60, 71, 74])
def test_a_mark_of_continuation_may_have_moved(column: int) -> None:
    """An editor that turns blanks into tabs, or the reverse, moves it out of column 72."""
    # GIVEN a map whose marks are in another column
    lines = [x[:-1].rstrip().ljust(column - 1) + "X" if x[71:72] == "X" else x for x in MAP.splitlines()]
    # WHEN it is assembled
    # THEN the lines are joined all the same
    assert symbolic("\n".join(lines)) == symbolic(MAP)


def test_a_map_is_found_by_the_name_of_its_mapset(tmp_path: Path) -> None:
    """COPY gives the name of the mapset, and the file may have the name of the program."""
    # GIVEN a folder of maps where one file holds the mapset SET1
    (tmp_path / "bms").mkdir()
    (tmp_path / "bms" / "PROG1.bms").write_text(MAP, encoding="utf-8")
    (tmp_path / "bms" / "PROG2.bms").write_text(MAP.replace("SET1", "SET2"), encoding="utf-8")
    # WHEN SET1 is looked for, then again beside a second file that also holds it
    found = find_copy("SET1", [tmp_path])
    (tmp_path / "bms" / "PROG3.bms").write_text(MAP, encoding="utf-8")
    # THEN it is found the first time only: nothing says which one is right
    assert found == tmp_path / "bms" / "PROG1.bms"
    assert find_copy("SET1", [tmp_path]) is None


def test_the_attributes_of_extatt_and_dsatts_are_combined() -> None:
    """Each attribute is one byte before the text of the field, so a group MOVE to the map would be shifted."""
    # GIVEN a map with both options, as the tools of IBM write them
    both = MAP.replace(
        "MODE=INOUT,LANG=COBOL,TIOAPFX=YES",
        "MODE=INOUT,LANG=COBOL,".ljust(46) + "X\n               EXTATT=YES,DSATTS=(COLOR,HILIGHT,OUTLINE,PS,SOSI)",
    )
    # WHEN it is assembled
    text = symbolic(both)
    # THEN VALIDN of EXTATT is there too, as in the copybooks that they generate
    assert "FILLER PICTURE X(6)." in text
    assert [x.split()[1] for x in text.splitlines() if "PICTURE X." in x][-6:] == ["NAMEC", "NAMEP", "NAMEH", "NAMEV", "NAMEU", "NAMEM"]


@pytest.mark.parametrize(
    ("old", "new", "refusal"),
    [
        ("LANG=COBOL,TIOAPFX=YES", "LANG=COBOL,\n               TIOAPFX=YES", "BMS operands"),
        ("MAP1     DFHMDI", "         COPY  OTHER\nMAP1     DFHMDI", "statement in a BMS source"),
    ],
)
def test_what_the_assembler_would_not_skip_is_refused(old: str, new: str, refusal: str) -> None:
    """A line that lost its mark in column 72 would be dropped with its options, and the layout would be another one."""
    # GIVEN a map with a line that is not understood
    # WHEN it is assembled
    # THEN it is refused
    with pytest.raises(Unsupported, match=refusal):
        symbolic(MAP.replace(old, new))


def test_a_remark_may_follow_a_last_comma() -> None:
    """The mark in column 72 says whether the operands go on: here none does, and the remark explains why the line stops."""
    # GIVEN a map with a comma, blanks and a remark after its last operand
    remarked = MAP.replace("SIZE=(24,80)", "SIZE=(24,80),   24 LINES")
    assert remarked != MAP
    # WHEN it is assembled
    # THEN the fields are the same
    assert symbolic(remarked) == symbolic(MAP)


def test_storage_auto_gives_the_twelve_bytes_of_the_prefix() -> None:
    """IBM: if STORAGE=AUTO is specified and TIOAPFX is not, TIOAPFX=YES is assumed."""
    # GIVEN a map with STORAGE=AUTO, then with an explicit TIOAPFX=NO on the map
    auto = MAP.replace("TIOAPFX=YES", "STORAGE=AUTO")
    # WHEN they are assembled
    # THEN the first one has the prefix in both structures, and not the second
    assert symbolic(auto).count("FILLER PIC X(12).") == 2
    assert "X(12)" not in symbolic(auto.replace("SIZE=(24,80)", "SIZE=(24,80),TIOAPFX=NO"))


def test_a_map_in_blocks_is_refused() -> None:
    """DATA=BLOCK is also an option of one map, and its layout is another one."""
    # GIVEN a map with this option
    # WHEN it is assembled
    # THEN it is refused
    with pytest.raises(Unsupported, match="BMS mapset"):
        symbolic(MAP.replace("SIZE=(24,80)", "SIZE=(24,80),DATA=BLOCK"))


def test_the_sqlca_is_the_one_of_db2(tmp_path: Path) -> None:
    """The precompiler writes it itself, whatever a folder holds under that name."""
    # GIVEN a program, and an SQLCA of another compiler beside it
    (tmp_path / "SQLCA.cpy").write_text("       01 SQLCA.\n          05 SQLCODE BINARY-LONG.\n", encoding="utf-8")
    source = tmp_path / "X.cbl"
    source.write_text(
        "       IDENTIFICATION DIVISION.\n       PROGRAM-ID. X.\n       DATA DIVISION.\n       WORKING-STORAGE SECTION.\n"
        "           EXEC SQL INCLUDE SQLCA END-EXEC.\n       PROCEDURE DIVISION.\n"
        "           EXEC SQL COMMIT END-EXEC.\n           IF SQLSTATE = '00000' DISPLAY 'OK' END-IF.\n           GOBACK.\n",
        encoding="utf-8",
    )
    # WHEN it is read
    program, issues = load(source, ReadOptions(copybooks=[tmp_path], ibm="EXTEND", quote="double"))
    # THEN the fields of Db2 are there
    assert program is not None
    assert [str(i) for i in issues] == []
