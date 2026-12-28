"""LINAGE and AT END-OF-PAGE: the second reading runs what the first one wrote, and sees each wrong number, test or order."""

from collections.abc import Iterator
from typing import Any

import pytest

from cobolean.lexer import joined, tokenize
from cobolean.parser import parse
from cobolean.parser.pages import PageParser
from cobolean.second_reading import pages
from cobolean.second_reading.linage import Page, Turn, turn
from cobolean.second_reading.pages import Outcomes, Unlike
from cobolean.second_reading.tree import Node

PROGRAM = """identification division.
program-id. a.
environment division.
input-output section.
file-control.
    select f assign to "f.txt".
    select g assign to "g.txt".
data division.
file section.
fd f {linage}.
01 r pic x(4).
fd g.
01 q pic x(4).
working-storage section.
01 n pic 99 value 2.
procedure division.
    open output f g.
    {body}.
    close f g.
    stop run.
"""
LINAGE = "linage is 6 lines with footing at 4 lines at top 1 lines at bottom 1"
BOTH = "at end-of-page add 1 to n not at eop add 2 to n end-write"
WRITES = [f"{write} {BOTH}" for write in ("write r after n", "write r before 2", "write r after 1 line", "write r", "write r before page")]
OTHERS = {"gt": ("ge", "le"), "ge": ("gt", "lt"), "ne": ("eq",)}  # a comparison -> wrong ones


def issues(body: str, linage: str = LINAGE) -> list[str]:
    return [str(x) for x in parse(joined(tokenize(PROGRAM.format(linage=linage, body=body), True))).issues]


def changed(x: Any, kept: set[int]) -> Iterator[Any]:
    """`x` with one number, one comparison or one sign changed, or without one of its statements. `kept`: the statements of the source."""
    if id(x) in kept or not isinstance(x, tuple | list):
        return
    if x[:1] == ("num",):
        yield ("num", x[1] - 1, x[2])
    elif x[:1] == ("cmp",):
        yield from (("cmp", other, *x[2:]) for other in OTHERS[str(x[1])])
    elif x[:1] in (("add",), ("sub",)):
        yield ("sub" if x[0] == "add" else "add", *x[1:])
    if isinstance(x, list):
        yield from (x[:k] + x[k + 1 :] for k in range(len(x)) if id(x[k]) not in kept)
    for k, y in enumerate(x):
        yield from (type(x)([*x[:k], z, *x[k + 1 :]]) for z in changed(y, kept))


def outcome(*arguments: Any) -> tuple | None:
    """The places of the statements that run at the end of a page, before it, and never; None if the lines are not those of GnuCOBOL."""
    try:
        found: Outcomes = pages.tried(*arguments)
    except (Unlike, KeyError):
        return None
    return tuple(None if x is None else [n.place for n in x] for x in (found.ends, found.goes_on, found.never))


@pytest.mark.parametrize("write", WRITES)
def test_each_wrong_line_is_seen(monkeypatch: pytest.MonkeyPatch, write: str) -> None:
    # GIVEN a WRITE that both readings read the same
    calls: list[tuple] = []
    tried = pages.tried
    monkeypatch.setattr(pages, "tried", lambda *x: calls.append(x) or tried(*x))
    assert issues(write) == []
    monkeypatch.undo()
    tree, node, *others = calls[0]
    right = outcome(tree, node, *others)
    assert right is not None
    # WHEN one thing is changed in what the first reading wrote
    kept = {id(s) for _, x in node.inner for s in x.made}
    wrong = list(changed(node.made, kept))
    unseen = [made for made in wrong if outcome(tree, Node(node.place, made, node.inner), *others) == right]
    # THEN it is seen
    assert len(wrong) > 20
    assert unseen == []


@pytest.mark.parametrize(
    ("body", "part", "other"),
    [
        ("write r at eop add 1 to n end-write", "FOOTING", 5),
        ("write r at eop add 1 to n end-write", "TOP", 0),
        ("write r at eop add 1 to n end-write", "LINES", 7),
        ("write r", "BOTTOM", 0),
    ],
)
def test_a_wrong_page_is_seen(monkeypatch: pytest.MonkeyPatch, body: str, part: str, other: int) -> None:
    # GIVEN a first reading that takes another number in LINAGE
    linage = PageParser.linage

    def wrong(self: PageParser, f: dict) -> None:
        linage(self, f)
        f["page"][part] = other

    assert issues(body) == []
    monkeypatch.setattr(PageParser, "linage", wrong)
    # WHEN the program is read, THEN the readings differ
    assert "two readings differ" in issues(body)[0]


@pytest.mark.parametrize("write", ["write r", "write q before 1"])
@pytest.mark.parametrize("phrases", ["at eop add 1 to n end-write", "not at eop add 1 to n end-write", BOTH])
def test_the_wrong_phrase_is_seen(monkeypatch: pytest.MonkeyPatch, write: str, phrases: str) -> None:
    """In a file with LINAGE and in another one, where no page ends."""
    # GIVEN a first reading that takes each phrase for the other one
    assert issues(f"{write} {phrases}") == []
    end_of_page = PageParser.end_of_page
    monkeypatch.setattr(PageParser, "end_of_page", lambda self: end_of_page(self)[::-1])
    # WHEN the program is read, THEN the readings differ
    assert "two readings differ" in issues(f"{write} {phrases}")[0]


@pytest.mark.parametrize("lost", ["counter", "top"])
def test_an_open_that_forgets_the_page_is_seen(monkeypatch: pytest.MonkeyPatch, lost: str) -> None:
    # GIVEN a first reading that does not give its first value to a field of the page
    opens = PageParser.opens_page

    def wrong(self: PageParser, f: dict, mode: str, line: int) -> list[tuple]:
        return [(*s[:3], [x for x in s[3] if x[2] != f[lost].name]) for s in opens(self, f, mode, line)]

    monkeypatch.setattr(PageParser, "opens_page", wrong)
    # WHEN the program is read, THEN the readings differ
    assert "the page of a file" in issues("write r")[0]


@pytest.mark.parametrize(
    "body", ["add 1 to linage-counter", "move 0 to linage-counter", "initialize linage-counter", "inspect r tallying linage-counter for all space"]
)
def test_a_program_that_sets_the_counter_is_refused(body: str) -> None:
    """GnuCOBOL stops the program at some values: this is not modelled."""
    # GIVEN a statement that sets LINAGE-COUNTER, WHEN it is read, THEN it is refused
    assert issues(f"write r {body}") != []


def test_the_counter_is_a_number() -> None:
    # GIVEN a program that reads LINAGE-COUNTER, WHEN both read it, THEN they agree
    assert issues("if linage-counter > 3 compute n = linage-counter * 2 end-if") == []


@pytest.mark.parametrize(
    ("counter", "after", "lines", "expected"),
    [
        (1, False, 1, Turn(1, 1, 2, False)),
        (3, True, 1, Turn(1, 1, 4, True)),
        (6, False, 1, Turn(1, 3, 1, True)),
        (5, True, 3, Turn(4, 1, 1, True)),
        (2, True, None, Turn(7, 1, 1, False)),
        (2, False, 0, Turn(1, 1, 2, False)),
    ],
)
def test_the_lines_of_a_page(counter: int, after: bool, lines: int | None, expected: Turn) -> None:
    """Measured with GnuCOBOL 3.1.2: 6 lines, FOOTING 4, one empty line at the top and one at the bottom."""
    # GIVEN a line of the page where the top is not written yet, WHEN a record is written, THEN the lines are those of GnuCOBOL
    assert turn(Page(6, 4, 1, 1), counter, 1, after, lines) == expected
