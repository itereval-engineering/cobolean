"""The three libraries must answer as the model, which Lean proves right."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from cobolean.installed import installed


def test_the_three_libraries_answer_as_the_model(root: Path) -> None:
    """Java and Rust are not proved: only the comparison protects them."""
    if shutil.which("lake") is None or not installed("javac") or not installed("cargo"):
        pytest.skip("Lean, Java or Rust is not installed")
    # GIVEN a tenth of the small domains, every length of field, and random cases
    command = [sys.executable, root / "checks" / "numbers_vs_model.py", "--small", "--random", "4000"]
    # WHEN Python, Java and Rust answer them, and the model too
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    # THEN there is no difference
    assert result.returncode == 0, result.stdout[-3000:] + result.stderr[-3000:]
    assert "; 0 lines where a library differs from the model" in result.stdout
