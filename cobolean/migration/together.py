"""Run a program of which one part is translated and the other is COBOL: two processes that work in turn, linked by two pipes."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from cobolean.migration.comparison import STOPPED, Outcome
from cobolean.migration.running import Given, cobol_ending, environment, given_to_cobol, place_of, taken_from_cobol

ACROSS = {"python": "crossing:Crossing", "java": "cobol.Crossing"}


def _wait(both: list[subprocess.Popen[bytes]], seconds: float) -> bool:
    """False if they had to be stopped."""
    limit = time.monotonic() + seconds
    try:
        for process in both:
            process.wait(max(0.0, limit - time.monotonic()) if seconds else None)
    except subprocess.TimeoutExpired:
        return False
    finally:
        for process in both:
            if process.poll() is None:
                process.kill()
                process.wait()
    return True


def _started(commands: list[list[str]], boxes: list[Path], endings: list[Path], given: Given, target: str) -> tuple[list[int | None], bytes, list[str]]:
    """The exit code and the errors of the COBOL, then of the translation. They write on the same screen."""
    to_cobol, to_translation = os.pipe(), os.pipe()
    pipes = [(to_cobol[0], to_translation[1]), (to_translation[0], to_cobol[1])]
    both: list[subprocess.Popen[bytes]] = []
    with tempfile.TemporaryFile() as typed, tempfile.TemporaryFile() as screen, tempfile.TemporaryFile() as first, tempfile.TemporaryFile() as second:
        errors = [first, second]
        typed.write(given.typed)
        typed.seek(0)
        for k, command in enumerate(commands):
            crossing = {"COBOLEAN_CROSSING": ",".join(map(str, pipes[k])), "COBOLEAN_OTHER": str(endings[1 - k]), "COBOLEAN_OUTSIDE": ACROSS[target]}
            environ = {**environment(given, endings[k]), **crossing}
            try:
                both.append(subprocess.Popen(command, cwd=boxes[k], stdin=typed, stdout=screen, stderr=errors[k], env=environ, pass_fds=pipes[k]))
            except OSError as error:  # the other part, if it has started, sees that it is alone
                errors[k].write(str(error).encode())
        for end in (*to_cobol, *to_translation):  # a side sees that the other has ended when nobody else holds the pipe
            os.close(end)
        in_time = _wait(both, given.seconds)
        for file in (screen, *errors):
            file.seek(0)
        told = [e.read().decode("latin-1") for e in errors]
        return [p.returncode if in_time and len(both) == len(commands) else None for p in both], screen.read(), told


def _ending(codes: list[int | None], endings: list[Path], errors: list[str], main: bool) -> str:
    """How the whole program ended. A part that could not go on is never taken for an abend of the program."""
    if any(code is None or code < 0 or code == 77 and not ending.exists() for code, ending in zip(codes, endings, strict=True)):
        return STOPPED
    ours = endings[1].read_text(encoding="ascii") if endings[1].exists() else STOPPED
    theirs = cobol_ending(endings[0], errors[0])
    if STOPPED in (ours, theirs) or "abend" in (ours, theirs):
        return STOPPED if STOPPED in (ours, theirs) else "abend"
    return theirs if main else ours


def run(command: list[str], program: Path, loaders: Path, build: Mapping[str, Any], given: Given) -> Outcome:
    """Each part has a folder with its own files."""
    part, files = build["part"], build["files"]
    theirs = {dd: about for dd, about in files.items() if dd in part["files"]}
    ours = {dd: about for dd, about in files.items() if dd not in theirs or dd in part["shared"]}
    with tempfile.TemporaryDirectory(prefix="parts-") as folder:
        boxes, endings = [Path(folder, n) for n in ("cobol", "translated")], [Path(folder, n) for n in ("cobol-ending", "ending")]
        for box in boxes:
            box.mkdir()
        given_to_cobol(boxes[0], Path(folder, "loading"), loaders, theirs, given)
        for dd, about in ours.items():
            if (content := given.files.get(dd)) is not None:
                place_of(boxes[1], about).write_bytes(content)
        start = time.perf_counter()
        commands = [[str(program)], [sys.executable if c == "{python}" else c for c in command]]
        codes, screen, errors = _started(commands, boxes, endings, given, build["target"])
        seconds = time.perf_counter() - start
        ending = _ending(codes, endings, errors, part["main"])
        if ending == STOPPED:
            late = f"stopped after {given.seconds:.0f} seconds\n" * (None in codes)
            return Outcome(STOPPED, screen, late + "".join(errors), {dd: given.files.get(dd) for dd in files}, [], seconds)
        found, others = taken_from_cobol(boxes[0], Path(folder, "loading"), loaders, theirs, given)
        found |= {dd: place_of(boxes[1], a).read_bytes() if place_of(boxes[1], a).exists() else None for dd, a in ours.items()}
        others += sorted({p.name for p in boxes[1].iterdir()} - {a["assign"] for a in ours.values()})
        return Outcome(ending, screen, "".join(errors), found, others, seconds)
