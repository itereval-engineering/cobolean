"""Run the Rust programs against GnuCOBOL: same input, same clock and same sandbox as difftest.py.

    uv run python checks/difftest_rust.py FOLDER N [SEED]       # FOLDER: the output of prove_rust.py; N programs at random, without CALL
    ONLY=call uv run python checks/difftest_rust.py ...         # only those with CALL, their subprograms compiled beside them
    ONLY=indexed uv run python checks/difftest_rust.py ...      # only those with an indexed file
    IBM=EXTEND uv run python checks/difftest_rust.py ...        # IBM mode: against the Python translation, for want of an IBM compiler

The indexed files of GnuCOBOL are read with Berkeley DB (read_bdb.c, package libdb-dev) and compared record by record.
sandbox.py says what running a program needs, root among others. COBOLEAN_RUST_RUNTIME: another folder for the library."""

import collections
import os
import random
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from functools import partial
from multiprocessing import Pool
from pathlib import Path
from unittest import mock

import difftest
import rust_batch as batch
import sandbox
from sandbox import Extra, Files, Outcome

from cobolean import loading, python_writer
from cobolean.source import read
from cobolean.source_format import free_format

WORK = difftest.S
READER = WORK / "read_bdb"
COMPARED, STOPPED = WORK / "compared", WORK / "stopped"  # one line per event: the processes share nothing else
DIFFERENCE, TOOL_ERROR = difftest.FAILURES
NOT_COMPILED = "cobc refuses"
ONLY = os.environ.get("ONLY", "")
PATTERNS = {"call": rb"\bCALL\b", "indexed": rb"\bINDEXED\b"}

Result = list[difftest.Verdict]


def note(file: Path, text: str) -> None:
    with file.open("a", encoding="utf-8") as f:
        f.write(text + "\n")


def run(command: list[str], folder: Path, stdin: bytes, extra: Extra = ()) -> Outcome:
    """The reference is GnuCOBOL, or Python in IBM mode. For difftest.py, "python3" stands for the translated program."""
    if command[0] == "python3":
        return sandbox.run([str(WORK / "rbin" / Path(command[-1]).stem)], folder, stdin, extra)
    if not batch.IBM:
        return sandbox.run(command, folder, stdin, extra)
    program = WORK / "py" / f"{Path(command[0]).name}.py"
    result = sandbox.run(["python3", "-B", "-S", str(program)], folder, stdin, (("PYTHONPATH", str(program.parent)), *extra))
    if result.code == 77:
        note(STOPPED, "77")
    return result


def berkeley_records(content: bytes) -> tuple[bytes, int]:
    """The records of an indexed file of GnuCOBOL, in the order of their key, and how many there are."""
    with tempfile.NamedTemporaryFile() as f:
        f.write(content)
        f.flush()
        result = subprocess.run([str(READER), f.name], capture_output=True, check=True)
    return result.stdout, int(result.stderr)


def same_records(berkeley: bytes, ours: bytes) -> bool:
    """Both libraries keep the same records, each in its own format."""
    records, count = berkeley_records(berkeley)
    if ours.endswith(b"COBOLEAN"):  # after the records: a rank of 4 bytes for each record and alternate key, then the number of these keys
        ours = ours[: -(count * 4 * struct.unpack(">I", ours[-12:-8])[0] + 12)]
    note(COMPARED, "filled" if records else "empty")
    return records == ours


def same_files(expected: Files, found: Files) -> bool:
    """Byte for byte, except the indexed files."""
    indexed = {n for n, content in expected.items() if content[12:16] in difftest.BERKELEY_DB}
    alternate = {n for n in indexed if n.rsplit(".", 1)[-1].isdigit() and n.rsplit(".", 1)[0] in indexed}  # F.1, F.2: the other keys of F
    if expected.keys() - alternate != found.keys():
        return False
    return all(same_records(expected[n], found[n]) if n in indexed else expected[n] == found[n] for n in found)


def cobc(source: Path, output: Path, *extra: str) -> str:
    """Compile with GnuCOBOL. Returns the end of the message when it refuses."""
    form = ["-free"] if free_format(read(source, False)) else []
    folders = [x for folder in [source.parent, *batch.copybooks(source.parent.parent)] for x in ("-I", str(folder))]
    command = ["cobc", *extra, "-w", *form, *folders, "-o", str(output), str(source)]
    result = subprocess.run(command, cwd=output.parent, capture_output=True, text=True, timeout=60)
    return result.stderr[-100:] or "no message" if result.returncode else ""


def called_sources(source: Path) -> dict[str, Path]:
    """The programs that the translation includes, by the name used in CALL."""
    called: dict[str, Path] = {}
    known: dict[str, Path] = {}
    for file in loading.cobol_files(source.parent):
        if file.resolve() != source.resolve():
            for name in re.findall(r"PROGRAM-ID\s*\.\s*[\"']?([\w$-]+)", file.read_bytes().decode("latin-1"), re.I):
                known.setdefault(name.upper(), file)
    waiting = [source]
    while waiting:
        text = waiting.pop().read_bytes().decode("latin-1").upper()
        for name in re.findall(r"[\"']([\w$ -]+)[\"']", text):
            file = known.get(name.strip())
            if file and name.strip() not in called:
                called[name.strip()] = file
                waiting.append(file)
    return called


def modules(name: str, source: Path) -> tuple[Extra, str]:
    """The called programs as modules, under each spelling of their name: GnuCOBOL looks for the case written in CALL."""
    called = called_sources(source)
    if not called:
        return (), ""
    folder = WORK / "lib" / name
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    texts = b"\n".join(f.read_bytes() for f in {source, *called.values()}).decode("latin-1")
    spellings = {x.strip() for x in re.findall(r"[\"']([\w$ -]+)[\"']", texts)}
    for program, file in called.items():
        module = folder / f"{program}.so"
        if problem := cobc(file, module, "-m"):
            return (), problem
        for other in {s for s in spellings if s.upper() == program} - {program}:
            (folder / f"{other}.so").symlink_to(module)
    return (("COB_LIBRARY_PATH", str(folder)),), ""


def rustc(source: Path, output: Path, library: Path) -> str:
    """Compile one program without Cargo, which would build the library each time."""
    links = ["--extern", f"cobol={library}/libcobol.rlib", "-L", f"dependency={library}/deps"]
    command = ["rustc", "--edition", "2021", "-A", "warnings", "-C", "debuginfo=0", "--crate-name", "prog", *links, "-o", str(output), str(source)]
    result = subprocess.run(command, capture_output=True, text=True)
    return f"rustc: {result.stderr[-300:]}" if result.returncode else ""


def compare(folder: Path, library: Path, source: Path, name: str) -> Result:
    """Compile both programs and run them on each set of inputs."""
    program = batch.load(source)
    if program is None:
        return [(TOOL_ERROR, "refused now, but proved before")]
    if ONLY == "indexed" and not any(f["org"] == "indexed" for f in program.files.values()):
        return []
    environment: Extra = ()
    if batch.IBM:
        (WORK / "py" / f"{name}.py").write_text(python_writer.generate(program, source.name), encoding="utf-8")
    else:
        environment, problem = modules(name, source)
        if problem := problem or cobc(source, WORK / "bin" / name, "-x"):
            return [(NOT_COMPILED, problem)]
    if problem := rustc(folder / f"{name}.rs", WORK / "rbin" / name, library):
        return [(DIFFERENCE, problem)]
    with mock.patch.multiple(difftest, run=run, same_files=same_files, libs=lambda _row, _used: environment):
        return difftest.test({"id": name}, program, {}, py=folder / f"{name}.rs")


def one(folder: Path, library: Path, job: tuple[Path, str]) -> tuple[Path, Result]:
    """A crash of this check is a result to look at, not the end of the others."""
    source, name = job
    try:
        return source, compare(folder, library, source, name)
    except Exception as error:
        return source, [(TOOL_ERROR, f"{type(error).__name__} {error}"[-200:])]
    finally:
        for place in ("bin", "rbin"):
            (WORK / place / name).unlink(missing_ok=True)
        shutil.rmtree(WORK / "lib" / name, ignore_errors=True)


def wanted(source: Path) -> bool:
    """Without ONLY, the programs with CALL are left out: they need their modules, and another run."""
    content = source.read_bytes()
    if ONLY:
        return bool(re.search(PATTERNS[ONLY], content, re.I))
    return bool(batch.IBM) or not re.search(PATTERNS["call"], content, re.I)


def prepare() -> None:
    """The folders and the tools that the sandbox needs."""
    difftest.prepare_work()
    (WORK / "rbin").mkdir(exist_ok=True)
    subprocess.run(["cc", str(Path(__file__).with_name("read_bdb.c")), "-o", str(READER), "-ldb"], check=True)
    COMPARED.write_text("", encoding="utf-8")
    STOPPED.write_text("", encoding="utf-8")


def main() -> int:
    start = time.time()
    folder, count = Path(sys.argv[1]).resolve(), int(sys.argv[2])
    prepare()
    programs = batch.proved_programs(folder, wanted)
    random.Random(sys.argv[3] if len(sys.argv) > 3 else "1").shuffle(programs)
    with Pool(4) as pool:
        results = pool.map(partial(one, folder, batch.rust_library()), programs[:count], chunksize=2)
    print(f"{len(results)} programs, {time.time() - start:.0f} s, runs:", dict(collections.Counter(v for _, r in results for v, _ in r)))
    if batch.IBM:
        print("stops of Python with exit code 77:", len(STOPPED.read_text(encoding="utf-8").split()))
    else:
        print("indexed files compared:", dict(collections.Counter(COMPARED.read_text(encoding="utf-8").split())))
    bad = [(source, [d for v, d in r if v in (DIFFERENCE, TOOL_ERROR)]) for source, r in results]
    bad = [(source, details) for source, details in bad if details]
    print("programs with a difference:", len(bad))
    for source, details in bad:
        print(source, "|", details[0][:330])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
