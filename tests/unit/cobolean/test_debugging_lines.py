"""The lines with a D in column 7 are compiled only after WITH DEBUGGING MODE in SOURCE-COMPUTER, as GnuCOBOL 3.1.2 does."""

import pytest

from cobolean.lines import logical_lines

HEAD = "       ENVIRONMENT DIVISION.\n       CONFIGURATION SECTION.\n"
DEBUG_LINE = '      D    DISPLAY "debug".\n'


def compiled(source: str) -> int:
    """How many debugging lines are compiled."""
    return sum('"debug"' in text for _, text, _ in logical_lines(source, False)[0])


@pytest.mark.parametrize(
    "computer",
    [
        "       SOURCE-COMPUTER. PC WITH DEBUGGING MODE.\n",
        "       SOURCE-COMPUTER. PC DEBUGGING MODE.\n",
        "       SOURCE-COMPUTER.\n           PC WITH\n           DEBUGGING\n           MODE.\n",
        "       SOURCE-COMPUTER. PC WITH DEBUGGING\n      * a comment.\n           MODE.\n",
        "       SOURCE-COMPUTER. PC WITH DEBUG\n      -    GING MODE.\n",
    ],
)
def test_the_clause_asks_for_the_lines_that_follow(computer: str) -> None:
    # GIVEN a program with the clause, and a debugging line before and after it
    source = HEAD + DEBUG_LINE + computer + DEBUG_LINE
    # WHEN its lines are read
    # THEN only the second one is compiled
    assert compiled(source) == 1


@pytest.mark.parametrize(
    "text",
    [
        '           DISPLAY "WITH DEBUGGING MODE".\n',
        '           DISPLAY "SOURCE-COMPUTER. PC WITH DEBUGGING MODE".\n',
        "      * SOURCE-COMPUTER. PC WITH DEBUGGING MODE.\n",
        "       REMARKS. WITH DEBUGGING MODE.\n       ENVIRONMENT DIVISION.\n",
        "       SOURCE-COMPUTER. PC. *> WITH DEBUGGING MODE\n",
        "      D    SOURCE-COMPUTER. PC WITH DEBUGGING MODE.\n",
        "       SOURCE-COMPUTER. PC.\n       SPECIAL-NAMES. DEBUGGING MODE.\n",
    ],
)
def test_the_same_words_elsewhere_ask_for_nothing(text: str) -> None:
    # GIVEN the words of the clause in a literal, a comment or another paragraph
    # WHEN the lines are read
    # THEN the debugging line is still a comment
    assert compiled(text + DEBUG_LINE) == 0
