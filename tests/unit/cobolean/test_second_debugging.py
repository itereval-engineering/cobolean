"""The lines with a D in column 7: the second reading compiles those that GnuCOBOL 3.1.2 compiles, in the fixed format."""

from pathlib import Path

import pytest

from cobolean.loading import with_copies
from cobolean.second_reading.text import reading
from cobolean.source import Unsupported

HEAD = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. {name}.
"""
COMPUTER = """       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. PC{clause}.
"""
BODY = """       PROCEDURE DIVISION.
           DISPLAY "A".
      D    DISPLAY "D".
"""
ASKED = COMPUTER.format(clause=" WITH DEBUGGING MODE")
FIRST, SECOND = HEAD.format(name="P"), HEAD.format(name="Q")
#: rule -> (source, whether each of its lines `DISPLAY "D"` is compiled); each source was run with GnuCOBOL
RULES = {
    "the clause": (FIRST + ASKED + BODY, [True]),
    "no clause": (FIRST + COMPUTER.format(clause="") + BODY, [False]),
    "without WITH": (FIRST + COMPUTER.format(clause=" DEBUGGING MODE") + BODY, [True]),
    "a literal": (FIRST + '       DATA DIVISION.\n       WORKING-STORAGE SECTION.\n       01 X PIC X(20) VALUE "DEBUGGING MODE".\n' + BODY, [False]),
    "a comment": (FIRST + "      * SOURCE-COMPUTER. PC WITH DEBUGGING MODE.\n" + BODY, [False]),
    "a comment at the end of a line": (FIRST + COMPUTER.format(clause=" *> WITH DEBUGGING MODE\n           ") + BODY, [False]),
    "REMARKS": (FIRST + "       REMARKS. SOURCE-COMPUTER. PC WITH DEBUGGING MODE.\n" + BODY, [False]),
    "several lines": (FIRST + COMPUTER.format(clause="\n           WITH DEBUGGING\n      * A COMMENT\n           MODE") + BODY, [True]),
    "a word cut in two": (FIRST + COMPUTER.format(clause=" WITH DEBUGGING MO\n      -    DE") + BODY, [True]),
    "a debugging line that holds the clause": (FIRST + COMPUTER.format(clause="\n      D    WITH DEBUGGING MODE\n           ") + BODY, [False]),
    "the programs after": (FIRST + ASKED + BODY + "       END PROGRAM P.\n" + SECOND + BODY, [True, True]),
    "the programs before": (FIRST + BODY + "       END PROGRAM P.\n" + SECOND + ASKED + BODY, [False, True]),
    "a contained program": (FIRST + ASKED + BODY + SECOND + BODY + "       END PROGRAM Q.\n       END PROGRAM P.\n", [True, True]),
}


@pytest.mark.parametrize("rule", RULES)
def test_a_debugging_line_is_compiled_when_gnucobol_does(rule: str) -> None:
    # GIVEN a source with lines DISPLAY "D" that only DEBUGGING MODE compiles, after a line DISPLAY "A"
    source, expected = RULES[rule]
    # WHEN the second reading reads it
    shown = "".join(text for text, kind, _, _ in reading(source, False, False).found if kind == "str" and text in ("A", "D"))
    # THEN it finds those lines, or takes them for comments
    assert [x == "D" for x in shown.replace("AD", "D")] == expected


@pytest.mark.parametrize(
    ("clause", "copybook"),
    [
        (" COPY BK", "           WITH DEBUGGING MODE\n"),
        (" WITH DEBUGGING MODE", '           DISPLAY "B".\n      D    DISPLAY "D".\n'),
    ],
)
def test_debugging_mode_through_a_copybook_is_refused(tmp_path: Path, clause: str, copybook: str) -> None:
    """GnuCOBOL follows it in both directions, and each file is read alone here."""
    # GIVEN a clause in a copybook, or a debugging line in one
    (tmp_path / "BK.cpy").write_text(copybook)
    source = FIRST + COMPUTER.format(clause=clause) + BODY + "           COPY BK.\n"
    # WHEN the program is read, THEN it is refused
    with pytest.raises(Unsupported):
        with_copies(source, [tmp_path], False, False, False)


def test_a_debugging_line_of_a_copybook_is_a_comment_without_the_clause(tmp_path: Path) -> None:
    # GIVEN a copybook with a debugging line, and no DEBUGGING MODE
    (tmp_path / "BK.cpy").write_text('           DISPLAY "B".\n      D    DISPLAY "D".\n')
    # WHEN the program is read
    found = with_copies(FIRST + BODY + "           COPY BK.\n", [tmp_path], False, False, False)
    # THEN neither line is there
    assert [t.text for t in found if t.kind == "str"] == ["A", "B"]
