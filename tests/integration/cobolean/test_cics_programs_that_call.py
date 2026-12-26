"""CICS programs that reach each other by CALL, directly or through a name held in a field, and the numbers of DFHVALUE."""

import json
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

CALLER = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. MAINP.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 N PIC 9(4) VALUE 3.
LINKAGE SECTION.
01 DFHCOMMAREA PIC X(10).
PROCEDURE DIVISION.
    {handle}
    CALL "SUBP" USING {areas} N.
    EXEC CICS SEND TEXT FROM(DFHCOMMAREA) END-EXEC.
    ADD 1 TO N.
    CALL "SUBP" USING {areas} N.
    EXEC CICS SEND TEXT FROM(N) END-EXEC.
    EXEC CICS RETURN END-EXEC.
"""
CALLED = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. SUBP.
DATA DIVISION.
LINKAGE SECTION.
{commarea}
01 K PIC 9(4).
PROCEDURE DIVISION USING K.
    IF K = 4
        EXEC CICS SEND TEXT FROM(EIBTRNID) END-EXEC
        EXEC CICS RETURN END-EXEC
    END-IF.
    {move}
    GOBACK.
"""
WITHOUT_CICS = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. SUBP.
DATA DIVISION.
LINKAGE SECTION.
01 K PIC 9(4).
PROCEDURE DIVISION USING K.
    GOBACK.
"""
WITH_AREA = CALLED.format(commarea="01 DFHCOMMAREA PIC X(10).", move='MOVE "FROM SUBP" TO DFHCOMMAREA.')
AREAS = "DFHEIBLK DFHCOMMAREA"


def translate(cobolean: Command, folder: Path, caller: str, called: str = "") -> subprocess.CompletedProcess[str]:
    """Translate a program, and the one that it calls, into `folder/out`."""
    (folder / "MAINP.cbl").write_text(caller, encoding="utf-8")
    if called:
        (folder / "SUBP.cbl").write_text(called, encoding="utf-8")
    return cobolean(folder / "MAINP.cbl", "--free", "--ibm", "EXTEND", "-o", folder / "out")


@pytest.mark.parametrize(
    ("called", "first"),
    [(WITH_AREA, "FROM SUBP"), (CALLED.format(commarea="", move="CONTINUE."), "")],
    ids=["with DFHCOMMAREA", "without DFHCOMMAREA"],
)
def test_the_called_program_shares_the_areas_of_cics(cobolean: Command, tmp_path: Path, called: str, first: str) -> None:
    """The translator of CICS makes DFHEIBLK and DFHCOMMAREA its first arguments, and its RETURN ends the task."""
    # GIVEN two programs with EXEC CICS
    translation = translate(cobolean, tmp_path, CALLER.format(handle="", areas=AREAS), called)
    assert translation.returncode == 0, translation.stdout + translation.stderr
    (tmp_path / "config.json").write_text(json.dumps({"programs": "out", "transactions": {"MN01": "MAINP"}, "start": "MN01"}), encoding="utf-8")
    (tmp_path / "keys.json").write_text('[{"key": "ENTER"}]', encoding="utf-8")
    # WHEN a task runs them
    run = subprocess.run([sys.executable, "out/region.py", "config.json", "keys.json"], cwd=tmp_path, capture_output=True, text=True, encoding="utf-8")
    # THEN the second CALL is the last statement of the task
    assert [json.loads(line)["send text"].strip("\0 ") for line in run.stdout.splitlines()] == [first, "MN01"], run.stderr


@pytest.mark.parametrize(
    ("caller", "called", "reason"),
    [
        (CALLER.format(handle="", areas=""), WITH_AREA, "does not give them"),
        (CALLER.format(handle="", areas=AREAS), WITHOUT_CICS, "has no EXEC CICS"),
        (CALLER.format(handle="EXEC CICS HANDLE CONDITION ERROR(P) END-EXEC. P.", areas=AREAS), WITH_AREA, "HANDLE is not supported"),
    ],
    ids=["no area", "program without EXEC CICS", "HANDLE"],
)
def test_calls_that_cics_would_not_link_as_written_are_refused(cobolean: Command, tmp_path: Path, caller: str, called: str, reason: str) -> None:
    """The arguments would be shifted, or a label of another program could be reached."""
    # GIVEN a CALL whose arguments, or whose HANDLE, we cannot follow
    # WHEN it is translated
    result = translate(cobolean, tmp_path, caller, called)
    # THEN it is refused
    assert result.returncode == 2
    assert reason in result.stdout + result.stderr


def test_a_key_without_its_copybook_names_the_copybook(cobolean: Command, tmp_path: Path) -> None:
    """DFHPF3 is in DFHAID, that every CICS has."""
    # GIVEN a program that tests a key and forgets COPY DFHAID
    text = CALLER.format(handle="IF EIBAID = DFHPF3 EXEC CICS RETURN END-EXEC END-IF.", areas=AREAS)
    # WHEN it is translated
    result = translate(cobolean, tmp_path, text, WITH_AREA)
    # THEN the message says what to add
    assert result.returncode == 2
    assert "add COPY DFHAID" in result.stdout + result.stderr


@pytest.mark.parametrize(("other", "code"), [("CONTINUE", 0), ("ACCEPT P", 2)], ids=["only MOVE", "ACCEPT"])
def test_the_name_in_a_field_is_one_of_those_moved_to_it(cobolean: Command, tmp_path: Path, other: str, code: int) -> None:
    """A literal used elsewhere is not the name of a program to CALL, unless something else may fill the field."""
    # GIVEN a CALL of the name in P, and the name of a CICS program that takes other arguments
    text = f"""\
IDENTIFICATION DIVISION.
PROGRAM-ID. MAINP.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 P PIC X(8).
01 N PIC 9(4) VALUE 3.
PROCEDURE DIVISION.
    MOVE "OTHER" TO P
    {other}
    CALL P USING N.
    DISPLAY "SUBP".
    STOP RUN.
"""
    # WHEN it is translated
    result = translate(cobolean, tmp_path, text, WITH_AREA)
    # THEN only the names that P may hold count
    assert result.returncode == code, result.stdout + result.stderr


VALUES = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 U PIC {picture}.
PROCEDURE DIVISION.
    MOVE DFHVALUE(UCTRAN) TO U.
    IF U = DFHVALUE(NOUCTRAN) DISPLAY "WRONG".
    IF U NOT = DFHVALUE(UCTRAN) DISPLAY "WRONG".
    EXEC CICS RETURN END-EXEC.
"""


@pytest.mark.parametrize(("picture", "code"), [("S9(8) COMP", 0), ("X(8)", 2)])
def test_numbers_of_cics_values_are_received_when_the_task_starts(cobolean: Command, tmp_path: Path, picture: str, code: int) -> None:
    """The translator of CICS writes them as literals: only a fullword treats a literal and a field alike."""
    # GIVEN a program that moves and compares DFHVALUE
    # WHEN it is translated
    result = translate(cobolean, tmp_path, VALUES.format(picture=picture))
    # THEN the outside gives the numbers once, or the program is refused
    assert result.returncode == code, result.stdout + result.stderr
    if not code:
        assert "DFHVALUE-UCTRAN=>1 DFHVALUE-NOUCTRAN=>2" in (tmp_path / "out" / "mainp.py").read_text(encoding="utf-8")
