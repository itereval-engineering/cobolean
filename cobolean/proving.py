"""Ask Lean whether the program written is the translation of the COBOL program."""

import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

from cobolean import lean_writer, paths
from cobolean.parser import Program

#: the only axioms accepted: those of Lean itself
AXIOMS = "depends on axioms: [propext, Classical.choice, Quot.sound]"
NAMESPACE = "Prog"


class ProofError(Exception):
    """Lean, or the reader of the translated program, does not accept the program."""


class ProofUnavailable(Exception):
    """Lean could not run, which says nothing about the translation."""


def workshop() -> Path:
    """Lean writes beside its sources, so those of an installed package are copied to the cache of the user."""
    if not paths.INSTALLED and os.access(paths.LEAN, os.W_OK):
        return paths.LEAN
    files = [f for f in sorted(paths.LEAN.rglob("*")) if f.is_file() and ".lake" not in f.parts]
    key = hashlib.sha256(b"".join(f.read_bytes() for f in files)).hexdigest()[:12]
    copy = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "cobolean" / key
    for f in files:
        target = copy / f.relative_to(paths.LEAN)
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(f, target)
    return copy


def statement(program: Program, translated: str, proof: str, side: str) -> str:
    """The Lean file: both programs, their equality, and the equivalence that follows from the general theorem."""
    ns = NAMESPACE
    return (
        f"import {proof}.Check\nset_option maxRecDepth 100000\nset_option maxHeartbeats 0\n\n{lean_writer.Emit(program).program(ns)}\n\n{translated}\n\n"
        f"theorem {ns}.check : {proof}.compile {ns}.cob = {ns}.{side} := by kernel_rfl\n"
        f"theorem {ns}.equivalent (fuel : Nat) (i : Core.Input) : {ns}.{side}.exec fuel i = {ns}.cob.exec fuel i :=\n"
        f"  {proof}.equivalent {ns}.check fuel i\n#print axioms {ns}.equivalent\n"
    )


def check(file: Path, proof: str) -> None:
    """Raise ProofError unless Lean accepts the file with no axiom but its own."""
    folder = workshop()
    if not (folder / ".lake").exists():
        print("First proof: Lean compiles the model, which takes a minute or two.", file=sys.stderr)
    built = subprocess.run(["lake", "build", f"{proof}.Check"], cwd=folder, capture_output=True, text=True, encoding="utf-8")
    if built.returncode:
        raise ProofUnavailable((built.stdout + built.stderr)[-2000:].strip())
    result = subprocess.run(["lake", "env", "lean", str(file.resolve())], cwd=folder, capture_output=True, text=True, encoding="utf-8")
    if result.returncode or AXIOMS not in result.stdout:
        raise ProofError(result.stdout[:2000] + result.stderr[:2000])
