"""Run one program in a folder of its own, on copies: whatever it does, the files of the job are not touched."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from cobolean.migration import reference
from cobolean.migration.comparison import STOPPED, Outcome
from cobolean.migration.desk import Asked, Desk
from cobolean.migration.ledger import MigrationError, digest, fingerprint

CLOCK = "%Y-%m-%d %H:%M:%S"


@dataclass
class Given:
    """What a run receives: its files, its standard input and the time."""

    files: dict[str, bytes | None]  # DD name -> content, None when there is no file
    typed: bytes = b""
    clock: str = ""  # the time that both programs see during the whole run, or nothing: the real one
    seconds: float = field(default=0.0)  # how long it may take, 0: no limit
    tape: list[Asked] | None = None  # the SQL statements of the run and their answers, None for a program without SQL
    desk: Desk | None = None  # who answers EXEC SQL now

    def entry(self) -> str:
        """The same fingerprint for the same data."""
        sql = {} if self.tape is None else {"sql": self.tape}
        return fingerprint({"files": {dd: None if c is None else digest(c) for dd, c in self.files.items()}, "typed": digest(self.typed), **sql})


def clock_library() -> Path | None:
    """libfaketime, that gives a program the time it is told."""
    return next((p for p in sorted(Path("/usr/lib").glob("*/faketime/libfaketime.so.1"))), None)


def now(alone: bool = False) -> str:
    """The time to give to both: that of FAKETIME if the caller has set it, or the present. A COBOL that runs alone has the real clock."""
    told = os.environ.get("FAKETIME", "")
    told = told if told[:1].isdigit() else "" if alone else datetime.now().strftime(CLOCK)
    return told if clock_library() else ""


def environment(given: Given, ending: Path) -> dict[str, str]:
    """The same for both. The variables of GnuCOBOL, which would send a file elsewhere, are not passed."""
    kept = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "TZ", "LANG", "SYSTEMROOT")}
    clock = {"LD_PRELOAD": str(clock_library()), "FAKETIME": given.clock} if given.clock and clock_library() else {}
    return {**kept, **clock, "COBOLEAN_ENDING": str(ending)}


def _started(command: list[str], box: Path, given: Given, ending: Path) -> tuple[int | None, bytes, str, float]:
    if given.desk:
        return given.desk.around(lambda pipes: _run(command, box, given, ending, pipes))
    return _run(command, box, given, ending)


def _run(command: list[str], box: Path, given: Given, ending: Path, pipes: tuple[int, ...] = ()) -> tuple[int | None, bytes, str, float]:
    start = time.perf_counter()
    environ = environment(given, ending)
    if pipes:
        environ |= {"COBOLEAN_CROSSING": ",".join(map(str, pipes)), "COBOLEAN_OUTSIDE": "cobol.Asking" if command[0] == "java" else "asking:Asking"}
    limit = given.seconds or None
    try:
        done = subprocess.run(command, cwd=box, input=given.typed, capture_output=True, env=environ, timeout=limit, pass_fds=pipes, check=False)
    except subprocess.TimeoutExpired:
        return None, b"", f"stopped after {given.seconds:.0f} seconds", given.seconds
    except OSError as error:
        return None, b"", str(error), 0.0
    return done.returncode, done.stdout, done.stderr.decode("latin-1"), time.perf_counter() - start


def place_of(box: Path, about: Mapping[str, Any]) -> Path:
    return box / about["assign"]


def translation(command: list[str], files: Mapping[str, Any], given: Given) -> Outcome:
    """Run the translation. Its files are those of the job, as they are."""
    with tempfile.TemporaryDirectory(prefix="translated-") as folder:
        box, ending = Path(folder, "run"), Path(folder, "ending")
        box.mkdir()
        for dd, about in files.items():
            if (content := given.files.get(dd)) is not None:
                place_of(box, about).write_bytes(content)
        code, screen, error, seconds = _started([sys.executable if c == "{python}" else c for c in command], box, given, ending)
        told = ending.read_text(encoding="ascii") if ending.exists() and code is not None else STOPPED
        found = {dd: place_of(box, about).read_bytes() if place_of(box, about).exists() else None for dd, about in files.items()}
        others = sorted({p.name for p in box.iterdir()} - {about["assign"] for about in files.values()})
        return Outcome(told, screen, error, found, others, seconds, given.desk.asked if given.desk else None)


def given_to_cobol(box: Path, side: Path, loaders: Path, files: Mapping[str, Any], given: Given) -> None:
    """Write the files of the job as GnuCOBOL reads them."""
    for dd, about in files.items():
        content = given.files.get(dd)
        if about["org"] != "indexed" and content is not None:
            place_of(box, about).write_bytes(content)
        elif content:  # an indexed file that was never loaded does not exist for GnuCOBOL
            reference.fill(loaders / reference.loader_name(about), content, place_of(box, about), side)


def taken_from_cobol(box: Path, side: Path, loaders: Path, files: Mapping[str, Any], given: Given) -> tuple[dict[str, bytes | None], list[str]]:
    """The opposite, with the names of the files that nobody expects."""
    found: dict[str, bytes | None] = {}
    keyed: set[str] = set()
    for dd, about in files.items():
        place = place_of(box, about)
        if about["org"] == "indexed" and place.exists():
            found[dd] = reference.empty(loaders / reference.loader_name(about), place, side)
            keyed |= {p.name for p in box.glob(f"{place.name}.*")}
        else:
            found[dd] = given.files.get(dd) if about["org"] == "indexed" else place.read_bytes() if place.exists() else None
    return found, sorted({p.name for p in box.iterdir()} - {about["assign"] for about in files.values()} - keyed)


def cobol(program: Path, loaders: Path, files: Mapping[str, Any], given: Given) -> Outcome:
    """Run the original program."""
    with tempfile.TemporaryDirectory(prefix="cobol-") as folder:
        box, ending, side = Path(folder, "run"), Path(folder, "ending"), Path(folder, "loading")
        box.mkdir()
        given_to_cobol(box, side, loaders, files, given)
        code, screen, error, seconds = _started([str(program)], box, given, ending)
        if code is None or code < 0:
            raise MigrationError(f"the original program did not end: {error or f'signal {-(code or 0)}'}")
        found, others = taken_from_cobol(box, side, loaders, files, given)
        return Outcome(cobol_ending(ending, error), screen, error, found, others, seconds, given.desk.asked if given.desk else None)


def cobol_ending(ending: Path, error: str) -> str:
    """How a COBOL program ended."""
    return ending.read_text(encoding="ascii") if ending.exists() and "libcob: error:" not in error else "abend"
