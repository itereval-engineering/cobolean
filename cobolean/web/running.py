"""Runs a translated program in a folder of its own, on explicit request only."""

import contextlib
import os
import shutil
import subprocess
import sys
import threading
from pathlib import Path
from typing import TYPE_CHECKING, Any

from cobolean import paths
from cobolean.web import bank
from cobolean.web.jobs import Job, Stopped, kill
from cobolean.web.workspace import decode

if TYPE_CHECKING:
    from cobolean.web.service import Asked, Service

SECONDS = 20
OUTPUT = 1_000_000
PREVIEW = 20_000
INPUT_FILE = 200 * 1024 * 1024
CONFINED = Path(__file__).resolve().parent / "confined.py"


def bring(result: dict[str, Any], asked: "Asked", work: Path, root: Path) -> list[str]:
    """Copy the data files that the program names, when they are next to the source."""
    copied = []
    for file in result["data_files"]:
        name = file["path"].replace("\\", "/")
        if not name or name.startswith("/") or ".." in Path(name).parts:
            continue
        place = bank.data_file(name) if asked.collection == "bank" else asked.source.parent / name
        if not place.resolve().is_relative_to(root.resolve()) or not place.is_file() or place.stat().st_size > INPUT_FILE:
            continue
        (work / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(place, work / name)
        copied.append(name)
    return copied


def listen(stream: Any, kept: bytearray, process: subprocess.Popen) -> None:
    """Keep the start of the output. A program that never stops writing is stopped."""
    while data := stream.read1(65536):
        kept += data
        if len(kept) > OUTPUT:
            kill(process)
            return


def readable(data: bytes, file: dict[str, Any] | None, ibm: bool) -> dict[str, Any]:
    """The start of a file, for the screen. A file without line ends is cut into records; those of a mainframe are in EBCDIC."""
    if not file or file["organization"] == "line":
        return {"preview": decode(data)[0], "ebcdic": False}
    size = file["record"]
    text = data.decode("cp037" if ibm else "latin-1")
    text = "".join(c if c.isprintable() else "\N{MIDDLE DOT}" for c in text)
    return {"preview": "\n".join(text[i : i + size] for i in range(0, len(text), size)), "ebcdic": ibm}


def files_after(work: Path, before: dict[str, tuple[int, int]], described: list[dict[str, Any]], ibm: bool) -> list[dict[str, Any]]:
    """What the program wrote."""
    known, found = {f["path"]: f for f in described}, []
    for path in sorted(p for p in work.rglob("*") if p.is_file()):
        name, state = path.relative_to(work).as_posix(), path.stat()
        if before.get(name) != (state.st_size, state.st_mtime_ns):
            with path.open("rb") as handle:
                data = handle.read(PREVIEW)
            found.append({"name": name, "size": state.st_size, "whole": state.st_size <= PREVIEW, **readable(data, known.get(name), ibm)})
    return found


def run(service: "Service", asked: "Asked", typed: str, job: Job) -> dict[str, Any]:
    """Translate, then run with the given input."""
    folder = service.results / job.id
    work = folder / "work"
    work.mkdir(parents=True)
    job.stage = "translate"
    result, _ = job.ask(service.request(asked, "translate", folder), SECONDS * 3)
    if result["status"] != "translated":
        raise Stopped("The program is refused: there is nothing to run.")
    program = folder / result["name"]
    program.write_text(result["text"], encoding="utf-8", newline="\n")
    shutil.copyfile(paths.PYTHON_RUNTIME / "cobolrt.py", folder / "cobolrt.py")
    copied = bring(result, asked, work, service.workspace.roots()[asked.collection])
    before = {p.relative_to(work).as_posix(): (p.stat().st_size, p.stat().st_mtime_ns) for p in work.rglob("*") if p.is_file()}
    job.stage = "run"
    said, code, reason = execute(job, program, work, typed)
    files = files_after(work, before, result["data_files"], bool(asked.options["ibm"]))
    return {
        **said,
        "covers": result["covers"],
        "code": code,
        "reason": reason,
        "copied": copied,
        "files": files,
        "outside": result["outside"],
    }


def execute(job: Job, program: Path, work: Path, typed: str) -> tuple[dict[str, str], int, str]:
    """Run in the confined process. Returns the output, the exit code, and why it was stopped if it was."""
    pipe = subprocess.PIPE
    kept = {name: os.environ[name] for name in ("PATH", "SYSTEMROOT", "TZ") if name in os.environ}
    process = job.start_process([sys.executable, "-I", str(CONFINED), str(program)], cwd=work, stdin=pipe, stdout=pipe, stderr=pipe, env=kept)
    streams = {"stdout": bytearray(), "stderr": bytearray()}
    listeners = [threading.Thread(target=listen, args=(getattr(process, n), kept_, process), daemon=True) for n, kept_ in streams.items()]
    for listener in listeners:
        listener.start()
    data = typed if typed.endswith("\n") or not typed else typed + "\n"
    reason = ""
    feeder = threading.Thread(target=feed, args=(process, data.encode("utf-8")), daemon=True)
    feeder.start()
    try:
        process.wait(SECONDS)
    except subprocess.TimeoutExpired:
        reason = f"Stopped after {SECONDS} seconds."
        kill(process)
        process.wait()
    for listener in listeners:
        listener.join(5)
    job.processes.discard(process)
    if job.stopped:
        reason = "Stopped."
    if max(map(len, streams.values())) > OUTPUT:
        reason = "Stopped: the program wrote more than 1 MB on the screen."
    return {n: decode(bytes(b[:OUTPUT]))[0] for n, b in streams.items()}, process.returncode, reason


def feed(process: subprocess.Popen, data: bytes) -> None:
    """Type the input. The program may end before it reads all of it."""
    with contextlib.suppress(BrokenPipeError, OSError):
        process.stdin.write(data)  # ty: ignore[missing-union-attribute]
        process.stdin.close()  # ty: ignore[missing-union-attribute]
