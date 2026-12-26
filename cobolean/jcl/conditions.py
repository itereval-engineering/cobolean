"""COND, and the expression of IF."""

from __future__ import annotations

import re
from collections.abc import Callable

from cobolean.jcl.model import Cond, Expr, Refused, Test
from cobolean.jcl.statements import inside, pieces

OPS = ("GT", "GE", "EQ", "LT", "LE", "NE")
SIGNS = {">": "GT", "<": "LT", "=": "EQ", ">=": "GE", "<=": "LE", "¬=": "NE", "!=": "NE", "¬>": "LE", "¬<": "GE", "NG": "LE", "NL": "GE"}
SIGNS |= {op: op for op in OPS}

#: the name of a step as written -> its name in the job
Find = Callable[[str, int], str]


def _code(text: str, line: int) -> int:
    if not text.isdigit() or int(text) > 4095:
        raise Refused(f"return code {text}", line)
    return int(text)


def cond(text: str | None, line: int, find: Find | None) -> Cond:
    """COND=(4,LT), COND=((0,NE,STEP1),EVEN), COND=ONLY... `find` is None for the COND of the job."""
    if not text:
        return Cond()
    parts = pieces(inside(text), line)
    if parts and parts[0].isdigit():
        parts = [f"({','.join(parts)})"]
    tests, after = [], ""
    for p in parts:
        if p in ("EVEN", "ONLY") and find and not after:
            after = p
            continue
        code, op, step, *more = [*pieces(inside(p), line), "", "", ""]
        if op not in OPS or any(more) or step and not find:
            raise Refused(f"COND={text}", line)
        tests.append(Test(_code(code, line), op, find(step, line) if step and find else ""))
    if len(tests) > 8:
        raise Refused("COND with more than 8 tests", line)
    return Cond(tuple(tests), after)


WORDS = re.compile(r"\s*(>=|<=|¬=|!=|¬>|¬<|[()=<>&|¬!]|[A-Z0-9@#$.]+)")


class _Reader:
    def __init__(self, text: str, line: int, find: Find) -> None:
        text = text.replace("\xac", "¬").replace("^", "¬").rstrip()
        self.words, at = [], 0
        while at < len(text):
            m = WORDS.match(text, at)
            if not m:
                raise Refused(f"IF {text}", line)
            self.words.append(m.group(1))
            at = m.end()
        self.text, self.line, self.find, self.i = text, line, find, 0

    def at(self, *words: str) -> bool:
        return self.i < len(self.words) and self.words[self.i] in words

    def take(self, *words: str) -> bool:
        found = self.at(*words)
        self.i += found
        return found

    def bad(self) -> Refused:
        return Refused(f"IF {self.text}", self.line)

    def next(self) -> str:
        if self.i >= len(self.words):
            raise self.bad()
        self.i += 1
        return self.words[self.i - 1]

    def either(self) -> Expr:
        e = self.both()
        while self.take("OR", "|"):
            e = Expr("or", of=(e, self.both()))
        return e

    def both(self) -> Expr:
        e = self.one()
        while self.take("AND", "&"):
            e = Expr("and", of=(e, self.one()))
        return e

    def one(self) -> Expr:
        if self.take("NOT", "¬", "!"):
            return Expr("not", of=(self.one(),))
        if self.take("("):
            e = self.either()
            if not self.take(")"):
                raise self.bad()
            return e
        *step, word = self.next().split(".")
        name = self.find(".".join(step), self.line) if step else ""
        if word == "RC":
            op = SIGNS.get(self.next())
            if not op:
                raise self.bad()
            return Expr("rc", name, op, _code(self.next(), self.line))
        if word in ("ABEND", "RUN") and (name or word == "ABEND"):
            e = Expr(word.lower(), name)
            if self.take("=", "EQ"):
                value = self.next()
                if value not in ("TRUE", "FALSE"):
                    raise self.bad()
                return e if value == "TRUE" else Expr("not", of=(e,))
            return e
        raise self.bad()


def expression(text: str, line: int, find: Find) -> Expr:
    """The test of an IF statement."""
    r = _Reader(text, line, find)
    e = r.either()
    if r.i < len(r.words):
        raise r.bad()
    return e
