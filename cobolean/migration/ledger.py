"""The journal of a migration. The state of every program is what the journal says, and nothing else.

Each entry holds the fingerprint of the one before it: an entry that is changed, removed or moved afterwards is seen. A journal
cut at its end, or written again as a whole, is not: keep the last fingerprint somewhere else, as each report shows it."""

from __future__ import annotations

import hashlib
import json
import os
from collections.abc import Generator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, TextIO

try:
    import fcntl
except ImportError:  # Windows, where the COBOL side does not run
    fcntl = None

Entry = dict[str, Any]
COBOL, BOTH, TRANSLATED = "cobol", "both", "translated"
FIRST = "0" * 64
AUTOMATIC = "cobolean (automatic)"


class MigrationError(Exception):
    """What was asked cannot be done, for a reason the user can act on."""


def digest(content: bytes) -> str:
    """The fingerprint of a content."""
    return hashlib.sha256(content).hexdigest()


def fingerprint(facts: Any) -> str:
    """The fingerprint of facts, whatever the order in which they were found."""
    return digest(json.dumps(facts, sort_keys=True, ensure_ascii=True).encode("ascii"))


def held(handle: TextIO, alone: bool, wait: bool) -> bool:
    """Lock an open file until it is closed, even by a crash. False if another run holds it."""
    if fcntl is None:
        return True
    try:
        fcntl.flock(handle, (fcntl.LOCK_EX if alone else fcntl.LOCK_SH) | (0 if wait else fcntl.LOCK_NB))
        return True
    except BlockingIOError:
        return False


class Ledger:
    """A folder: the journal, the jobs, the compiled COBOL and the files that were compared."""

    def __init__(self, folder: Path) -> None:
        self.folder = folder.resolve()
        self.journal = self.folder / "journal.jsonl"
        if not self.journal.exists():
            raise MigrationError(f"{folder} is not a migration: create it with `cobolean-migrate create {folder}`")
        self.entries = self._read()

    @classmethod
    def create(cls, folder: Path, runs: int, cycles: list[str]) -> Ledger:
        """The rule for a move is written first, before any result is known."""
        if (folder / "journal.jsonl").exists():
            raise MigrationError(f"{folder} already holds a migration")
        if runs < 1:
            raise MigrationError("at least one compared run is needed before a move")
        folder.mkdir(parents=True, exist_ok=True)
        folder.chmod(0o700)  # it will hold the data of every run
        (folder / "journal.jsonl").touch()
        ledger = cls(folder)
        ledger.add("created", runs=runs, cycles=cycles)
        return ledger

    # -- the journal
    def _read(self) -> list[Entry]:
        entries, before = [], FIRST
        for n, line in enumerate(self.journal.read_text(encoding="utf-8").splitlines(), 1):
            try:
                entry = json.loads(line)
                told = entry.pop("fingerprint")
            except (ValueError, KeyError, AttributeError):
                raise MigrationError(f"{self.journal}, line {n}: not an entry. The journal was damaged: restore it from a copy") from None
            if entry.get("before") != before or fingerprint(entry) != told:
                raise MigrationError(f"{self.journal}, line {n}: the journal was changed after it was written. Restore it from a copy")
            before = told
            entries.append({**entry, "fingerprint": told})
        return entries

    @contextmanager
    def alone(self) -> Generator[None]:
        """One writer at a time, who has read everything."""
        with open(self.folder / "journal.lock", "a", encoding="utf-8") as lock:
            held(lock, True, True)
            self.entries = self._read()
            yield

    def add(self, kind: str, **facts: Any) -> Entry:
        """Write an entry, on the disk before anything that depends on it is done."""
        with self.alone():
            return self._append(kind, facts)

    def _append(self, kind: str, facts: Entry) -> Entry:
        when = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        entry = {"kind": kind, "when": when, **facts, "before": self.last}
        entry["fingerprint"] = fingerprint(entry)
        with open(self.journal, "a", encoding="utf-8", newline="\n") as h:
            h.write(json.dumps(entry, sort_keys=True) + "\n")
            h.flush()
            os.fsync(h.fileno())
        self.entries.append(entry)
        return entry

    @property
    def last(self) -> str:
        """The fingerprint to keep elsewhere."""
        return self.entries[-1]["fingerprint"] if self.entries else FIRST

    # -- what it says
    def of(self, kind: str, **wanted: Any) -> list[Entry]:
        """The entries of a kind, in order."""
        return [e for e in self.entries if e["kind"] == kind and all(e.get(k) == v for k, v in wanted.items())]

    @property
    def policy(self) -> Entry:
        return self.of("created")[0]

    def builds(self, program: str = "") -> list[Entry]:
        """The last registration of each program in each job. What a job no longer runs is left out."""
        jobs = {e["job"]: e["builds"] for e in self.of("registered")}
        return [b for builds in jobs.values() for b in builds if program in ("", b["program"])]

    def programs(self) -> list[str]:
        """Every program, once."""
        return sorted({b["program"] for b in self.builds()})

    def build(self, identity: str) -> Entry:
        """A registration by its fingerprint."""
        found = next((b for b in self.builds() if b["id"] == identity), None)
        if not found:
            raise MigrationError("this job was registered again since: use the new one")
        return found

    def past_build(self, identity: str) -> Entry:
        """A registration by its fingerprint, even if another one replaced it."""
        return next(b for e in self.of("registered") for b in e["builds"] if b["id"] == identity)

    def run(self, name: str) -> Entry:
        """A run by its name."""
        found = self.of("run", run=name)
        if not found:
            raise MigrationError(f"no run {name}")
        return found[0]

    def mode(self, program: str) -> str:
        """Who works. A translation that is not the one that was accepted never does: the COBOL takes its place."""
        moves = self.of("mode", program=program)
        if not moves:
            return COBOL
        same = {b["id"] for b in self.builds(program)} <= set(moves[-1]["builds"])
        return moves[-1]["mode"] if same or moves[-1]["mode"] != TRANSLATED else COBOL

    def move(self, program: str, mode: str, by: str, because: str) -> Entry:
        """Say who works from now on."""
        return self.add("mode", program=program, mode=mode, by=by, because=because, builds=[b["id"] for b in self.builds(program)])

    # -- the files that were compared
    def keep(self, content: bytes) -> str:
        """Keep a content once, whatever the number of runs that saw it."""
        name = digest(content)
        place = self.folder / "store" / name[:2] / name
        if not place.exists():
            place.parent.mkdir(parents=True, exist_ok=True)
            draft = place.with_name(f"{name}.{os.getpid()}")
            draft.write_bytes(content)
            draft.replace(place)
        return name

    def kept(self, name: str) -> bytes:
        """A content that was kept."""
        place = self.folder / "store" / name[:2] / name
        if not place.exists():
            raise MigrationError(f"the content {name[:12]} is no longer in {self.folder / 'store'}")
        content = place.read_bytes()
        if digest(content) != name:
            raise MigrationError(f"{place} was changed after it was written")
        return content
