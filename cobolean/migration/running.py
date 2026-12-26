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
from cobolean.migration.ledger import MigrationError, digest, fingerprint

CLOCK = "%Y-%m-%d %H:%M:%S"


@dataclass
class Given:
    """What a run receives: its files, its standard input and the time."""

    files: dict[str, bytes | None]  # DD name -> content, None when there is no file
    typed: bytes = b""
    clock: str = ""  # the time that both programs see during the whole run, or nothing: the real one
    seconds: float = field(default=0.0)  # how long it may take, 0: no limit

    def entry(self) -> str:
        """The same fingerprint for the same data."""
        return fingerprint({"files": {dd: None if c is None else digest(c) for dd, c in self.files.items()}, "typed": digest(self.typed)})


def clock_library() -> Path | None:
    """libfaketime, that gives a program the time it is told."""
    return next((p for p in sorted(Path("/usr/lib").glob("*/faketime/libfaketime.so.1"))), None)


def now(alone: bool = False) -> str:
    """The time to give to both: that of FAKETIME if the caller has set it, or the present. A COBOL that runs alone has the real clock."""
    told = os.environ.get("FAKETIME", "")
    told = told if told[:1].isdigit() else "" if alone else datetime.now().strftime(CLOCK)
    return told if clock_library() else ""


def _environment(given: Given, ending: Path) -> dict[str, str]:
    """The same for both. The variables of GnuCOBOL, which would send a file elsewhere, are not passed."""
    kept = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "TZ", "LANG", "SYSTEMROOT")}
    clock = {"LD_PRELOAD": str(clock_library()), "FAKETIME": given.clock} if given.clock and clock_library() else {}
    return {**kept, **clock, "COBOLEAN_ENDING": str(ending)}


def _started(command: list[str], box: Path, given: Given, ending: Path) -> tuple[int | None, bytes, str, float]:
    start = time.perf_counter()
    try:
        done = subprocess.run(command, cwd=box, input=given.typed, capture_output=True, env=_environment(given, ending), timeout=given.seconds or None)
    except subprocess.TimeoutExpired:
        return None, b"", f"stopped after {given.seconds:.0f} seconds", given.seconds
    except OSError as error:
        return None, b"", str(error), 0.0
    return done.returncode, done.stdout, done.stderr.decode("latin-1"), time.perf_counter() - start


def _place(box: Path, about: Mapping[str, Any]) -> Path:
    return box / about["assign"]


def translation(command: list[str], files: Mapping[str, Any], given: Given) -> Outcome:
    """Run the translation. Its files are those of the job, as they are."""
    with tempfile.TemporaryDirectory(prefix="translated-") as folder:
        box, ending = Path(folder, "run"), Path(folder, "ending")
        box.mkdir()
        for dd, about in files.items():
            if (content := given.files.get(dd)) is not None:
                _place(box, about).write_bytes(content)
        code, screen, error, seconds = _started([sys.executable if c == "{python}" else c for c in command], box, given, ending)
        told = ending.read_text(encoding="ascii") if ending.exists() and code is not None else STOPPED
        found = {dd: _place(box, about).read_bytes() if _place(box, about).exists() else None for dd, about in files.items()}
        others = sorted({p.name for p in box.iterdir()} - {about["assign"] for about in files.values()})
        return Outcome(told, screen, error, found, others, seconds)


def cobol(program: Path, loaders: Path, files: Mapping[str, Any], given: Given) -> Outcome:
    """Run the original program."""
    with tempfile.TemporaryDirectory(prefix="cobol-") as folder:
        box, ending, side = Path(folder, "run"), Path(folder, "ending"), Path(folder, "loading")
        box.mkdir()
        for dd, about in files.items():
            content = given.files.get(dd)
            if about["org"] != "indexed" and content is not None:
                _place(box, about).write_bytes(content)
            elif content:  # an indexed file that was never loaded does not exist for GnuCOBOL
                reference.fill(loaders / reference.loader_name(about), content, _place(box, about), side)
        code, screen, error, seconds = _started([str(program)], box, given, ending)
        if code is None or code < 0:
            raise MigrationError(f"the original program did not end: {error or f'signal {-(code or 0)}'}")
        told = ending.read_text(encoding="ascii") if ending.exists() and "libcob: error:" not in error else "abend"
        found: dict[str, bytes | None] = {}
        keyed: set[str] = set()
        for dd, about in files.items():
            place = _place(box, about)
            if about["org"] == "indexed" and place.exists():
                found[dd] = reference.empty(loaders / reference.loader_name(about), place, side)
                keyed |= {p.name for p in box.glob(f"{place.name}.*")}
            else:
                found[dd] = given.files.get(dd) if about["org"] == "indexed" else place.read_bytes() if place.exists() else None
        others = sorted({p.name for p in box.iterdir()} - {about["assign"] for about in files.values()} - keyed)
        return Outcome(told, screen, error, found, others, seconds)
