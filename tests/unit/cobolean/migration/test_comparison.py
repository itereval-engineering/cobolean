"""Every byte counts, and a difference says where to look."""

import pytest

from cobolean.migration.comparison import Outcome, differences, told

FILES = {"OUT": {"recfm": "F", "lrecl": [10], "print": False, "fields": [["NAME", 0, 4], ["AMOUNT", 4, 6]]}}


def test_the_place_of_a_difference_is_named() -> None:
    """Record, column, field, both values, and how many records differ."""
    # GIVEN two files of three records
    cobol, new = b"ANNA000100BOB 000200EVE 000300", b"ANNA000100BOB 000201EVE 000301"
    # WHEN they are compared
    found = differences(Outcome("code 0", files={"OUT": cobol}), Outcome("code 0", files={"OUT": new}), FILES)
    # THEN the first one is described
    assert [told(f) for f in found] == ["OUT: record 2, column 10, field AMOUNT (2 of 3 records differ): 000200 in COBOL, 000201 in the translation"]


@pytest.mark.parametrize(
    ("new", "expected"),
    [
        (Outcome("code 4", b"OK", files={"OUT": b"x"}), "ending: code 0 in COBOL, code 4 in the translation"),
        (Outcome("abend", b"OK", files={"OUT": b"x"}), "ending: code 0 in COBOL, abend in the translation"),
        (Outcome("stopped", b"OK", files={"OUT": b"x"}), "the translation gave no answer, COBOL ended with code 0"),
        (Outcome("code 0", b"KO", files={"OUT": b"x"}), "screen: byte 1"),
        (Outcome("code 0", b"OK", files={"OUT": None}), "OUT: not written by the translation"),
        (Outcome("code 0", b"OK", files={"OUT": b""}), "OUT: record 1, column 1, field NAME (1 bytes against 0)"),
        (Outcome("code 0", b"OK", files={"OUT": b"x"}, others=["T"]), "T: written by the translation, and no DD statement names it"),
    ],
)
def test_nothing_is_left_out(new: Outcome, expected: str) -> None:
    """The return code, the screen, the files, and those that nobody expected."""
    # GIVEN the results of the COBOL WHEN the translation gives something else THEN it is said
    assert [f["where"] for f in differences(Outcome("code 0", b"OK", files={"OUT": b"x"}), new, FILES)] == [expected]


def test_only_the_columns_named_are_ignored() -> None:
    """The time of each record cannot be the same on two computers; the rest must be."""
    # GIVEN records whose columns 1 to 4 hold a time
    cobol, new = Outcome("code 0", files={"OUT": b"0900000100"}), Outcome("code 0", files={"OUT": b"0905000100"})
    # WHEN these columns are ignored THEN they are not seen, and the others are
    assert differences(cobol, new, FILES, {"OUT": [(1, 4)]}) == []
    assert differences(cobol, new, FILES, {"OUT": [(5, 6)]}) != []
