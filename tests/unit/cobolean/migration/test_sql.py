"""The precompiler of the reference, and the values that go between COBOL fields and a database."""

import datetime
import sqlite3
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from cobolean.loading import ReadOptions
from cobolean.migration.database import Condition, Database, number, stored, value
from cobolean.migration.ledger import MigrationError
from cobolean.migration.precompiling import precompiled

PACKED, SMALL = ["num", 5, 2, True, "comp3"], ["num", 4, 0, True, "comp5"]
VARYING = ["varchar", SMALL, 2, 5]
SQLCA: list[Any] = [["SQLCODE", 0, 4, 1, ["num", 9, 0, True, "comp5"]], ["SQLERRD", 4, 4, 6, ["num", 9, 0, True, "comp5"]], ["SQLSTATE", 28, 5, 1, ["text", 5]]]
FREE = """identification division.
program-id. SHORT.
data division.
working-storage section.
exec sql include SQLCA end-exec.
01 A pic s9(4) comp-5.
01 G. 05 B pic x(3). 05 C pic x(3).
procedure division.
main-p.
    display 'EXEC SQL here'. *> EXEC SQL there
    if A = 0 exec sql select X, Y, Z into :A, :G from T where X <0 or X = :A end-exec else exec sql commit end-exec end-if.
    {more}
    goback.
"""


def test_a_statement_is_cut_where_it_begins_and_ends(tmp_path: Path) -> None:
    """In the middle of a line, in free format, with a comparison that looks like a place for a field."""
    source = tmp_path / "SHORT.cbl"
    source.write_text(FREE.format(more=""), encoding="ascii")
    done = precompiled([source], ReadOptions())
    assert [s["text"] for s in done.statements] == ["SQL select X, Y, Z into >0, >1, >2 from T where X <0 or X = <0", "SQL commit"]
    assert "X <0 or X = \x010\x02" in done.statements[0]["sql"]
    text = done.sources[source]
    assert "display 'EXEC SQL here'. *> EXEC SQL there" in text and "OF G" in text
    assert text.count("CALL 'cobolean_sql'") == 2


@pytest.mark.parametrize("statement", ["exec sql execute immediate :G end-exec.", "exec sql delete from T where current of C1 end-exec."])
def test_a_statement_whose_effect_is_not_known_is_refused(tmp_path: Path, statement: str) -> None:
    """Better before the first night than during one."""
    source = tmp_path / "SHORT.cbl"
    source.write_text(FREE.format(more=statement), encoding="ascii")
    with pytest.raises(MigrationError):
        precompiled([source], ReadOptions())


@pytest.mark.parametrize(
    ("shape", "given", "data", "back"),
    [
        (PACKED, Decimal("-12.345"), bytes.fromhex("01234d"), Decimal("-12.34")),
        (PACKED, 0.1 + 0.2, bytes.fromhex("00030c"), Decimal("0.30")),
        (["text", 4], "AB", b"AB  ", "AB"),
        (VARYING, "ABC", b"\x03\x00ABC  ", "ABC"),
        (["text", 10], datetime.date(2026, 12, 26), b"2026-12-26", "2026-12-26"),
        (["text", 8], datetime.time(9, 5), b"09.05.00", "09.05.00"),
    ],
)
def test_a_value_goes_into_a_field_and_comes_back(shape: list[Any], given: Any, data: bytes, back: Any) -> None:
    """Decimals that do not fit are cut."""
    assert stored(shape, given) == (data, 0)
    assert value(shape, data) == back


def test_what_does_not_fit_is_said() -> None:
    """A number is an error for the program, a text is cut with its length told, a character is never replaced."""
    with pytest.raises(Condition) as error:
        number(PACKED, 1000)
    assert error.value.args == (-304, "22003")
    assert stored(VARYING, "ABCDEFG") == (b"\x05\x00ABCDE", 7)
    with pytest.raises(MigrationError):
        stored(["text", 3], "\u20ac")


@pytest.mark.parametrize(
    ("sql", "code"),
    [
        ("SELECT N FROM T WHERE N = 9", 100),
        ("SELECT N FROM T", -811),
        ("SELECT W FROM T WHERE N = 2", -305),
        ("INSERT INTO T VALUES (1, 'x')", -803),
        ("INSERT INTO T VALUES (NULL, 'x')", -407),
        ("DELETE FROM T WHERE N = 9", 100),
        ("SELECT N FROM NOWHERE", -204),
        ("FETCH C9 INTO", -501),
        ("SELECT N FROM T WHERE N = 1", 0),
    ],
)
def test_each_end_of_a_statement_has_its_sqlcode(sql: str, code: int) -> None:
    """After an error, the fields keep what they held."""
    base = sqlite3.connect(":memory:")
    base.executescript("CREATE TABLE T (N INT PRIMARY KEY NOT NULL, W TEXT); INSERT INTO T VALUES (1, 'one'), (2, NULL);")
    reads = sql.startswith(("SELECT", "FETCH"))
    marked = sql.replace(" FROM", " INTO \x030\x02 FROM", 1) if sql.startswith("SELECT") else sql + " \x030\x02" * reads
    out = Database(base, []).execute({"text": "SQL " + sql, "sql": marked, "sent": [], "filled": [SMALL] * reads, "sqlca": SQLCA}, [])
    answer = out[-1]
    assert answer and value(SQLCA[0][4], answer[:4]) == code
    assert out[:-1] == [b"\x01\x00" if code == 0 else None] * reads
