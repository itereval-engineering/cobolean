"""Differential test: the program compiled by GnuCOBOL against its Python translation, with the same inputs and the same frozen clock.

    CORPUS=FOLDER python3 checks/difftest.py                 # the programs that scan.py accepts; writes FOLDER/diff.json
    CORPUS=FOLDER python3 checks/difftest.py ID...           # the programs whose id starts so

The screen, the return code and the files are compared. scan.py describes the corpus, sandbox.py what running a program needs."""

import collections
import re
import shutil
import subprocess
import sys
import tempfile
import traceback
from collections.abc import Callable
from pathlib import Path

import indexed_files
import sandbox
import scan
from program_inputs import keyboard, make_files
from sandbox import Extra, Files, Outcome, run
from scan import Row

from cobolean import python_writer
from cobolean.parser import Program, parse
from cobolean.paths import PYTHON_RUNTIME
from cobolean.source import Unsupported

Verdict = tuple[str, str]  # what a run shows, and the detail

S = scan.WORK
VARIANTS = 3
FLAGS: list[str] = []  # options of cobc for the called programs
READER = S / "read_bdb"
KILLED = (-9, -24, -25, 152, 153)  # stopped by a limit of the sandbox
FAILURES = ("difference", "tool error")
LOST_NAME = re.compile(r"\(status = 31\) for file \S+ \(''\)")  # ASSIGN TO WORD, where WORD is not declared
NAME_LOST = "GnuCOBOL 3.1.2 lost the name of a file: docs/what-is-proved.md"
UNFINISHED = ("outside the model", "endless")


def prepare_work() -> None:
    """Make the folders that the runs share, once, before the workers start."""
    for name in ("bin", "py", "mod", "lib", "run"):
        (S / name).mkdir(parents=True, exist_ok=True)
    (S / "run").chmod(0o777)
    sandbox.check_ready(S / "run")
    for name in ("cobolrt.py", "terminal.py"):  # the second one shows the full screens
        shutil.copy(PYTHON_RUNTIME / name, S / "py")
    indexed_files.build_reader(READER)


def compile_cobol(row: Row, output: Path, *options: str) -> subprocess.CompletedProcess[bytes]:
    """Compile with GnuCOBOL in an empty folder, so that nothing but the copybooks of the corpus is found."""
    free = ["-free"] if row["fmt"] == "free" else []
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "p.cob").write_bytes(scan.clean_source(row))
        command = ["cobc", *options, "-w", *FLAGS, *free, "-o", str(output), *scan.include_options(row), "p.cob"]
        return subprocess.run(command, cwd=folder, capture_output=True, timeout=100)


def libs(row: Row, used: dict[str, Row]) -> Extra:
    """Compile the called programs as modules, under every spelling of the CALL statements, since GnuCOBOL looks for that file name."""
    if not used:
        return ()
    spellings: dict[str, set[str]] = {}
    for program in (row, *used.values()):
        for m in re.finditer(rb"[\"']([\w$ -]+)[\"']", scan.source_file(program).read_bytes()):
            name = m[1].decode("latin-1").strip()
            spellings.setdefault(name.upper(), {name.upper()}).add(name)
    folder = S / "lib" / row["id"]
    folder.mkdir(parents=True, exist_ok=True)
    for name, program in used.items():
        module = S / "mod" / (program["id"] + ".so")
        if not module.exists():  # built apart: another worker may want it too
            with tempfile.TemporaryDirectory(dir=module.parent) as folder_of_build:
                built = Path(folder_of_build) / module.name
                compile_cobol(program, built, "-m")
                if built.exists():
                    built.replace(module)
        for spelling in spellings.get(name, {name}):
            link = folder / (spelling + ".so")
            if not link.exists():
                link.symlink_to(module)
    return (("COB_LIBRARY_PATH", str(folder)),)


def as_ours(relative: bytes, record: int) -> bytes:
    """A relative file of GnuCOBOL (the size of the record or 0, then its bytes) in the format of our runtime."""
    slots = [relative[i : i + 8 + record] for i in range(0, len(relative), 8 + record)]
    return b"".join(b"%010d" % (n + 1) + slot[8:] for n, slot in enumerate(slots) if any(slot[:8]))


def same_content(reference: bytes, translated: bytes) -> bool:
    if reference == translated:
        return True
    sizes = (n - 8 for n in range(9, len(reference) + 1) if len(reference) % n == 0 and len(translated) % (n + 2) == 0)
    return any(as_ours(reference, size) == translated for size in sizes)


def same_files(reference: Files, translated: Files) -> bool:
    """Compare the names and the content of the files; GnuCOBOL and our runtimes each have a format for the indexed and the relative ones."""
    indexed = indexed_files.indexed_names(reference)
    alternates = {name: indexed_files.alternate_files(name, indexed) for name in indexed}
    beside = {other for others in alternates.values() for other in others}
    if reference.keys() - beside != translated.keys():
        return False
    return all(
        indexed_files.same_indexed(READER, reference[name], [reference[other] for other in alternates[name]], ours)
        if name in indexed
        else same_content(reference[name], ours)
        for name, ours in translated.items()
    )


def workspace(prefix: str) -> tuple[Path, Path]:
    """Make a new folder to delete afterwards and, four levels below, the one to run in: some programs write in `..`."""
    base = Path(tempfile.mkdtemp(prefix=prefix, dir=S / "run"))
    folder = base / "1" / "2" / "3" / "4"
    folder.mkdir(parents=True)
    return base, folder


def _interrupted(reference: Outcome, translated: Outcome) -> Verdict | None:
    """Judge the runs that did not reach their end; None when both did."""
    (rc, o1, f1, e1), (rp, o2, f2, e2) = reference, translated
    if "timeout" in (rc, rp) or rc in KILLED or rp in (*KILLED, 120):
        return "endless" if sandbox.same_start(o1, o2) else "difference", f"return codes {rc} {rp}"
    if isinstance(rc, int) and (rc < 0 or rc == 139 or "SIGSEGV" in e1 or "SIGABRT" in e1):
        return "reference crash", str(rc)
    if LOST_NAME.search(e1):
        return "reference crash", NAME_LOST
    if rp == 77:
        return "outside the model" if o1.startswith(o2) else "difference", e2.strip()[-90:]
    if rp == 1 and "runtime error" in e2:
        changed = [name for name in {*f1, *f2} if f1.get(name) != f2.get(name)]
        agree = rc != 0 and o1 == o2 and same_files(f1, f2)
        return "ok" if agree else "difference", f"fatal {rc} {o1[-60:]!r} {o2[-60:]!r} {changed} {e1[-80:]}"
    return None


def judge(reference: Outcome, translated: Outcome, compare_errors: bool) -> Verdict:
    """Compare two runs; the error output counts only for a program that writes to it."""
    if verdict := _interrupted(reference, translated):
        return verdict
    (rc, o1, f1, e1), (rp, o2, f2, e2) = reference, translated
    if rp != 0 and "Traceback" in e2:
        return "difference", f"python: {rc} {rp} {e2[-200:]}"
    if rc != rp:
        return "difference", f"return code {rc} {rp} {e1[-80:]} | {e2[-80:]}"
    if compare_errors and e1 != e2 and "libcob:" not in e1:
        return "difference", f"stderr {e1[-80:]!r} {e2[-80:]!r}"
    if o1 != o2:
        return "difference", sandbox.screens_apart(("cobol", "python"), o1, o2)
    if not same_files(f1, f2):
        return "difference", sandbox.files_apart(f1, f2)
    return "ok", "" if rc == 0 else f"return code {rc}"


def test(row: Row, program: Program, used: dict[str, Row], variants: int = VARIANTS, py: Path | None = None) -> list[Verdict]:
    """Judge each variant of the inputs: ok, difference, outside the model, reference crash or endless."""
    identifier = row["id"]
    py = py or S / "py" / f"{identifier}.py"
    library = libs(row, used)
    compare_errors = "display_error(" in py.read_text()
    sides = (
        ("cobol", [str(S / "bin" / identifier)], library),
        ("python", ["python3", "-B", "-S", str(py)], (("PYTHONPATH", str(S / "py")), *library)),
    )
    verdicts = []
    for variant in range(variants):
        outcomes = []
        for side, command, extra in sides:
            base, folder = workspace(f"{identifier}_{side}_")
            try:
                make_files(program, folder, variant)
                sandbox.give_to_nobody(base)
                outcomes.append(run(command, folder, keyboard(variant), extra))
            finally:
                shutil.rmtree(base, ignore_errors=True)
        verdicts.append(judge(outcomes[0], outcomes[1], compare_errors))
    return verdicts


def write_python(row: Row, program: Program, folder: Path) -> str:
    """Translate a program of the corpus and keep the result, which the later scripts read."""
    text = python_writer.generate(program, f"{row['repo']}/{row['path']}".replace("\\", "/"))
    (folder / f"{row['id']}.py").write_text(text)
    return text


def one(row: Row) -> tuple[str, list[Verdict] | None]:
    """Translate and test a program; None when it is refused."""
    try:
        used: dict[str, Row] = {}
        program = parse(scan.load(row), scan.finder(row, used))
        if program.issues or not program.paras:
            return row["id"], None
        write_python(row, program, S / "py")
        return row["id"], test(row, program, used)
    except Unsupported:
        return row["id"], None
    except Exception:
        return row["id"], [("tool error", traceback.format_exc()[-300:])]


def summary(verdicts: list[Verdict]) -> str:
    """Sum up a program: one difference condemns it, and it is "ok" only if no run stopped outside the model or without an end."""
    seen = {status for status, _ in verdicts}
    if seen & set(FAILURES):
        return "difference"
    if "ok" not in seen:
        return "inconclusive"
    return "partly ok" if seen & set(UNFINISHED) else "ok"


def report(results: dict[str, list[Verdict]], total: Callable[[list[Verdict]], str] = summary) -> None:
    """Print the totals, then the first difference of at most 45 programs."""
    print(len(results), dict(collections.Counter(map(total, results.values()))))
    print(collections.Counter(status for verdicts in results.values() for status, _ in verdicts))
    failures = {i: [detail for status, detail in verdicts if status in FAILURES] for i, verdicts in results.items()}
    for identifier, details in [(i, details) for i, details in failures.items() if details][:45]:
        print(identifier[:6], details[0].replace("\n", " ")[-230:])


def main() -> None:
    """Test the selection and keep the verdicts of a full run."""
    rows = scan.selection(sys.argv[1:], suffix="")
    prepare_work()
    with scan.pool(6) as workers:
        results = {i: verdicts for i, verdicts in workers.imap_unordered(one, rows, chunksize=2) if verdicts}
    if len(sys.argv) == 1:
        scan.save("diff.json", results)
    report(results)


if __name__ == "__main__":
    main()
