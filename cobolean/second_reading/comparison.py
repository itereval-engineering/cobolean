"""The second reading of a program against the tree of the first one, one statement at a time."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from itertools import pairwise

from cobolean.parser.trees import mark_of
from cobolean.second_reading.conditions import Conditions, evaluated
from cobolean.second_reading.meaning import same_condition
from cobolean.second_reading.operands import Names
from cobolean.second_reading.operations import Operations
from cobolean.second_reading.statements import Branch, Statement
from cobolean.second_reading.tree import Node, Step, Tree, phrase_of
from cobolean.second_reading.words import Word

#: statements that may leave nothing in the tree: they do nothing, or nothing here
SILENT = {"CONTINUE", "EXIT", "READY", "RESET", "ENTRY", "NEXT", "USE", "COMMIT"}
#: statements whose phrase NOT ON EXCEPTION always runs, so that the tree has its statements just after
NEVER_FAILS = {"DISPLAY"}
LOOPS = ("UNTIL", "VARYING", "TIMES", "FOREVER")


class Difference(Exception):
    """The two readings do not say the same."""

    def __init__(self, line: int, what: str) -> None:
        super().__init__(what)
        self.line, self.what = line, what


def glue(made: list[tuple]) -> Iterator[tuple]:
    """What the statement gave itself, at any depth, without the statements of the source that are inside."""
    for s in made:
        yield s
        for x in s:
            if isinstance(x, list):
                yield from glue([y for y in x if mark_of(y) is None])


class Comparison:
    """Goes through both readings together."""

    def __init__(self, tree: Tree, names: Names, classes: set[str], operations: Operations) -> None:
        self.tree, self.names, self.classes, self.operations = tree, names, classes, operations

    def bodies(self, mine: list[Statement], theirs: list[Node]) -> None:
        nodes = list(theirs)
        for s in self.flattened(mine, {n.place: n for n in theirs}):
            if nodes and nodes[0].place == s.word.place:
                self.statement(s, nodes.pop(0))
            elif s.verb not in SILENT and not self.nothing_to_do(s):
                raise Difference(s.word.line, f"{s.verb} is at another place, or missing")
        if nodes:
            line = nodes[0].made[0]
            raise Difference(getattr(mark_of(line), "line", 0), "a statement is inside another one, or not in the source")

    def nothing_to_do(self, s: Statement) -> bool:
        """CORRESPONDING without any common name, a DISPLAY that only says what the next ACCEPT reads, or a declaration in SQL."""
        texts = [str(w) for w in s.head]
        if s.verb == "GO" and texts in ([], ["TO"]):  # its target comes from ALTER only
            return True
        if s.verb == "EXEC":
            return texts[0] == "SQL" and s.head[1].text.split()[0].upper() in ("DECLARE", "WHENEVER")
        return s.verb == "MOVE" and texts[0] in ("CORRESPONDING", "CORR") or s.verb == "DISPLAY" and texts[-2:] == ["UPON", "ENVIRONMENT-NAME"]

    def never_fails(self, s: Statement) -> bool:
        return s.verb in NEVER_FAILS or s.verb == "CALL" and self.operations.system_routine(s)

    def flattened(self, body: list[Statement], places: dict[int, Node]) -> Iterator[Statement]:
        """The statements, with those of a PERFORM that is no loop, or of an EVALUATE that has no choice, in their place."""
        for s in body:
            if s.word.place in places:
                yield s
                if self.never_fails(s) and not places[s.word.place].inner:
                    yield from self.flattened([x for b in s.branches if b.role == "NOT" for x in b.body], places)
            elif s.verb == "PERFORM" and s.inline and not s.head:
                yield from self.flattened(s.branches[0].body if s.branches else [], places)
            elif s.verb == "EVALUATE":
                arms, other = self.choices(s)
                if arms:
                    yield s
                else:
                    yield from self.flattened(other, places)
            else:
                yield s

    # -- one statement ---------------------------------------------------------------------------
    def statement(self, s: Statement, n: Node) -> None:
        if s.verb == "IF":
            self.if_statement(s, n)
        elif s.verb == "EVALUATE":
            arms, other = self.choices(s)
            self.chain(s, n, next(x for x in n.made if x[0] == "if"), arms, other)
        elif s.verb == "SEARCH":
            self.search(s, n)
        elif s.verb == "PERFORM":
            self.perform(s, n)
        else:
            self.phrases(s, n)
        if what := self.operations.difference(s, n):
            raise Difference(s.word.line, f"{s.verb}: {what} is not the same")

    def inside(self, n: Node, wanted: Callable[[tuple[Step, ...]], bool]) -> list[Node]:
        return [x for way, x in n.inner if wanted(way)]

    def test(self, words: list[Word], theirs: tuple, line: int) -> None:
        self.agree(Conditions(words, self.names, self.classes).whole(), theirs, line)

    def agree(self, mine: tuple, theirs: tuple, line: int) -> None:
        if not same_condition(mine, self.tree.condition(theirs)):
            raise Difference(line, "a condition is not the same")

    def if_statement(self, s: Statement, n: Node) -> None:
        if len(n.made) != 1 or n.made[0][0] != "if":
            raise Difference(s.word.line, "IF is not a choice")
        self.test(s.head, n.made[0][1], s.word.line)
        for role, part in (("THEN", 2), ("ELSE", 3)):
            body = [x for b in s.branches if b.role == role for x in b.body]
            self.bodies(body, self.inside(n, lambda way, part=part: way[0].part == part))

    def choices(self, s: Statement) -> tuple[list[tuple[tuple, Branch]], list[Statement]]:
        """The conditions and the statements of EVALUATE, up to a WHEN that always holds, and the statements of this one."""
        arms = []
        for b in s.branches:
            condition = evaluated(s.head, b.tests, self.names, self.classes)
            if condition is None:
                return arms, b.body
            arms.append((condition, b))
        return arms, []

    def chain(self, s: Statement, n: Node, choice: tuple, arms: list[tuple[tuple, Branch]], other: list[Statement] | None) -> None:
        """IF ... ELSE IF ... in the tree. `other`: what the last ELSE holds, None when it is not of the source."""
        for k, (condition, branch) in enumerate(arms):
            if choice[0] != "if":
                raise Difference(branch.tests[0][0].line, "WHEN is missing")
            self.agree(condition, choice[1], s.word.line)
            self.bodies(branch.body, self.inside(n, lambda way, c=choice: way[-1].through is c and way[-1].part == 2))
            if k < len(arms) - 1:
                choice = next((x for x in choice[3] if x[0] == "if" and mark_of(x) is None), ("",))
        if other is not None:
            self.bodies(other, self.inside(n, lambda way: way[-1].through is choice and way[-1].part == 3))

    def search(self, s: Statement, n: Node) -> None:
        loop = next(x for x in n.made if x[0] == "while")
        tests = [x for x in loop[3] if x[0] == "if"]
        end = [x for b in s.branches if b.role == "ON" for x in b.body]
        self.bodies(end, self.inside(n, lambda way: way[-1].through is tests[0]))
        arms = [(evaluated([Word("TRUE", 0, "word", 0)], b.tests, self.names, self.classes) or (), b) for b in s.branches if b.role == "WHEN"]
        self.chain(s, n, tests[1], arms, None)

    def phrases(self, s: Statement, n: Node) -> None:
        """[NOT] ON SIZE ERROR and the like."""
        if self.never_fails(s) and not n.inner:
            return
        for role in ("ON", "NOT"):
            body = [x for b in s.branches if b.role == role and not self.operations.never_runs(s, b) for x in b.body]
            self.bodies(body, self.inside(n, lambda way, role=role: phrase_of(way) == role))

    # -- loops -----------------------------------------------------------------------------------
    def perform(self, s: Statement, n: Node) -> None:
        body = [x for b in s.branches for x in b.body]
        self.bodies(body, [x for _, x in n.inner])
        texts = [str(w) for w in s.head]
        after = any(pair == ("TEST", "AFTER") for pair in pairwise(texts))
        wanted = [self.condition_of(x) for x in until(s.head)]
        found = [(c, last) for c, last in ((self.tree.condition(c), last) for c, last in ends(n.made)) if not self.is_added(c)]
        if len(wanted) != len(found) or not all(same_condition(a, b) for a, (b, _) in zip(wanted, found, strict=True)):
            raise Difference(s.word.line, "the end of a loop is not the same")
        if any(last != after for _, last in found):
            raise Difference(s.word.line, "TEST BEFORE or AFTER is not the same")

    def is_added(self, c: tuple) -> bool:
        """A test on a field that the first reading adds."""
        return c[0] == "relation" and c[2][0] == "field" and self.names.is_added(c[2][1])

    def condition_of(self, words: list[Word]) -> tuple:
        return Conditions(words, self.names, self.classes).whole()


def until(head: list[Word]) -> list[list[Word]]:
    """The words of each UNTIL, the outer loop first."""
    found: list[list[Word]] = []
    reading = False
    for w in head:
        if str(w) in ("UNTIL", "AFTER", "VARYING"):
            reading = str(w) == "UNTIL"
            if reading:
                found.append([])
        elif reading:
            found[-1].append(w)
    return [x for x in found if [str(w) for w in x] != ["EXIT"]]


def ends(made: list[tuple]) -> Iterator[tuple[tuple, bool]]:
    """(condition, whether it is tested after the statements) for those that leave the loops of the tree, the outer loop first, even if the test comes after the inner loop."""
    for s in glue(made):
        if s[0] == "while":
            if s[2] is not None:
                yield s[2], False
            own = [x for x in s[3] if mark_of(x) is None]
            yield from ((x[1], True) for x in own if x[0] == "if" and x[2] == [("break",)] and not x[3])
