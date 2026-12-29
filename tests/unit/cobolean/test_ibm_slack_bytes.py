"""SYNCHRONIZED for IBM: a record is read when each field is already on its boundary, and refused when bytes would have to be added."""

from pathlib import Path

import pytest

from cobolean.loading import ReadOptions, load
from cobolean.parser.model import Item

PROGRAM = """\
       IDENTIFICATION DIVISION.
       PROGRAM-ID. X.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
{data}
       PROCEDURE DIVISION.
           DISPLAY LENGTH OF G.
           STOP RUN.
"""


def read(folder: Path, data: str) -> tuple[dict[str, Item], list[str]]:
    """Both readings must agree on the layout, or `load` refuses the program."""
    source = folder / "X.cbl"
    source.write_text(PROGRAM.format(data=data.replace(". 05", ".\n       05")), encoding="utf-8")
    program, issues = load(source, ReadOptions(copybooks=[], ibm="EXTEND", quote="double"))
    return {x.cob: x for x in program.all} if program else {}, [str(x) for x in issues]


def places(it: Item, at: int = 0) -> dict[str, int]:
    """The offset of each field of the program, in the first occurrence of its table."""
    found, start = {}, {}
    for x in it.children:
        start[x.name] = start[x.redefines] if x.redefines else at
        found |= ({} if x.cob == "FILLER" else {x.cob: start[x.name]}) | places(x, start[x.name])
        at = max(at, start[x.name] + x.size * max(1, x.occurs))
    return found


@pytest.mark.parametrize(
    ("data", "size", "expected"),
    [
        ("       01 G. 05 A PIC XX. 05 T OCCURS 3. 10 B PIC S9(4) COMP SYNC. 10 C PIC XX.", 14, {"A": 0, "T": 2, "B": 2, "C": 4}),
        # the clause of the record holds for all its fields, and does nothing to the decimal ones
        ("       01 G SYNC. 05 A PIC X(4). 05 B PIC S9(9) COMP. 05 D PIC S9(5) COMP-3.", 11, {"A": 0, "B": 4, "D": 8}),
        ("       01 G. 05 A PIC X(4). 05 P POINTER SYNC.", 8, {"A": 0, "P": 4}),
    ],
)
def test_a_field_already_on_its_boundary_needs_no_byte(tmp_path: Path, data: str, size: int, expected: dict[str, int]) -> None:
    """The clause then changes nothing, whichever bytes IBM adds in the other cases."""
    # GIVEN a record with SYNCHRONIZED fields
    # WHEN it is read for IBM
    items, refusals = read(tmp_path, data)
    # THEN the fields follow each other
    assert refusals == []
    assert items["G"].size == size
    assert places(items["G"]) == expected


@pytest.mark.parametrize(
    "data",
    [
        "       01 G. 05 A PIC X. 05 B PIC S9(9) COMP SYNC.",
        "       01 G SYNC. 05 A PIC X. 05 B PIC S9(9) COMP.",
        "       01 G. 05 A PIC X. 05 P POINTER SYNC.",
        "       01 G. 05 A PIC X(4). 05 B PIC S9(18) COMP SYNC.",
        "       01 G. 05 A PIC X. 05 B PIC X(4). 05 C REDEFINES B PIC S9(9) COMP SYNC.",
        # the first occurrence is on the boundary, and the second one is not
        "       01 G. 05 T OCCURS 3. 10 B PIC S9(4) COMP SYNC. 10 C PIC X.",
    ],
)
def test_a_record_that_needs_slack_bytes_is_refused(tmp_path: Path, data: str) -> None:
    """How many bytes, and in which group they count, is not established: a wrong place gives other numbers without an error."""
    # GIVEN a field that is not on its boundary, WHEN the record is read, THEN it is refused
    assert any("SYNCHRONIZED" in x for x in read(tmp_path, data)[1])
