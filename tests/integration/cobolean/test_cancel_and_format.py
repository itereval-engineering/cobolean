"""CANCEL of a program that is running, CALL of a contained program, and SOURCE FORMAT directives."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

PROGRAMS = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN1.
PROCEDURE DIVISION.
    CALL "SUB1".
    {in_main}.
    CALL "SUB1".
    STOP RUN.
END PROGRAM MAIN1.
IDENTIFICATION DIVISION.
PROGRAM-ID. SUB1.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 N PIC 9 VALUE 0.
PROCEDURE DIVISION.
    ADD 1 TO N.
    DISPLAY N.
    CALL "SUB2".
END PROGRAM SUB1.
IDENTIFICATION DIVISION.
PROGRAM-ID. SUB2.
PROCEDURE DIVISION.
    {in_sub}.
END PROGRAM SUB2.
"""


@pytest.mark.parametrize(
    ("in_main", "in_sub", "printed"),
    [
        ("CONTINUE", "CONTINUE", "1\n2\n"),
        ('CANCEL "SUB1"', "CONTINUE", "1\n1\n"),
        ('CANCEL "MAIN1"', "CONTINUE", None),
        ("CONTINUE", 'CANCEL "SUB2"', None),
        ("CONTINUE", 'CANCEL "SUB1"', None),
        ("CONTINUE", 'CANCEL "MAIN1"', None),
    ],
)
def test_cancel_of_a_running_program_is_refused(cobolean: Command, run_python: Command, tmp_path: Path, in_main: str, in_sub: str, printed: str | None) -> None:
    """GnuCOBOL stops with an error on such a CANCEL."""
    # GIVEN a program that cancels itself, one of its callers or a program that has ended
    source = tmp_path / "MAIN1.cbl"
    source.write_text(PROGRAMS.format(in_main=in_main, in_sub=in_sub), encoding="utf-8")
    # WHEN it is translated
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN only the last one is accepted
    assert translation.returncode == (0 if printed else 2), translation.stdout + translation.stderr
    if printed:
        assert run_python(tmp_path / "out" / "main1.py").stdout == printed


@pytest.mark.parametrize(("directive", "code"), [(">>SOURCE FORMAT IS FIXED", 0), (">>SOURCE FORMAT VARIABLE", 2), ('$SET SOURCEFORMAT "VARIABLE"', 2)])
def test_variable_format_is_refused(cobolean: Command, tmp_path: Path, directive: str, code: int) -> None:
    """The text after column 72 belongs to the program in this format."""
    # GIVEN a source that chooses its format
    source = tmp_path / "T.cbl"
    lines = [directive, "IDENTIFICATION DIVISION.", "PROGRAM-ID. T.", "PROCEDURE DIVISION.", "    STOP RUN."]
    source.write_text("".join(f"       {line}\n" for line in lines), encoding="utf-8")
    # WHEN it is translated
    translation = cobolean(source, "-o", tmp_path / "out")
    # THEN only the fixed format is accepted
    assert translation.returncode == code, translation.stdout + translation.stderr


CONTAINED = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN1.
PROCEDURE DIVISION.
    CALL "{first}".
    STOP RUN.
IDENTIFICATION DIVISION.
PROGRAM-ID. S1.
PROCEDURE DIVISION.
    CALL "{second}".
IDENTIFICATION DIVISION.
PROGRAM-ID. S2.
PROCEDURE DIVISION.
    CALL "{third}".
END PROGRAM S2.
END PROGRAM S1.
IDENTIFICATION DIVISION.
PROGRAM-ID. T1{common}.
PROCEDURE DIVISION.
    DISPLAY "T1".
END PROGRAM T1.
END PROGRAM MAIN1.
IDENTIFICATION DIVISION.
PROGRAM-ID. D1.
PROCEDURE DIVISION.
    CALL "T1".
END PROGRAM D1.
"""


@pytest.mark.parametrize(
    ("first", "second", "third", "common", "accepted"),
    [
        ("T1", "S2", "S1", "", True),
        ("T1", "S2", "T1", " IS COMMON", True),
        ("S1", "S2", "T1", " IS COMMON PROGRAM", True),
        ("S1", "T1", "T1", "", False),
        ("S2", "T1", "T1", " COMMON", False),
        ("D1", "T1", "T1", " COMMON", False),
    ],
)
def test_call_of_a_contained_program(
    cobolean: Command, run_python: Command, tmp_path: Path, first: str, second: str, third: str, common: str, accepted: bool
) -> None:
    """Only its container knows it, and the programs inside this one if it is COMMON."""
    # GIVEN programs that contain others
    source = tmp_path / "MAIN1.cbl"
    source.write_text(CONTAINED.format(first=first, second=second, third=third, common=common), encoding="utf-8")
    # WHEN one of them calls a contained program
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN the calls that GnuCOBOL does not resolve are refused
    assert translation.returncode == (0 if accepted else 2), translation.stdout + translation.stderr
    if accepted:
        assert run_python(tmp_path / "out" / "main1.py").stdout == "T1\n"


CAUGHT = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN1.
PROCEDURE DIVISION.
    CALL "S1"{caught}.
    DISPLAY "END".
    STOP RUN.
END PROGRAM MAIN1.
IDENTIFICATION DIVISION.
PROGRAM-ID. S1.
PROCEDURE DIVISION.
    CALL "{called}" ON EXCEPTION DISPLAY "INNER" END-CALL.
END PROGRAM S1.
IDENTIFICATION DIVISION.
PROGRAM-ID. S2.
PROCEDURE DIVISION.
    DISPLAY "S2".
END PROGRAM S2.
"""


@pytest.mark.parametrize(
    ("caught", "called", "printed"),
    [
        ("", "MISSING", "INNER\nEND\n"),
        (' ON EXCEPTION DISPLAY "OUTER" END-CALL', "S2", "S2\nEND\n"),
        (' ON EXCEPTION DISPLAY "OUTER" END-CALL', "MISSING", None),
    ],
)
def test_exception_of_an_inner_call(cobolean: Command, run_python: Command, tmp_path: Path, caught: str, called: str, printed: str | None) -> None:
    """GnuCOBOL runs the ON EXCEPTION of both calls."""
    # GIVEN a program that goes on when the program it calls is missing
    source = tmp_path / "MAIN1.cbl"
    source.write_text(CAUGHT.format(caught=caught, called=called), encoding="utf-8")
    # WHEN its caller also has ON EXCEPTION
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN it is refused
    assert translation.returncode == (0 if printed else 2), translation.stdout + translation.stderr
    if printed:
        assert run_python(tmp_path / "out" / "main1.py").stdout == printed


INITIAL = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN1.
PROCEDURE DIVISION.
    CALL "S1".
    CANCEL "{cancelled}".
    CALL "S1".
    STOP RUN.
IDENTIFICATION DIVISION.
PROGRAM-ID. S1{options}.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 N PIC 9 VALUE 0.
PROCEDURE DIVISION.
    ADD 1 TO N.
    DISPLAY N.
    {call}.
IDENTIFICATION DIVISION.
PROGRAM-ID. S2.
PROCEDURE DIVISION.
    CONTINUE.
END PROGRAM S2.
END PROGRAM S1.
END PROGRAM MAIN1.
"""


@pytest.mark.parametrize(
    ("options", "call", "cancelled", "printed"),
    [
        ("", 'CALL "S2"', "NONE", "1\n2\n"),
        (" INITIAL", "CONTINUE", "NONE", "1\n1\n"),
        (" IS COMMON INITIAL PROGRAM", "CONTINUE", "NONE", "1\n1\n"),
        (" IS INITIAL COMMON", "CONTINUE", "NONE", "1\n1\n"),
        (" INITIAL", 'CALL "S2"', "NONE", None),
        ("", 'CALL "S2"', "S2", None),
        ("", 'CALL "S2"', "S1", "1\n1\n"),
    ],
)
def test_initial_and_contained_programs(
    cobolean: Command, run_python: Command, tmp_path: Path, options: str, call: str, cancelled: str, printed: str | None
) -> None:
    """INITIAL may follow COMMON; the programs contained in an INITIAL one are not translated."""
    # GIVEN a program with options that contains another one
    source = tmp_path / "MAIN1.cbl"
    source.write_text(INITIAL.format(options=options, call=call, cancelled=cancelled), encoding="utf-8")
    # WHEN it is called twice
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN its fields have the values that GnuCOBOL gives them
    assert translation.returncode == (0 if printed else 2), translation.stdout + translation.stderr
    if printed:
        assert run_python(tmp_path / "out" / "main1.py").stdout == printed


NEIGHBOURS = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN1.
PROCEDURE DIVISION.
    CALL "{first}". CALL "{second}". {cancel}.
    CALL "{first}". CALL "{second}".
    STOP RUN.
{programs}END PROGRAM MAIN1.
"""
PLAIN = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. S1{options}.
PROCEDURE DIVISION.
    CONTINUE.
END PROGRAM S1.
"""
CONTAINER = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T1.
PROCEDURE DIVISION.
    CALL "U1".
IDENTIFICATION DIVISION.
PROGRAM-ID. U1.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 N PIC 9 VALUE 0.
PROCEDURE DIVISION.
    ADD 1 TO N.
    DISPLAY N.
END PROGRAM U1.
END PROGRAM T1.
"""


@pytest.mark.parametrize("container_first", [True, False])
@pytest.mark.parametrize(("options", "cancel"), [(" INITIAL", "CONTINUE"), ("", 'CANCEL "S1"')])
def test_reset_before_a_container(cobolean: Command, run_python: Command, tmp_path: Path, container_first: bool, options: str, cancel: str) -> None:
    """GnuCOBOL also resets the programs that the next neighbour contains."""
    # GIVEN a program that gets its initial values back, and a neighbour that contains another program
    plain = PLAIN.format(options=options)
    programs = CONTAINER + plain if container_first else plain + CONTAINER
    source = tmp_path / "MAIN1.cbl"
    source.write_text(NEIGHBOURS.format(first="T1", second="S1", cancel=cancel, programs=programs), encoding="utf-8")
    # WHEN it is translated
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN it is refused if the neighbour comes after
    assert translation.returncode == (0 if container_first else 2), translation.stdout + translation.stderr
    if container_first:
        assert run_python(tmp_path / "out" / "main1.py").stdout == "1\n2\n"
