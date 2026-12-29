"""Forms of GnuCOBOL that the first reading writes in its own way: the second one compares what they do."""

from collections.abc import Callable
from fractions import Fraction
from itertools import pairwise
from typing import Any

import pytest

from cobolean.lexer import joined, tokenize
from cobolean.parser import expressions, parse, units
from cobolean.parser.sorting import SortParser
from cobolean.parser.string_overlaps import StringOverlapParser
from cobolean.second_reading.check import confirm
from cobolean.second_reading.dates import DAYS, day_of_integer
from cobolean.second_reading.outside import takes_digits

PROGRAM = """identification division.
program-id. a.
data division.
working-storage section.
01 n pic 9(8).
01 m pic 9(8).
01 x pic x(12).
01 y pic x(12).
01 r pic 9(4) comp-x.
01 q pic x(4) comp-x value 5.
01 i binary-long-long.
01 area1 pic x(16).
01 t.
   03 e occurs 4 ascending key is k descending key j.
      05 j pic 9.
      05 k pic 9.
{data}
procedure division.
    {body}.
    stop run.
"""
#: what both readings must read the same, with a word and another one that changes what the statement does
FORMS = {
    "move function day-of-integer(n) to m": ("day-of-integer", "DATE-OF-INTEGER"),
    "sort e": ("e", "T"),
    "sort e descending": ("descending", "ASCENDING"),
    "string x(1:4) '-' x(5:2) delimited by size into x": ("5", "6"),
    "string '-' x delimited by size into x": ("x", "Y"),
    "string y delimited by space x delimited by size into x(2:9)": ("9", "8"),
    "unstring x delimited by space into y x": ("space", "ZERO"),
    "evaluate n when > 1 and < 4 or = 9 move 1 to m end-evaluate": ("and", "OR"),
    "if x not is numeric move 1 to m end-if": ("numeric", "ALPHABETIC"),
    "call 'CBL_CHECK_FILE_EXIST' using x area1": ("area1", "Y"),
    "call 'CBL_CHECK_FILE_EXIST' using 'f' area1 returning n": ("n", "M"),
    "set environment 'A' to x": ("x", "Y"),
    "set environment x to 'B'": ("x", "Y"),
    "display 'A' upon environment-name display x upon environment-value": ("x", "Y"),
    "display x upon environment-name display 'B' upon environment-value": ("x", "Y"),
    "display x upon environment-name accept y from environment-value": ("x", "Y"),
    "add 1 to tally": ("tally", "RETURN-CODE"),
    "move tally to n": ("tally", "RETURN-CODE"),
    **{f"compute n = function {x}(m) + 1": (x, y) for x, y in pairwise(("exp", "exp10", "log", "log10", "sin", "cos", "tan", "asin", "acos", "atan", "SQRT"))},
    "if function log(n) > function sin(m) move 1 to m end-if": ("log", "EXP"),
    "compute n = function exp(m / 7)": ("m", "N"),
}


def issues(body: str, data: str = "") -> list[str]:
    return [str(x) for x in parse(joined(tokenize(PROGRAM.format(body=body, data=data), True))).issues]


@pytest.mark.parametrize("body", FORMS)
def test_a_new_form_is_read_twice(monkeypatch: pytest.MonkeyPatch, body: str) -> None:
    # GIVEN a form of GnuCOBOL, and what the first reading gives to the second one
    around, other = FORMS[body]
    kept: list[tuple] = []
    monkeypatch.setattr(units, "confirm", lambda tokens, parser: kept.append((tokens, parser)) or confirm(tokens, parser))
    # WHEN both read it
    found = issues(body)
    # THEN they agree, and no longer do if one word of the statement is another one
    assert found == []
    tokens, parser = kept[0]
    end = next(k for k in range(len(tokens) - 1, 0, -1) if tokens[k].text == "STOP")
    start = next(k for k, t in enumerate(tokens) if t.text == "PROCEDURE")
    word = next(t for t in tokens[start:end] if t.text.lower() == around)
    object.__setattr__(word, "text", other)
    assert confirm(tokens, parser) is not None


def without_copy(self: Any, out: list, target: tuple, write: tuple, parts: list, line: int) -> list:
    return parts


def last_only(self: Any, out: list, target: tuple, write: tuple, parts: list, line: int) -> list:
    """Each source is kept, but before anything is written."""
    first: list[tuple] = []
    found = READ_IN_TURN(self, first, target, write, parts, line)
    out += [s for s in first if s[0] == "assign"]
    return found


def wrong_day(n: tuple) -> tuple:
    """Without the test of a number that is no day."""
    e = DAY(n)
    return ("add", e[1], e[2][2][1][2][0])


READ_IN_TURN, DAY = StringOverlapParser.read_in_turn, expressions.day_of_integer
WRONG: list[tuple[Any, str, Callable, str]] = [
    (StringOverlapParser, "read_in_turn", without_copy, "string x(1:4) '-' x(5:2) delimited by size into x"),
    (StringOverlapParser, "read_in_turn", without_copy, "string '-' x delimited by size into x"),
    (StringOverlapParser, "read_in_turn", last_only, "string x(1:4) '-' x(5:2) delimited by size into x"),
    (StringOverlapParser, "read_before", lambda self, out, source, delimiters, into: source, "unstring x delimited by space into y x"),
    (SortParser, "own_key", lambda self, it, one, line: [("str", "asc"), ("load", "ref", it.name, one)], "sort e"),
    (expressions, "day_of_integer", wrong_day, "move function day-of-integer(n) to m"),
]


@pytest.mark.parametrize(("where", "name", "wrong", "body"), WRONG)
def test_a_wrong_first_reading_is_seen(monkeypatch: pytest.MonkeyPatch, where: Any, name: str, wrong: Callable, body: str) -> None:
    # GIVEN a first reading that forgets a rule of GnuCOBOL
    assert issues(body) == []
    monkeypatch.setattr(where, name, wrong)
    monkeypatch.setattr(units.Parser, "apart", lambda *x: None)
    # WHEN the program is read, THEN the readings differ
    assert any("two readings differ" in x for x in issues(body))


@pytest.mark.parametrize(
    ("usage", "other"),
    [
        ("pic 9(4) comp-x", "comp-5"),
        ("pic x(4) comp-x", "comp-5"),
        ("pic 9(8) comp-x", "comp"),
        ("binary-int", "binary-short"),
        ("binary-long-long", "binary-long"),
    ],
)
def test_the_storage_of_a_number_is_read_twice(monkeypatch: pytest.MonkeyPatch, usage: str, other: str) -> None:
    # GIVEN a field that both readings read the same
    kept: list[tuple] = []
    monkeypatch.setattr(units, "confirm", lambda tokens, parser: kept.append((tokens, parser)) or confirm(tokens, parser))
    assert issues("move 1 to z", f"01 z {usage}.") == []
    # WHEN the source has another usage, THEN the readings differ
    tokens, parser = kept[0]
    word = [t for t in tokens if t.text.lower() == usage.split()[-1]][-1]
    object.__setattr__(word, "text", other.upper())
    assert confirm(tokens, parser) is not None


def test_a_table_that_synchronized_makes_longer_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """GnuCOBOL adds 3 bytes after each occurrence, to align the next one."""
    # GIVEN a first reading that does not know it
    monkeypatch.setattr("cobolean.parser.data_layout.ksize", lambda kind: 1)
    data = "01 g. 03 h occurs 3. 05 a pic 9(9) comp-5 sync. 05 b pic x."
    # WHEN the program is read, THEN the second reading refuses it
    assert any("second reading: SYNCHRONIZED in a table" in x for x in issues("move 1 to a(1)", data))


def test_the_days_tried_are_those_of_the_calendar() -> None:
    """Measured with GnuCOBOL 3.1.2."""
    # GIVEN numbers of days, WHEN the day of the year is asked, THEN it is that of GnuCOBOL
    known = {-1: 0, 0: 0, 1: 1601001, 366: 1602001, 367: 1602002, 148000: 2006077, 3067670: 9999364, 3067671: 9999365, 3067672: 0}
    assert {n: day_of_integer(Fraction(n)) for n in known} == known
    assert {1, 148000, 3067671, 3067672} <= {*DAYS}


@pytest.mark.parametrize("body", ["set environment 'A' to n", "set environment n to 'A'", "display 'A' upon environment-name display n upon environment-value"])
def test_the_digits_of_a_number_are_not_its_bytes(monkeypatch: pytest.MonkeyPatch, body: str) -> None:
    """GnuCOBOL gives 00u to a variable for -5 in PIC S9(3), and the digits are 005."""
    # GIVEN a first reading that takes the digits of the number
    assert issues(body) == []
    one_text = units.Parser.one_text

    def digits(self: Any, v: tuple, line: int) -> tuple:
        e = one_text(self, v, line)
        return ("load", "digits", *e[2:]) if e[0] == "load" else e

    monkeypatch.setattr(units.Parser, "one_text", digits)
    # WHEN the program is read, THEN the readings differ
    assert any("two readings differ" in x for x in issues(body))


@pytest.mark.parametrize("word", ["spaces", "zeros", "quotes"])
def test_a_figurative_constant_is_one_character(word: str) -> None:
    # GIVEN a figurative constant, WHEN both read it, THEN they agree
    assert issues(f"set environment 'A' to {word}") == []


@pytest.mark.parametrize(
    ("statement", "wrong"),
    [
        (("prim", "environment", (("load", "digits", "o", ()),)), True),
        (("effif", "has_environment", (("load", "digits", "o", ()),), [], []), True),
        (("assign", "move", "x", (), ("prim", "environment", (("load", "text", "o", ()),))), False),
        (("if", ("cmp", "eq", ("num", 1, 0), ("num", 1, 0)), []), False),
        (("times", [("stop",)], []), False),
    ],
)
def test_the_name_of_a_variable_is_the_bytes_of_a_field(statement: tuple, wrong: bool) -> None:
    """ACCEPT FROM ENVIRONMENT of a number with a sign: GnuCOBOL looks for 00u."""
    # GIVEN a statement of the first reading, WHEN it is looked at, THEN only the digits of a number are refused
    assert takes_digits(statement) is wrong


def test_a_function_of_a_real_number_has_one_argument(monkeypatch: pytest.MonkeyPatch) -> None:
    # GIVEN a first reading that forgets the second argument of a function that takes one
    kept: list[tuple] = []
    monkeypatch.setattr(units, "confirm", lambda tokens, parser: kept.append((tokens, parser)))
    assert issues("compute n = function log(m)") == []
    tokens, parser = kept[0]
    k = next(k for k, t in enumerate(tokens) if t.text == "LOG")
    # WHEN the source has a second one
    tokens.insert(k + 3, tokens[k + 2])
    # THEN the program is refused
    assert "LOG with 2 arguments" in str(confirm(tokens, parser))
