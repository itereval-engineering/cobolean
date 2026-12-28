"""LINAGE and AT END-OF-PAGE: what the tree does is run on some lines of the page, and compared with what GnuCOBOL does there.

The first reading writes the count of the lines with ordinary fields and tests. Their form is not compared here, only their effect."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from itertools import product

from cobolean.second_reading.actions import Actions, Store
from cobolean.second_reading.grammar import PAGE
from cobolean.second_reading.linage import COUNTER, Page, turn
from cobolean.second_reading.meaning import equal
from cobolean.second_reading.operands import Names
from cobolean.second_reading.runs import Run, Runs, Said
from cobolean.second_reading.selects import Select
from cobolean.second_reading.statements import Statement
from cobolean.second_reading.tree import Node, Tree
from cobolean.second_reading.words import CannotRead

COMPARISONS: dict[str, Callable[[int, int], bool]] = {
    "eq": lambda a, b: a == b,
    "ne": lambda a, b: a != b,
    "lt": lambda a, b: a < b,
    "gt": lambda a, b: a > b,
    "le": lambda a, b: a <= b,
    "ge": lambda a, b: a >= b,
}
#: the statements whose fields that change are all known: in another one, LINAGE-COUNTER may be read or set
READING = {"MOVE", "ADD", "SUBTRACT", "MULTIPLY", "DIVIDE", "COMPUTE", "SET", "DISPLAY", "IF", "EVALUATE", "PERFORM", "WRITE"}


class Unlike(Exception):
    """The tree does something else than GnuCOBOL, or something that is not known here."""


@dataclass
class Trial:
    """Runs what one statement gave to the tree. `fields`: the values of those that the first reading adds; `failed`: files whose
    operation fails; `amount`: the operand of ADVANCING and its value; `inner`: tuple of the tree -> the statement of the source inside."""

    tree: Tree
    fields: dict[str, int]
    failed: set[str]
    inner: dict[int, Node]
    amount: tuple[tuple, int] | None = None
    record: tuple | None = None
    before: int = 0
    after: int = 0
    done: bool = False  # the record is written
    ran: list[Node] = field(default_factory=list)
    always: list[tuple] = field(default_factory=list)  # the statements that no test holds

    def start(self, n: Node) -> None:
        self.always = n.made
        self.run(n.made)

    def run(self, body: Iterable[tuple]) -> None:
        for s in body:
            if id(s) in self.inner:
                node = self.inner[id(s)]
                if not self.ran or self.ran[-1] is not node:
                    self.ran.append(node)
            elif s[0] == "if":
                self.run(s[2] if self.holds(s[1]) else s[3])
            elif s[0] == "assign":
                self.assign(s)
            elif s[0] == "eff" and s[1].startswith("open_"):
                pass
            elif s[0] == "eff" and s[1].startswith("write"):
                self.write(s[1], s[2])
            else:
                raise Unlike

    def assign(self, s: tuple) -> None:
        if self.tree.names.is_added(self.tree.keys.get(s[2], s[2])) or s[2] in self.fields:
            self.fields[s[2]] = self.value(s[4])
        elif self.done or s not in self.always:  # the MOVE of FROM comes before the record, whatever the line
            raise Unlike

    def write(self, name: str, given: tuple) -> None:
        if self.record is None:  # a file without LINAGE, whose operands are compared elsewhere
            self.done = True
            return
        if name != "write_before":
            raise Unlike
        lines = self.value(given[2])
        if given[1] == ("str", "") and lines > 0:
            self.before, self.after = (self.before, self.after + lines) if self.done else (self.before + lines, self.after)
        elif not self.done and lines > 0 and equal(self.record, self.tree.operand(given[1])):
            self.done, self.after = True, lines
        else:
            raise Unlike

    def value(self, e: tuple) -> int:
        if e[0] == "num" and not e[2]:
            return e[1]
        if e[0] == "load" and e[2] in self.fields:
            return self.fields[e[2]]
        if e[0] in ("add", "sub"):
            a, b = self.value(e[1]), self.value(e[2])
            return a + b if e[0] == "add" else a - b
        if self.amount and equal(self.amount[0], self.tree.operand(e)):
            return self.amount[1]
        raise Unlike

    def holds(self, c: tuple) -> bool:
        if c[0] == "cmp":
            return COMPARISONS[c[1]](self.value(c[2]), self.value(c[3]))
        if c[:1] == ("test",) and c[1][:2] == ("prim", "failed") and self.is_after():
            return c[1][2][0][1] in self.failed
        raise Unlike

    def is_after(self) -> bool:
        """Whether an operation that may fail is behind."""
        return self.done or self.record is None and self.amount is None


@dataclass
class Outcomes:
    """The inner statements that run when the page ends, when it does not, and those that no trial runs. None: this never happens."""

    ends: list[Node] | None = None
    goes_on: list[Node] | None = None
    never: list[Node] = field(default_factory=list)
    has_page: bool = True  # the file has LINAGE

    def add(self, ends: bool, ran: list[Node]) -> None:
        known = self.ends if ends else self.goes_on
        if known is not None and [id(x) for x in known] != [id(x) for x in ran]:
            raise Unlike
        if ends:
            self.ends = ran
        else:
            self.goes_on = ran


def inside(n: Node) -> dict[int, Node]:
    return {id(s): x for _, x in n.inner for s in x.made}


def around(*values: int) -> set[int]:
    return {x + k for x in values for k in (-1, 0, 1)}


def tried(tree: Tree, n: Node, page: Page, theirs: dict, record: tuple, after: bool, lines: tuple) -> Outcomes:
    """A WRITE in a file with LINAGE. `theirs`: the file in the first reading."""
    counter, top = theirs["counter"].name, theirs["top"].name
    inner, found = inside(n), Outcomes()
    amounts: set[int | None] = {None}
    if lines[0] == "number":
        amounts = {int(lines[1])}
    elif lines != ("text", "PAGE"):
        amounts = {x for x in around(1, page.footing, page.lines) if x >= 0}
    here = {x for x in around(1, page.footing, page.lines, *(page.lines - (x or 0) for x in amounts)) if 1 <= x <= page.lines}
    for at, waiting, amount, fails in product(sorted(here), {0, page.top}, amounts, (False, True)):
        trial = Trial(tree, {counter: at, top: waiting}, {theirs["name"]} if fails else set(), inner, (lines, amount or 0), record)
        trial.start(n)
        expected = turn(page, at, waiting, after, amount)
        if not trial.done or (trial.before, trial.after) != (expected.before, expected.after):
            raise Unlike
        if (trial.fields[counter], trial.fields[top]) != ((at, waiting) if fails else (expected.counter, 0)) or fails and trial.ran:
            raise Unlike
        if not fails:
            found.add(expected.ends, trial.ran)
    ran = {id(x) for x in [*(found.ends or []), *(found.goes_on or [])]}
    found.never = [x for _, x in n.inner if id(x) not in ran]
    return found


def tried_without_page(tree: Tree, n: Node) -> Outcomes:
    """A WRITE with an END-OF-PAGE phrase in another file: the statements that run after a success, and none after a failure."""
    name = next((s[2][0][1] for s in n.made if s[0] == "eff" and s[1].startswith("write")), "")
    chosen: list[set[str]] = [set(), {name}]
    trials = [Trial(tree, {}, failed, inside(n)) for failed in chosen]
    for t in trials:
        t.start(n)
    if trials[1].ran:
        raise Unlike
    ran = {id(x) for x in trials[0].ran}
    return Outcomes(goes_on=trials[0].ran, never=[x for _, x in n.inner if id(x) not in ran], has_page=False)


def open_differs(tree: Tree, n: Node, files: dict[str, tuple[Page, dict]]) -> str:
    """After OPEN, the count starts at 1 and the top of the page is to be written, for each file of `files` that is open."""
    names = [f["name"] for _, f in files.values()]
    for failed in (set(), set(names), *({x} for x in names)):
        start = {f[x].name: 7 for _, f in files.values() for x in ("counter", "top")}
        trial = Trial(tree, dict(start), failed, {})
        try:
            trial.start(n)
        except Unlike:
            return "the page of a file"
        wanted = {f[x].name: 7 if f["name"] in failed else y for p, f in files.values() for x, y in (("counter", 1), ("top", p.top))}
        if {k: trial.fields[k] for k in start} != wanted:
            return "the page of a file"
    return ""


class Paging:
    """OPEN and WRITE on files with LINAGE, and the phrases of the end of a page."""

    tree: Tree
    names: Names
    files: dict[str, Select]
    first_files: dict[str, dict]

    def stores_differ(self, mine: list[Store], theirs: Actions) -> str:
        raise NotImplementedError

    def runs_differ(self, mine: list[Run], theirs: Actions) -> str:
        raise NotImplementedError

    def keeps_counter(self, s: Statement, theirs: Actions) -> None:
        """GnuCOBOL stops when the program gives some values to LINAGE-COUNTER: this is not modelled."""
        given = s.verb not in READING and COUNTER in map(str, s.head)
        if self.names.pages and s.verb not in ("OPEN", "WRITE") and (given or any(x.where[1] == COUNTER for x in theirs.stores)):
            raise CannotRead(s.word.line, "LINAGE-COUNTER set by the program")

    def pages_of(self, said: Said) -> dict[str, tuple[Page, dict]]:
        """The files with LINAGE of a statement: name -> the page, and what the first reading knows of the file."""
        found = [r.given[0][1] for r in said.runs if r.given and r.given[0][0] == "file"]
        return {name: (self.names.pages[name], self.first_files[name]) for name in found if name in self.names.pages}

    def page_differs(self, s: Statement, n: Node, said: Said, theirs: Actions, pages: dict[str, tuple[Page, dict]]) -> str:
        """Without the lines of a WRITE, that `written` compares."""
        theirs.stores = [x for x in theirs.stores if x.where[1] != COUNTER]
        if s.verb == "OPEN" and (what := open_differs(self.tree, n, pages)):
            return what
        return self.stores_differ(said.stores, theirs) or ("" if s.verb == "WRITE" else self.runs_differ(said.runs, theirs))

    def written(self, s: Statement, n: Node) -> Outcomes | None:
        """The inner statements of a WRITE that has END-OF-PAGE or whose file has LINAGE; None for the others."""
        reader = Runs(s.head, self.names, set())
        reader.files = self.files
        name, record, *_ = (x for r in reader.write().runs for x in (r.given[0][1], *r.given[1:], None))
        if name in self.names.pages:
            way, lines = reader.advancing
            return tried(self.tree, n, self.names.pages[name], self.first_files[name], record or (), way == "after", lines)
        if any(b.condition == PAGE for b in s.branches):
            return tried_without_page(self.tree, n)
        return None
