"""The small CICS region and SQL database of runtimes/python/region.py: the branch example, then commands one by one."""

import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

PROGRAM = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. {name}.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 R.
          05 K PIC X(3).
          05 V PIC X(5).
       01 W PIC S9(8) COMP.
       01 N PIC S9(4) COMP.
       01 L PIC S9(4) COMP.
       01 T PIC X(20).
       01 P POINTER.
       01 Q POINTER.
       LINKAGE SECTION.
       01 DFHCOMMAREA PIC X(8).
       01 A PIC X(8).
       PROCEDURE DIVISION.
       P.
{body}
           EXEC CICS RETURN END-EXEC.
{after}"""
SHOW_R, SHOW_T = (f"EXEC CICS SEND TEXT FROM({area}) END-EXEC" for area in "RT")
READ = "EXEC CICS READ FILE('F') INTO(R) RIDFLD(K) END-EXEC"
READ_WITH_RESPONSE = "EXEC CICS READ FILE('F') INTO(R) RIDFLD(K) RESP(W) END-EXEC"
RECORDS = ("A  one", "B  two", "Ca three")


class Case(NamedTuple):
    """Commands and the texts that they send, or the code of the abnormal end."""

    name: str
    commands: list[str]
    expected: list[str] | str
    after: str = ""


CASES = [
    Case(
        "BROWSE",
        [
            "MOVE 'B' TO K",
            "EXEC CICS STARTBR FILE('F') RIDFLD(K) RESP(W) END-EXEC",
            *["EXEC CICS READNEXT FILE('F') INTO(R) RIDFLD(K) RESP(W) END-EXEC", SHOW_R] * 2,
            *["EXEC CICS READPREV FILE('F') INTO(R) RIDFLD(K) RESP(W) END-EXEC", SHOW_R] * 2,
            "EXEC CICS ENDBR FILE('F') END-EXEC",
        ],
        ["B  two", "Ca three", "Ca three", "B  two"],
    ),
    Case(
        "NOTFOUND",
        ["MOVE 'Z' TO K", "EXEC CICS HANDLE CONDITION NOTFND(LOST) END-EXEC", READ, SHOW_R],
        ["LOST"],
        "       LOST.\n           EXEC CICS SEND TEXT FROM('LOST') END-EXEC.\n           EXEC CICS RETURN END-EXEC.\n",
    ),
    Case("NORESP", ["MOVE 'Z' TO K", READ, SHOW_R], "AEIM"),
    Case(
        "GENERIC1",
        ["MOVE 'C' TO K", "MOVE 1 TO N", "EXEC CICS READ FILE('F') INTO(R) RIDFLD(K) KEYLENGTH(N) GENERIC RESP(W) END-EXEC", SHOW_R],
        ["Ca three"],
    ),
    Case(
        "UPDATES",
        [
            *["MOVE 'B' TO K", "EXEC CICS READ FILE('F') INTO(R) RIDFLD(K) UPDATE END-EXEC"],
            *["MOVE 'new' TO V", "EXEC CICS REWRITE FILE('F') FROM(R) END-EXEC"],
            *["MOVE SPACES TO R", "MOVE 'B' TO K", READ, SHOW_R],
            "EXEC CICS WRITE FILE('F') FROM(R) RIDFLD(K) RESP(W) END-EXEC",
            *["IF W = DFHRESP(DUPREC) MOVE 'duplicate' TO T END-IF", SHOW_T],
            *["EXEC CICS DELETE FILE('F') RIDFLD(K) END-EXEC", READ_WITH_RESPONSE],
            *["IF W = DFHRESP(NOTFND) MOVE 'absent' TO T END-IF", SHOW_T],
        ],
        ["B  new", "duplicate", "absent"],
    ),
    Case(
        "QUEUES",
        [
            *["MOVE 'first' TO T", "MOVE 20 TO L", "EXEC CICS WRITEQ TS QUEUE('Q') FROM(T) LENGTH(L) ITEM(N) END-EXEC"],
            *["MOVE 'second' TO T", "EXEC CICS WRITEQ TS QUEUE('Q') FROM(T) LENGTH(L) ITEM(N) END-EXEC"],
            *["IF N = 2 MOVE 1 TO N END-IF", "EXEC CICS READQ TS QUEUE('Q') INTO(T) LENGTH(L) ITEM(N) END-EXEC", SHOW_T],
            *["MOVE 3 TO N", "EXEC CICS READQ TS QUEUE('Q') INTO(T) LENGTH(L) ITEM(N) RESP(W) END-EXEC"],
            *["IF W = DFHRESP(ITEMERR) MOVE 'end' TO T END-IF", SHOW_T],
        ],
        ["first", "end"],
    ),
    Case(
        "LINKING",
        [
            *["MOVE 'abc' TO R", "EXEC CICS LINK PROGRAM('LINKED') COMMAREA(R) LENGTH(8) END-EXEC", SHOW_R],
            "EXEC CICS LINK PROGRAM('NOTHING') RESP(W) END-EXEC",
            *["IF W = DFHRESP(PGMIDERR) MOVE 'unknown' TO T END-IF", SHOW_T],
        ],
        ["abcgiven", "unknown"],
    ),
    Case(
        "ADDRESS",
        [
            *["SET P Q TO ADDRESS OF R", "IF P NOT = NULL AND P = Q MOVE 'same' TO T END-IF", SHOW_T],
            *["SET P TO ADDRESS OF DFHCOMMAREA", "IF P = NULL MOVE 'no area' TO T END-IF", SHOW_T],
        ],
        ["same", "no area"],
    ),
    Case(
        "STORAGE",
        [
            *["MOVE 'A' TO K", "EXEC CICS READ FILE('F') SET(ADDRESS OF A) RIDFLD(K) END-EXEC", "EXEC CICS SEND TEXT FROM(A) END-EXEC"],
            *["MOVE '*' TO T", "EXEC CICS GETMAIN SET(ADDRESS OF A) INITIMG(T) FLENGTH(8) END-EXEC", "EXEC CICS SEND TEXT FROM(A) END-EXEC"],
            *["MOVE 'abc' TO R", "EXEC CICS LINK PROGRAM('APART') COMMAREA(R) LENGTH(8) END-EXEC", SHOW_R],
        ],
        ["A  one", "********", "abcnew"],
    ),
    Case(  # there is no such record, so the area has no address
        "UNSET",
        ["MOVE 'Z' TO K", "EXEC CICS READ FILE('F') SET(ADDRESS OF A) RIDFLD(K) NOHANDLE END-EXEC", "EXEC CICS SEND TEXT FROM(A) END-EXEC"],
        "exit 77",
    ),
]
#: it changes the COMMAREA, then takes other storage for it: the program that links to it sees the first change only
APART = Case("APART", ["MOVE 'abcnew' TO DFHCOMMAREA", "EXEC CICS GETMAIN SET(ADDRESS OF DFHCOMMAREA) FLENGTH(8) END-EXEC", "MOVE 'lost' TO DFHCOMMAREA"], [])
LINKED = Case("LINKED", ["MOVE DFHCOMMAREA TO R", "MOVE 'given' TO V", "MOVE R TO DFHCOMMAREA"], [])


def translate(cobolean: Command, source: Path, output: Path) -> None:
    """Translate a program of the region."""
    result = cobolean(source, "--ibm", "COMPAT", "-o", output)
    assert result.returncode == 0, (source.name, result.stderr)


def run_region(folder: Path, config: dict, keys: list) -> list[dict]:
    """Play the keys of a terminal and return what the region sends."""
    (folder / "config.json").write_text(json.dumps(config), encoding="utf-8")
    (folder / "keys.json").write_text(json.dumps(keys), encoding="utf-8")
    result = subprocess.run([sys.executable, "py/region.py", "config.json", "keys.json"], cwd=folder, capture_output=True, text=True, encoding="utf-8")
    assert result.returncode == 0, result.stderr
    return [json.loads(line) for line in result.stdout.splitlines()]


def write_program(folder: Path, case: Case) -> Path:
    """Write the commands of a case as a COBOL program, cut before column 73."""
    lines = [re.sub(r"(.{1,58})(?: |$)", lambda m: f"{' ' * 11}{m[1]}\n", command).rstrip() + "." for command in case.commands]
    source = folder / f"{case.name}.cbl"
    source.write_text(PROGRAM.format(name=case.name, body="\n".join(lines), after=case.after), encoding="utf-8")
    return source


@pytest.fixture
def bank(root: Path, cobolean: Command, tmp_path: Path) -> Path:
    """Install the branch example: its two programs, translated, and its database."""
    shutil.copytree(root / "examples" / "branch", tmp_path, dirs_exist_ok=True)
    for name in ("BRANCH01", "LISTING"):
        translate(cobolean, tmp_path / f"{name}.cbl", tmp_path / "py")
    with sqlite3.connect(tmp_path / "branch.db") as database:
        database.executescript((tmp_path / "accounts.sql").read_text(encoding="utf-8"))
    return tmp_path


def test_bank_example_runs_as_documented(bank: Path) -> None:
    """The example shows a transaction and a batch program that share one database, which no smaller test does."""
    # GIVEN the branch example and the keys of a short session
    config, keys = (json.loads((bank / name).read_text(encoding="utf-8")) for name in ("region.json", "keys.json"))
    # WHEN the session is played, then the batch program lists the accounts
    screens = run_region(bank, config, keys)
    environment = {**os.environ, "COBOLEAN_OUTSIDE": "region:from_file", "COBOLEAN_REGION": "region.json"}
    listing = subprocess.run([sys.executable, "py/listing.py"], cwd=bank, capture_output=True, text=True, encoding="utf-8", env=environment)
    # THEN each key gets its message, and the balance, the journal and the total show the credit
    messages = [screen.get("fields", {}).get("MESS", screen.get("send text")) for screen in screens]
    assert messages == ["ACCOUNT NUMBER ?", "UNKNOWN ACCOUNT", None, "ACCOUNT CREDITED", "INVALID AMOUNT", "UNKNOWN KEY", "GOODBYE"]
    assert screens[3]["fields"]["BAL"].strip() == "1620.85"
    assert (bank / "journal.dat").read_bytes() == "1002000001".encode("cp037") + bytes.fromhex("000010050c") + "T001".encode("cp037")
    assert listing.stdout.splitlines()[-1].split() == ["TOTAL", "1700.85"], listing


@pytest.mark.parametrize("case", CASES, ids=[case.name for case in CASES])
def test_commands_answer_as_cics(cobolean: Command, tmp_path: Path, case: Case) -> None:
    """Programs decide on the response of each command, so a wrong one changes their path silently."""
    # GIVEN an EBCDIC file with three records, and the program
    (tmp_path / "f.dat").write_bytes("".join(record.ljust(8) for record in RECORDS).encode("cp037"))
    for program in (case, LINKED, APART):
        translate(cobolean, write_program(tmp_path, program), tmp_path / "py")
    files = {"F": {"path": "f.dat", "length": 8, "key": [0, 3]}}
    # WHEN its transaction runs
    sent = run_region(tmp_path, {"programs": "py", "start": "T", "transactions": {"T": case.name}, "files": files}, [])
    # THEN it sends the expected texts, or ends with the expected code
    obtained = sent[-1]["abend"] if isinstance(case.expected, str) else [screen.get("send text") for screen in sent]
    assert obtained == case.expected, sent
