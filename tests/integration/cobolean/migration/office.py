"""The migration of a program that uses a database, for the tests."""

import argparse
import shutil
import sqlite3
from pathlib import Path
from typing import Any

import pytest

from cobolean.migration.comparison import Outcome
from cobolean.migration.ledger import Ledger, fingerprint
from cobolean.migration.registering import executed, register
from cobolean.migration.working import work

from .bills import SOURCES, TABLES


class Office:
    """The program, its database and its migration."""

    def __init__(self, folder: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self.folder, self.base = folder, folder / "bills.db"
        for name, text in SOURCES.items():
            (folder / name).write_text(text, encoding="ascii")
        self.sql(TABLES)
        self.ledger = Ledger.create(folder / "migration", 2, [])
        monkeypatch.setenv("COBOLEAN_DATABASE", f"sqlite:{self.base}")

    def sql(self, script: str) -> None:
        """Somebody else changes the database."""
        db = sqlite3.connect(self.base)
        db.executescript(script)
        db.close()

    def rows(self) -> list[Any]:
        """All that the database holds."""
        db = sqlite3.connect(self.base)
        found = [
            db.execute(f"SELECT * FROM {t} ORDER BY 1").fetchall()
            for t in ("BILL", "NOTE")
            if db.execute("SELECT 1 FROM sqlite_master WHERE name=?", (t,)).fetchone()
        ]
        db.close()
        return found

    def change(self, name: str, old: str, new: str) -> None:
        """Another version of a source."""
        text = (self.folder / name).read_text(encoding="ascii")
        assert old in text
        (self.folder / name).write_text(text.replace(old, new), encoding="ascii")

    def add(self, mode: str = "cobol", **options: Any) -> None:
        """`cobolean-migrate add`, then the decision."""
        lists = {n: [] for n in ("programs", "procs", "copybooks", "symbol", "assume_done", "in_cobol")}
        given = {"source": self.folder / "PAY.jcl", "target": "python", "ibm": None, "quote": None, "prove": False}
        register(self.ledger, argparse.Namespace(**{**lists, **given, **options}))
        self.decide(mode)

    def decide(self, mode: str) -> None:
        """Who works from now on."""
        if mode != self.ledger.mode("BILLS"):
            self.ledger.move("BILLS", mode, "Ada", "a test")

    def plant(self, right: str, wrong: str) -> None:
        """A fault of the translation that nobody noticed."""
        old = self.ledger.builds("BILLS")[0]
        place = self.ledger.folder / "jobs" / "PAY" / "programs" / "bills"
        text = (place / "bills.py").read_text(encoding="utf-8")
        assert right in text
        (place / "bills.py").write_text(text.replace(right, wrong, 1), encoding="utf-8")
        build = {**old, "translation": executed(place, "python", "bills")}
        build["id"] = fingerprint({k: v for k, v in build.items() if k not in ("id", "binary", "origins")})
        mode = self.ledger.mode("BILLS")
        self.ledger.add("registered", job="PAY", builds=[build], jcl="")
        self.decide(mode)

    def night(self) -> tuple[Outcome, str, bytes]:
        """One run of the step. Returns also the file that it wrote."""
        box = self.folder / "box"
        shutil.rmtree(box, ignore_errors=True)
        box.mkdir()
        chosen, said = work(self.ledger, self.ledger.builds("BILLS")[0]["id"], box, b"")
        return chosen, said, (box / "OUTFILE").read_bytes() if (box / "OUTFILE").exists() else b""

    def nights(self, *modes: str) -> list[tuple[bytes, bytes, list[Any]]]:
        """The screen, the file and the database after a night in each state, all from the same database."""
        start, found = self.base.read_bytes(), []
        for mode in modes:
            self.base.write_bytes(start)
            self.decide(mode)
            chosen, _, file = self.night()
            found.append((chosen.screen, file, self.rows()))
        return found
