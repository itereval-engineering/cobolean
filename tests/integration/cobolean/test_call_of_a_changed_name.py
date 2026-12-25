"""CALL of the name held in a field that has a VALUE, after something other than a MOVE to this field changed it."""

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
   05 befor pic x(8).
   05 p pic x(8) value "PROGA".
{data}
procedure division.
    {change}
    call p.
    display "PROGB".
    stop run.
end program a.
identification division.
program-id. chg.
data division.
linkage section.
01 l{linkage}.
procedure division using l.
    move "PROGB" to {changed}.
    goback.
end program chg.
"""
WHOLE = """.
   05 filler pic x(8).
   05 l2 pic x(8)"""
CALLED = """identification division.
program-id. {name}.
procedure division.
    display "in {name}".
    goback.
end program {name}.
"""


@pytest.mark.parametrize(
    ("data", "change", "linkage"),
    [
        ("", 'call "chg" using p', " pic x(8)"),
        ("", 'call "chg" using g', WHOLE),
        ("01 r redefines g. 05 filler pic x(8). 05 q pic x(8).", 'move "PROGB" to q', WHOLE),
        ("01 r redefines g pic x(16).", 'call "chg" using r', WHOLE),
        ("", "continue", WHOLE),
    ],
    ids=["argument", "group as argument", "redefinition", "redefinition as argument", "unchanged"],
)
def test_the_new_name_is_called(cobolean: Command, run_python: Command, tmp_path: Path, data: str, change: str, linkage: str) -> None:
    """The translation kept the VALUE, and called the first program in silence."""
    # GIVEN a field that holds the name of a program, and may be changed under another name or by a program called
    source = tmp_path / "a.cob"
    called = "".join(CALLED.format(name=name) for name in ("PROGA", "PROGB"))
    changed = "l2" if linkage == WHOLE else "l"
    source.write_text(SOURCE.format(data=data, change=change, linkage=linkage, changed=changed) + called)
    # WHEN it is translated and run
    translation = cobolean("--free", source, "-o", tmp_path)
    assert translation.returncode == 0, translation.stderr
    result = run_python(tmp_path / "a.py")
    # THEN it calls the program whose name the field holds now, as GnuCOBOL does
    assert result.stdout.splitlines() == ["in PROGA" if change == "continue" else "in PROGB", "PROGB"], result.stderr
