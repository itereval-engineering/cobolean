"""Executes the SQL of a COBOL program on a database, through any Python connection with `?` parameters, and fills its SQLCA.

`COBOLEAN_DATABASE` says which one: `sqlite:/folder/file.db`, or `/folder/file.py:function`, a function that returns a connection.
An error whose SQLCODE is not known stops the program: no code is made up."""

from __future__ import annotations

import datetime
import importlib.util
import os
import re
import sqlite3
import sys
from collections.abc import Sequence
from decimal import ROUND_DOWN, Decimal
from pathlib import Path
from typing import Any

from cobolean import paths
from cobolean.migration.ledger import MigrationError

#: SQLSTATE -> SQLCODE of Db2, for connections that only give the first
CODES = {"23505": -803, "23503": -530, "23502": -407, "42704": -204, "42P01": -204, "40001": -911, "57033": -913}
OF_SQLITE = {
    "UNIQUE": (-803, "23505"),
    "FOREIGN KEY": (-530, "23503"),
    "NOT NULL": (-407, "23502"),
    "CHECK": (-545, "23513"),
    "no such table": (-204, "42704"),
}


#: a field to fill and its indicator, in a statement of `precompiling.py`
FILLED = r"\x03\d+\x02(?::\x03\d+\x02)?"


class Condition(Exception):
    """(SQLCODE, SQLSTATE) of a statement that failed: the program sees it."""


def _library() -> Any:
    """The numbers of COBOL, read and written by the library of the translations."""
    if "cobolrt" not in sys.modules:
        spec = importlib.util.spec_from_file_location("cobolrt", paths.PYTHON_RUNTIME / "cobolrt.py")
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        sys.modules["cobolrt"] = module
        spec.loader.exec_module(module)
    return sys.modules["cobolrt"]


def _kind(shape: Sequence[Any]) -> Any:
    return _library().Num(*shape[1:])


def value(shape: Sequence[Any], data: bytes) -> Any:
    """What a field holds: a number, or a text without the spaces that end a CHAR."""
    if shape[0] == "num":
        kind = _kind(shape)
        n = _library()._get_num(kind, data)
        return Decimal(n).scaleb(-kind.scale) if kind.scale else n
    if shape[0] == "varchar":
        size = value(shape[1], data[: shape[2]])
        return data[shape[2] :][:size].decode("latin-1")
    return data.decode("latin-1").rstrip(" ")


def number(shape: Sequence[Any], v: Any) -> bytes:
    """A number in a field. Decimals that do not fit are cut, as Db2 does; a whole part that does not fit is an error."""
    kind = _kind(shape)
    n = int((Decimal(format(v, ".15g") if isinstance(v, float) else str(v)) * 10**kind.scale).to_integral_value(ROUND_DOWN))
    room = 256**kind.size // (2 if kind.signed else 1) if kind.usage == "comp5" else 10**kind.digits
    if abs(n) >= room:
        raise Condition(-304, "22003")
    return _library()._put_num(kind, n)


def _written(v: Any) -> str:
    """Dates as Db2 gives them in the ISO format."""
    if isinstance(v, datetime.datetime):
        return v.strftime("%Y-%m-%d-%H.%M.%S.%f")
    return v.strftime("%H.%M.%S") if isinstance(v, datetime.time) else str(v)


def stored(shape: Sequence[Any], v: Any) -> tuple[bytes, int]:
    """The bytes of a value, and its length when a text had to be cut."""
    if shape[0] == "num":
        return number(shape, v), 0
    try:
        text = _written(v).encode("latin-1")
    except UnicodeEncodeError:
        raise MigrationError("the database holds a character that a COBOL field of one byte a character cannot") from None
    room = shape[-1]
    cut = len(text) if len(text) > room else 0
    head = number(shape[1], min(len(text), room)) if shape[0] == "varchar" else b""
    return head + text[:room].ljust(room), cut


def sqlca(area: Sequence[Sequence[Any]], code: int, state: str, rows: int, warning: bool) -> bytes:
    """The answer that every statement gives."""
    known = {"SQLCAID": "SQLCA", "SQLCABC": 136, "SQLCODE": code, "SQLERRML": 0, "SQLSTATE": state}
    known |= dict.fromkeys(["SQLWARN0", "SQLWARN1"], "W" * warning)
    out = bytearray(b" " * max(at + size * times for _, at, size, times, _ in area))
    for name, at, size, times, shape in area:
        for k in range(times):
            v = known.get(name, 0 if shape[0] == "num" else "")
            v = rows if name == "SQLERRD" and k == 2 else v
            out[at + k * size : at + (k + 1) * size] = stored(shape, v)[0]
    return bytes(out)


def _forms(sql: str) -> str:
    """The forms of Db2 that sqlite does not have."""
    spec = importlib.util.spec_from_file_location("answers", paths.PYTHON_RUNTIME / "answers.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.dialect(sql)


def connected() -> Any:
    """The connection that `COBOLEAN_DATABASE` names. A transaction begins with the first statement."""
    told = os.environ.get("COBOLEAN_DATABASE", "")
    kind, _, place = told.partition(":")
    if kind == "sqlite" and Path(place).is_absolute() and Path(place).is_file():
        return sqlite3.connect(place, isolation_level="DEFERRED")
    file, _, function = told.rpartition(":")
    if Path(file).is_absolute() and Path(file).is_file():
        spec = importlib.util.spec_from_file_location("cobolean_database", file)
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(module)
            return getattr(module, function)()
        except Exception as error:  # whatever the function of somebody else may raise
            raise MigrationError(f"no connection from {told}: {error}") from error
    raise MigrationError("this program uses SQL: set COBOLEAN_DATABASE to sqlite:/FOLDER/FILE.db, or to /FOLDER/FILE.py:FUNCTION")


class _Rows:
    """Rows that are already read."""

    def __init__(self, rows: list[Any]) -> None:
        self.rows = iter(rows)

    def fetchone(self) -> Any:
        """The next one, or None."""
        return next(self.rows, None)


class Database:
    """One connection, for one run of a program."""

    def __init__(self, connection: Any, held: Sequence[str]) -> None:
        self.connection, self.held = connection, held
        self.sqlite = isinstance(connection, sqlite3.Connection)
        self.cursors: dict[str, Any] = {}
        self.commits = 0
        if getattr(connection, "autocommit", False) is True or self.sqlite and connection.isolation_level is None:
            raise MigrationError("the connection to the database commits after each statement: nothing could be undone. Turn its autocommit off")

    def execute(self, statement: dict[str, Any], sent: list[bytes]) -> list[bytes | None]:
        """The new content of each field, then the SQLCA. A field that is not filled is None."""
        out: list[bytes | None] = [None] * len(statement["filled"])
        code, state, rows, warning = 0, "00000", 0, False
        try:
            row, rows = self._run(statement, sent)
            if row is None:
                code, state = 100, "02000"
            else:
                warning = self._fill(statement, row, out)
        except Condition as error:
            code, state = error.args
            out = [None] * len(out)
        return [*out, sqlca(statement["sqlca"], code, state, rows, warning)]

    def _asked(self, sql: str, args: list[Any]) -> Any:
        try:
            cursor = self.connection.cursor()
            cursor.execute(_forms(sql) if self.sqlite else sql, args)
            return cursor
        except Exception as error:
            raise self._condition(error, sql) from error

    def _condition(self, error: Exception, sql: str) -> Exception:
        """The SQLCODE of an error of the connection."""
        said, state = str(error), getattr(error, "sqlstate", None) or ""
        if m := re.search(r"SQLCODE\s*=\s*(-\d+)", said):
            told = re.search(r"SQLSTATE\s*=\s*(\w{5})", said)
            return Condition(int(m[1]), told[1] if told else state or "     ")
        if state in CODES:
            return Condition(CODES[state], state)
        if self.sqlite and (known := next((c for text, c in OF_SQLITE.items() if text in said), None)):
            return Condition(*known)
        return MigrationError(f"SQL: {said}, in {sql[:200]}. Its SQLCODE is not known, so the program is stopped")

    def _run(self, statement: dict[str, Any], sent: list[bytes]) -> tuple[Any, int]:
        """The row, or () when there is none to give, and the number of rows. (None, 0): not found."""
        sql, args = statement["sql"], []
        verb = sql.split()[0].upper()

        def param(m: re.Match) -> str:
            v = value(statement["sent"][int(m[1])], sent[int(m[1])])
            if m[2] and value(statement["sent"][int(m[2])], sent[int(m[2])]) < 0:
                v = None
            args.append(float(v) if self.sqlite and isinstance(v, Decimal) else v)
            return "?"

        def bound(text: str) -> str:
            return re.sub(r"\x01(\d+)\x02(?::\x01(\d+)\x02)?", param, text)

        if verb == "OPEN":
            name, query = sql[5:].split(" FOR ", 1)
            if name.upper() in self.cursors:
                raise Condition(-502, "24502")
            cursor = self._asked(bound(query), args)
            self.cursors[name.upper()] = _Rows(cursor.fetchall()) if self.sqlite else cursor  # sqlite: a later UPDATE would change what is read
            return (), 0
        if verb == "FETCH":
            name = re.sub(r"\s+INTO\s.*", "", sql, flags=re.S | re.I).split()
            if len(name) > 3 or len(name) == 3 and name[1].upper() not in ("NEXT", "FROM"):
                raise MigrationError(f"SQL: {sql[:60]}: only the next row can be fetched")
            if name[-1].upper() not in self.cursors:
                raise Condition(-501, "24501")
            row = self.cursors[name[-1].upper()].fetchone()
            return row, int(row is not None)
        if verb == "CLOSE":
            if self.cursors.pop(sql.split()[1].upper(), None) is None:
                raise Condition(-501, "24501")
            return (), 0
        if verb in ("COMMIT", "ROLLBACK"):
            self.end(verb == "COMMIT")
            return (), 0
        return self._other(verb, sql, bound, args)

    def _other(self, verb: str, sql: str, bound: Any, args: list[Any]) -> tuple[Any, int]:
        if verb == "SET":
            sql = "SELECT " + sql[4:].split("=", 1)[1] if self.sqlite else "VALUES " + sql[4:].split("=", 1)[1]
        cursor = self._asked(bound(re.sub(rf"\bINTO\s+{FILLED}(\s*,\s*{FILLED})*", "", sql)), args)
        if verb in ("SELECT", "WITH", "VALUES", "SET"):
            found = cursor.fetchmany(2)
            if len(found) > 1:
                raise Condition(-811, "21000")
            return (found[0], 1) if found else (None, 0)
        if verb not in ("INSERT", "UPDATE", "DELETE", "MERGE"):
            return (), 0
        return ((), cursor.rowcount) if cursor.rowcount else (None, 0)

    def _fill(self, statement: dict[str, Any], row: Sequence[Any], out: list[bytes | None]) -> bool:
        """Put the columns in the fields. True if a text was cut."""
        warned = False
        places = re.findall(r"\x03(\d+)\x02(?::\x03(\d+)\x02)?", statement["sql"]) if row else []
        if len(places) != len(row):
            raise MigrationError(f"SQL: {len(row)} columns for {len(places)} fields in {statement['text'][4:60]}")
        for (at, null), v in zip(places, row, strict=True):
            if v is None and not null:
                raise Condition(-305, "22002")
            cut = 0
            if v is not None:
                out[int(at)], cut = stored(statement["filled"][int(at)], v)
                warned |= bool(cut)
            if null:
                out[int(null)] = number(statement["filled"][int(null)], -1 if v is None else cut)
        return warned

    def end(self, good: bool) -> None:
        """Commit, or undo. Only the cursors WITH HOLD stay open after a commit."""
        try:
            (self.connection.commit if good else self.connection.rollback)()
        except Exception as error:
            raise self._condition(error, "COMMIT" if good else "ROLLBACK") from error
        self.commits += good
        self.cursors = {n: c for n, c in self.cursors.items() if good and n in self.held}
