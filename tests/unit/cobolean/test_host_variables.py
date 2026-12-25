"""Which host variables Db2 reads and which it writes: a mistake there is invisible to the proof."""

from pathlib import Path

import pytest

from cobolean import python_writer
from cobolean.loading import ReadOptions, load

PROGRAM = """\
       IDENTIFICATION DIVISION.
       PROGRAM-ID. X.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
           EXEC SQL INCLUDE SQLCA END-EXEC.
           EXEC SQL DECLARE C1 CURSOR FOR SELECT X FROM T END-EXEC.
       01 A PIC X.
       01 B PIC X.
       01 WS-FROM-X PIC X.
       01 K PIC S9(4) COMP.
       01 G.
          05 IND PIC S9(4) COMP OCCURS 2.
          05 ONE PIC S9(4) COMP.
       01 S.
          05 S1 PIC X.
          05 S2 PIC X.
       PROCEDURE DIVISION.
           EXEC SQL
             {statement}
           END-EXEC.
           GOBACK.
"""


def translate(folder: Path, statement: str) -> tuple[str, list[str]]:
    """Return the Python of a program that holds one SQL statement, and the refusals."""
    source = folder / "X.cbl"
    source.write_text(PROGRAM.format(statement=statement.replace("\n", "\n             ")), encoding="utf-8")
    program, issues = load(source, ReadOptions(copybooks=[], ibm="EXTEND", quote="double"))
    return "" if issues or program is None else python_writer.generate(program, "X"), [str(i) for i in issues]


@pytest.mark.parametrize(
    ("statement", "expected"),
    [
        ("FETCH NEXT FROM C1 INTO :A", 'FETCH NEXT FROM C1 INTO >0 SQLCA=>1", 0, ws.ref.a,'),
        ("FETCH C1 INTO :A, :B", 'FETCH C1 INTO >0, >1 SQLCA=>2", 0, ws.ref.a, ws.ref.b,'),
        ("SELECT X, (SELECT 1 FROM U)\nINTO :A, :B FROM T WHERE Z = :B", 'INTO >0, >1 FROM T WHERE Z = <0 SQLCA=>2", 1, ws.ref.b, ws.ref.a, ws.ref.b,'),
        ("SELECT X, Y INTO :WS-FROM-X, :A FROM T", 'INTO >0, >1 FROM T SQLCA=>2", 0, ws.ref.ws_from_x, ws.ref.a,'),
        ("WITH Q AS (SELECT X FROM T)\nSELECT X INTO :A FROM Q", 'SELECT X INTO >0 FROM Q SQLCA=>1", 0, ws.ref.a,'),
        ("SELECT I INTO :A FROM FINAL TABLE\n(INSERT INTO T (N) VALUES (:B))", 'VALUES (<0)) SQLCA=>1", 1, ws.ref.b, ws.ref.a,'),
        ("SELECT X INTO :A FROM T\nWHERE Z = 'INTO :B' AND Y = :B", "'INTO :B' AND Y = <0 SQLCA=>1\", 1, ws.ref.b, ws.ref.a,"),
        (
            "SELECT X /* it's FROM */ INTO /* FROM */ :A -- don't :K\nFROM T WHERE Z = 'it''s /* :K'",
            """INTO >0 FROM T WHERE Z = 'it''s /* :K' SQLCA=>1", 0, ws.ref.a,""",
        ),
        ("SET :A = CASE WHEN :B = 1 THEN 2 END", 'SET >0 = CASE WHEN <0 = 1 THEN 2 END SQLCA=>1", 1, ws.ref.b, ws.ref.a,'),
        ("GET DIAGNOSTICS :K = ROW_COUNT", 'GET DIAGNOSTICS >0 = ROW_COUNT SQLCA=>1", 0, ws.ref.k,'),
        ("SELECT X INTO :A :G.ONE FROM T", 'INTO >0:>1 FROM T SQLCA=>2", 0, ws.ref.a, ws.ref.one,'),
        ("SELECT X, Y INTO :S:IND FROM T", 'INTO >0:>1, >2:>3 FROM T SQLCA=>4", 0, ws.ref.s1, ws.ref.ind[1], ws.ref.s2, ws.ref.ind[2],'),
    ],
)
def test_what_db2_writes_is_filled(tmp_path: Path, statement: str, expected: str) -> None:
    """A row that is fetched and not stored would leave the fields of the program unchanged."""
    # GIVEN a statement with host variables that are read and written
    # WHEN it is translated
    text, refusals = translate(tmp_path, statement)
    # THEN each field is on its side of the call
    assert refusals == []
    assert expected in text


@pytest.mark.parametrize(
    ("statement", "refusal"),
    [
        ("SELECT X /* it's /* nested */ */ INTO :A FROM T", "open literal or comment"),
        ("SELECT X INTO :A FROM T /* FROM", "open literal or comment"),
        ("SELECT X INTO :A FROM T WHERE Z = 'AB\nC'", "open literal or comment"),
        ("EXPLAIN PLAN FOR :A", "EXEC SQL form"),
        ("SET (:A, :B) = (1, 2)", "EXEC SQL form"),
        ("PREPARE S1 INTO :A FROM :B", "EXEC SQL form"),
        ("EXECUTE S1 INTO :A USING :B", "EXEC SQL form"),
        ("GET DIAGNOSTICS CONDITION :K\n:A = MESSAGE_TEXT", "EXEC SQL form"),
        ("SELECT X INTO :A :IND(2) FROM T", "host variable with a subscript"),
        ("SELECT X INTO :A :IND FROM T", "indicator that is not a number"),
        ("SELECT X, Y INTO :S :K FROM T", "host structure with another number of indicators"),
    ],
)
def test_a_direction_that_is_not_sure_is_refused(tmp_path: Path, statement: str, refusal: str) -> None:
    """Guessing would be silent when the guess is wrong."""
    # GIVEN a statement whose fields we cannot sort, or with an indicator that Db2 does not take
    # WHEN it is translated
    text, refusals = translate(tmp_path, statement)
    # THEN it is refused
    assert text == ""
    assert any(refusal in r for r in refusals)
