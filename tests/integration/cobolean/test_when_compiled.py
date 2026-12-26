"""FUNCTION WHEN-COMPILED gives the time of the translation."""

import subprocess
from collections.abc import Callable
from pathlib import Path

Command = Callable[..., subprocess.CompletedProcess[str]]
PROGRAM = """\
       IDENTIFICATION DIVISION.
       PROGRAM-ID. T.
       PROCEDURE DIVISION.
           DISPLAY FUNCTION WHEN-COMPILED ' '
               FUNCTION WHEN-COMPILED (1:4).
           STOP RUN.
"""


def test_when_compiled_can_be_repeated(cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch) -> None:
    """SOURCE_DATE_EPOCH sets the date, as for other tools."""
    # GIVEN the date of a build
    monkeypatch.setenv("SOURCE_DATE_EPOCH", "86400")
    (tmp_path / "t.cbl").write_text(PROGRAM)
    # WHEN the program is translated, then runs
    translation = cobolean(tmp_path / "t.cbl", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stderr
    result = run_python(tmp_path / "out" / "t.py")
    # THEN it shows this date
    assert result.stdout == "1970010200000000+0000 1970\n"
