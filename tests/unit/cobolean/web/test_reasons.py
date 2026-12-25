"""A refusal must say what is wrong, where, and what to try."""

import pytest

from cobolean.web.linemap import FILE_STEP
from cobolean.web.reasons import explain


def refusal(tag: str, line: int, detail: str = "") -> dict[str, object]:
    """What the translator reports."""
    return {"tag": tag, "line": line, "detail": detail}


def test_same_cause_is_said_once_with_all_its_lines() -> None:
    """A long list of equal messages hides the other causes."""
    # GIVEN the same construct on two lines, one of them in a called program
    refusals = [refusal("COMP-1/COMP-2", 5), refusal("COMP-1/COMP-2", 5), refusal("COMP-1/COMP-2", FILE_STEP + 9)]
    # WHEN they are explained
    causes = explain(refusals)["causes"]
    # THEN there is one cause, with each place once
    assert [c["places"] for c in causes] == [[{"file": 0, "line": 5}, {"file": 1, "line": 9}]]


def test_consequences_are_set_aside() -> None:
    """An unknown name often only follows from the field that was refused above."""
    # GIVEN a refused field and the statement that uses it, WHEN they are explained
    said = explain([refusal("COMP-1/COMP-2", 5), refusal("unknown name", 7, "PRICE")])
    # THEN only the first is a cause
    assert len(said["causes"]) == 1
    assert (said["others"], said["other_lines"]) == (1, [7])


@pytest.mark.parametrize(("tag", "setting"), [("EXEC without --ibm", {"dialect": "ibm-compat"}), ("PIC over 18 digits in IBM", {"dialect": "ibm-extend"})])
def test_a_setting_that_helps_is_offered(tag: str, setting: dict[str, str]) -> None:
    """The options of the command line mean nothing on the page: a button does it."""
    # GIVEN a refusal that a setting can lift, WHEN it is explained
    cause = explain([refusal(tag, 3)])["causes"][0]
    # THEN the page can offer it, and does not speak of the command line
    assert setting in [a["set"] for a in cause["actions"]]
    assert "--" not in cause["title"] + cause["advice"]


def test_missing_copybooks_count_as_one_cause_in_a_survey() -> None:
    """Otherwise a folder without its copybooks shows hundreds of causes."""
    # GIVEN two copybooks that are missing, WHEN they are explained
    causes = explain([refusal("COPY not found", 1, "A"), refusal("COPY not found", 2, "B")])["causes"]
    # THEN both are named, in one family
    assert len({c["title"] for c in causes}) == 2
    assert {c["family"] for c in causes} == {"Copybooks are missing"}
