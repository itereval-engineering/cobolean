"""How a program is cut in two parts: what is read of the COBOL, and the texts that stand for the other part."""

from pathlib import Path

import pytest

from cobolean.jcl.programs import files_of
from cobolean.loading import ReadOptions, load
from cobolean.migration.halves import host, in_c, stub
from cobolean.migration.ledger import MigrationError
from cobolean.migration.outline import arguments, called, outline
from cobolean.source import Tok

BANK = Path(__file__).parents[4] / "examples" / "bank"
OPTIONS = ReadOptions(None, [BANK / "repaired", BANK / "carddemo" / "cpy"])
#: every kind of file: sequential, indexed with several keys, records of several sizes, lines of a printer
FILES = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. KINDS.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT OPTIONAL F-A ASSIGN TO AAA FILE STATUS IS ST.
           SELECT F-B ASSIGN TO BBB ORGANIZATION INDEXED
               ACCESS DYNAMIC RECORD KEY B-KEY
               ALTERNATE RECORD KEY B-OTHER STATUS ST.
           SELECT F-C ASSIGN TO CCC.
           SELECT F-D ASSIGN TO DDD.
           SELECT F-E ASSIGN TO EEE ORGANIZATION LINE SEQUENTIAL.
       DATA DIVISION.
       FILE SECTION.
       FD  F-A.
       01  A-REC PIC X(80).
       FD  F-B.
       01  B-REC.
           05  FILLER PIC X(2).
           05  B-KEY PIC X(4).
           05  B-OTHER PIC X(6).
           05  FILLER PIC X(8).
       FD  F-C RECORD VARYING FROM 1 TO 50.
       01  C-REC PIC X(50).
       FD  F-D.
       01  D-REC PIC X(132).
       FD  F-E.
       01  E-REC PIC X(40).
       WORKING-STORAGE SECTION.
       01  ST PIC XX.
{storage}       PROCEDURE DIVISION.
       MAIN-P.
           OPEN INPUT F-A F-C I-O F-B.
           OPEN OUTPUT F-D, EXTEND F-E.
           WRITE D-REC FROM ST AFTER ADVANCING 2 LINES.
{statements}           CLOSE F-A F-B F-C F-D F-E.
           GOBACK.
"""


@pytest.mark.parametrize("name", ["CBACT01C", "CBACT04C", "CBTRN01C", "CBTRN02C", "CBTRN03C", "CBSTM03B"])
def test_the_outline_says_the_same_of_the_files_as_the_whole_program(name: str) -> None:
    """On programs written by others."""
    source = next(f for f in (BANK / "carddemo" / "cbl").iterdir() if f.stem == name)
    program, refusals = load(source, OPTIONS)
    assert program and not refusals
    assert files_of(outline(source, OPTIONS), name, 0) == files_of(program, name, 0) != {}


def test_the_stub_gives_the_job_the_files_of_the_other_part(tmp_path: Path) -> None:
    """The job only gives a program the files that it names."""
    # GIVEN a program with every kind of file, and data that cannot be read
    source = tmp_path / "KINDS.cbl"
    source.write_text(FILES.format(storage="", statements=""), encoding="ascii")
    whole, refusals = load(source, OPTIONS)
    assert whole and not refusals
    source.write_text(FILES.format(storage="       01  P USAGE POINTER.\n", statements="           ALLOCATE 10 CHARACTERS RETURNING P.\n"), encoding="ascii")
    files = files_of(outline(source, OPTIONS), "KINDS", 0)
    assert files == files_of(whole, "KINDS", 0) and len(files) == 5
    # WHEN a stub or a host stands for it
    for text in (stub("KINDS", [10, 2], files), host("KINDS", {"ONE": [4], "TWO": []}, files)):
        stands = tmp_path / "STANDS.cbl"
        stands.write_text(text, encoding="ascii")
        program, refusals = load(stands, OPTIONS)
        # THEN Cobolean finds the same files in it
        assert program and not refusals, refusals
        assert files_of(program, "KINDS", 0) == files


def test_a_file_whose_name_is_in_unreadable_data_is_refused(tmp_path: Path) -> None:
    """Its place would only be known during the run."""
    source = tmp_path / "KINDS.cbl"
    text = FILES.format(storage="       01  P USAGE POINTER.\n       01  AAA PIC X(8).\n", statements="")
    source.write_text(text, encoding="ascii")
    with pytest.raises(MigrationError, match="assigned to AAA"):
        outline(source, OPTIONS)


@pytest.mark.parametrize(
    ("field", "why"),
    [("05  T PIC X OCCURS 1 TO 9 DEPENDING ON N", "size that changes"), ("05  T USAGE POINTER", "pointer"), ("05  T PIC X(9)", "")],
)
def test_an_argument_must_be_bytes_of_a_known_size(tmp_path: Path, field: str, why: str) -> None:
    """Only bytes go from one part to the other."""
    source = tmp_path / "SUB.cbl"
    source.write_text(
        "       IDENTIFICATION DIVISION.\n       PROGRAM-ID. SUB.\n       DATA DIVISION.\n       LINKAGE SECTION.\n"
        f"       01  G.\n           05  N PIC 9.\n           {field}.\n       PROCEDURE DIVISION USING G.\n           GOBACK.\n",
        encoding="ascii",
    )
    if not why:
        assert arguments(outline(source, OPTIONS), "SUB") == [10]
        return
    with pytest.raises(MigrationError, match=why):
        arguments(outline(source, OPTIONS), "SUB")


def test_a_call_of_a_field_may_reach_any_program_that_is_named() -> None:
    """MOVE 'RATES' TO NEXT-ONE, then CALL NEXT-ONE."""

    def toks(*words: str) -> list[Tok]:
        return [Tok(w.strip("'"), 1, "str" if w[0] == "'" else "word") for w in words]

    known = {"RATES", "ROUNDS"}
    assert called(toks("MOVE", "'RATES'", "TO", "X", "CALL", "'ROUNDS'"), known) == ["ROUNDS"]
    assert called(toks("MOVE", "'RATES'", "TO", "X", "CALL", "X"), known) == ["RATES"]


def test_the_c_functions_have_the_names_that_gnucobol_looks_for() -> None:
    """A hyphen, and a digit at the start, are not allowed in C."""
    text = in_c({"A-B": [4, 2], "1ST": []})
    assert "int A__B(void *a0, void *a1)" in text and "{4, 2}" in text and "int _1ST(void)" in text
