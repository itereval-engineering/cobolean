"""RENAMES of one field, and what stops or refuses a program near PICTURE and RELATIVE KEY."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

RENAMED = """identification division.
program-id. t.
data division.
working-storage section.
01 g.
   05 a pic {clauses}.
66 b renames a.
procedure division.
    display b.
    stop run.
"""


@pytest.mark.parametrize(
    ("clauses", "accepted"),
    [
        ("s9(4)", True),
        ("zz9", True),
        ("s9(4) sign trailing separate", False),
        ("s9(4) sign leading", False),
        ("s9(4) comp", False),
        ("s9(4) comp-3", False),
        ("x(4) justified right", False),
        ("zz9 blank when zero", False),
    ],
)
def test_renames_of_a_field_with_other_clauses_than_its_picture(cobolean: Command, tmp_path: Path, clauses: str, accepted: bool) -> None:
    """GnuCOBOL gives the new name the PICTURE only: it then reads and writes other bytes than the first name."""
    # GIVEN another name for a field
    source = tmp_path / "t.cob"
    source.write_text(RENAMED.format(clauses=clauses), encoding="utf-8")
    # WHEN it is translated for GnuCOBOL, then for IBM
    gnucobol, ibm = (cobolean("--free", *options, source, "-o", tmp_path / "out") for options in ((), ("--ibm", "COMPAT")))
    # THEN GnuCOBOL refuses the clauses that the new name would lose, and IBM keeps them all
    assert gnucobol.returncode == (0 if accepted else 2), gnucobol.stdout + gnucobol.stderr
    assert accepted or "RENAMES of this field" in gnucobol.stdout + gnucobol.stderr
    assert ibm.returncode == 0, ibm.stdout + ibm.stderr


STOPPED = """identification division.
program-id. t.
environment division.
input-output section.
file-control.
    select f assign to "t.dat" organization relative access random relative key k.
data division.
file section.
fd f.
01 r pic x(3).
working-storage section.
01 k pic 9(3) value 0.
01 g value "  00".
   05 n pic s9(4).
01 p pic {picture}.
01 t pic x(5).
procedure division.
    {statements}
    stop run.
"""


@pytest.mark.parametrize(
    ("statements", "message", "picture"),
    [
        ('open output f. move "abc" to r. write r invalid key display "no" end-write. close f.', "RELATIVE file", "9"),
        ("display function trim(n).", "digits", "9"),
        ('move "12-45" to t move t to p.', "PICTURE with P", "9(3)p(2)"),
        ('move "12x" to t move t to p.', "PICTURE with P", "s99ppp"),
        ('move "1.2.3" to t move t to p.', "PICTURE with P", "pp99"),
    ],
)
def test_the_program_stops_with_the_cause(
    cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, statements: str, message: str, picture: str
) -> None:
    """A key of 0, FUNCTION TRIM of a number that holds spaces, a text under a P: the answer of GnuCOBOL is not modelled."""
    # GIVEN such a program
    source = tmp_path / "t.cob"
    source.write_text(STOPPED.format(statements=statements, picture=picture), encoding="utf-8")
    assert cobolean("--free", source, "-o", tmp_path / "out").returncode == 0
    monkeypatch.chdir(tmp_path)
    # WHEN it runs
    run = run_python(tmp_path / "out" / "t.py")
    # THEN it stops and says why
    assert run.returncode == 77
    assert message in run.stderr
