"""CALL of a name that only ENTRY gives, in a program of the same source."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]
SOURCE = """identification division.
program-id. a.
procedure division.
 call "y"{exception}.
 stop run.
end program a.
identification division.
program-id. c.
procedure division.
 display "c".
 goback.
{entry}
end program c.
"""


@pytest.mark.parametrize("target", ["python", "java", "rust"])
@pytest.mark.parametrize("exception", ["", ' on exception display "none" end-call'])
def test_call_of_an_entry_is_refused(cobolean: Command, tmp_path: Path, exception: str, target: str) -> None:
    """GnuCOBOL finds the entry. The translation did not, and ran ON EXCEPTION in silence."""
    # GIVEN a CALL of an ENTRY of a program that no CALL reaches
    source = tmp_path / "a.cob"
    source.write_text(SOURCE.format(exception=exception, entry=' entry "Y". display "y". goback.'))
    # WHEN it is translated
    result = cobolean("--free", source, "-o", tmp_path / "out", "--target", target)
    # THEN it is refused, and nothing is written
    assert result.returncode == 2, result.stderr
    assert "ENTRY" in result.stderr
    assert not (tmp_path / "out").exists()


def test_call_of_an_absent_program_still_runs_on_exception(cobolean: Command, run_python: Command, tmp_path: Path) -> None:
    # GIVEN the same program, without the entry
    source = tmp_path / "a.cob"
    source.write_text(SOURCE.format(exception=' on exception display "none" end-call', entry=""))
    # WHEN it is translated and run
    assert cobolean("--free", source, "-o", tmp_path).returncode == 0
    result = run_python(tmp_path / "a.py")
    # THEN it does what GnuCOBOL does
    assert result.stdout == "none\n"
