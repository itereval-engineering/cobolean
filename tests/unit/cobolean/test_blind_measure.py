"""The published score must follow from the published verdicts."""

import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    "line",
    [
        "random  python  published          570/816 = 70%",
        "picture python  published          629/852 = 74%",
        "random  python  all 4 runs         483/647 = 75%",
        "picture python  all 4 runs         480/640 = 75%",
    ],
)
def test_the_table_is_counted_from_the_verdicts(root: Path, line: str) -> None:
    """README.md gives these figures."""
    # GIVEN the verdict of each program
    script = root / "checks" / "blind" / "summary.py"
    # WHEN they are counted
    printed = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, check=True).stdout
    # THEN the published figures come out
    assert line in printed
