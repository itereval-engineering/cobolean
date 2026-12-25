"""COPY REPLACING of a part of a word changes the length of the line, and column 73 ends the COBOL."""

from pathlib import Path

import pytest

from cobolean.copying import expand_copy
from cobolean.lexer import tokenize
from cobolean.replacing import replace_parts
from cobolean.source import Tok, Unsupported


def replaced(line: str, new: str) -> str:
    """Replace :T: in one line of fixed format."""
    return replace_parts(line, [([":", "T", ":"], [Tok(new, 1, "word")])], [], False, 1)


def test_the_identification_columns_do_not_enter_the_text() -> None:
    """Columns 73 to 80 would move left with a shorter name, and be read as COBOL."""
    # GIVEN a line whose last columns hold the name of the member
    line = "           MOVE :T:-A TO B.".ljust(72) + "MEMBER01"
    # WHEN the mark is replaced by a shorter word
    # THEN the name of the member is gone
    assert replaced(line, "X") == "           MOVE X-A TO B."


def test_a_line_that_becomes_too_long_goes_on_with_the_next() -> None:
    """What passes column 72 would be dropped without a word."""
    # GIVEN a line that is almost full
    line = "           MOVE :T:-FIRST-FIELD TO :T:-SECOND-FIELD OF THE-GROUP.".ljust(72)
    # WHEN the mark is replaced by a longer word
    text = replaced(line, "CUSTOMER-MASTER")
    # THEN nothing is lost
    assert all(len(x) <= 72 for x in text.split("\n"))
    assert [t.text for t in tokenize(text, False)] == ["MOVE", "CUSTOMER-MASTER-FIRST-FIELD", "TO", "CUSTOMER-MASTER-SECOND-FIELD", "OF", "THE-GROUP", "."]


def test_literals_and_comments_are_kept() -> None:
    """Only the words of the program are replaced."""
    # GIVEN a mark in a literal, and in a comment
    # WHEN the text is replaced
    # THEN they are as they were
    assert replaced("           MOVE ':T:' TO :T:-A. *> :T: isn't", "X") == "           MOVE ':T:' TO X-A."
    assert replaced("      * :T: IS A MARK", "X") == "      * :T: IS A MARK"


def test_an_open_literal_is_refused() -> None:
    """It runs to column 72, so its length would change."""
    # GIVEN a literal that goes on with the next line
    # WHEN a word before it is replaced
    # THEN the line is refused
    with pytest.raises(Unsupported, match="literal of several lines"):
        replaced("           MOVE :T:-A TO B DISPLAY 'ABC", "X")


def test_a_mark_between_angle_brackets_is_read() -> None:
    """`>==` would be taken for `>=` and `=`."""
    # GIVEN the end of ==<<TAG>>==
    # WHEN it is cut into words
    # THEN the delimiter is whole
    assert [t.text for t in tokenize("==<<TAG>>== BY", True)] == ["==", "<", "<", "TAG", ">", ">", "==", "BY"]


def test_the_new_text_is_not_replaced_again() -> None:
    """Each word of the copybook is replaced once, by the first pair that matches."""
    # GIVEN two marks, the first replaced by the name of the second
    parts = [([":", "T", ":"], [Tok("U", 1, "word")]), ([":", "U", ":"], [Tok("V", 1, "word")])]
    # WHEN a line has both
    # THEN each has its own text
    assert replace_parts("MOVE :T:-A TO :U:-A.", parts, [], True, 1) == "MOVE U-A TO V-A."


@pytest.mark.parametrize(("new", "words"), [("P", ["P-X"]), ("X:T:", []), ("P-X OF Q", ["P-X"])])
def test_a_new_text_that_would_be_replaced_again_is_refused(new: str, words: list[str]) -> None:
    """COPY C REPLACING ==:T:== BY ==P== ==P-X== BY ==Q-X==: the word P-X that comes from :T:-X must stay."""
    # GIVEN a new text that forms another replaced word
    parts = [([":", "T", ":"], [Tok(new, 1, "word")])]
    # WHEN the copybook is read
    # THEN it is refused
    with pytest.raises(Unsupported, match="replaced again"):
        replace_parts("DISPLAY :T:-X :T: -X.", [(parts[0][0], parts[0][1])], words, True, 1)


@pytest.mark.parametrize(
    ("text", "statement"),
    [
        ("DISPLAY WK-:A:.", "==:A:== BY ==WK== ==WK-:A:== BY ==VAL=="),
        ("DISPLAY :A::B:.", "==:B:== BY ==WK=="),
        ("DISPLAY :A:-:B:.", "==:B:== BY ==WK== ==WK== BY ==A=="),
        ("DISPLAY WK-(T).", "==WK-:A:== BY ==VAL== ==(T)== BY ==X=="),
    ],
)
def test_what_the_compilers_do_not_read_alike_is_refused(tmp_path: Path, text: str, statement: str) -> None:
    """GnuCOBOL matches whole words from left to right; the marks are replaced here in the text, which differs in these cases."""
    # GIVEN a copybook with marks that meet another replaced word
    (tmp_path / "C.cpy").write_text(text, encoding="utf-8")
    # WHEN it is copied
    # THEN the COPY is refused
    with pytest.raises(Unsupported, match="COPY REPLACING"):
        expand_copy(tokenize(f'COPY "C.cpy" REPLACING {statement}.', True), [tmp_path], True)
