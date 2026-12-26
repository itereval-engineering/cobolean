"""Lean proves the numbers of the model against their definition, and the calculations of the Python library against the model."""

import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from cobolean import paths

pytestmark = pytest.mark.skipif(shutil.which("lake") is None, reason="Lean is not installed")
AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


@pytest.mark.parametrize("library", ["Spec", "Library"])
def test_numbers_are_proved_without_other_axioms(library: str) -> None:
    """An unfinished proof is an axiom: the build alone would accept it."""
    # GIVEN the proofs, built
    built = subprocess.run(["lake", "build", library], cwd=paths.LEAN, capture_output=True, text=True, encoding="utf-8")
    assert built.returncode == 0, built.stdout[-3000:]
    # WHEN Lean lists what each theorem assumes
    listed = subprocess.run(["lake", "env", "lean", f"{library}/Check.lean"], cwd=paths.LEAN, capture_output=True, text=True, encoding="utf-8")
    assert listed.returncode == 0, listed.stdout
    # THEN there are only the usual axioms of Lean
    lists = re.findall(r"depends on axioms: \[([^\]]*)\]", listed.stdout)
    asked = (paths.LEAN / library / "Check.lean").read_text(encoding="utf-8").count("#print axioms")
    assert len(lists) + listed.stdout.count("does not depend on any axioms") == asked > 10
    assert {name.strip() for names in lists for name in names.split(",")} <= AXIOMS


ERRORS = [
    ("    return (2 * n + d) // (2 * d)\n", "    return (2 * n + d - 1) // (2 * d)\n"),  # ROUNDED sends a half down
    ('        if h[-1] == "d" and not k.signed and', '        if h[-1] == "c" and not k.signed and'),  # a sign read in a COMP-3 without S
    ("        if len(d) > digits or neg", "        if len(d) > digits + 1 or neg"),  # one digit too many by the fast way
]


def test_an_error_in_the_python_library_is_refused(root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A proof that accepts everything would look exactly like a proof that works."""
    # GIVEN the proofs, built, and libraries with one error: in a calculation, in the bytes of a field, in a faster way
    subprocess.run(["lake", "build", "Library"], cwd=paths.LEAN, check=True, stdout=subprocess.DEVNULL)
    monkeypatch.syspath_prepend(str(root / "checks"))
    import library_mutants
    import python_library

    source = python_library.SOURCE.read_text(encoding="utf-8")
    # WHEN Lean checks the proofs again
    # THEN it accepts the library, and refuses each error
    assert library_mutants.refused(source) == ""
    for right, wrong in ERRORS:
        assert source.count(right) == 1
        assert library_mutants.refused(source.replace(right, wrong)) == "Lean"


def test_python_does_what_the_proof_supposes(root: Path) -> None:
    """The proof reads a description of the operations of Python: an error there would prove nothing."""
    # GIVEN cases of each operation that this description names
    # WHEN Python and Lean answer them
    result = subprocess.run([sys.executable, root / "checks" / "semantics_vs_python.py", "1000"], capture_output=True, text=True, encoding="utf-8")
    # THEN there is no difference
    assert result.returncode == 0, result.stdout + result.stderr
    assert "; 0 differences" in result.stdout
