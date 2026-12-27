"""The forms that the first reading tolerates: the second one knows them too, and checks them."""

from collections.abc import Callable

import pytest

from cobolean.dialect import Ibm
from cobolean.lexer import joined, tokenize
from cobolean.parser import parse, units
from cobolean.parser.model import Item
from cobolean.second_reading.check import confirm
from cobolean.second_reading.meaning import equal
from cobolean.second_reading.operands import Names, Operands
from cobolean.second_reading.records import Data, Field
from cobolean.second_reading.words import Cursor, words_of

PROGRAM = """identification division.
program-id. a.
data division.
working-storage section.
01 n pic 99.
01 i pic s9(3).
01 l pic 9(3).
01 w pic x(4).
01 t.
   03 v pic s9(4) occurs 9.
procedure division.
    {body}.
    stop run.
"""
FORMS = {  # what both readings must read the same, and a word that one of them would take for another
    "evaluate n = 12 when true move 1 to l when false move 2 to l end-evaluate": ("true", "FALSE"),
    "evaluate l also i when numeric also positive move 1 to l end-evaluate": ("positive", "NEGATIVE"),
    "if n = 1 stop run returning 4 end-if": ("4", "5"),
    "sort v ascending": ("ascending", "DESCENDING"),
    "if (w) = 'ab' move 1 to l end-if": ("ab", "ac"),
    "move 'a' & 'b' to w": ("ab", "ac"),
    "move function module-id to w": ("module-id", "CURRENT-DATE"),
    "accept n from escape key": ("escape", "TIME"),
}


@pytest.mark.parametrize("body", FORMS)
def test_a_tolerated_form_is_read_twice(monkeypatch: pytest.MonkeyPatch, body: str) -> None:
    """A form that only the first reading knows would be refused; one that the second does not check would not be seen."""
    # GIVEN a form that GnuCOBOL accepts, and what the first reading gives to the second one
    around, other = FORMS[body]
    kept: list[tuple] = []
    monkeypatch.setattr(units, "confirm", lambda tokens, parser: kept.append((tokens, parser)) or confirm(tokens, parser))
    # WHEN both read it
    found = parse(joined(tokenize(PROGRAM.format(body=body), True)))
    # THEN they agree, and no longer do if a word is another one
    assert [str(x) for x in found.issues] == []
    tokens, parser = kept[0]
    word = next(t for t in reversed(tokens) if t.text.lower() == around)
    object.__setattr__(word, "text", other)
    assert confirm(tokens, parser) is not None


SQL = """identification division.
program-id. a.
data division.
working-storage section.
01 sqlcode pic s9(9) comp-5.
01 n pic x(8).
procedure division.
    perform p
    stop run.
p.
    exec sql declare c1 cursor for select a from t end-exec.
    exec sql {asked} end-exec.
"""


def test_a_cursor_declared_among_the_statements_does_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    # GIVEN a paragraph that declares a cursor and opens it, in IBM COBOL
    tokens = joined(tokenize(SQL.format(asked="open c1"), True))
    # WHEN both read it
    found = parse(tokens, ibm=Ibm())
    # THEN they agree, but no longer do if the first one forgets a command that does something
    assert [str(x) for x in found.issues] == []
    monkeypatch.setattr(units.Parser, "sql", lambda *_: None)
    assert ["two readings differ" in str(x) for x in parse(tokens, ibm=Ibm()).issues] == [True]


def quotients(e: object) -> object:
    """The tree of a first reading that knows a division in the argument of a function."""
    if isinstance(e, tuple) and e[:1] == ("div",):
        return ("prim", "argument_quotient", (quotients(e[1]), quotients(e[2]), ("num", 2, 0)))
    return tuple(map(quotients, e)) if isinstance(e, tuple) else e


@pytest.mark.parametrize(
    ("body", "other"),
    [
        ("compute l = function sqrt(n / (i - 1))", ("1", "2")),
        ("if function abs(n / i) > 2 move 1 to l end-if", ("n", "L")),
        ("compute l = function max(n / 7 / 3, i)", ("7", "8")),
        ("compute l = function sqrt(n / i)", ("sqrt", "ABS")),
    ],
)
def test_a_division_in_the_argument_of_a_function_is_read_twice(monkeypatch: pytest.MonkeyPatch, body: str, other: tuple[str, str]) -> None:
    # GIVEN a first reading that gives such a division its own name
    monkeypatch.setattr(units.Parser, "number_argument", lambda self, _ln, _name="": quotients(self.inside(True)))
    kept: list[tuple] = []
    monkeypatch.setattr(units, "confirm", lambda tokens, parser: kept.append((tokens, parser)) or confirm(tokens, parser))
    # WHEN both read it
    found = parse(joined(tokenize(PROGRAM.format(body=body), True)))
    # THEN they agree, and no longer do if a word is another one
    assert [str(x) for x in found.issues] == []
    tokens, parser = kept[0]
    object.__setattr__(next(t for t in reversed(tokens) if t.text.lower() == other[0]), "text", other[1])
    assert confirm(tokens, parser) is not None


def test_a_division_outside_a_function_is_not_one_of_its_arguments() -> None:
    """By zero, the first one stops or goes to ON SIZE ERROR, and the second one gives 0."""
    # GIVEN the same division, in an argument and outside, and one by a constant
    names = Names(Data())
    names.data.fields += [Field(1, x, 1, k, "WORKING-STORAGE") for k, x in enumerate("AB")]

    def read(text: str) -> tuple:
        return Operands(Cursor(words_of(tokenize(text, True), False)), names).expression()

    # WHEN they are read
    outside, inside = read("a / b"), read("function sqrt(a / b)")[2]
    # THEN they differ, and only for a divisor that may be zero
    assert (outside[0], inside[0]) == ("div", "quotient")
    assert not equal(outside, inside)
    assert read("a / 7") == read("function sqrt(a / 7)")[2]


NO_PICTURE = """identification division.
program-id. a.
data division.
working-storage section.
01 g.
   05 e value {value}.
      88 e1 value "Z".
   05 t occurs 2 value "QQ".
01 h.
   05 filler value 'NUMBER OF RECORDS'.
   05 j value "AB" & "CDE" justified right.
procedure division.
    move "ABC" to e. initialize g. if e1 display t(1). display length of g.
    stop run.
"""


def with_the_length_of_its_value(size: Callable, more: int) -> Callable:
    """A first reading that knows an item without PICTURE, and gives it `more` characters."""

    def group_size(self: units.Parser, it: Item, at: int, inside: bool) -> int:
        if it.children or not it.value:
            return size(self, it, at, inside)
        length = len(str(it.value[1])) + more
        it.kind = ("textj" if it.just else "text", length)
        return length

    return group_size


@pytest.mark.parametrize(
    ("value", "ibm", "more", "expected"),
    [
        ('"ABC"', False, 0, []),
        ('"ABC"', False, 1, ["G has 7 bytes in one reading and 10 in the other"]),
        ('"ABC"', True, 0, ["E has no PICTURE"]),
        ("all 'AB'", False, 0, ["E has no PICTURE"]),
    ],
)
def test_an_item_without_picture_has_the_length_of_its_value(monkeypatch: pytest.MonkeyPatch, value: str, ibm: bool, more: int, expected: list[str]) -> None:
    # GIVEN items under a group whose only description is a text, which GnuCOBOL accepts and IBM does not
    monkeypatch.setattr(units.Parser, "size_of_value", lambda *_: 0)  # the first reading of this test has its own
    monkeypatch.setattr(units.Parser, "group_size", with_the_length_of_its_value(units.Parser.group_size, more))
    # WHEN both read them
    found = parse(joined(tokenize(NO_PICTURE.format(value=value), True)), ibm=Ibm() if ibm else None)
    # THEN they agree only on the length of the text
    assert [str(x).split(": ", 2)[2] for x in found.issues] == expected
