"""Which statement each phrase, ELSE, WHEN and END-x belongs to.

The first reading calls itself for each nested statement. This one goes through the words once, with the list of the statements
that are still open: a phrase belongs to the innermost one that can have it and does not have it yet."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field

from cobolean.second_reading.grammar import CLOSED, CONDITIONS, EXITS, INLINE, ONE_KIND, OVERFLOW, SILENT, SPELLINGS, VERBS
from cobolean.second_reading.words import CannotRead, Cursor, Word


@dataclass
class Branch:
    """Statements inside a statement. `role`: THEN, ELSE, BODY, WHEN, ON or NOT; `tests`: the words of each WHEN that leads there."""

    role: str
    condition: str = ""
    tests: list[list[Word]] = field(default_factory=list)
    body: list[Statement] = field(default_factory=list)


@dataclass
class Statement:
    """`head`: the words before the first branch."""

    verb: str
    word: Word
    head: list[Word] = field(default_factory=list)
    branches: list[Branch] = field(default_factory=list)
    inline: bool = False
    skips: bool = False  # NEXT SENTENCE, with something after it in the sentence

    def has(self, role: str, condition: str) -> bool:
        return any(b.role == role and b.condition == condition for b in self.branches)

    def inner(self) -> Iterator[Statement]:
        """The statement and all those inside it."""
        yield self
        for b in self.branches:
            for s in b.body:
                yield from s.inner()


def find_skips(body: list[Statement], after: bool = False) -> None:
    """Tell the statements NEXT SENTENCE that skip something. `after`: the sentence goes on after `body`, or `body` runs again."""
    for s in reversed(body):
        s.skips = after and s.verb == "NEXT"
        for b in s.branches:
            find_skips(b.body, after or s.inline)
        after = after or s.verb not in SILENT


class SentenceReader:
    """Reads the statements up to a period."""

    def __init__(self, cursor: Cursor) -> None:
        self.c = cursor
        self.open: list[Statement] = []
        self.found: list[Statement] = []

    def read(self) -> list[Statement]:
        while not self.c.done and self.c.kind() != "dot":
            self.step()
        if any(s.inline for s in self.open):
            raise CannotRead(self.c.line, "PERFORM without END-PERFORM")
        self.c.i += 1
        find_skips(self.found)
        return self.found

    def step(self) -> None:
        """One word that starts something, or an operand of the statement being read."""
        c = self.c
        if c.see() in ("DFHRESP", "DFHVALUE") and c.see(1) == "(" and c.see(3) == ")":  # the name between the parentheses may be that of a verb
            for _ in range(4):
                self.operand()
        elif c.see() in VERBS and (c.see() != "NEXT" or c.see(1) == "SENTENCE"):
            self.start()
        elif c.see() == "ELSE":
            self.close_until(lambda s: s.verb == "IF" and not s.has("ELSE", ""), "ELSE")
            self.open[-1].branches.append(Branch("ELSE"))
            c.i += 1
        elif c.see() == "WHEN":
            self.when()
        elif c.see() in CLOSED:
            verb = CLOSED[c.see()]
            self.close_until(lambda s: s.verb == verb and (s.inline or verb != "PERFORM"), c.see())
            self.open.pop()
            c.i += 1
        elif phrase := self.phrase():
            self.condition(*phrase)
        elif c.see() == "THEN" and self.open and self.open[-1].verb == "IF" and not self.open[-1].branches:
            c.i += 1
        else:
            self.operand()

    def operand(self) -> None:
        word = self.c.take()
        if not self.open:
            raise CannotRead(word.line, f"{word.text} does not start a statement")
        last = self.open[-1]
        if last.branches and last.branches[-1].role == "WHEN" and not last.branches[-1].body:
            last.branches[-1].tests[-1].append(word)
        elif last.branches:
            raise CannotRead(word.line, f"{word.text} does not start a statement")
        else:
            last.head.append(word)

    # -- statements ------------------------------------------------------------------------------
    def start(self) -> None:
        """A new statement: it ends those before it that have no branch open."""
        c, word = self.c, self.c.take()
        while self.open and not self.receives(self.open[-1]):
            self.open.pop()
        s = Statement(word.text, word)
        (self.open[-1].branches[-1].body if self.open else self.found).append(s)
        self.open.append(s)
        if word.text == "EXEC":
            while c.see() != "END-EXEC":
                s.head.append(c.take())
            c.i += 1
        elif word.text == "USE":
            while c.kind() != "dot":
                s.head.append(c.take())
        elif word.text in ("EXIT", "NEXT") and c.see() in (*EXITS, "SENTENCE"):
            s.head.append(c.take())
            if c.see() == "CYCLE":
                s.head.append(c.take())
        elif word.text == "PERFORM":
            s.inline = self.performs_statements()
            while s.inline and c.see() in INLINE:
                s.head.append(c.take())
            if c.see() == "EXIT" and s.head and str(s.head[-1]) == "UNTIL":  # a loop that only EXIT PERFORM ends
                s.head.append(c.take())

    @staticmethod
    def receives(s: Statement) -> bool:
        """Whether the next statement is inside this one."""
        if not s.branches and (s.verb == "IF" or s.inline):
            s.branches.append(Branch("THEN" if s.verb == "IF" else "BODY"))
        return bool(s.branches)

    def performs_statements(self) -> bool:
        """PERFORM with its own statements, and not the name of a paragraph: `PERFORM N TIMES`, but `PERFORM P N TIMES`."""
        c, k = self.c, 1
        if c.see() in INLINE or c.see() in VERBS or c.see() == "END-PERFORM":
            return True
        if c.see() == "LENGTH" and c.see(1) == "OF":
            k = 3
        elif c.see() == "FUNCTION":
            k = 2
        while c.see(k) in ("OF", "IN"):
            k += 2
        if c.see(k) == "(":
            depth = 0
            while depth or c.see(k) == "(":
                depth += {"(": 1, ")": -1}.get(c.see(k), 0)
                k += 1
                if not c.kind(k):
                    break
        return c.see(k) == "TIMES"

    def close_until(self, wanted, what: str) -> None:
        """End the statements inside the one that `what` belongs to. The END-PERFORM of an inline PERFORM cannot be left out."""
        while self.open and not wanted(self.open[-1]):
            if self.open.pop().inline:
                raise CannotRead(self.c.line, f"{what} inside a PERFORM without END-PERFORM")
        if not self.open:
            raise CannotRead(self.c.line, f"{what} does not belong to any statement")

    # -- phrases ---------------------------------------------------------------------------------
    def when(self) -> None:
        self.close_until(lambda s: s.verb in ("EVALUATE", "SEARCH"), "WHEN")
        self.c.i += 1
        branches = self.open[-1].branches
        if not branches or branches[-1].role != "WHEN" or branches[-1].body:
            branches.append(Branch("WHEN"))
        branches[-1].tests.append([])

    def phrase(self) -> tuple[str, str, int] | None:
        """(ON or NOT, condition, number of words) of the phrase that starts here."""
        c, k = self.c, 0
        if c.see(-1) == "FROM":  # ACCEPT ... FROM ESCAPE KEY
            return None
        role = "NOT" if c.see() == "NOT" else "ON"
        k += role == "NOT"
        k += c.see(k) in ("ON", "AT")
        for spelling, condition in SPELLINGS.items():
            if tuple(c.see(k + n) for n in range(len(spelling))) == spelling:
                k += len(spelling)
                return role, condition, k + (condition == "INVALID KEY" and c.see(k) == "KEY")
        return None

    def condition(self, role: str, condition: str, length: int) -> None:
        def can_have(s: Statement) -> bool:
            kinds = {b.condition for b in s.branches if b.condition}
            if s.verb == "CALL" and role == "NOT" and condition == OVERFLOW:  # only ON OVERFLOW exists
                return False
            if s.verb in ONE_KIND and kinds - {condition}:
                return False
            return condition in CONDITIONS.get(s.verb, ()) and not s.has(role, condition)

        self.close_until(can_have, f"{'NOT ' if role == 'NOT' else ''}{condition}")
        self.open[-1].branches.append(Branch(role, condition))
        self.c.i += length
