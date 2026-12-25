"""The format of a source that does not say it."""

import pytest

from cobolean.source_format import free_format

LONG = '           ASSIGN TO "/workspace/subsystems/08-account/data/history/account.idx"\n'


@pytest.mark.parametrize(
    ("line", "free"),
    [
        (LONG, True),
        (LONG + "      * a comment of the fixed format\n", False),
        ('           DISPLAY "short".' + " " * 60 + "SEQUENCE\n", False),
    ],
)
def test_literal_that_passes_column_72_means_free_format(line: str, free: bool) -> None:
    """In fixed format the literal would never end, and the compiler would refuse the program."""
    # GIVEN a source whose divisions start in area A
    source = "       IDENTIFICATION DIVISION.\n       PROGRAM-ID. T.\n" + line
    # WHEN its format is guessed, THEN only a cut literal makes it free
    assert free_format(source) is free
