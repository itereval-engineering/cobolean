"""What the three Rust checks share: how to load a program, and how to ask Lean about many programs at once."""

import json
import os
import re
import subprocess
from collections.abc import Callable
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

from cobolean import loading, paths, proving
from cobolean.parser import Program

HEADER = "import RustProof.Check\nset_option maxRecDepth 100000\nset_option maxHeartbeats 0\n\n"
IBM = os.environ.get("IBM")
PROVED = "proved"
REFUSED = "refused"


class Statement(NamedTuple):
    """One theorem for Lean, and what to call it in the report."""

    name: str
    text: str


@lru_cache(None)
def copybooks(folder: Path) -> list[Path]:
    """The folders that hold copybooks around a program; twelve are enough for any repository we met."""
    return sorted({f.parent for f in folder.rglob("*") if f.suffix.lower() in (".cpy", ".copy")})[:12]


def options(source: Path) -> loading.ReadOptions:
    """The same choices for the proof and for the run, or they would not be about the same program."""
    return loading.ReadOptions(copybooks=copybooks(source.parent.parent), ibm=IBM)


def load(source: Path) -> Program | None:
    """The program, or None when it is refused."""
    program, refusals = loading.load(source, options(source))
    return None if refusals else program


def lean_environment() -> None:
    """Compile the proof once, then let every process call `lean` directly."""
    folder = proving.workshop()
    subprocess.run(["lake", "build", "RustProof"], cwd=folder, check=True, stdout=subprocess.DEVNULL)
    found = subprocess.run(["lake", "env", "printenv", "LEAN_PATH"], cwd=folder, capture_output=True, text=True, check=True)
    os.environ["LEAN_PATH"] = found.stdout.strip()


def groups(statements: list[Statement], limit: int) -> list[list[Statement]]:
    """Several theorems per process: loading Lean costs more than checking one of them."""
    found: list[list[Statement]] = []
    size = limit
    for statement in statements:
        if size >= limit:
            found.append([])
            size = 0
        found[-1].append(statement)
        size += len(statement.text)
    return found


def ask_lean(file: Path, group: list[Statement]) -> str:
    """What Lean says about a group. An error in one theorem does not stop the next."""
    file.write_text(HEADER + "\n".join(s.text for s in group), encoding="utf-8")
    return subprocess.run(["lean", str(file)], capture_output=True, text=True).stdout


def accepted(output: str) -> set[str]:
    """The namespaces whose equivalence is proved, with no axiom but those of Lean."""
    return set(re.findall(r"'(\w+)\.Prog\.equivalent' " + re.escape(proving.AXIOMS), output))


def proved_programs(folder: Path, keep: Callable[[Path], bool] = lambda _: True) -> list[tuple[Path, str]]:
    """The programs that prove_rust.py proved: source, and name of the files written."""
    report = json.loads((folder / "report.json").read_text(encoding="utf-8"))
    return sorted((Path(source), name) for source, (name, state) in report.items() if state == PROVED and keep(Path(source)))


def rust_library() -> Path:
    """The compiled library: every program is linked to it, instead of compiling it again."""
    folder = Path(os.environ.get("COBOLEAN_RUST_RUNTIME") or paths.RUST_RUNTIME).resolve()
    target = Path(os.environ.get("CARGO_TARGET_DIR") or folder / "target")
    subprocess.run(["cargo", "build", "--release", "--quiet"], cwd=folder, check=True)
    return target / "release"
