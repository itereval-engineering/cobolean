"""Run the COBOL semantics written in Lean against the program compiled by GnuCOBOL, with the inputs of difftest.py.

    CORPUS=FOLDER python3 checks/lean_vs_cobol.py [ID...]              # writes FOLDER/lean.json when no id is given
    CORPUS=FOLDER IBM=COMPAT python3 checks/lean_vs_cobol.py [ID...]   # writes FOLDER/lean_ibm.json

This test is the reason to believe in the model that the theorem is about. In the IBM dialect there is no compiler to compare
with: the reference is the Python program written by prove.py (run it first, with the same IBM), which checks that the two
runtimes, Python and Lean, say the same thing.
`lake` and `lean` must be in the PATH. RUNS: how many inputs to try for each program (default 2). scan.py describes the corpus."""

import collections
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import NamedTuple

import difftest
import prove
import sandbox
import scan
from difftest import KILLED, Verdict
from program_inputs import keyboard, make_files
from sandbox import Extra, Outcome
from scan import IBM, Row

from cobolean import lean_writer
from cobolean.parser import Program, parse, walk_stmts
from cobolean.paths import PYTHON_RUNTIME

W = scan.WORK / f"lean_runs{scan.SUFFIX}"
PY = prove.PY
RUNS = int(os.environ.get("RUNS", "2"))
LONGEST_SCREEN = 100_000
HEADER = "import LeanRun\nset_option maxRecDepth 100000\nset_option maxHeartbeats 0\n\n"


class Case(NamedTuple):
    """One run of the reference: its inputs are in `folder`, where Lean writes its own results."""

    folder: Path
    names: list[str]  # the input files, stored as in0, in1...
    reference: Outcome


Prepared = tuple[str, str, list[Case]]  # id, Lean text of the program, runs


def _asks_outside(program: Program) -> bool:
    return any(s[1] == "exchange" for _, _, body in program.paras for s in walk_stmts(body) if len(s) > 1)


def _command(row: Row, program: Program, library: Extra, variant: int, folder: Path) -> tuple[list[str], Extra]:
    """Choose the reference; CICS and SQL commands are answered at random, and Lean reads the same answers."""
    if not IBM:
        return [str(difftest.S / "bin" / row["id"])], library
    extra: Extra = (("PYTHONPATH", str(PY)), *library)
    if _asks_outside(program):
        folder.chmod(0o777)
        (folder / "replies").touch()
        (folder / "replies").chmod(0o666)
        extra = (*extra, ("COBOLEAN_OUTSIDE", "random_outside:RandomOutside"), ("RANDOM_OUTSIDE", f"{variant}:{folder}"))
    return ["python3", "-B", "-S", str(PY / f"{row['id']}.py")], extra


def _run_reference(row: Row, program: Program, library: Extra, variant: int) -> Case:
    folder = W / f"{row['id']}_{variant}"
    folder.mkdir(parents=True)
    stdin = keyboard(variant)
    base, inside = difftest.workspace(f"{row['id']}_lean_")
    try:
        make_files(program, inside, variant)
        names = list(sandbox.files_under(base, inside))
        (folder / "stdin").write_bytes(stdin)
        (folder / "lib").write_text(library[0][1] if library else "")
        (folder / "dirs").write_text("\n".join(os.path.relpath(path, inside) for path in [base, *base.rglob("*")] if path.is_dir()))
        for i, name in enumerate(names):
            shutil.copy(inside / name, folder / f"in{i}")
        sandbox.give_to_nobody(base)
        command, extra = _command(row, program, library, variant, folder)
        return Case(folder, names, sandbox.run(command, inside, stdin, extra))
    finally:
        shutil.rmtree(base, ignore_errors=True)


def prepare(row: Row) -> Prepared | None:
    """Run the reference and write the same inputs for Lean; None for an empty program."""
    used: dict[str, Row] = {}
    program = parse(scan.load(row), scan.finder(row, used), IBM)
    if not program.paras:
        return None
    library = difftest.libs(row, used)
    cases = [_run_reference(row, program, library, variant) for variant in range(RUNS)]
    return row["id"], lean_writer.Emit(program).program("P" + row["id"]), cases


def _comparable(case: Case) -> bool:
    return case.reference.code not in ("timeout", *KILLED, 137) and len(case.reference.screen) <= LONGEST_SCREEN


def _run_lean(name: str, programs: list[Prepared], limit: int) -> str:
    text = HEADER
    for identifier, source, cases in programs:
        text += source + "\n"
        for case in cases:
            text += f'#eval LeanRun.go P{identifier}.cob "{case.folder}" [{", ".join(map(lean_writer.ls, case.names))}]\n'
    file = W / f"{name}.lean"
    file.write_text(text)
    try:
        return subprocess.run(["lean", "--tstack=1000000", str(file)], capture_output=True, text=True, timeout=limit).stdout
    except subprocess.TimeoutExpired:
        return ""


def lean(batch: list[Prepared]) -> tuple[dict[str, list[Verdict]], str]:
    """Run a batch in one process; if it takes too long, run what is missing one process at a time."""
    output = _run_lean("B" + batch[0][0], [(i, source, [c for c in cases if _comparable(c)]) for i, source, cases in batch], 25)
    for identifier, source, cases in batch:
        for k, case in enumerate(cases):
            if _comparable(case) and not (case.folder / "status").exists():
                output += _run_lean(f"S{identifier}_{k}", [(identifier, source, [case])], 8)
    return {identifier: [verdict(case) for case in cases] for identifier, _, cases in batch}, output[:400]


def verdict(case: Case) -> Verdict:
    """Compare what Lean wrote with the run of the reference."""
    code, screen, _, errors = case.reference
    if code in ("timeout", *KILLED) or len(screen) > LONGEST_SCREEN:
        return "endless", ""
    if (isinstance(code, int) and code < 0) or "SIGSEGV" in errors or "SIGABRT" in errors:
        return "reference crash", ""
    if code == 137:
        return "endless", ""
    file = case.folder / "status"
    status = file.read_text() if file.exists() else "absent"
    outside = status.startswith(("model", "size"))
    if status in ("fuel", "absent"):
        return "too long for Lean", ""
    if IBM and (code == 77) != outside:
        return "difference", f"Python {code}, Lean {status}"
    if outside:
        return "outside the model", status
    if status.startswith("fatal"):
        return "ok" if code else "difference", status
    word, *rest = status.split()
    if word != "ok":
        return "difference", status
    if int(rest[0]) != code:
        return "difference", f"return code {code}, Lean {status}"
    return _same_results(case)


def _same_results(case: Case) -> Verdict:
    folder, reference = case.folder, case.reference
    names = (folder / "names").read_text()
    files = {str(Path(name.rstrip())): (folder / f"out{i}").read_bytes() for i, name in enumerate(names.split("\n") if names else [])}
    screen = (folder / "screen").read_bytes()
    if (folder / "sent").exists() and (folder / "sent").read_text() != (folder / "asked").read_text():
        return "difference", "commands sent"
    if screen != reference.screen:
        return "difference", sandbox.screens_apart(("reference", "lean"), reference.screen, screen)
    if not difftest.same_files(reference.files, files):
        return "difference", sandbox.files_apart(reference.files, files)
    return "ok", ""


def _set_up() -> None:
    prove.prepare_lean("LeanRun")
    difftest.prepare_work()
    shutil.rmtree(W, ignore_errors=True)
    W.mkdir()
    if IBM:
        if not PY.exists():
            sys.exit(f"{PY} is missing: run checks/prove.py first, with the same IBM.")
        shutil.copy(PYTHON_RUNTIME / "cobolrt.py", PY)
        shutil.copy(Path(__file__).with_name("random_outside.py"), PY)


def main() -> None:
    """Compare the selection and keep the verdicts of a full run."""
    start = time.time()
    rows = scan.selection(sys.argv[1:])
    _set_up()
    with scan.pool(6) as workers:
        prepared = [x for x in workers.map(prepare, rows, chunksize=2) if x]
    print(f"references ready in {time.time() - start:.0f} s", flush=True)
    prepared.sort(key=lambda x: -len(x[1]))
    n = max(1, len(prepared) // 8)
    results: dict[str, list[Verdict]] = {}
    with scan.pool(4) as workers:
        for verdicts, output in workers.imap_unordered(lean, [prepared[i::n] for i in range(n) if prepared[i::n]]):
            results.update(verdicts)
            if output.strip():
                print(output[:300])
    print(len(results), collections.Counter(status for verdicts in results.values() for status, _ in verdicts), f"{time.time() - start:.0f} s")
    for identifier, verdicts in results.items():
        if details := [detail for status, detail in verdicts if status == "difference"]:
            print(identifier[:6], details[0][:230])
    if len(sys.argv) == 1:
        scan.save(f"lean{scan.SUFFIX}.json", results)


if __name__ == "__main__":
    main()
