"""The comparison tool of the IBM test kit must agree with the values that it ships."""

import json
import subprocess
from collections.abc import Callable
from pathlib import Path

Command = Callable[..., subprocess.CompletedProcess[str]]


def test_kit_agrees_with_its_own_expected_values(root: Path, run_python: Command, tmp_path: Path) -> None:
    """A comparison tool that finds differences here would report false errors to users."""
    # GIVEN the values the model expects, presented as compiler results
    kit = root / "ibm-kit"
    # WHEN they are compared with the model
    report = tmp_path / "report"
    expected = kit / "expected" / "COMPAT.txt"
    result = run_python(kit / "compare.py", expected, "--system", "zos", "-o", report)
    # THEN no test differs
    assert result.returncode == 0, result.stderr
    assert " 0 different" in result.stdout


def test_kit_reads_both_configurations_of_linux(root: Path, run_python: Command, tmp_path: Path) -> None:
    """On Linux, run.sh runs everything twice: reading only one part would hide the differences of the other."""
    # GIVEN a result file with the two configurations written by run.sh
    kit = root / "ibm-kit"
    expected = (kit / "expected" / "COMPAT.txt").read_text(encoding="latin-1")
    results = tmp_path / "results.txt"
    results.write_text(f"*SYSTEM linux\n*CONFIG host\n{expected}\n*CONFIG native\n{expected}", encoding="latin-1")
    # WHEN it is compared with the model
    report = tmp_path / "report"
    result = run_python(kit / "compare.py", results, "-o", report)
    # THEN the report has both, and no test differs
    assert result.returncode == 0, result.stderr
    assert " 0 different" in result.stdout
    assert set(json.loads(report.with_suffix(".json").read_text(encoding="utf-8"))["options"]) == {"host", "native"}
