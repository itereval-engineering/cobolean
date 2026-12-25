"""Python runs at most 20 loops and 100 levels one inside the other: beyond, nothing is written."""

import subprocess
import sys
from pathlib import Path

import pytest

PROGRAM = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. DEEP.
       PROCEDURE DIVISION.
"""


def translate(folder: Path, opening: str, closing: str, depth: int) -> subprocess.CompletedProcess:
    lines = [opening] * depth + ["DISPLAY 'IN'"] + [closing] * depth + [".", "STOP RUN."]
    (folder / "deep.cbl").write_text(PROGRAM + "".join(f"           {line}\n" for line in lines))
    command = [sys.executable, "-m", "cobolean", str(folder / "deep.cbl"), "-o", str(folder / "out")]
    return subprocess.run(command, capture_output=True, text=True, check=False)


@pytest.mark.parametrize(("opening", "closing", "depth"), [("PERFORM 1 TIMES", "END-PERFORM", 50), ("IF 1 = 1", "END-IF", 150)])
def test_refuses_what_python_cannot_run(tmp_path: Path, opening: str, closing: str, depth: int) -> None:
    # GIVEN statements nested deeper than Python accepts
    # WHEN
    result = translate(tmp_path, opening, closing, depth)
    # THEN
    assert result.returncode == 2
    assert "Python cannot run statements nested this deep" in result.stdout + result.stderr
    assert not (tmp_path / "out" / "deep.py").exists()


@pytest.mark.parametrize(("opening", "closing", "depth"), [("PERFORM 1 TIMES", "END-PERFORM", 15), ("IF 1 = 1", "END-IF", 80)])
def test_writes_what_python_can_run(tmp_path: Path, opening: str, closing: str, depth: int) -> None:
    # GIVEN statements nested as deep as Python accepts
    translate(tmp_path, opening, closing, depth)
    # WHEN
    run = subprocess.run([sys.executable, str(tmp_path / "out" / "deep.py")], capture_output=True, text=True, check=False)
    # THEN
    assert run.stdout == "IN\n"
