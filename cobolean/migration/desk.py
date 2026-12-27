"""Answers the EXEC SQL of a run, and keeps each statement with its answer: the tape.

The database works once. The first program to run asks it; the other one receives the same answers from the tape, as long as it
sends the same statements with the same values in the same order. This is what the proof says of the two programs: whatever the
answers are, they ask the same things."""

from __future__ import annotations

import os
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Any, BinaryIO, TypeVar

from cobolean.migration.database import Database
from cobolean.migration.ledger import MigrationError

#: [statement, [values sent], [answers, or None for a field that does not change]], as text: one character is one byte
Asked = list[Any]
T = TypeVar("T")


def _text(data: bytes | None) -> str | None:
    return None if data is None else data.decode("latin-1")


class Desk:
    """`tape`: the answers to give first. `database`: what answers after them, if anything does."""

    def __init__(self, build: dict[str, Any], tape: list[Asked], database: Database | None = None) -> None:
        self.statements = build["sql"]["statements"]
        self.by_text = {s["text"]: s for s in self.statements}
        self.tape, self.database = tape, database
        self.asked: list[Asked] = []
        self.kept = 0  # the statements up to the last COMMIT, which nobody can undo
        self.holding = False  # a cursor stayed open after that COMMIT
        self.refused: MigrationError | None = None  # the database could not answer
        self.apart = False  # what was asked is not what is on the tape

    def answer(self, statement: dict[str, Any], sent: list[bytes]) -> list[bytes | None] | None:
        """None: no answer can be given."""
        now: Asked = [statement["text"], [_text(x) for x in sent], None]
        n = len(self.asked)
        self.asked.append(now)
        if n < len(self.tape):
            if self.tape[n][:2] != now[:2]:
                self.apart = True
                return None
            now[2] = self.tape[n][2]
            return [None if x is None else x.encode("latin-1") for x in now[2]]
        if self.database is None:
            self.apart = True
            return None
        try:
            found = self.database.execute(statement, sent)
        except Exception as error:  # whatever a connection may raise: the program must not go on without an answer
            self.refused = error if isinstance(error, MigrationError) else MigrationError(f"SQL: {error}, in {statement['text'][4:200]}")
            return None
        now[2] = [_text(x) for x in found]
        if statement["sql"].split()[0].upper() == "COMMIT":
            self.kept, self.holding = len(self.asked), bool(self.database.cursors)
        return found

    def _serve(self, coming: BinaryIO, going: BinaryIO) -> None:
        while line := coming.readline():
            kind, what, *sizes = line.decode("latin-1").split()
            if kind == "S":  # the COBOL: a number, and all the fields
                statement = self.statements[int(what) - 1]
            else:
                text = coming.read(int(what)).decode("latin-1")
                statement = self.by_text.get(text) or {"text": text, "sql": text, "sent": [], "filled": []}
            fields = [coming.read(int(size)) for size in sizes]
            if kind == "T" and statement["text"] not in self.by_text:
                self.asked.append([statement["text"], [_text(x) for x in fields], None])
                self.apart, found = True, None
            else:
                found = self.answer(statement, fields[: len(statement["sent"])])
            try:
                if found is None:
                    going.write(b"X\n")
                else:
                    sizes = [b"-" if x is None else b"%d" % len(x) for x in found]
                    if kind == "S":  # the fields that were sent come first, and do not change
                        sizes = [b"-"] * len(statement["sent"]) + sizes
                    going.write(b" ".join([b"A", *sizes]) + b"\n" + b"".join(x for x in found if x is not None))
                going.flush()
            except BrokenPipeError:
                pass

    def around(self, run: Callable[[tuple[int, int]], T]) -> T:
        """Run a program that receives these two pipes, and answer until it ends."""
        to_program, from_program = os.pipe(), os.pipe()
        theirs = (to_program[0], from_program[1])

        def started() -> T:
            try:
                return run(theirs)
            finally:
                for end in theirs:
                    os.close(end)

        with ThreadPoolExecutor(1) as pool:
            done = pool.submit(started)
            with os.fdopen(to_program[1], "wb") as going, os.fdopen(from_program[0], "rb") as coming:
                self._serve(coming, going)
            return done.result()
