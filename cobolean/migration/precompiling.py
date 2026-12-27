"""The original COBOL with EXEC SQL, made ready for GnuCOBOL: each statement becomes a CALL that asks `desk.py`.

This is the work of a precompiler. The statements are cut from the source here, and must be those that the translator read. Which
fields a statement sends and which ones it fills is decided by the same table for both (`cobolean/host_variables.py`)."""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from cobolean.copying import INCLUDE
from cobolean.embedded import Command
from cobolean.host_variables import HostVariables, is_text
from cobolean.library import SUPPLIED, find_copy
from cobolean.loading import ReadOptions, load, tokens
from cobolean.migration.ledger import MigrationError
from cobolean.parser import Program
from cobolean.parser.model import Item
from cobolean.source import Unsupported, read
from cobolean.source_format import free_format
from cobolean.sql_text import sql_text

START = re.compile(r"\bEXEC(?:UTE)?\s+SQL\b", re.I)
END = re.compile(r"\bEND-EXEC\b", re.I)
CURSOR = re.compile(r"DECLARE\s+(\S+)\s+((?:\w+\s+)*?CURSOR\b.*?\bFOR)\s+(.*)$", re.I | re.S)
DECLARED = re.compile(r"(BEGIN|END)\s+DECLARE\s+SECTION$|DECLARE\s+\S+\s+(TABLE|STATEMENT)\b", re.I)
WHENEVER = re.compile(r"WHENEVER\s+(NOT\s+FOUND|SQLERROR|SQLWARNING)\s+(CONTINUE|GO\s*TO\s+:?\s*(\S+))$", re.I)
TESTS = {
    "SQLERROR": "SQLCODE < 0",
    "NOT FOUND": "SQLCODE = 100",
    "SQLWARNING": "(SQLCODE > 0 AND SQLCODE NOT = 100) OR SQLWARN0 = 'W'",
}
#: statements whose effect does not end with the transaction, or that need another connection
REFUSED = {"CONNECT", "DISCONNECT", "RELEASE", "SAVEPOINT", "CALL", "PREPARE", "EXECUTE", "GET"}


@dataclass
class Precompiled:
    """The sources for GnuCOBOL, and the statements that they number."""

    sources: dict[Path, str] = field(default_factory=dict)
    copybooks: dict[str, str] = field(default_factory=dict)
    statements: list[dict[str, Any]] = field(default_factory=list)
    held: list[str] = field(default_factory=list)  # cursors WITH HOLD


def uses_sql(source: Path, options: ReadOptions) -> bool:
    """EXEC SQL in the program, or in one of its copybooks."""
    return any(t.kind == "sql" for t in tokens(source, options))


def _shape(item: Item) -> list[Any]:
    """How to read the bytes of a field: a number, a VARCHAR or a text."""
    if item.kind[0] == "num":
        return list(item.kind)
    if item.kind[0] == "group" and is_text(item) and len(item.children) == 2 and item.children[0].kind[0] == "num":
        return ["varchar", list(item.children[0].kind), item.children[0].size, item.children[1].size]
    return ["text", item.size]


def _area(item: Item) -> list[Any]:
    """The SQLCA of the program: [name, place, size, how many times, shape] of each field."""
    found, at = [], 0
    if not item.children:
        return [[item.cob, 0, item.size, 1, _shape(item)]]
    for c in item.children:
        inside = _area(c) if c.children else [[c.cob, 0, c.size, max(1, c.occurs), _shape(c)]]
        found += [[name, at + place, *rest] for name, place, *rest in inside]
        at += c.size * max(1, c.occurs)
    return found


class _Marked(Command):
    """The places of the fields between control characters: `A <0` may also be a comparison with zero."""

    def send(self, e: tuple) -> str:
        """A value that the statement receives."""
        return super().send(e).replace("<", "\x01") + "\x02"

    def fill(self, e: tuple) -> str:
        """A field that the answer fills."""
        return super().fill(e).replace(">", "\x03") + "\x02"


class _Fields(HostVariables):
    """Finds the fields of a program that is already read."""

    def __init__(self, program: Program) -> None:
        self.items = [i for i in program.all if i.section != "INDEX"]

    def resolve(self, name: str, within: Sequence[str], line: int) -> Item:
        """The field `name` of the groups `within`."""
        found = [i for i in self.items if i.cob == name and all(g in [p.cob for p in i.chain()] for g in within)]
        if len(found) != 1:
            raise MigrationError(f"line {line}: EXEC SQL names {name}, which {'is not declared' if not found else 'has two meanings'}")
        return found[0]


class _Source:
    """One source, statement after statement in the order of the text."""

    def __init__(self, source: Path, options: ReadOptions, done: Precompiled) -> None:
        program, refusals = load(source, options)
        if program is None or refusals:
            raise MigrationError(f"{source.name}: {'; '.join(map(str, refusals[:3]))}")
        self.source, self.options, self.done, self.fields = source, options, done, _Fields(program)
        self.cursors: dict[str, str] = {}
        self.whenever: dict[str, str | None] = {}
        self.sqlca = next((i for i in program.items if i.cob in ("SQLCA", "SQLCODE")), None)
        self.seen: list[str] = []

    def name(self, load_of: tuple) -> str:
        """`("load", "ref", name, subscripts)` as COBOL writes it."""
        item = next(i for i in self.fields.items if i.name == load_of[2])
        names = [item.cob, *(p.cob for p in item.chain())]
        if "FILLER" in names[:1]:
            raise MigrationError(f"{self.source.name}: a FILLER in a host structure")
        subscript = f" ({', '.join(str(s[1]) for s in load_of[3])})" if load_of[3] else ""
        return "\n               OF ".join(n for n in names if n != "FILLER") + subscript

    def executed(self, sql: str, line: int) -> list[str]:
        """A statement that asks something of the database."""
        verb = re.match(r"\w*", sql)[0].upper()  # ty: ignore[not-subscriptable]
        if verb in REFUSED or "CURRENT OF" in sql.upper():
            raise MigrationError(f"{self.source.name}, line {line}: EXEC SQL {verb} in a program that moves is not supported")
        if m := re.match(r"OPEN\s+(\S+)$", sql, re.I):
            sql = f"OPEN {m[1]} FOR {self.cursors.get(m[1].upper(), '')}"
        if self.sqlca is None:
            raise MigrationError(f"{self.source.name}: EXEC SQL without SQLCA")
        command = Command()
        try:
            text = "SQL " + self.fields.host_variables(command, verb, sql, line)
            marked = self.fields.host_variables(_Marked(), verb, sql, line)
        except Unsupported as refusal:
            raise MigrationError(f"{self.source.name}: {refusal}") from None
        shapes = [[_shape(next(i for i in self.fields.items if i.name == a[2])) for a in side] for side in (command.sent, command.areas)]
        self.done.statements.append({"text": text, "sql": marked, "sent": shapes[0], "filled": shapes[1], "sqlca": _area(self.sqlca)})
        given = [f"               {self.name(a)}" for a in (*command.sent, *command.areas)]
        call = f"           CALL 'cobolean_sql' USING BY CONTENT '{len(self.done.statements)}'"
        lines = [call, "               BY REFERENCE RETURN-CODE", *given, f"               {self.sqlca.cob}", "           END-CALL"]
        lines += [f"           IF {TESTS[event]}\n               GO TO {label}\n           END-IF" for event in TESTS if (label := self.whenever.get(event))]
        return lines

    def statement(self, sql: str, line: int, procedure: bool) -> list[str]:
        """What GnuCOBOL reads instead."""
        if m := INCLUDE.fullmatch(sql):
            self.copybook(m[1])
            return [f"           COPY {m[1]}."]
        self.seen.append(sql)
        nothing = ["           CONTINUE"] * procedure
        if m := CURSOR.match(sql):
            self.cursors[m[1].upper()] = m[3]
            if re.search(r"\bWITH\s+HOLD\b", m[2], re.I) and m[1].upper() not in self.done.held:
                self.done.held.append(m[1].upper())
            return nothing
        if m := WHENEVER.match(sql):
            self.whenever[re.sub(r"\s+", " ", m[1].upper())] = m[3] and m[3].upper()
            return nothing
        if DECLARED.match(sql) or not procedure:
            return nothing
        return self.executed(sql, line)

    def copybook(self, name: str) -> None:
        """A copybook may hold the declaration of a table, that GnuCOBOL does not know."""
        found = find_copy(name, [self.source.parent, *self.options.copybooks]) or SUPPLIED / f"{name.upper()}.cpy"
        if not found.exists():
            raise MigrationError(f"{self.source.name}: copybook {name} is not found")
        text = read(found, False)
        for m in re.finditer(r"\bCOPY\s+[\"']?([\w$#@-]+)", text, re.I):
            self.copybook(m[1])
        self.done.copybooks[f"{name}.cpy"] = self.text(text, free_format(read(self.source, False)), None)

    def text(self, text: str, free: bool, procedure: bool | None = False) -> str:
        """The whole text, with each statement replaced. `procedure` is None in a copybook, which holds declarations only."""
        out, lines, k = [], text.split("\n"), 0
        while k < len(lines):
            line = _code(lines[k], free)
            if procedure is False and re.match(r"\s*PROCEDURE\s+DIVISION\b", line, re.I):
                procedure = True
            m = _start(line)
            if not m:
                out.append(lines[k])
                k += 1
                continue
            first, parts, rest = k, [], line[m.end() :]
            while not (end := END.search(rest)):
                parts.append(rest)
                k += 1
                if k == len(lines):
                    raise MigrationError(f"{self.source.name}, line {first + 1}: EXEC SQL without END-EXEC")
                rest = _code(lines[k], free)
            sql = sql_text("\n".join([*parts, rest[: end.start()]]), first + 1)
            if procedure is None and not DECLARED.match(sql) and not CURSOR.match(sql):
                raise MigrationError(f"{self.source.name}: a copybook with EXEC SQL {sql[:20]}")
            new, after = self.statement(sql, first + 1, bool(procedure)), rest[end.end() :]
            if not procedure or new[-1].endswith("."):
                after = re.sub(r"^(\s*)\.", r"\1 ", after)
            margin = " " * 7 * (not free)
            out += [*([margin + line[: m.start()]] if line[: m.start()].strip() else []), *new]
            # what follows keeps its columns, and may hold another statement
            lines[k] = margin + " " * (len(_code(lines[k], free)) - len(after)) + after
            k += not after.strip()
        return "\n".join(out)


def _code(line: str, free: bool) -> str:
    """The part of a line that is COBOL: nothing for a comment."""
    if free:
        return "" if line.lstrip().startswith("*>") else line
    return "" if line[6:7] in ("*", "/") else line[7:72]


def _start(line: str) -> re.Match[str] | None:
    """The first EXEC SQL that is neither in a text nor in a comment at the end of the line."""
    hidden = [m.span() for m in re.finditer(r"'[^']*'|\"[^\"]*\"|\*>.*", line)]
    return next((m for m in START.finditer(line) if not any(a <= m.start() < b for a, b in hidden)), None)


def precompiled(sources: Sequence[Path], options: ReadOptions) -> Precompiled:
    """The sources of a program, each with its copybooks."""
    done = Precompiled()
    for source in sources:
        if not uses_sql(source, options):
            continue
        one = _Source(source, options, done)
        text = read(source, False)
        done.sources[source] = one.text(text, free_format(text))
        theirs = [t.text for t in tokens(source, options) if t.kind == "sql"]
        if sorted(theirs) != sorted(one.seen):
            raise MigrationError(f"{source.name}: its EXEC SQL statements are not cut in the same way by the translator")
    shapes: dict[str, Any] = {}
    for s in done.statements:
        if shapes.setdefault(s["text"], s) != s:
            raise MigrationError(f"the statement {s['text'][4:60]}... is written twice with fields of other kinds: give one of them another form")
    return done
