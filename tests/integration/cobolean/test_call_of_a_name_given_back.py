"""CALL of a name that only the program called before knows."""

import subprocess
from collections.abc import Callable
from pathlib import Path

Command = Callable[..., subprocess.CompletedProcess[str]]
PROGRAM = """\
identification division.
program-id. a.
data division.
working-storage section.
01 p pic x(8) value "PROGA".
procedure division.
    call p.
    call "chg" using p.
    call p.
    stop run.
end program a.
identification division.
program-id. chg.
data division.
linkage section.
01 l pic x(8).
procedure division using l.
    move "PROGB" to l.
    goback.
end program chg.
identification division.
program-id. proga.
procedure division.
    display "in PROGA".
    goback.
end program proga.
identification division.
program-id. progb.
procedure division.
    display "in PROGB".
    goback.
end program progb.
"""


def test_the_program_named_by_another_is_called(cobolean: Command, run_python: Command, tmp_path: Path) -> None:
    # GIVEN a name that is only written in the program that changes the field
    source = tmp_path / "a.cob"
    source.write_text(PROGRAM)
    # WHEN it is translated and run
    translation = cobolean("--free", source, "-o", tmp_path)
    assert translation.returncode == 0, translation.stderr
    result = run_python(tmp_path / "a.py")
    # THEN both programs are called, as GnuCOBOL does
    assert result.stdout == "in PROGA\nin PROGB\n", result.stderr
