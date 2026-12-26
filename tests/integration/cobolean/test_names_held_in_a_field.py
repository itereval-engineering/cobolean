"""CALL of a name held in a field: which programs it can reach, when the field has a VALUE and when it is changed."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

SOURCE = """identification division.
program-id. a.
data division.
working-storage section.
01 g.
   05 p pic x(4){value}.
procedure division.
    {change}
    call p.
    display "end".
    stop run.
end program a.
identification division.
program-id. chg.
data division.
linkage section.
01 l pic x(4).
procedure division using l.
    move "PROB" to l.
    goback.
end program chg.
"""
CALLED = """identification division.
program-id. {name}.
procedure division.
    display "in {name}".
    goback.
end program {name}.
"""


@pytest.mark.parametrize("options", [(), ("--ibm", "EXTEND")], ids=["GnuCOBOL", "IBM"])
@pytest.mark.parametrize(
    ("value", "change", "expected"),
    [
        (' value "PROA"', 'call "chg" using p', "PROB"),
        (' value "PROA"', 'call "chg" using g', "PROB"),
        ("", 'move "PROA" to p call "chg" using p', "PROB"),
        ("", 'move "PROA" to p', "PROA"),
        ("", 'move "PROB" to g', "PROB"),
        ("", 'move "PROBLEM" to p', "PROB"),
        (' value all "P"', "continue", "PPPP"),
        ("", 'move all "P" to p', "PPPP"),
        (' value "PROA"', "continue", "PROA"),
    ],
)
def test_the_program_whose_name_the_field_holds_is_called(
    cobolean: Command, run_python: Command, tmp_path: Path, options: tuple[str, ...], value: str, change: str, expected: str
) -> None:
    """A name left out of the choice would stop the run, and a stale one would call another program."""
    # GIVEN a field that holds the name of a program
    source = tmp_path / "a.cob"
    names = 'display "PROA" "PROB" "PPPP".'  # the literals of the source are the candidates
    text = SOURCE.format(value=value, change=change).replace('display "end".', 'display "end".\n    ' + names)
    source.write_text(text + "".join(CALLED.format(name=n) for n in ("PROA", "PROB", "PPPP")), encoding="utf-8")
    # WHEN it is translated and run
    translation = cobolean("--free", *options, source, "-o", tmp_path)
    assert translation.returncode == 0, translation.stdout + translation.stderr
    result = run_python(tmp_path / "a.py")
    # THEN it calls that program
    assert result.stdout.splitlines() == [f"in {expected}", "end", "PROAPROBPPPP"], result.stderr
