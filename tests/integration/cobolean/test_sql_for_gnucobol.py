"""EXEC SQL in a program for GnuCOBOL and one of its precompilers, and the environment variables that such programs read."""

import json
import sqlite3
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

SQL = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
WORKING-STORAGE SECTION.
EXEC SQL INCLUDE SQLCA END-EXEC.
01 K PIC 9(4) VALUE 2.
01 N PIC X(6).
PROCEDURE DIVISION.
    EXEC SQL SELECT NAME INTO :N FROM T WHERE ID = :K END-EXEC
    DISPLAY N SQLCODE
    MOVE 9 TO K
    EXEC SQL SELECT NAME INTO :N FROM T WHERE ID = :K END-EXEC
    DISPLAY N SQLCODE
    STOP RUN.
"""
VARIABLE = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 G PIC X(8) VALUE "COBTEST".
01 A PIC {picture}.
PROCEDURE DIVISION.
    DISPLAY {name} UPON ENVIRONMENT-NAME
    {between}ACCEPT A FROM ENVIRONMENT-VALUE
    DISPLAY "[" A "]".
    STOP RUN.
"""


def translate(cobolean: Command, folder: Path, text: str, *options: str) -> subprocess.CompletedProcess[str]:
    """Translate one free-format program into `folder/out`."""
    source = folder / "T.cbl"
    source.write_text(text, encoding="utf-8")
    return cobolean(source, "--free", *options, "-o", folder / "out")


def test_a_row_is_read_without_the_ibm_mode(cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """GixSQL and Open-COBOL-ESQL bring EXEC SQL to GnuCOBOL."""
    # GIVEN a table and a program that reads it
    with sqlite3.connect(tmp_path / "t.db") as base:
        base.executescript("CREATE TABLE T (ID INTEGER, NAME TEXT); INSERT INTO T VALUES (2, 'DURAND');")
    base.close()
    (tmp_path / "region.json").write_text(json.dumps({"programs": "out", "database": str(tmp_path / "t.db")}), encoding="utf-8")
    translation = translate(cobolean, tmp_path, SQL)
    assert translation.returncode == 0, translation.stdout + translation.stderr
    # WHEN it runs
    monkeypatch.setenv("COBOLEAN_OUTSIDE", "region:from_file")
    monkeypatch.setenv("COBOLEAN_REGION", str(tmp_path / "region.json"))
    result = run_python(tmp_path / "out" / "t.py")
    # THEN the fields and SQLCODE have the answers, and the field keeps its value when there is no row
    assert result.stdout == "DURAND+0000000000\nDURAND+0000000100\n", result.stderr


def test_the_call_of_the_precompiler_may_change_return_code(cobolean: Command, tmp_path: Path) -> None:
    """The precompilers write a CALL in place of the statement, and GnuCOBOL sets RETURN-CODE after every CALL."""
    # GIVEN a program with SQL
    # WHEN it is translated
    translate(cobolean, tmp_path, SQL)
    # THEN the answer of the outside includes RETURN-CODE, which is also the exit code of the program
    assert "RETURN-CODE=>1 SQLCA=>2" in (tmp_path / "out" / "t.py").read_text(encoding="utf-8")


def test_a_cursor_declared_among_the_statements_may_change_return_code(
    cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A precompiler may write a CALL there too, so the outside is asked."""
    # GIVEN a cursor declared in the PROCEDURE DIVISION
    declared = "PROCEDURE DIVISION.\n    EXEC SQL DECLARE C CURSOR FOR SELECT NAME FROM T END-EXEC\n    DISPLAY RETURN-CODE."
    assert translate(cobolean, tmp_path, SQL.replace("PROCEDURE DIVISION.", declared)).returncode == 0
    assert 'exchange("SQL DECLARE C RETURN-CODE=>0"' in (tmp_path / "out" / "t.py").read_text(encoding="utf-8")
    # WHEN it runs, without any database
    (tmp_path / "region.json").write_text('{"programs": "out"}', encoding="utf-8")
    monkeypatch.setenv("COBOLEAN_OUTSIDE", "region:from_file")
    monkeypatch.setenv("COBOLEAN_REGION", str(tmp_path / "region.json"))
    # THEN region.py answers the declaration
    assert run_python(tmp_path / "out" / "t.py").stdout.splitlines()[0] == "+000000000"


def test_cics_still_needs_the_ibm_mode(cobolean: Command, tmp_path: Path) -> None:
    """There is no CICS for GnuCOBOL."""
    # GIVEN a program with a CICS command
    # WHEN it is translated without the IBM mode
    refusal = translate(cobolean, tmp_path, SQL.replace("STOP RUN", "EXEC CICS RETURN END-EXEC"))
    # THEN it is refused
    assert refusal.returncode == 2
    assert "EXEC CICS needs the IBM mode" in refusal.stdout + refusal.stderr


@pytest.mark.parametrize(
    ("name", "picture", "value", "expected"),
    [  # what GnuCOBOL 3.1.2 prints
        ('"COBTEST"', "X(5)", "a value", "[a val]"),
        ("G", "X(5) JUSTIFIED RIGHT", "a value", "[value]"),
        ("G", "9(5)", " 12.5", "[00012]"),
        ("G", "S9(5)V99", " 12.5", "[+00012.50]"),
        ("G", "S9(4) COMP", "abc", "[+0000]"),
        ('"COBNONE"', "X(3)", "a value", "[   ]"),
    ],
)
def test_a_variable_named_by_display(
    cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str, picture: str, value: str, expected: str
) -> None:
    """DISPLAY UPON ENVIRONMENT-NAME, then ACCEPT FROM ENVIRONMENT-VALUE, is ACCEPT FROM ENVIRONMENT."""
    # GIVEN a program that asks for a variable
    translation = translate(cobolean, tmp_path, VARIABLE.format(name=name, picture=picture, between=""))
    assert translation.returncode == 0, translation.stdout + translation.stderr
    # WHEN it runs
    monkeypatch.setenv("COBTEST", value)
    # THEN it shows what GnuCOBOL shows
    assert run_python(tmp_path / "out" / "t.py").stdout == expected + "\n"


def test_a_period_may_follow_the_name(cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Two sentences do the same as one, if the period ends nothing else."""
    # GIVEN a period between the two statements
    text = VARIABLE.format(name="G", picture="X(7)", between=". ")
    assert translate(cobolean, tmp_path, text).returncode == 0
    # WHEN the program runs
    monkeypatch.setenv("COBTEST", "a value")
    # THEN it shows the variable
    assert run_python(tmp_path / "out" / "t.py").stdout == "[a value]\n"
    # WHEN that period also ends an IF
    refusal = translate(cobolean, tmp_path, text.replace("    DISPLAY G UPON", '    IF G = "X" DISPLAY G UPON'))
    # THEN the program is refused, without advice about --ibm
    assert refusal.returncode == 2
    assert "one right after the other" in refusal.stdout + refusal.stderr
    assert "--ibm" not in refusal.stdout + refusal.stderr


@pytest.mark.parametrize(("between", "options"), [("DISPLAY G ", ()), ("", ("--ibm", "COMPAT"))])
def test_the_name_must_be_used_at_once(cobolean: Command, tmp_path: Path, between: str, options: tuple[str, ...]) -> None:
    """The name stays for the other programs, which is not modelled; and Enterprise COBOL has no such device."""
    # GIVEN a statement between the two, or the IBM mode
    # WHEN the program is translated
    refusal = translate(cobolean, tmp_path, VARIABLE.format(name="G", picture="X", between=between), *options)
    # THEN it is refused
    assert refusal.returncode == 2
    assert "ENVIRONMENT-NAME" in refusal.stdout + refusal.stderr
