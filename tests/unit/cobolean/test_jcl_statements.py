"""The form of the statements: columns, continuations, comments, and data between them."""

import pytest

from cobolean.jcl.model import Refused
from cobolean.jcl.statements import parameters, split


def test_a_statement_goes_on_after_a_comma() -> None:
    """What follows the operand is a comment, and columns 73 to 80 are numbers."""
    text = "//A        EXEC PGM=X,   the program".ljust(72) + "00010000\n//* in the middle\n//             COND=(0,NE)  why\n"
    [step] = split(text)
    assert (step.name, step.op, step.line) == ("A", "EXEC", 1)
    assert parameters(step)[1] == {"PGM": "X", "COND": "(0,NE)"}


def test_a_text_between_apostrophes_goes_on_in_column_16() -> None:
    """It is cut at column 71, wherever this falls."""
    first = "//A EXEC PGM=X,PARM='"
    text = first + "1" * (71 - len(first)) + "\n//             22'\n"
    assert parameters(split(text)[0])[1]["PARM"] == "'" + "1" * (71 - len(first)) + "22'"


def test_data_ends_at_the_next_statement_or_at_its_delimiter() -> None:
    """DD DATA and DLM let the data hold statements."""
    text = "//A DD *\n ONE\n//B DD DATA,DLM=ZZ\n//NOT A STATEMENT\n/*\nZZ\n//C DD *\nTWO\n/*\n//\n//D DD DUMMY\n"
    found = {s.name: [x.rstrip() for x in s.data] for s in split(text)}
    assert found["A"] == [" ONE"]
    assert found["B"] == ["//NOT A STATEMENT", "/*"]
    assert found["C"] == ["TWO"]


@pytest.mark.parametrize("text", ["//A EXEC PGM=X,\n", "//A EXEC PGM=X,PARM='NEVER CLOSED\n", "//A EXEC PGM=X,COND=((0,NE)\n", "WHAT IS THIS\n"])
def test_a_broken_statement_is_refused(text: str) -> None:
    """Its rest would be read as something else."""
    with pytest.raises(Refused):
        for s in split(text):
            parameters(s)
