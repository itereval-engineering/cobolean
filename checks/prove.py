"""Have Lean check every accepted program of a corpus: the Python written, read back, is the translation of the COBOL.

    CORPUS=FOLDER python3 checks/prove.py                    # the programs that scan.py accepts; writes FOLDER/proof.json
    CORPUS=FOLDER IBM=COMPAT python3 checks/prove.py ID...   # the IBM dialect, for the programs whose id starts so

`lake` and `lean` must be in the PATH. scan.py describes the corpus."""

import collections
import os
import re
import shutil
import subprocess
import sys
import time

import difftest
import scan
from scan import Row

from cobolean import lean_writer, proving, python_reader
from cobolean.parser import Program, parse

L = scan.WORK / f"lean{scan.SUFFIX}"
PY = scan.WORK / f"py{scan.SUFFIX}"
HEADER = "import Proof.Check\nset_option maxRecDepth 100000\nset_option maxHeartbeats 0\n\n"
BATCH_SIZE = 250_000  # characters of Lean
Proofs = tuple[list[tuple[str, bool]], list[str], float]  # (id, proved) for each program, the first errors, seconds


def prepare_lean(target: str) -> None:
    """Build a Lean module once, and tell the workers where it is: they call `lean` directly, which starts faster than `lake`."""
    if not shutil.which("lake") or not shutil.which("lean"):
        sys.exit("lake and lean are not in the PATH: install Lean 4 (https://lean-lang.org/install).")
    folder = proving.workshop()
    subprocess.run(["lake", "build", target], cwd=folder, check=True, stdout=subprocess.DEVNULL)
    result = subprocess.run(["lake", "env", "printenv", "LEAN_PATH"], cwd=folder, check=True, capture_output=True, text=True)
    os.environ["LEAN_PATH"] = result.stdout.strip()


def theorem(program: Program, text: str, ns: str) -> str:
    """State the equivalence in a namespace of its own, so that several programs fit in one file. `text`: the Python program."""
    return (
        f"{lean_writer.Emit(program).program(ns)}\n\n{python_reader.Reader(text).program(ns)}\n\n"
        f"theorem {ns}.check : Proof.compile {ns}.cob = {ns}.py := by kernel_rfl\n"
        f"theorem {ns}.equivalent (fuel : Nat) (i : Core.Input) : {ns}.py.exec fuel i = {ns}.cob.exec fuel i :=\n"
        f"  Proof.equivalent {ns}.check fuel i\n#print axioms {ns}.equivalent\n"
    )


def emit(row: Row) -> tuple[str, str | None, int]:
    """Write the theorem of a program. Returns its namespace (None if refused, "!..." if we fail) and the length of the Lean text."""
    try:
        program = parse(scan.load(row), scan.finder(row), scan.IBM)
        if program.issues or not program.paras:
            return row["id"], None, 0
        ns = "P" + row["id"]
        title = f"/- {row['repo']}/{row['path']}".replace("-/", "- /") + " -/\n"
        lean_text = title + theorem(program, difftest.write_python(row, program, PY), ns)
        (L / f"{ns}.lean").write_text(HEADER + lean_text)
        return row["id"], ns, len(lean_text)
    except Exception as e:
        return row["id"], f"!{type(e).__name__}: {e}"[:200], 0


def lean(batch: list[str]) -> Proofs:
    """Check several programs in one process, because loading Lean costs more than checking."""
    file = L / f"B{batch[0]}.lean"
    file.write_text(HEADER + "\n".join((L / f"{ns}.lean").read_text().removeprefix(HEADER) for ns in batch))
    start = time.time()
    try:
        output = subprocess.run(["lean", str(file)], capture_output=True, text=True, timeout=600).stdout
    except subprocess.TimeoutExpired:
        output = "timeout"
    file.unlink()
    proved = set(re.findall(r"'(P\w+)\.equivalent' " + re.escape(proving.AXIOMS), output))
    errors = [line for line in output.splitlines() if "error" in line or line == "timeout"]
    return [(ns[1:], ns in proved) for ns in batch], errors[:4], time.time() - start


def batches(emitted: list[tuple[str, int]]) -> list[list[str]]:
    """Group the programs, the longest first, into files of a reasonable size."""
    groups: list[list[str]] = []
    current: list[str] = []
    size = 0
    for ns, length in sorted(emitted, key=lambda x: -x[1]):
        current.append(ns)
        size += length
        if size > BATCH_SIZE:
            groups.append(current)
            current, size = [], 0
    return [*groups, current] if current else groups


def check_all(groups: list[list[str]], show_errors: bool = True) -> tuple[dict[str, bool], float]:
    """Run Lean on every batch. Returns what is proved and the seconds spent in Lean."""
    proved: dict[str, bool] = {}
    seconds = 0.0
    with scan.pool(4) as workers:
        for checked, errors, spent in workers.imap_unordered(lean, groups):
            seconds += spent
            proved.update(checked)
            for error in errors if show_errors else ():
                print(error[:260])
    return proved, seconds


def _reason(result: bool | str) -> str:
    return re.sub(r"line \d+|\d+", "", result)[:110] if isinstance(result, str) else "refused by Lean"


def main() -> None:
    """Prove the selection and keep the results of a full run."""
    start = time.time()
    rows = scan.selection(sys.argv[1:])
    prepare_lean("Proof.Check")
    for folder in (L, PY):
        folder.mkdir(parents=True, exist_ok=True)
    with scan.pool(4) as workers:
        emitted = [(i, ns, size) for i, ns, size in workers.map(emit, rows, chunksize=8) if ns]
    todo = [(ns, size) for _, ns, size in emitted if ns[0] != "!"]
    groups = batches(todo)
    print(f"{len(todo)} programs, {sum(size for _, size in todo) >> 10} KB of Lean, {len(groups)} batches, ready in {time.time() - start:.0f} s", flush=True)
    proved, seconds = check_all(groups)
    results: dict[str, bool | str] = {**{i: ns for i, ns, _ in emitted if ns[0] == "!"}, **proved}
    failures = {i: result for i, result in results.items() if result is not True}
    print(f"proved {len(results) - len(failures)}/{len(results)}, {time.time() - start:.0f} s in all, {seconds:.0f} s of Lean")
    print(collections.Counter(map(_reason, failures.values())).most_common(15))
    print([i[:6] for i in failures][:20])
    if len(sys.argv) == 1:
        scan.save(f"proof{scan.SUFFIX}.json", {"ok": results, "seconds": round(time.time() - start), "lean_seconds": round(seconds)})


if __name__ == "__main__":
    main()
