"""Forms that GnuCOBOL reads in its own way, and statements that the first reading could forget: the second one checks them."""

from collections.abc import Callable
from typing import Any

import pytest

from cobolean.dialect import Ibm
from cobolean.lexer import joined, tokenize
from cobolean.parser import parse, units

PROGRAM = """identification division.
program-id. a.
data division.
working-storage section.
01 k pic 9.
01 z pic 9.
01 a pic 9(5).
01 s pic s9(5).
01 d pic 9(3)v99.
01 t. 05 v pic 9 occurs 5 indexed by x.
procedure division.
m section.
p1.
    {body}.
    display k.
p2.
    stop run.
"""


def refusals(body: str, ibm: bool = False) -> list[str]:
    return [str(x).split(": ", 1)[1] for x in parse(joined(tokenize(PROGRAM.format(body=body), True)), ibm=Ibm() if ibm else None).issues]


@pytest.fixture
def first_reading_that_goes_on(monkeypatch: pytest.MonkeyPatch) -> list[bool]:
    """A first reading that tries the next WHEN after one that ends with an EXIT without effect, unless [False] is put there."""
    right, left = [True], units.Parser.s_exit

    def s_exit(self: units.Parser, out: list, ln: int) -> None:
        if self.up() == "PROGRAM" and not self.p.using:
            self.next()
            self.no_way_out = self.i
        else:
            left(self, out, ln)

    def s_evaluate(self: units.Parser, out: list[tuple], _ln: int) -> None:
        subjects, arms, other = [self.subject()], [], []
        while self.at("WHEN"):
            condition, body = self.when_phrases(subjects), self.stmts({"WHEN"})
            if condition is None:
                other = body
            else:
                arms.append((condition, body, right[0] and self.i == self.no_way_out))
        self.opt("END-EVALUATE")
        for condition, body, goes_on in reversed(arms):
            other = [("if", condition, body, []), *other] if goes_on else [("if", condition, body, other)]
        out.extend(other)

    monkeypatch.setattr(units.Parser, "s_exit", s_exit)
    monkeypatch.setattr(units.Parser, "s_evaluate", s_evaluate)
    return right


GOES_ON = {
    "the first WHEN": "evaluate k when 2 display 'A' exit program when 3 display 'B' when other display 'C' end-evaluate",
    "one in the middle": "evaluate k when 1 display 'A' when 2 display 'B' exit when 3 display 'C' when other display 'D' end-evaluate",
    "all of them": "evaluate k when 1 display 'A' exit program when 2 exit program when other display 'B' display 'C' end-evaluate",
    "GO TO DEPENDING ON": "evaluate k when 1 go to p1 p2 depending on z when 1 display 'B' end-evaluate",
    "inside an IF": "if z = 1 evaluate k when 1 display 'A' exit program when other display 'B' end-evaluate display 'C' end-if",
    "inside another EVALUATE": "evaluate z when 1 evaluate k when 1 exit program when other display 'B' end-evaluate when 2 display 'C' end-evaluate",
}


@pytest.mark.parametrize("name", GOES_ON)
def test_the_next_when_is_tried_after_an_exit_without_effect(first_reading_that_goes_on: list[bool], name: str) -> None:
    """GnuCOBOL 3.1.2 shows A then C for the first one when K is 2."""
    # GIVEN an EVALUATE whose WHEN ends with an EXIT without effect
    # WHEN the first reading tries the next WHEN, THEN both agree
    assert refusals(GOES_ON[name]) == []
    # AND they no longer do when it leaves the EVALUATE
    first_reading_that_goes_on[0] = False
    assert len(refusals(GOES_ON[name])) == 1


@pytest.mark.parametrize(
    "body",
    [
        "evaluate k when 2 display 'A' when 3 display 'B' when other display 'C' end-evaluate",
        "evaluate k when 2 exit paragraph when other display 'C' end-evaluate",
        "evaluate k when 2 if z = 0 exit program end-if when other display 'C' end-evaluate",
    ],
)
def test_the_next_when_is_not_tried_after_another_end(monkeypatch: pytest.MonkeyPatch, body: str) -> None:
    # GIVEN an EVALUATE that every WHEN leaves
    assert refusals(body) == []
    right = units.Parser.s_evaluate

    def goes_on(self: units.Parser, out: list[tuple], ln: int) -> None:
        found: list[tuple] = []
        right(self, found, ln)
        out.extend([(*found[0][:3], []), *found[0][3]])

    # WHEN the first reading tries the next WHEN
    monkeypatch.setattr(units.Parser, "s_evaluate", goes_on)
    # THEN the program is refused
    assert len(refusals(body)) == 1


@pytest.mark.parametrize(
    "body",
    [
        "if k = 1 exit paragraph end-if",
        "if k = 1 exit section end-if",
        "perform until k > 3 add 1 to k if k = 2 exit perform end-if end-perform",
        "perform until k > 3 add 1 to k if k = 2 exit perform cycle end-if end-perform",
    ],
)
def test_an_exit_that_the_first_reading_forgets_is_seen(monkeypatch: pytest.MonkeyPatch, body: str) -> None:
    # GIVEN a statement EXIT that leaves something
    assert refusals(body) == []
    right = units.Parser.s_exit
    # WHEN the first reading reads it and writes nothing
    monkeypatch.setattr(units.Parser, "s_exit", lambda self, _out, ln: right(self, [], ln))
    # THEN the program is refused
    assert refusals(body) == ["two readings differ: EXIT is at another place, or missing"]


@pytest.mark.parametrize(
    ("body", "seen"),
    [
        ("if k = 1 next sentence end-if display k", True),
        ("if k = 1 next sentence else display 'A' end-if", False),
        ("perform until k > 3 add 1 to k if k = 2 next sentence end-if end-perform", True),
    ],
)
def test_a_next_sentence_that_the_first_reading_forgets_is_seen(monkeypatch: pytest.MonkeyPatch, body: str, seen: bool) -> None:
    # GIVEN a NEXT SENTENCE
    assert refusals(body) == []
    # WHEN the first reading reads it and writes nothing
    monkeypatch.setattr(units.Parser, "s_next", lambda self, _out, _ln: self.need("SENTENCE"))
    # THEN the program is refused, if there was something to skip
    assert bool(refusals(body)) is seen


def raw(e: Any) -> Callable:
    """A first reading that writes these characters for a literal."""
    return lambda _self, _v, it, subs, _ln: ("assign", "raw", it.name, subs, e)


@pytest.mark.parametrize(
    ("body", "expected"),
    [
        ("move ' 12' to a", ("str", "00 12")),
        ("move 'NOM   ' to a", ("str", "OM   ")),
        ("move '-12' to s", ("str", "00-12")),
        ("move ' 12' to d", ("prim", "text_to_num", (("str", " 12"), ("num", 3, 0), ("num", 2, 0)))),
    ],
)
def test_a_literal_that_is_no_number_goes_to_a_number(monkeypatch: pytest.MonkeyPatch, body: str, expected: tuple) -> None:
    """The characters are those that GnuCOBOL 3.1.2 shows."""
    # GIVEN a first reading that writes the characters GnuCOBOL writes
    monkeypatch.setattr(units.Parser, "move_to_number", raw(expected))
    # WHEN both read the MOVE, THEN they agree
    assert refusals(body) == []
    # AND they no longer do with other characters
    monkeypatch.setattr(units.Parser, "move_to_number", raw(("str", "12000")))
    assert len(refusals(body)) == 1


@pytest.mark.parametrize(("value", "agree"), [(7, True), (8, False)])
def test_an_index_is_numeric_for_initialize(monkeypatch: pytest.MonkeyPatch, value: int, agree: bool) -> None:
    # GIVEN a first reading that gives a value to an index, alone or before a field
    def replacing(self: units.Parser, out: list[tuple], rs: list[tuple], _ln: int) -> None:
        while not self.at("."):
            self.next()
        out.extend(("assign", "move", r[0].name, (), ("num", value, 0)) for r in rs)

    monkeypatch.setattr(units.Parser, "initialize_replacing", replacing)
    # WHEN both read INITIALIZE REPLACING NUMERIC, THEN they agree on the value only
    for fields in ("x", "x k"):
        assert (refusals(f"initialize {fields} replacing numeric data by 7") == []) is agree
    # AND the index does not change for another category
    assert refusals("initialize x replacing alphanumeric by 'A'") != []
