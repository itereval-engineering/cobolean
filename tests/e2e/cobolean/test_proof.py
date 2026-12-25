"""Lean must accept a correct translation, and the check must be able to fail."""

import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

from cobolean import proving
from cobolean.installed import installed
from cobolean.loading import ReadOptions, load
from cobolean.targets import TARGETS

Command = Callable[..., subprocess.CompletedProcess[str]]

pytestmark = pytest.mark.skipif(shutil.which("lake") is None, reason="Lean is not installed")
#: what the target needs, and how its program is started
TOOLS = {
    "python": ("", lambda out: [sys.executable, out / "payroll.py"]),
    "java": ("javac", lambda out: ["java", "-cp", out / "classes", "Payroll"]),
    "rust": ("cargo", lambda out: [out / "target" / "release" / "payroll"]),
}


def skip_without(target: str) -> None:
    """Each language is optional, like for a user."""
    tool = TOOLS[target][0]
    if tool and not installed(tool):
        pytest.skip(f"{tool} is not installed")


@pytest.mark.parametrize("target", TOOLS)
def test_payroll_is_proved_and_runs(root: Path, cobolean: Command, tmp_path: Path, target: str) -> None:
    """The proof is the product: a target whose proof or program broke must not be released."""
    skip_without(target)
    # GIVEN the payroll example, translated with its proof
    result = cobolean(root / "docs" / "examples" / "PAYROLL.cbl", "-o", tmp_path, "--target", target, "--prove")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "Equivalence proved by Lean." in result.stdout
    # WHEN the program runs
    run = subprocess.run(TOOLS[target][1](tmp_path), input="40\n", capture_output=True, text=True, encoding="utf-8")
    # THEN it prints what the COBOL program prints
    assert (run.returncode, run.stdout.split()) == (0, ["PAY", "514.39"]), run.stderr


@pytest.mark.parametrize(("target", "file"), [("python", "payroll.py"), ("java", "Payroll.java"), ("rust", "src/main.rs")])
def test_proof_refuses_an_altered_program(root: Path, tmp_path: Path, target: str, file: str) -> None:
    """A check that accepts everything would look exactly like a check that works."""
    skip_without(target)
    # GIVEN a translation in which one number was changed after the fact
    source = root / "docs" / "examples" / "PAYROLL.cbl"
    program, _ = load(source, ReadOptions())
    assert program is not None
    translation = TARGETS[target](program, source, tmp_path)
    translation.write()
    text = (tmp_path / file).read_text(encoding="utf-8")
    assert "1.25" in text
    (tmp_path / file).write_text(text.replace("1.25", "1.26"), encoding="utf-8")
    # WHEN Lean checks it
    translation.lean_file.write_text(proving.statement(program, translation.read_back(), translation.proof, translation.side), encoding="utf-8")
    # THEN the proof is refused
    with pytest.raises(proving.ProofError):
        proving.check(translation.lean_file, translation.proof)
