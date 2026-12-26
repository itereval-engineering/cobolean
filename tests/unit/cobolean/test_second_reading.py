"""One word that the first reading would take for another must not go unseen: the second reading has the right one."""

from collections.abc import Generator
from contextlib import contextmanager

import pytest

from cobolean import loading
from cobolean.lexer import tokenize
from cobolean.loading import words
from cobolean.parser import data_entries, parse, units
from cobolean.second_reading.check import confirm
from cobolean.source import Tok, Unsupported

SOURCE = """identification division.
program-id. a.
environment division.
input-output section.
file-control.
    select optional e assign to "e.dat" organization line sequential file status is st.
    select k assign to "k.dat" organization indexed access mode dynamic record key kk alternate record key ka.
    select w assign to "w.dat".
data division.
file section.
fd e.
01 re pic x(4).
fd k.
01 rk.
   05 kk pic x(4).
   05 ka pic x(3).
sd w.
01 rw.
   05 wa pic 9(2).
   05 wb pic x(2).
working-storage section.
01 st pic xx.
01 n pic 9(4) value 12.
01 m pic s9(4) sign trailing separate value 7.
01 z pic zz9.99.
01 c pic s9(5)v99 comp-3.
01 g.
   05 a pic x(4) value "abcd".
   05 b redefines a pic 9(4).
   05 d redefines b pic xx.
01 t.
   05 r occurs 5 indexed by i j.
      10 v pic 9(3).
      10 q pic x occurs 2.
01 f pic x value "y".
   88 yes value "y" "Y".
   88 no value "n".
procedure division.
first-part section.
start-it.
    if n > 10 and < 20 or m = 3 display "in" else display "out" end-if
    compute c rounded = (n + 2) * m - 5 / 2
    move v (n + m * 2) to z
    add n to m giving n
    perform walk varying i from 1 by 2 until i > 5 after j from 1 by 1 until j = 3
    perform with test after until n = 0 subtract 1 from n end-perform
    evaluate true when yes move 1 to n when n < 5 move 2 to n when other move 3 to n end-evaluate
    search r varying i at end display "none" when v (i) = 7 display "found" end-search
    go to walk start-it depending on n
    set no to true.
walk.
    read e at end move "x" to f not at end rewrite rk invalid key display "bad" end-rewrite end-read
    read k key is ka invalid key continue end-read
    read k into g key is kk invalid key continue end-read
    start k key >= kk invalid key continue end-start
    inspect a tallying n for leading "a" before initial "c"
    string a delimited by space b delimited by size into z with pointer n
    unstring a delimited by all "," into f st tallying in n
    initialize t replacing numeric data by 4
    display function trim (a leading) upon syserr
    accept n from time
    sort w on ascending key wa descending key wb using e giving e.
last-part section.
other.
    if n = 4 exit section end-if
    open input e output k close e with lock
    move n (2:1) to f
    stop run.
"""


@contextmanager
def first_reading_kept() -> Generator[list]:
    """What the first reading gives to the second one."""
    kept: list = []

    def keep(tokens: list[Tok], parser: units.Parser) -> Unsupported | None:
        kept.append((tokens, parser))
        return confirm(tokens, parser)

    with pytest.MonkeyPatch.context() as m:
        m.setattr(units, "confirm", keep)
        yield kept


@pytest.fixture(scope="module")
def reading() -> tuple[list[Tok], units.Parser]:
    """A program that both readings understand the same."""
    with first_reading_kept() as kept:
        program = parse(tokenize(SOURCE, True))
    assert [str(x) for x in program.issues] == []
    return kept[0]


def places(tokens: list[Tok], around: str) -> int:
    """The rank of the word between [ and ] in these words."""
    texts = around.replace("[", " ").replace("]", " ").split()
    rank = next(k for k, x in enumerate(around.split()) if x.startswith("["))
    found = [k for k in range(len(tokens)) if [t.text.lower() for t in tokens[k : k + len(texts)]] == texts]
    assert len(found) == 1, (around, found)
    return found[0] + rank


@pytest.mark.parametrize(
    ("around", "other"),
    [
        # files
        ("organization [line] sequential", "IS"),
        ("organization [indexed] access", "RELATIVE"),
        ("access mode [dynamic]", "RANDOM"),
        ("record key [kk]", "KA"),
        ("status is [st]", "F"),
        ("to [e.dat]", "x.dat"),
        # data
        ("n pic [9(4)] value", "9(5)"),
        ("m pic [s9(4)] sign", "9(4)"),
        ("sign [trailing] separate", "LEADING"),
        ("z pic [zz9.99]", "ZZZ.99"),
        ("s9(5)v99 [comp-3]", "COMP"),
        ("value [12]", "13"),
        ("d redefines [b]", "F"),
        ("occurs [5] indexed", "6"),
        ("indexed by [i] j", "K"),
        ("10 [q] pic", "QQ"),
        # conditions
        ("n [>] 10", ">="),
        ("and [<] 20", ">"),
        ("20 [or] m", "AND"),
        ("m = [3]", "4"),
        ("when [yes] move", "NO"),
        # arithmetic and MOVE
        ("n [+] 2", "-"),
        (") [*] m", "/"),
        ("+ m [*] 2", "+"),
        ("c [rounded] =", "N"),
        ("add n to m [giving] n", "TO"),
        ("n ( [2] : 1 )", "1"),
        # where the program goes
        ("perform [walk] varying", "OTHER"),
        ("i from [1] by 2", "2"),
        ("by [2] until", "3"),
        ("[after] until n", "BEFORE"),
        ("go to walk [start-it]", "OTHER"),
        ("depending on [n]", "M"),
        ("exit [section]", "PERFORM"),
        ("search [r] varying", "T"),
        # nesting
        ("[end-read] read k key is ka", "CONTINUE"),
        ("[else] display out", "CONTINUE"),
        ("[end-evaluate] search", "CONTINUE"),
        # the library
        ("read k key is [ka]", "KK"),
        ("read k into g key is [kk]", "N"),
        ("key >= [kk] invalid", "RK"),
        ("key [>=] kk", ">"),
        ("for [leading] a", "ALL"),
        ("[before] initial", "AFTER"),
        ("delimited by [size]", "SPACE"),
        ("by [all] ,", "SPACE"),
        ("tallying in [n]", "M"),
        ("numeric data by [4]", "5"),
        ("a [leading] ) upon", "TRAILING"),
        ("upon [syserr]", "SYSOUT"),
        ("from [time]", "DATE"),
        ("on [ascending] key", "DESCENDING"),
        ("descending key [wb]", "WA"),
        ("[input] e output k", "I-O"),
        ("with [lock]", "REEL"),
    ],
)
def test_a_word_read_for_another_is_seen(reading: tuple[list[Tok], units.Parser], around: str, other: str) -> None:
    """The proof would hold for the wrong program."""
    # GIVEN a program where both readings agree
    tokens, parser = reading
    assert confirm(tokens, parser) is None
    # WHEN one word of the source is not the one that the first reading took
    word = tokens[places(tokens, around)]
    right = word.text
    object.__setattr__(word, "text", other)
    refusal = confirm(tokens, parser)
    object.__setattr__(word, "text", right)
    # THEN the program is refused
    assert refusal is not None
    assert refusal.tag in ("two readings differ", "second reading")


HEAD = """identification division.
program-id. a.
environment division.
input-output section.
file-control.
    select e assign to "e.dat" organization line sequential.
    select s assign to "s.dat" organization line sequential.
data division.
file section.
fd e.
01 re pic x(4).
fd s.
01 rs pic x(4).
working-storage section.
01 i pic 9(3) value 1.
01 l pic 9(3) value 2.
01 t.
   03 v pic s9(4) occurs 900 indexed by ix comp-5.
procedure division.
"""
AT_END = """    read e at end write rs
      not at end display "read"
    end-read."""


def subscript_from_left_to_right(self: units.Parser) -> tuple:
    """As it once was: I + L * 100 read as (I + L) * 100."""
    e = self.operand()
    while self.at("+", "-", "*"):
        op = self.next().text
        e = ({"+": "add", "-": "sub", "*": "mul"}[op], e, self.operand())
    return e


def phrases_of_any_statement(self: units.Parser, end: str, _words: tuple = ()) -> tuple:
    """As it once was: a statement took the phrases that cannot be its own."""
    return self.overflow_of_any(end, ("END", "INVALID", "EOP", "END-OF-PAGE"))


def refusal(body: str) -> list[str]:
    return [x.tag for x in parse(tokenize(HEAD + body, True)).issues]


def test_a_known_defect_put_back_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """Lean proved these translations, and their results were wrong."""
    # GIVEN three programs that are translated today
    subscript, index, phrase = "    display v (i + l * 100).", "    display length of t.", AT_END
    assert [refusal(x) for x in (subscript, index, phrase)] == [[], [], []]
    # WHEN the first reading makes its old mistakes again
    monkeypatch.setattr(units.Parser, "overflow_of_any", units.Parser.overflow, raising=False)
    with monkeypatch.context() as m:
        m.setattr(units.Parser, "subscript", subscript_from_left_to_right)
        first = refusal(subscript)
    with monkeypatch.context() as m:
        m.setattr(data_entries, "CLAUSES", data_entries.CLAUSES - {"COMP-5"})
        second = refusal(index)
    with monkeypatch.context() as m:
        m.setattr(units.Parser, "overflow", phrases_of_any_statement)
        third = refusal(phrase)
    # THEN each program is refused
    assert [first, second, third] == [["two readings differ"]] * 3


@pytest.mark.parametrize(
    "line",
    [
        "       MOVE A TO B.                                                     NAME0001",
        "      * A COMMENT",
        "           DISPLAY 'IT''S'.",
        "           DISPLAY 'A LITERAL THAT GOES ON\n      -    'WITH THE NEXT LINE'.",
        "       01 A PIC S9(4)V99 COMP-3. *> THE END",
        "           COMPUTE A = B * 1.8- 32.",
    ],
)
def test_the_words_of_a_line_are_read_twice(line: str) -> None:
    """The columns, the comments and the literals decide what the program says."""
    # GIVEN a line of fixed format
    # WHEN it is cut into words
    # THEN both readings find the same ones
    assert [t.text for t in words(line, False, False)] == [t.text for t in tokenize(line, False)]


def test_a_text_cut_in_another_way_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """A comma or a point in the wrong place gives another number."""
    # GIVEN a first reading that would not know that the comma is the decimal point
    monkeypatch.setattr(loading, "tokenize", lambda text, free, _comma: tokenize(text, free, False))
    # WHEN a program that says so is read
    # THEN it is refused
    with pytest.raises(Unsupported, match="two readings differ"):
        words("01 A PIC 9V99 VALUE 1,25.", True, True)
