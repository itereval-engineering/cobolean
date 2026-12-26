"""Small programs of the IBM mode, each about forms that the Language Reference of Enterprise COBOL describes."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]
PROGRAMS = sorted((Path(__file__).parent / "ibm_programs").glob("*.cbl"))
#: these end with a case that IBM gives no result for: the program stops
STOPPED = ("number_read_from_edited", "floating_point_too_close", "merge_of_files_in_order")


@pytest.mark.parametrize("source", PROGRAMS, ids=lambda path: path.stem)
def test_program_follows_the_language_reference(cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch, source: Path) -> None:
    """The file `.out` next to each program holds what the rules of the Language Reference give."""
    # GIVEN a program, translated in IBM mode
    translation = cobolean(source, "--ibm", "COMPAT", "-o", tmp_path)
    assert translation.returncode == 0, translation.stdout + translation.stderr
    monkeypatch.chdir(tmp_path)
    # WHEN it runs
    result = run_python(tmp_path / f"{source.stem}.py", stdin="   12,34 \nabc\n")
    # THEN it shows this text
    assert result.stdout.encode() == source.with_suffix(".out").read_bytes()
    assert result.returncode == (77 if source.stem in STOPPED else 0), result.stderr
