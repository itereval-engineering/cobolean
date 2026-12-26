"""A WHEN that ends with a statement after which GnuCOBOL 3.1.2 forgets to leave the EVALUATE or the SEARCH."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]
PROGRAM = """identification division.
program-id. p.
data division.
working-storage section.
01 g pic 9 value 1.
01 t value "123".
 05 tb pic 9 occurs 3 indexed by ix.
procedure division.
p0.
 set ix to 1.
 {statement}
 display "end".
 stop run.
p1.
 display "p1".
"""
REFUSED = {
    "exit": 'evaluate g when 1 exit when other display "other" end-evaluate.',
    "go to": 'evaluate g when 1 go to p1 p1 depending on g when other display "other" end-evaluate.',
    "search": 'search tb at end display "absent" when tb(ix) = 1 exit end-search.',
    "at end": "search tb at end exit when tb(ix) = 9 continue end-search.",
    "second when": 'search tb when tb(ix) = 1 exit when tb(ix) = 2 display "two" end-search.',
}


@pytest.mark.parametrize("statement", REFUSED.values(), ids=REFUSED)
def test_a_when_that_gnucobol_does_not_leave_is_refused(cobolean: Command, tmp_path: Path, statement: str) -> None:
    """GnuCOBOL runs the next WHEN too: the translation would differ without a message."""
    # GIVEN a WHEN that ends with EXIT or GO TO ... DEPENDING ON
    source = tmp_path / "p.cob"
    source.write_text(PROGRAM.format(statement=statement))
    # WHEN it is translated
    result = cobolean("--free", source, "-o", tmp_path / "out")
    # THEN it is refused with the reason
    assert result.returncode == 2
    assert "at the end of a WHEN" in result.stderr + result.stdout


def test_the_last_when_can_end_with_exit(cobolean: Command, run_python: Command, tmp_path: Path) -> None:
    """Nothing follows it in the EVALUATE, so GnuCOBOL leaves it."""
    # GIVEN an EVALUATE whose last WHEN is an EXIT
    source = tmp_path / "p.cob"
    source.write_text(PROGRAM.format(statement='evaluate g when 2 display "two" when other exit end-evaluate.'))
    # WHEN it is translated and run
    result = cobolean("--free", source, "-o", tmp_path)
    assert result.returncode == 0, result.stderr
    # THEN the program goes on after it
    assert run_python(tmp_path / "p.py").stdout == "end\n"
