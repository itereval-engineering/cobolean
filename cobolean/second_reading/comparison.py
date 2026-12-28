"""The second reading of a program against the tree of the first one, one statement at a time."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from itertools import pairwise

from cobolean.parser.trees import mark_of
from cobolean.second_reading.conditions import Conditions, evaluated
from cobolean.second_reading.grammar import SILENT
from cobolean.second_reading.meaning import same_condition
from cobolean.second_reading.operands import Names
from cobolean.second_reading.operations import Operations
from cobolean.second_reading.pages import Unlike
from cobolean.second_reading.statements import Branch, Statement
from cobolean.second_reading.tree import Node, Step, Tree, phrase_of
from cobolean.second_reading.words import Word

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


def ends_empty(body: list[Statement]) -> bool:
    """The last statement is an EVALUATE whose last WHEN has nothing to do: GnuCOBOL loses count of the WHEN around it."""
    last = body[-1] if body else None
    return last is not None and last.verb == "EVALUATE" and bool(last.branches) and (not last.branches[-1].body or ends_empty(last.branches[-1].body))


class Comparison:
    """Goes through both readings together."""

    def __init__(self, tree: Tree, names: Names, classes: set[str], operations: Operations) -> None:
        self.tree, self.names, self.classes, self.operations = tree, names, classes, operations

    def bodies(self, mine: list[Statement], theirs: list[Node]) -> None:
        nodes = list(theirs)
        for s in self.flattened(mine, {n.place: n for n in theirs}):
            if nodes and nodes[0].place == s.word.place:
                self.statement(s, nodes.pop(0))
            elif not self.nothing_to_do(s):
                raise Difference(s.word.line, f"{s.verb} is at another place, or missing")
        if nodes:
            line = nodes[0].made[0]
            raise Difference(getattr(mark_of(line), "line", 0), "a statement is inside another one, or not in the source")

    def nothing_to_do(self, s: Statement) -> bool:
        """Such as CORRESPONDING without any common name, a DISPLAY that only says what the next ACCEPT reads, or a declaration in SQL."""
        texts = [str(w) for w in s.head]
        if s.verb in SILENT:
            return not self.operations.must_leave(s)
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
                if s.verb == "EVALUATE" and self.goes_on_after(s, places[s.word.place]):
                    yield from self.flattened(self.choices(s)[1], places)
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
            self.evaluate(s, n)
        elif s.verb == "SEARCH":
            self.search(s, n)
        elif s.verb == "PERFORM":
            self.perform(s, n)
        elif s.verb == "WRITE":
            self.write(s, n)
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

    def goes_on(self, branch: Branch, n: Node) -> bool:
        """GnuCOBOL forgets to leave an EVALUATE after a WHEN that ends with one of these, when it does nothing: it tries the next ones."""
        last = branch.body[-1] if branch.body and not self.operations.ibm else None
        words = [str(w) for w in last.head] if last else []
        if not last or last.verb == "GO":
            return "DEPENDING" in words
        return last.verb == "EXIT" and (not words or words[0] == "PROGRAM" and all(x.place != last.word.place for _, x in n.inner))

    def goes_on_after(self, s: Statement, n: Node) -> bool:
        """Every WHEN goes on, so that the statements of WHEN OTHER follow the EVALUATE in the tree."""
        return all(self.goes_on(b, n) for _, b in self.choices(s)[0])

    def evaluate(self, s: Statement, n: Node) -> None:
        """Each WHEN is an IF of the tree. The next one is in its ELSE, or after it when the WHEN goes on."""
        arms, other = self.choices(s)
        if not self.operations.ibm and any(ends_empty(b.body) for b in s.branches[:-1]):
            raise Difference(s.word.line, "an EVALUATE that ends with an empty WHEN, inside another one")
        level, around = [x for x in n.made if x[0] == "if"], None
        for condition, branch in arms:
            if not level:
                raise Difference(branch.tests[0][0].line, "WHEN is missing")
            choice, *level = level
            self.agree(condition, choice[1], s.word.line)
            self.bodies(branch.body, self.inside(n, lambda way, c=choice: way[-1].through is c and way[-1].part == 2))
            if not self.goes_on(branch, n):
                if level:
                    raise Difference(s.word.line, "a WHEN is tried after another one")
                level, around = [x for x in choice[3] if x[0] == "if" and mark_of(x) is None], choice
            elif choice[3]:
                raise Difference(s.word.line, "a WHEN is not tried after another one")
        if level:
            raise Difference(s.word.line, "a WHEN is not in the source")
        if around:
            self.bodies(other, self.inside(n, lambda way: way[-1].through is around and way[-1].part == 3))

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

    def write(self, s: Statement, n: Node) -> None:
        """AT END-OF-PAGE. Without it, NOT AT END-OF-PAGE runs at the end of a page too."""
        try:
            found = self.operations.written(s, n)
        except Unlike:
            raise Difference(s.word.line, "the lines of the page are not the same") from None
        if found is None:
            return self.phrases(s, n)
        on, no = ([x for b in s.branches if b.role == role for x in b.body] for role in ("ON", "NOT"))
        with_end = any(b.role == "ON" for b in s.branches)
        reached = [(found.ends, on if with_end else no), (found.goes_on, no)]
        for nodes, body in reached:
            if nodes is not None:
                self.bodies(body, nodes)
        if found.has_page:
            self.bodies(on if with_end and found.ends is None else no if with_end and found.goes_on is None else [], found.never)
        elif found.never:
            raise Difference(s.word.line, "a statement never runs")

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
