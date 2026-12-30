"""Small programs, each about one part of the language, print what GnuCOBOL 3.1.2 prints."""

import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]
PROGRAMS = sorted((Path(__file__).parent / "programs").glob("*.cob"))


@pytest.mark.parametrize("source", PROGRAMS, ids=lambda path: path.stem)
def test_program_gives_the_gnucobol_screen(cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch, source: Path) -> None:
    """The file `.out` next to each program was written by GnuCOBOL."""
    if source.stem in ("shell", "system_routines", "delete_file", "time_of_a_file", "environment_of_a_command") and sys.platform == "win32":
        pytest.skip("its commands are for sh")
    # GIVEN a program, translated
    translation = cobolean(source, "-o", tmp_path)
    assert translation.returncode == 0, translation.stderr
    monkeypatch.chdir(tmp_path)
    # WHEN it runs in an empty folder
    result = run_python(tmp_path / f"{source.stem}.py", stdin="l1\nl2\n")
    # THEN the screen is the same, and the program did not stop out of caution
    assert result.stdout.encode() == source.with_suffix(".out").read_bytes()
    assert result.returncode != 77
