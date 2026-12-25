"""The first example of the documentation must keep working from source file to printed result."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]


@pytest.mark.parametrize(
    ("hours", "expected"),
    [("40", "PAY   514.39"), ("0", "PAY     0.00"), ("60", "PAY   826.14"), ("999", "PAY TOO LARGE")],
)
def test_translated_payroll_prints_the_cobol_result(root: Path, cobolean: Command, run_python: Command, tmp_path: Path, hours: str, expected: str) -> None:
    """These are 12.47 times the hours, with 25% more over 35 hours, and an amount that does not fit."""
    # GIVEN the payroll example, translated
    translation = cobolean(root / "docs" / "examples" / "PAYROLL.cbl", "-o", tmp_path)
    assert translation.returncode == 0, translation.stderr
    # WHEN the Python program runs
    result = run_python(tmp_path / "payroll.py", stdin=hours + "\n")
    # THEN it prints what the COBOL program prints
    assert result.returncode == 0
    assert result.stdout.rstrip("\n") == expected
