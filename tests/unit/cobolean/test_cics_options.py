"""The direction of each CICS option is trusted: a mistake there is invisible to the proof."""

import re
from pathlib import Path

import pytest

from cobolean import python_writer
from cobolean.cics_documented import PAGES
from cobolean.cics_options import BOTH, DIRECTIONS, FILLED, RESP, SENT, command_of, direction
from cobolean.loading import ReadOptions, load

PROGRAM = """\
       IDENTIFICATION DIVISION.
       PROGRAM-ID. X.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 N PIC S9(8) COMP.
       01 T PIC X(16).
       01 U PIC X(16).
       PROCEDURE DIVISION.
           EXEC CICS {command}
           END-EXEC.
           EXEC CICS RETURN END-EXEC.
"""


def translate(folder: Path, command: str) -> tuple[str, list[str]]:
    """Return the Python of a program that holds one command, and the refusals."""
    source = folder / "X.cbl"
    source.write_text(PROGRAM.format(command=command), encoding="utf-8")
    program, issues = load(source, ReadOptions(copybooks=[], ibm="EXTEND", quote="double"))
    return "" if issues or program is None else python_writer.generate(program, "X"), [str(i) for i in issues]


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        ("GET COUNTER(T) POOL(U) VALUE(N)", 'CICS GET COUNTER=<0 POOL=<1 VALUE=>0 EIB=>1", 2, ws.ref.t, ws.ref.u, ws.ref.n,'),
        ("UPDATE COUNTER(T) VALUE(N)", 'CICS UPDATE COUNTER=<0 VALUE=<1 EIB=>0", 2, ws.ref.t, ws.ref.n,'),
        ("WRITE OPERATOR TEXT(T) REPLY(U)", 'CICS WRITE OPERATOR TEXT=<0 REPLY=>0 EIB=>1", 1, ws.ref.t, ws.ref.u,'),
        ("RETRIEVE INTO(T) RTRANSID(U)", 'CICS RETRIEVE INTO=>0 RTRANSID=>1 EIB=>2", 0, ws.ref.t, ws.ref.u,'),
        ("INQUIRE TRANSACTION(T) PRIORITY(N)", 'CICS INQUIRE TRANSACTION=<0 PRIORITY=>0 EIB=>1", 1, ws.ref.t, ws.ref.n,'),
        ("INQUIRE FILE(T) DSNAME(U)", 'CICS INQUIRE FILE=<0 DSNAME=>0 EIB=>1", 1, ws.ref.t, ws.ref.u,'),
        ("INQUIRE TSQNAME(T) NUMITEMS(N)", 'CICS INQUIRE TSQNAME=<0 NUMITEMS=>0 EIB=>1", 1, ws.ref.t, ws.ref.n,'),
        ("INQUIRE FILE(T) NEXT", 'CICS INQUIRE FILE=>0 NEXT EIB=>1", 0, ws.ref.t,'),
        ("WEB SEND FROM(T) ACTION(DFHVALUE(EVENTUAL))", 'CICS WEB SEND FROM=<0 ACTION=<1 EIB=>0", 2, ws.ref.t, "DFHVALUE(EVENTUAL)",'),
        ("SPOOLREAD TOKEN(T) INTO(U) TOFLENGTH(N)", 'CICS SPOOLREAD TOKEN=<0 INTO=>0 TOFLENGTH=<1>1 EIB=>2", 2, ws.ref.t, ws.ref.n, ws.ref.u, ws.ref.n,'),
        ("WEB EXTRACT HOST(T) HOSTLENGTH(N)", 'CICS WEB EXTRACT HOST=>0 HOSTLENGTH=<0>1 EIB=>2", 1, ws.ref.n, ws.ref.t, ws.ref.n,'),
    ],
)
def test_answers_go_where_ibm_puts_them(tmp_path: Path, command: str, expected: str) -> None:
    """An answer sent instead of stored would leave the field of the program unchanged."""
    # GIVEN a command whose options go both ways
    # WHEN it is translated
    text, refusals = translate(tmp_path, command)
    # THEN each field is on its side of the call
    assert refusals == []
    assert expected in text


def test_an_option_outside_the_table_has_no_direction() -> None:
    """Guessing one direction would be silent when the guess is wrong."""
    # GIVEN options that the table lists, and one that it does not
    # WHEN their directions are asked
    # THEN the unknown one has none, for every command
    assert [direction("READ", x, []) for x in ("FILE", "INTO", "RIDFLD")] == [SENT, FILLED, BOTH]
    assert all(direction(command, "SOMETHING", []) is None for command in [*DIRECTIONS, "HANDLE", "ISSUE"])
    assert direction("INQUIRE", "SOMETHING", ["FILE", "SOMETHING"]) is None


@pytest.mark.parametrize(("verb", "names"), [("FROBNICATE", []), ("WEB", ["INVENTED"]), ("GET", ["SOMETHING"])])
def test_an_unknown_command_is_refused(verb: str, names: list[str]) -> None:
    """Nothing is known of what it does."""
    # GIVEN a verb, or a kind of command, that is not listed
    # WHEN the command is looked up
    # THEN there is none
    assert command_of(verb, names) is None


@pytest.mark.parametrize(
    ("command", "refusal"),
    [
        ("SPOOLOPEN OUTPUT TOKEN(T) OUTDESCR(U)", "EXEC CICS SPOOLOPEN OUTDESCR"),
        ("WEB EXTRACT REALM(T)", "EXEC CICS EXTRACT WEB REALM"),
        ("GET COUNTER(T) VALUE(N) INVENTED(U)", "EXEC CICS GET COUNTER INVENTED"),
        ("READ FILE('F') INTO(T) RIDFLD(U) INVENTED(N)", "EXEC CICS READ INVENTED"),
        ("ASSIGN INVENTED(N)", "EXEC CICS ASSIGN INVENTED"),
        ("INQUIRE FILE(T) INVENTED(N)", "EXEC CICS INQUIRE INVENTED"),
        ("ISSUE ERASEAUP TERMID(T)", "EXEC CICS ISSUE TERMID"),
        ("DOCUMENT CREATE DOCTOKEN(T)", "EXEC CICS DOCUMENT"),
    ],
)
def test_an_option_that_its_page_does_not_settle_is_refused(tmp_path: Path, command: str, refusal: str) -> None:
    """An answer that is lost is not seen by the proof."""
    # GIVEN an option that the table does not hold
    # WHEN the command is translated
    text, refusals = translate(tmp_path, command)
    # THEN it is refused by its name
    assert text == ""
    assert any(refusal in r for r in refusals)


def test_the_pages_are_those_of_commands_of_the_table() -> None:
    """A reader must be able to check the table."""
    # GIVEN the commands that have a page of their own
    # WHEN they are looked up
    # THEN each is in the table, and its pages are on a site of IBM
    assert set(PAGES) <= set(DIRECTIONS)
    assert all(re.match(r"https://(www\.|www\.redbooks\.)?ibm\.com/", page) for pages in PAGES.values() for page in pages)


def test_conditions_have_the_numbers_of_ibm() -> None:
    """One name missing from the list would shift all those that follow."""
    # GIVEN numbers read in the description of EIBRESP, on both sides of each gap
    known = {"NORMAL": 0, "NOTFND": 13, "LENGERR": 22, "PARTNFAIL": 66, "USERIDERR": 69, "SUPPRESSED": 72, "RESIDERR": 75, "NOSPOOL": 80}
    known |= {"ALLOCERR": 85, "OUTDESCRERR": 96, "LOCKED": 100, "CONTAINERERR": 110, "NOTFINISHED": 113, "CHANNELERR": 122, "BUSY": 128}
    # WHEN they are compared with the table
    # THEN they agree
    assert {name: RESP[name] for name in known} == known
