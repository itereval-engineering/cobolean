"""REPLACE of a mark such as ==:TAG:==: it was put between two words when it is a part of one."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]
SOURCE = """identification division.
program-id. a.
data division.
working-storage section.
01 ws pic 99 value 50.
01 b pic 99 value 8.
01 ws-b pic 99 value 77.
01 aws pic 99 value 33.
01 a pic 99 value 11.
01 n pic s999.
procedure division.
    replace ==:P:== by ==ws==.
    {statement}.
    stop run.
"""


@pytest.mark.parametrize("statement", ["compute n = :P:-b display n", "display a:P:", "display :P:-b"])
def test_a_mark_that_is_a_part_of_a_word_is_refused(cobolean: Command, tmp_path: Path, statement: str) -> None:
    """:P:-B was read as the subtraction WS - B, where GnuCOBOL reads the name WS-B. The proof held, and the result was wrong."""
    # GIVEN a mark that touches a word
    source = tmp_path / "a.cob"
    source.write_text(SOURCE.format(statement=statement))
    # WHEN it is translated
    translation = cobolean("--free", source, "-o", tmp_path)
    # THEN it is refused, with the reason
    assert translation.returncode == 2
    assert "REPLACE of a part of a word" in translation.stderr


# what GnuCOBOL 3.1.2 displays for each of them
WHOLE_WORDS = {
    "compute n = :P: - b display n": "+042",
    "compute n = (:P:) display n": "+050",
    "display a :P: b": "115008",
    "display b, :P:, a": "085011",
}


@pytest.mark.parametrize("statement", WHOLE_WORDS)
def test_a_mark_that_is_a_whole_word_is_replaced(cobolean: Command, run_python: Command, tmp_path: Path, statement: str) -> None:
    # GIVEN a mark between spaces or separators
    source = tmp_path / "a.cob"
    source.write_text(SOURCE.format(statement=statement))
    # WHEN it is translated and run
    translation = cobolean("--free", source, "-o", tmp_path)
    assert translation.returncode == 0, translation.stderr
    result = run_python(tmp_path / "a.py")
    # THEN the result is that of GnuCOBOL
    assert result.stdout.splitlines() == [WHOLE_WORDS[statement]], result.stderr
