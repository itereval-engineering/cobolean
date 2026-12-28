"""An address is an opaque value: a program may keep it, and must never be able to give it away."""

from pathlib import Path

import pytest

from cobolean import python_writer
from cobolean.loading import ReadOptions, load

PROGRAM = """\
       IDENTIFICATION DIVISION.
       PROGRAM-ID. X.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 G.
          05 P POINTER VALUE NULL.
          05 Q USAGE IS POINTER.
          05 T PIC X(4).
       01 H PIC X(12).
       LINKAGE SECTION.
       01 DFHCOMMAREA PIC X(8).
       01 L PIC X(8).
       PROCEDURE DIVISION.
           SET P Q TO ADDRESS OF DFHCOMMAREA.
           IF P = NULL MOVE 'NULL' TO T END-IF.
           {statement}.
           EXEC CICS RETURN END-EXEC.
"""


def translate(folder: Path, program: str) -> tuple[str, list[str]]:
    """Return the Python of a program, and the refusals."""
    source = folder / "X.cbl"
    source.write_text(program, encoding="utf-8")
    result, issues = load(source, ReadOptions(copybooks=[], ibm="EXTEND", quote="double"))
    return "" if issues or result is None else python_writer.generate(result, "X"), [str(i) for i in issues]


@pytest.mark.parametrize(
    "statement",
    ["INITIALIZE G", "SET Q TO P", "SET P TO NULL", "MOVE T TO H", "EXEC CICS SEND TEXT FROM(T) END-EXEC", "EXEC CICS GETMAIN SET(P) FLENGTH(8) END-EXEC"],
)
def test_a_program_may_keep_an_address(tmp_path: Path, statement: str) -> None:
    """Many CICS programs store the address of their COMMAREA and never use it."""
    # GIVEN a program that takes an address, and a statement that keeps it inside
    # WHEN it is translated
    text, refusals = translate(tmp_path, PROGRAM.format(statement=statement))
    # THEN the address is asked once, and copied to the second pointer
    assert refusals == []
    assert 'exchange("ADDRESS OF dfhcommarea=>0", 0, ws.ref.p)\n    ws.q = ws.text.p' in text


@pytest.mark.parametrize(
    "statement",
    [
        "MOVE G TO H",
        "MOVE Q TO H",
        "DISPLAY P",
        "STRING G DELIMITED BY SIZE INTO H",
        "CALL 'Z' USING G",
        "EXEC CICS SEND TEXT FROM(G) END-EXEC",
        "EXEC CICS LINK PROGRAM('Z') COMMAREA(G) END-EXEC",
    ],
)
def test_an_address_cannot_leave_the_program(tmp_path: Path, statement: str) -> None:
    """Whoever receives it would read a memory that does not exist."""
    # GIVEN a program that takes an address and then uses the group that holds it
    # WHEN it is translated
    text, refusals = translate(tmp_path, PROGRAM.format(statement=statement))
    # THEN it is refused
    assert text == ""
    assert any("address given away" in r for r in refusals)


@pytest.mark.parametrize(
    "statement",
    [
        "SET ADDRESS OF L TO P",
        "SET P TO ADDRESS OF L",
        "EXEC CICS ADDRESS SET(P) USING(Q) END-EXEC",
        "EXEC CICS ADDRESS CWA(ADDRESS OF L) END-EXEC",
        "EXEC CICS LOAD PROGRAM('T') SET(ADDRESS OF L) END-EXEC",
        "EXEC CICS READ FILE('F') SET(ADDRESS OF T) RIDFLD(T) END-EXEC",
    ],
)
def test_what_an_address_points_to_is_refused(tmp_path: Path, statement: str) -> None:
    """Following an address is not modelled."""
    # GIVEN a program that goes through an address
    # WHEN it is translated
    text, refusals = translate(tmp_path, PROGRAM.format(statement=statement))
    # THEN it is refused
    assert text == ""
    assert refusals


@pytest.mark.parametrize(
    "command",
    ["READ FILE('F') SET({area}) RIDFLD(T)", "READQ TS QUEUE('Q') SET({area}) LENGTH(N)", "RECEIVE SET({area}) LENGTH(N)", "GETMAIN SET({area}) FLENGTH(8)"],
)
def test_storage_given_to_the_program_fills_the_area(tmp_path: Path, command: str) -> None:
    """Nobody else sees this storage: the area is a field of the program whose first content comes from CICS."""
    # GIVEN a command that puts an area of the LINKAGE SECTION at the address of new storage
    program = PROGRAM.replace("01 H PIC X(12).", "01 H PIC X(12).\n       01 N PIC S9(4) COMP.")
    # WHEN it is translated
    text, refusals = translate(tmp_path, program.format(statement=f"EXEC CICS {command.format(area='ADDRESS OF L')} END-EXEC"))
    # THEN the answer fills the storage, and the area has its address only if the command ends well
    assert refusals == []
    assert " AREA=>0" in text
    assert '    if ws.storage_given != 0:\n        bind("l", ws.ref.storage)\n' in text


def test_a_length_goes_with_an_area_of_variable_size(tmp_path: Path) -> None:
    """CICS writes LENGTH(LENGTH OF area) where it is left out, and the size of this one changes."""
    # GIVEN an area that OCCURS DEPENDING ON, sent whole and then in part
    program = PROGRAM.replace("01 H PIC X(12).", "01 N PIC 9(4) COMP VALUE 3.\n       01 H.\n          05 C PIC X OCCURS 0 TO 8 DEPENDING ON N.")
    send = "EXEC CICS WRITEQ TS QUEUE('Q') FROM(H{part}) END-EXEC"
    # WHEN both are translated
    whole, _ = translate(tmp_path, program.format(statement=send.format(part="")))
    part, _ = translate(tmp_path, program.format(statement=send.format(part="(1:2)")))
    # THEN the size goes with the first one only
    assert 'FROM=<1 LENGTH=<2 EIB=>0", 3, "Q", ws.ref.h, 0 + ws.n * 1' in whole
    assert "LENGTH" not in part.split("WRITEQ")[1].split("\n")[0]


def test_a_pointer_in_the_shared_area_is_refused(tmp_path: Path) -> None:
    """The program that linked to this one sees its COMMAREA without any statement that sends it."""
    # GIVEN a program that keeps an address in its COMMAREA
    program = PROGRAM.format(statement="CONTINUE").replace("DFHCOMMAREA PIC X(8).", "DFHCOMMAREA.\n          05 C POINTER.")
    # WHEN it is translated
    _, refusals = translate(tmp_path, program)
    # THEN it is refused
    assert any("POINTER in a shared area" in r for r in refusals)


def test_null_is_for_pointers_only(tmp_path: Path) -> None:
    """IBM refuses it elsewhere, and the program that has it is not what it seems."""
    # GIVEN a character field with VALUE NULL
    program = PROGRAM.format(statement="CONTINUE").replace("T PIC X(4).", "T PIC X(4) VALUE NULL.")
    # WHEN it is translated
    _, refusals = translate(tmp_path, program)
    # THEN it is refused
    assert any("VALUE NULL" in r for r in refusals)
