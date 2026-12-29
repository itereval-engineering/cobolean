"""COMP-1 and COMP-2, read twice: how numbers are compared, which bytes are copied, and what a literal like 1.5E-3 is worth."""

import pytest

from cobolean.lexer import joined, tokenize
from cobolean.parser import floats, parse, units
from cobolean.parser.trees import mark_of, marked
from cobolean.second_reading.text import confirmed
from cobolean.source import Unsupported

PROGRAM = """identification division.
program-id. a.
data division.
working-storage section.
78 k value 1.0E3.
01 d comp-2 value 1.5E-3.
01 e computational-2.
01 f comp-1 value -2.50E1.
01 h usage float-short.
01 g.
   03 g1 comp-2.
   03 g2 comp-2 occurs 3.
01 n pic 9(4) value 1.
01 v pic 9(4)v9 value 1.
01 w pic 9(10) value 1.
01 x pic x(8).
procedure division.
    {body}.
    stop run.
"""
IF = "if {} display 'T' end-if"
AGREED = [
    *(IF.format(x) for x in ("d = e", "d = 2", "d = 2.0", "2 = d", "d = n", "n = d", "d = v", "d = w", "d + 1 = e", "d is positive", "not d < e or > f")),
    *(IF.format(x) for x in ("function abs(d) = e", "function max(d e) = 2", "function sqrt(d) = e", "g2(n) = 1.000E1", "d = zero", "zero = d")),
    "evaluate d when 1 thru 3 display 'T' end-evaluate",
    "evaluate n when d thru e display 'T' end-evaluate",
    "evaluate n when 1 thru d display 'T' end-evaluate",
    *("move d to e", "move d to f", "move f to h", "move x to d", "move g to d", "move d to g", "move n to d", "move g2(1) to g2(n)", "move k to d"),
    *("add n to d", "add w to d", "add v to d", "add n v to d", "add n to d rounded", "add n to d giving e", "subtract n from d f g2(2)"),
    *("compute d = e * 1.5E0 + n", "perform varying d from 0 by 0.1 until d > 1 display d end-perform", "initialize d g"),
]


def issues(body: str, program: str = PROGRAM) -> list[str]:
    return [str(x) for x in parse(joined(tokenize(program.format(body=body), True))).issues]


@pytest.mark.parametrize("body", AGREED)
def test_both_readings_agree(body: str) -> None:
    # GIVEN a statement with numbers in floating point
    # WHEN it is read twice
    # THEN both readings say the same
    assert issues(body) == []


@pytest.mark.parametrize("body", ["d = e", "d = 2.0", "2 = d", "n = d", "d = v", "function sqrt(d) = e", "function abs(d) = e"])
def test_an_exact_comparison_is_not_one_within_a_ten_millionth(monkeypatch: pytest.MonkeyPatch, body: str) -> None:
    # GIVEN a first reading that compares every number exactly
    monkeypatch.setattr(floats, "compared", lambda p, x, op, y, line: ("cmp", op, x, y))
    # WHEN GnuCOBOL takes near numbers for equal
    found = issues(IF.format(body))
    # THEN the program is refused
    assert "two readings differ" in found[0]


@pytest.mark.parametrize("body", ["d = 2", "d = n", "d + 1 = e", "d = zero", "d = w"])
def test_a_comparison_within_a_ten_millionth_is_not_exact(monkeypatch: pytest.MonkeyPatch, body: str) -> None:
    # GIVEN a first reading that takes near numbers for equal everywhere
    monkeypatch.setattr(floats, "compared", lambda p, x, op, y, line: ("cmp", op, ("prim", "float_order", (x, y)), ("num", 0, 0)))
    # WHEN GnuCOBOL compares exactly
    found = issues(IF.format(body))
    # THEN the program is refused
    assert "two readings differ" in found[0]


def test_the_lower_bound_of_a_range_is_on_the_left(monkeypatch: pytest.MonkeyPatch) -> None:
    # GIVEN a first reading that writes `d >= 1` for the lower bound, which is exact, where GnuCOBOL has `1 <= d`
    monkeypatch.setattr(floats, "in_operand", lambda p, *operands: False)
    # WHEN a range is read
    found = issues("evaluate d when 1 thru 3 display 'T' end-evaluate")
    # THEN the program is refused
    assert "two readings differ" in found[0]


@pytest.mark.parametrize("body", ["add n to d", "subtract n from d f"])
def test_a_zero_that_would_change_the_bytes_is_seen(monkeypatch: pytest.MonkeyPatch, body: str) -> None:
    # GIVEN a first reading that adds a zero as any other number
    monkeypatch.setattr("cobolean.parser.arithmetic.unless_zero", lambda by, add, items: add)
    # WHEN GnuCOBOL leaves the field as it is
    # THEN the program is refused
    assert "the test of a zero" in issues(body)[0]


@pytest.mark.parametrize(("body", "how"), [("move d to e", "move"), ("move d to f", "raw"), ("move n to d", "raw")])
def test_the_bytes_are_copied_between_fields_of_the_same_type_only(monkeypatch: pytest.MonkeyPatch, body: str, how: str) -> None:
    # GIVEN a first reading that copies the wrong way
    right = units.Parser.move

    def move(self: units.Parser, v: tuple, dst: tuple, ln: int) -> tuple:
        s = right(self, v, dst, ln)
        return marked(("assign", how, *s[2:4], ("load", "text" if how == "raw" else "value", *s[4][2:])), mark_of(s))

    monkeypatch.setattr(units.Parser, "move", move)
    # WHEN a number is moved
    # THEN the program is refused
    assert "the way that it copies a number" in issues(body)[0]


@pytest.mark.parametrize("body", [IF.format("d = k"), IF.format("n = k"), "add k to n", "compute n = n * k", "initialize n replacing numeric by k"])
def test_a_constant_like_1_0e3_is_only_moved(body: str) -> None:
    # GIVEN a constant of level 78 that is worth 1.0E3
    # WHEN a statement compares with it, or adds it: GnuCOBOL then takes it for 10
    # THEN the program is refused
    assert issues(body)


@pytest.mark.parametrize(
    ("literal", "value"),
    [("1.0E-4", "0.00010"), ("1.000E3", "1000"), ("12.5E+1", "125"), ("125.5E-2", "1.255"), ("0.5e0", "0.5"), ("1.5E3", "1500"), ("1.23456E2", "123.456")],
)
def test_the_point_of_a_literal_moves(literal: str, value: str) -> None:
    # GIVEN the words that the first reading finds around a literal in floating point
    body = f"move {literal} to d"
    toks = tokenize(body, True)
    assert toks[1].text == value
    # WHEN the second one reads the same characters
    # THEN they agree on its value, and no longer do if the first one is wrong
    assert confirmed(toks, body, True, False) == toks
    toks[1].text = value + "0"
    with pytest.raises(Unsupported, match="two readings differ"):
        confirmed(toks, body, True, False)


@pytest.mark.parametrize("clause", ["comp-1 pic 9(4)", "comp-2 sync", "comp-2 blank when zero"])
def test_another_clause_is_refused(clause: str) -> None:
    # GIVEN a field in floating point with a clause that has no meaning there
    # WHEN it is read
    # THEN the program is refused
    assert issues("display d", PROGRAM.replace("float-short", clause))
