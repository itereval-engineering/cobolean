"""Rules of reading that both readings once had wrong: each was found by running the source with GnuCOBOL 3.1.2, and each reading is tried alone."""

from pathlib import Path

import pytest

from cobolean import loading
from cobolean.copying import expand_copy
from cobolean.lexer import tokenize
from cobolean.second_reading.copies import with_copybooks
from cobolean.second_reading.text import reading
from cobolean.source import Unsupported

FORMAT_FREE = "       >>SOURCE FORMAT IS FREE\n"


def first_words(text: str, folder: Path, free: bool) -> list[str]:
    """The words, by the first reading alone."""
    return [t.text for t in expand_copy(tokenize(text, free), [folder], free, text=text)]


def second_words(text: str, folder: Path, free: bool) -> list[str]:
    """The words, by the second reading alone."""
    copied = with_copybooks(text, lambda name, _: ((folder / f"{name.lower()}.cpy").read_text(encoding="utf-8"), free), free, False)
    return [w[0] for w in (reading(text, free, False).found if copied is None else copied)]


BOTH = pytest.mark.parametrize("words", [first_words, second_words])


@BOTH
@pytest.mark.parametrize(
    ("lines", "expected"),
    [
        ("       >>IF K DEFINED\n           A\n       $ELSE\n           B\n       $END\n           C\n", "B C"),
        ("       $IF K NOT DEFINED\n           A\n       >>END-IF\n           C\n", "A C"),
        ("       >>DEFINE K AS 2\n       >>IF K > 1\n           A\n       >>ELSE-IF K = 1\n           B\n       >>END-IF\n", "A"),
        ("       >>IF K DEFINED\n       >>IF L DEFINED\n           A\n       >>END-IF\n       >>ELSE\n           B\n       >>END-IF\n", "B"),
    ],
)
def test_the_lines_that_directives_keep(words, tmp_path: Path, lines: str, expected: str) -> None:
    """$ELSE and $END count like >>ELSE and >>END-IF: without them, the rest of the program was lost."""
    # GIVEN lines among directives, in fixed format, WHEN they are read, THEN the words are those that GnuCOBOL compiles
    assert words(lines, tmp_path, False) == expected.split()


@BOTH
def test_a_star_in_column_1_of_the_free_format_multiplies(words, tmp_path: Path) -> None:
    """Only *> starts a comment there."""
    # GIVEN a product cut before its sign, WHEN it is read, THEN the second line counts
    assert words("COMPUTE A = B\n* C\n*> D\n", tmp_path, True) == ["COMPUTE", "A", "=", "B", "*", "C"]


@BOTH
@pytest.mark.parametrize("cut", [("1.", "5"), ("1", ".5"), ("*", "* 2"), (">", "= 2")])
def test_a_number_or_a_sign_cut_between_two_lines_is_refused(words, tmp_path: Path, cut: tuple[str, str]) -> None:
    """GnuCOBOL joins the two lines: `1.` and `5` are 1.5, and not the end of a sentence."""
    # GIVEN such a line and its continuation, WHEN they are read, THEN they are refused
    with pytest.raises(Unsupported):
        words(f"           COMPUTE A = {cut[0]}\n      -    {cut[1]}\n", tmp_path, False)


@BOTH
@pytest.mark.parametrize(
    ("old", "text"),
    [
        ("1", "ADD 1,2 TO A."),
        ("2", "ADD 1,2 TO A."),
        ("ADD 1", "ADD 1,2 TO A."),
        ("1", "MOVE -1 TO A."),
        ("-", "MOVE -1 TO A."),
        ("1", "DISPLAY A,1."),
        ("A B", "DISPLAY A,B."),
        (",", "DISPLAY A,B."),
        (",A", "DISPLAY B A."),
        (":A", "DISPLAY :AB."),
        ('"A"', 'DISPLAY "A""A".'),
        ("1", "COMPUTE A = 1.5."),
    ],
)
@pytest.mark.parametrize("by", ["COPY", "REPLACE"])
def test_a_part_of_a_word_of_the_compiler_is_not_replaced(words, tmp_path: Path, old: str, text: str, by: str) -> None:
    """For GnuCOBOL -1 and 1,2 are single words, a comma without a space is a word, and "A""A" is two literals."""
    # GIVEN a text to replace that is not a word there
    (tmp_path / "bk.cpy").write_text(f"           {text}\n", encoding="utf-8")
    replacing = f"=={old}== BY ==X==."
    source = f"           COPY bk REPLACING {replacing}\n" if by == "COPY" else f"           REPLACE {replacing}\n           {text}\n"
    # WHEN the source is read
    try:
        found = words(source, tmp_path, False)
    except Unsupported:
        return
    # THEN it is refused, or nothing is replaced
    assert "X" not in found


@BOTH
@pytest.mark.parametrize(
    ("copybook", "replacing"),
    [
        ("           COPY in REPLACING ==C== BY ==B==.\n", "==B== BY ==X=="),  # what a COPY wrote is not replaced again
        ("           REPLACE ==A== BY ==B==.\n           DISPLAY A.\n", "==A== BY ==X=="),  # a REPLACE statement is left as it is
        ('           DISPLAY "A".\n', '==.== BY =="Z"=='),  # "A""Z" is one literal
        ("           COPY in REPLACING ==:C:== BY ==B==.\n", "TRAILING ==B== BY ==X=="),
    ],
)
def test_replacements_that_meet_are_refused(words, tmp_path: Path, copybook: str, replacing: str) -> None:
    # GIVEN a copybook where the replacement meets another one, or a literal
    (tmp_path / "in.cpy").write_text("           DISPLAY C :C:.\n", encoding="utf-8")
    (tmp_path / "bk.cpy").write_text(copybook, encoding="utf-8")
    # WHEN it is copied, THEN it is refused
    with pytest.raises(Unsupported):
        words(f"           COPY bk REPLACING {replacing}.\n", tmp_path, False)


@BOTH
@pytest.mark.parametrize(
    "lines",
    [
        "       >>IF K DEFINED\n           A\n",  # GnuCOBOL refuses it; the end of the program was left out in silence
        "       >>IF K DEFINED\n       >>IF K DEFINED\n       >>ELSE\n       >>IF K DEFINED\n       >>END-IF\n       >>END-IF\n       >>END-IF\n",
    ],
)
def test_directives_that_nothing_closes_or_that_gnucobol_loses_are_refused(words, tmp_path: Path, lines: str) -> None:
    # GIVEN such directives, WHEN the source is read, THEN it is refused
    with pytest.raises(Unsupported):
        words(lines, tmp_path, False)


@pytest.mark.parametrize(
    ("program", "copybook"),
    [
        ("       >>IF 1 = 1\n           A\n       >>END-IF\n", ""),
        ("       >>IF K DEFINED\n           A\n>>ELSE\n           B\n       >>END-IF\n", ""),  # GnuCOBOL sees nothing before column 7
        ("       >>DEFINE K AS 1\n           COPY bk.\n", "       >>IF K DEFINED\n           A\n       >>END-IF\n"),
        ("           COPY bk.\n       >>IF K DEFINED\n           A\n       >>END-IF\n", "       >>DEFINE K AS 1\n"),
        (FORMAT_FREE + "           COPY bk.\n", "           A\n"),
    ],
)
def test_directives_whose_effect_is_not_known_are_refused(tmp_path: Path, program: str, copybook: str) -> None:
    """GnuCOBOL keeps the names of >>DEFINE and the format from one file to the next."""
    # GIVEN a program and its copybook, WHEN they are read, THEN they are refused
    (tmp_path / "bk.cpy").write_text(copybook, encoding="utf-8")
    with pytest.raises(Unsupported):
        first_words(program, tmp_path, False)


@pytest.mark.parametrize("cut", ['EVALUATE A WHEN 12 EVALUATE A WHEN 1 END-EVALUATE WHEN OTHER DISPLAY "2" END-EVALUATE'])
def test_an_inner_evaluate_that_ends_with_an_empty_when_is_refused(tmp_path: Path, cut: str) -> None:
    """GnuCOBOL 3.1.2 then runs the WHEN OTHER of the outer one, although its first WHEN holds."""
    # GIVEN such a program, and the same one with CONTINUE
    head = "IDENTIFICATION DIVISION.\nPROGRAM-ID. T.\nDATA DIVISION.\nWORKING-STORAGE SECTION.\n01 A PIC 99 VALUE 12.\nPROCEDURE DIVISION.\n"
    source = tmp_path / "t.cob"
    found = []
    # WHEN they are read
    for text in (cut, cut.replace("WHEN 1 END", "WHEN 1 CONTINUE END")):
        source.write_text(f"{head}    {text}.\n    STOP RUN.\n", encoding="utf-8")
        found.append([str(x) for x in loading.load(source, loading.ReadOptions(free=True))[1]])
    # THEN only the first is refused
    assert "empty WHEN" in found[0][0]
    assert found[1] == []


@BOTH
def test_nothing_before_column_7_starts_a_comment(words, tmp_path: Path) -> None:
    """GnuCOBOL leaves out columns 1 to 6 of the fixed format, *> included."""
    # GIVEN *> in column 4, WHEN the line is read, THEN what follows column 7 counts
    assert words("   *>      A\n      *>   B\n       *>  C\n           D\n", tmp_path, False) == ["A", "D"]


@BOTH
@pytest.mark.parametrize("new", [" B", "B ", " "])
def test_a_mark_replaced_by_a_text_with_a_space_is_refused(words, tmp_path: Path, new: str) -> None:
    """A:T: becomes the two words A and B, not AB."""
    # GIVEN a mark whose new text starts or ends with a space, WHEN the source is read, THEN it is refused
    with pytest.raises(Unsupported):
        words(f"REPLACE ==:T:== BY =={new}==.\nDISPLAY A:T:.\n", tmp_path, True)


def test_a_literal_that_starts_a_continuation_line_is_read(tmp_path: Path) -> None:
    """The N at the end of LON is not the N of N"..."."""
    # GIVEN a literal on a continuation line, after a word, WHEN it is read, THEN both are found
    assert first_words('           DISPLAY LON\n      -    " ALT".\n', tmp_path, False) == ["DISPLAY", "LON", " ALT", "."]


def test_a_directive_in_a_literal_does_not_change_the_format(tmp_path: Path) -> None:
    # GIVEN a program with a COPY and a literal that holds the text of a directive
    (tmp_path / "bk.cpy").write_text("           A\n", encoding="utf-8")
    # WHEN it is read, THEN the copybook is there
    assert "A" in first_words('           COPY bk.\n           DISPLAY ">>SOURCE FORMAT IS FREE".\n', tmp_path, False)


@BOTH
@pytest.mark.parametrize("quote", ["'", '"'])
@pytest.mark.parametrize("between", ["", "\n", "      * A\n"])
def test_a_literal_closed_in_column_72_before_a_quote_on_the_next_line_is_refused(words, tmp_path: Path, quote: str, between: str) -> None:
    """GnuCOBOL reads the two quotes as one inside the literal, which goes on; one column before, the literal is closed."""
    # GIVEN a literal closed in column 71 or 72, and a continuation line that starts with the same quote
    literal, after = f"{quote}A{quote}", f"{between}      -    {quote}{quote} *>B{quote}.\n"
    # WHEN it is read, THEN only column 72 is refused
    assert words("           DISPLAY".ljust(68) + literal + "\n" + after, tmp_path, False) == ["DISPLAY", "A", " "]
    with pytest.raises(Unsupported):
        words("           DISPLAY".ljust(69) + literal + "\n" + after, tmp_path, False)


@pytest.mark.parametrize("before", ["", "\n      *> A\n"])
def test_a_format_set_before_everything_is_that_of_the_copybooks(tmp_path: Path, before: str) -> None:
    """GnuCOBOL reads the copybooks in the format of the line that copies them, whatever its options say."""
    # GIVEN a source that begins with a directive, and a copybook that only the free format reads whole
    (tmp_path / "bk.cpy").write_text('DISPLAY "A"'.rjust(80) + ".\n", encoding="utf-8")
    source = tmp_path / "t.cob"
    source.write_text(f"{before}{FORMAT_FREE}IDENTIFICATION DIVISION.\nPROGRAM-ID. T.\nPROCEDURE DIVISION.\nCOPY bk.\n", encoding="utf-8")
    # WHEN it is read as if its format were fixed
    found = [t.text for t in loading.tokens(source, loading.ReadOptions(free=False))]
    # THEN the copybook is there
    assert found[-3:] == ["DISPLAY", "A", "."]


def test_the_numbers_of_the_lines_do_not_hide_a_directive(tmp_path: Path) -> None:
    """The columns 1 to 6 of the fixed format hold anything, *> too: many sources begin with *>GCOB >>SOURCE FORMAT IS FIXED."""
    # GIVEN such a line, WHEN it is read, THEN it is a directive for both readings
    for words in (first_words, second_words):
        assert words("*>GCOB >>SOURCE FORMAT IS FIXED\n           A\n", tmp_path, False) == ["A"]
