"""The forms that the first reading tolerates: the second one knows them too, and checks them."""

import pytest

from cobolean.dialect import Ibm
from cobolean.lexer import joined, tokenize
from cobolean.parser import parse, units
from cobolean.second_reading.check import confirm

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
