"""The programs of a corpus in IBM mode against ironwork: screen, return code and files, for two sets of inputs.

    CORPUS=FOLDER IBM=COMPAT IRONWORK=COMMAND python3 checks/ibm_corpus_ironwork.py [ID...]    # writes FOLDER/diff_ironwork.json

ironwork knows a file only by a DD name: the ASSIGN clauses are rewritten for it. An indexed file is compared only through what the
program displays of it. ironwork.py says what IRONWORK is and what an agreement is worth; scan.py describes the corpus."""

import collections
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import NamedTuple

import difftest
import ironwork
import sandbox
import scan
from difftest import KILLED, Verdict
from program_inputs import keyboard, make_files
from sandbox import OUTPUT_LIMIT, Files, Outcome
from scan import Row

from cobolean.parser import Program, parse
from cobolean.paths import PYTHON_RUNTIME

PY = scan.WORK / "py_ibm"
RUNS = scan.WORK / "ironwork"  # the folders that its sandbox sees as /w
ABEND, RETURN_CODE_IN_TEXT = 240, 239  # what ironwork returns after an abnormal end, and when the return code is over 238
REFUSALS = range(241, 247)
OPTIONS = ["--compliance", "extended", "--clock", sandbox.CLOCK.replace(" ", "T"), "-I", "/w/copybooks", "-L", "/w/lib"]
LARGEST_COPYBOOK = 300_000
NOT_A_NAME = r"(?!(?:ORGANI[SZ]ATION|ACCESS|FILE|STATUS|RECORD|SEQUENTIAL|INDEXED|LINE|RELATIVE|ALTERNATE|LOCK|PADDING|RESERVE|SHARING|IS)\b)"
WRITE_ADVANCING = r"\bWRITE\s+([\w-]+)(?:(?!\bWRITE\b|\bEND-WRITE\b|\.\s)[\s\S])*?\b(?:BEFORE|AFTER)\b"


class Case(NamedTuple):
    """A program ready for ironwork."""

    row: Row
    program: Program
    used: dict[str, Row]
    source: str  # with DD names
    names: dict[str, str]  # DD name -> name of the file on disk
    compared: dict[str, str]  # name on disk -> organization, for the files whose content is compared


def utf8(data: bytes) -> bytes:
    """ironwork reads UTF-8; the sources of a corpus are in UTF-8 or in latin-1."""
    try:
        data.decode("utf-8")
        return data
    except UnicodeDecodeError:
        return data.decode("latin-1").encode("utf-8")


def latin(data: bytes) -> bytes:
    """Bring the output of ironwork back to one byte per character, as ours."""
    return data.decode("utf-8", "replace").encode("latin-1", "replace")


def disk_name(file: dict) -> str | None:
    """Give the name that program_inputs.make_files uses; None if it is not known beforehand."""
    name = file["assign"][1]
    return None if file.get("to_item") or not name or name[0] in "</" or ".." in name or "\\" in name else name


def with_dd_names(source: str, files: list[dict]) -> tuple[str, dict[str, str]] | None:
    """Make every ASSIGN name a DD, one for each file on disk; None if a clause is not found."""
    names: dict[str, str] = {}
    for file in files:
        name = disk_name(file)
        dd = next((known for known, other in names.items() if other == name), f"DD{len(names)}")
        select = rf"(?im)(^[^*\n]{{0,60}}\bSELECT\s+(?:OPTIONAL\s+)?{re.escape(file['cob'])}\s[^.]*?\bASSIGN\s+(?:TO\s+)?)"
        assigned = rf"(?:(?:\"[^\"\n]*\"|'[^'\n]*'|{NOT_A_NAME}[\w-]+)\s*)+"
        source, n = re.subn(select + assigned, rf"\g<1>{dd}\n{' ' * 11}", source)
        if n != 1 or name is None:
            return None
        names[dd] = name
    return source, names


def printed(source: str, files: list[dict]) -> set[str]:
    """Find the files written by WRITE ... BEFORE or AFTER: their control characters differ (see docs/internals/IBM.md)."""
    records = {m[1].upper() for m in re.finditer(WRITE_ADVANCING, source, re.I)}
    return {file["cob"] for file in files if any(record.cob.upper() in records for record in file["recs"])}


def contents(folder: Path, compared: dict[str, str]) -> Files:
    """Read the files that the program leaves."""
    return {name: (folder / name).read_bytes()[:OUTPUT_LIMIT] for name in compared if (folder / name).is_file()}


def _prepare_folder(case: Case, folder: Path, variant: int) -> None:
    folder.chmod(0o755)
    for name in ("copybooks", "lib", "files"):
        (folder / name).mkdir()
    (folder / "p.cbl").write_text(case.source, "utf-8", newline="")
    make_files(case.program, folder / "files", variant)
    sandbox.give_to_nobody(folder / "files")
    for copybooks in scan.incs(case.row["repo"], scan.source_file(case.row)):
        for file in copybooks.iterdir():
            target = folder / "copybooks" / file.name
            if file.is_file() and file.stat().st_size < LARGEST_COPYBOOK and not target.exists():
                target.write_bytes(utf8(scan.clean(file)))
    for name, called in case.used.items():
        (folder / "lib" / f"{name}.cbl").write_bytes(utf8(scan.clean_source(called)))


def run_ironwork(case: Case, variant: int) -> Outcome:
    """Run the program with ironwork, in its own sandbox."""
    folder = Path(tempfile.mkdtemp(dir=RUNS))
    screen = folder / "screen"
    code: int | str = "timeout"
    errors = ""
    try:
        _prepare_folder(case, folder, variant)
        files = [option for dd, name in case.names.items() for option in ("--dd", f"{dd}=/w/files/{name}")]
        command = [ironwork.command(), str(folder), "run", "/w/p.cbl", *OPTIONS, *files]
        with screen.open("wb") as output:
            try:
                r = subprocess.run(command, input=keyboard(variant), stdout=output, stderr=subprocess.PIPE, timeout=6)
                code, errors = r.returncode, r.stderr.decode("utf-8", "replace")
            except subprocess.TimeoutExpired:
                pass
        written = contents(folder / "files", case.compared)
        written = {name: latin(data) if case.compared[name] == "line" else data for name, data in written.items()}
        return Outcome(code, latin(screen.read_bytes()[:OUTPUT_LIMIT]), written, errors)
    finally:
        shutil.rmtree(folder)


def run_python(case: Case, variant: int) -> Outcome:
    """Run the translation in the sandbox of difftest.py."""
    identifier = case.row["id"]
    base, folder = difftest.workspace(f"{identifier}_ironwork_")
    try:
        make_files(case.program, folder, variant)
        sandbox.give_to_nobody(base)
        outcome = sandbox.run(["python3", "-B", "-S", str(PY / f"{identifier}.py")], folder, keyboard(variant), (("PYTHONPATH", str(PY)),))
        return outcome._replace(files=contents(folder, case.compared))
    finally:
        shutil.rmtree(base)


def _stopped(theirs: Outcome, ours: Outcome) -> Verdict | None:
    """Judge the runs that did not reach their end; None when both did."""
    (rc, o1, _, e1), (rp, o2, _, e2) = theirs, ours
    if rc == ABEND and rp == 1:
        return "ok", ""  # after an abnormal end, the files left open cannot be compared
    if rc in REFUSALS:
        return "refused by ironwork", next((x for x in e1.splitlines() if "warning" not in x and "informational" not in x), "")[-200:]
    if "timeout" in (rc, rp) or rc in (*KILLED, 137) or rp in (*KILLED, 120):
        return "endless" if sandbox.same_start(o1, o2) else "difference", f"return codes {rc} {rp}"
    if rp == 77:
        return "outside the model" if o1.startswith(o2) else "difference", f"{rc} {e1[-90:]!r} | {e2.strip()[-90:]}"
    return None


def judge(theirs: Outcome, ours: Outcome) -> Verdict:
    """Compare two runs."""
    if theirs.code == RETURN_CODE_IN_TEXT and (m := re.search(r"RETURN-CODE (\d+) exits 239", theirs.errors)):
        theirs = theirs._replace(code=int(m[1]) & 255)
    if verdict := _stopped(theirs, ours):
        return verdict
    codes = f"{theirs.code} {ours.code}"
    if theirs.screen != ours.screen:
        errors = theirs.errors.strip()[-150:] if isinstance(theirs.code, int) and theirs.code > 238 else ""
        return "difference", f"{sandbox.screens_apart(('ironwork', 'python'), theirs.screen, ours.screen)} | {codes} {errors}"
    if theirs.files != ours.files:
        return "difference", sandbox.files_apart(theirs.files, ours.files)
    if theirs.code == ABEND:
        return "ok" if ours.code else "difference", f"abnormal end {theirs.errors[-150:]!r} | {ours.code} {ours.errors[-90:]!r}"
    return "ok" if theirs.code == ours.code else "difference", f"return code {codes}"


def _case(row: Row, program: Program, used: dict[str, Row]) -> Case | None:
    """Rewrite the program for ironwork; None when an ASSIGN clause resists."""
    files = [file for file in program.files.values() if file.get("used") and not file["sd"]]
    text = utf8(scan.clean_source(row)).decode("utf-8")
    rewritten = with_dd_names(text, files)
    if rewritten is None or any(re.search(rb"(?i)\bSELECT\s", scan.clean_source(called)) for called in used.values()):
        return None
    skipped = printed(text, files)
    compared = {name: file["org"] for file in files if file["org"] != "indexed" and file["cob"] not in skipped and (name := disk_name(file))}
    return Case(row, program, used, *rewritten, compared)


def one(row: Row) -> tuple[str, list[Verdict] | None]:
    """Translate and compare a program; None when it is refused or uses a relative file."""
    used: dict[str, Row] = {}
    program = parse(scan.load(row), scan.finder(row, used), scan.IBM)
    if program.issues or not program.paras or any(file["org"] == "relative" for file in program.files.values()):
        return row["id"], None
    difftest.write_python(row, program, PY)
    case = _case(row, program, used)
    if case is None:
        return row["id"], [("ASSIGN not rewritten", "")]
    return row["id"], [judge(run_ironwork(case, variant), run_python(case, variant)) for variant in (0, 1)]


def total(verdicts: list[Verdict]) -> str:
    """Sum up a program: one difference condemns it."""
    seen = [status for status, _ in verdicts]
    return next((status for status in ("difference", "ok") if status in seen), seen[0])


def main() -> None:
    """Compare the selection and keep the verdicts of a full run."""
    if not scan.IBM:
        sys.exit("Set IBM to COMPAT or EXTEND: ironwork is compared with the IBM mode.")
    ironwork.command()
    rows = scan.selection(sys.argv[1:])
    difftest.prepare_work()
    for folder in (PY, RUNS):
        folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(PYTHON_RUNTIME / "cobolrt.py", PY)
    with scan.pool(4) as workers:
        results = {i: verdicts for i, verdicts in workers.imap_unordered(one, rows, chunksize=2) if verdicts}
    if len(sys.argv) == 1:
        scan.save("diff_ironwork.json", results)
    print(len(results), collections.Counter(map(total, results.values())), collections.Counter(s for v in results.values() for s, _ in v))
    for identifier, verdicts in results.items():
        if details := [detail for status, detail in verdicts if status == "difference"]:
            print(identifier[:6], details[0][:330])


if __name__ == "__main__":
    main()
