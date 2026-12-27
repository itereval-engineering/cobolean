"""Who runs a program tonight, and whose files are kept.

- `cobol`: the original program runs, and nothing else.
- `both`: both run on copies of the same files. The results of the COBOL are kept, whatever the translation did.
- `translated`: the translation runs on copies. Its results are kept if it ended with a return code. Otherwise the COBOL runs on the
  files as they were, its results are kept, and the program goes back to COBOL. `check` runs the COBOL later on the same data."""

from __future__ import annotations

import hashlib
import json
import os
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from cobolean.migration import running, together
from cobolean.migration.comparison import STOPPED, Outcome, differences, told
from cobolean.migration.database import Condition, Database, connected
from cobolean.migration.desk import Desk
from cobolean.migration.ledger import AUTOMATIC, COBOL, TRANSLATED, Entry, Ledger, MigrationError, digest, held
from cobolean.migration.registering import WRITES, executed
from cobolean.migration.rules import DIFFERENT, SAME, UNCHECKED
from cobolean.migration.running import Given

PATIENCE = 300  # seconds that a translation may always take


def changed(ledger: Ledger, build: Entry) -> str:
    """The first file of the translation that is no longer the one that was compared."""
    folder = ledger.folder / "jobs" / build["job"] / "programs" / build["place"]
    now = executed(folder, build["target"], Path(build["command"][-1]).name)
    return next((f for f in sorted(now.keys() | build["translation"].keys()) if now.get(f) != build["translation"].get(f)), "")


def by_cobol(ledger: Ledger, build: Entry, given: Given) -> Outcome:
    """The original program, which must be the one that was registered."""
    if not build["cobol"]:
        raise MigrationError(f"{build['program']} runs in COBOL on your mainframe, not here: compare with `cobolean-migrate record`")
    place = ledger.folder / "cobol" / build["cobol"]
    if digest((place / "program").read_bytes()) != build["binary"]:
        raise MigrationError(f"{place / 'program'} was changed after it was registered")
    return running.cobol(place / "program", place, build["files"], given)


def by_translation(ledger: Ledger, build: Entry, given: Given) -> Outcome:
    """The translation, unless one of its files was changed."""
    if f := changed(ledger, build):
        return Outcome(STOPPED, error=f"{f} was changed after it was registered: the translation is not run")
    here = str(ledger.folder / "jobs" / build["job"])
    command = [c.replace("{here}", here) for c in build["command"]]
    if "part" not in build:
        return running.translation(command, build["files"], given)
    program = ledger.folder / "cobol" / build["part"]["place"] / "program"
    if digest(program.read_bytes()) != build["part_binary"]:
        return Outcome(STOPPED, error=f"{program} was changed after it was registered: the translation is not run")
    return together.run(command, program, ledger.folder / "cobol" / build["cobol"], build, given)


def _patience(ledger: Ledger, build: Entry) -> float:
    """A translation that never ends must not hold the night: 50 times the longest run of the COBOL, and never less than 5 minutes."""
    return max([PATIENCE, *(50 * r["cobol"]["seconds"] for r in ledger.of("run", build=build["id"]) if r["cobol"])])


# -- the files of the job
@contextmanager
def _reserved(ledger: Ledger, box: Path, files: dict[str, Any]) -> Generator[None]:
    """Nobody else writes these files, or reads those that will be written, as far as this migration knows."""
    (ledger.folder / "locks").mkdir(exist_ok=True)
    locks = []
    try:
        for about in files.values():
            place = (box / about["assign"]).resolve()
            if place.parent == box.resolve():  # a file of this step only
                continue
            lock = open(ledger.folder / "locks" / hashlib.sha256(str(place).encode()).hexdigest(), "a", encoding="utf-8")
            locks.append(lock)
            if not held(lock, bool(WRITES & set(about["modes"])), False):
                raise MigrationError(f"{place.name} is used by another run: nothing was started")
        yield
    finally:
        for lock in locks:
            lock.close()


def _content(box: Path, about: dict[str, Any]) -> bytes | None:
    place = box / about["assign"]
    return place.read_bytes() if place.exists() else None


def publish(box: Path, files: dict[str, Any], given: Given, chosen: Outcome, database: Database | None = None) -> None:
    """Put the results in the files of the job. Everything is written beside them first, so that a full disk changes nothing.
    The database ends its transaction just before they take their place: a program that abends leaves nothing in it."""
    if touched := next((dd for dd, about in files.items() if _content(box, about) != given.files[dd]), ""):
        raise MigrationError(f"{touched} was changed by somebody else during the run: no result is kept")
    drafts, done = [], False
    try:
        for dd, about in files.items():
            content = chosen.files.get(dd)
            if not WRITES & set(about["modes"]) or content is None or content == given.files[dd]:
                continue
            place = (box / about["assign"]).resolve()
            draft = place.with_name(f".{place.name}.{os.getpid()}.new")
            drafts.append((draft, place))
            with open(draft, "wb") as h:
                h.write(content)
                h.flush()
                os.fsync(h.fileno())
        if database:
            _ended(database, chosen.ended)
            done = chosen.ended
        for draft, place in drafts:
            draft.replace(place)
        done = False
    except OSError as error:
        if not done:
            raise
        left = [f"{draft} to {place.name}" for draft, place in drafts if draft.exists()]
        raise MigrationError(f"the files are not all in place, and the database is committed: {error}. Rename {', '.join(left)}") from error
    finally:
        for draft, _ in [] if done else drafts:
            draft.unlink(missing_ok=True)


def _ended(database: Database, good: bool) -> None:
    try:
        database.end(good)
    except Condition as error:
        raise MigrationError(f"the database refused the last COMMIT, SQLCODE {error.args[0]}: no result is kept") from error


# -- the journal
def summary(ledger: Ledger, outcome: Outcome | None) -> dict[str, Any] | None:
    if outcome is None:
        return None
    files = {dd: None if c is None else [ledger.keep(c), len(c)] for dd, c in outcome.files.items()}
    screen = [ledger.keep(outcome.screen), len(outcome.screen)]
    return {"ending": outcome.ending, "screen": screen, "files": files, "seconds": round(outcome.seconds, 3), "error": outcome.error[-500:]}


def written(ledger: Ledger, build: Entry, given: Given, mode: str, cobol: Outcome | None, new: Outcome, **more: Any) -> Entry:
    """Write a run in the journal, with what it received, so that anyone can do it again."""
    found = differences(cobol, new, build["files"], more.get("ignored")) if cobol else []
    count = len(ledger.of("run")) + 1
    facts = {
        "run": f"{count}-{os.urandom(3).hex()}",
        "program": build["program"],
        "job": build["job"],
        "build": build["id"],
        "mode": mode,
        "cycle": os.environ.get("COBOLEAN_CYCLE", ""),
        "clock": given.clock,
        "entry": given.entry(),
        "given": {dd: None if c is None else [ledger.keep(c), len(c)] for dd, c in given.files.items()},
        "typed": ledger.keep(given.typed),
        **({} if given.tape is None else {"sql": ledger.keep(json.dumps(given.tape).encode("ascii"))}),
        "cobol": summary(ledger, cobol),
        "translated": summary(ledger, new),
        "differences": found,
        "verdict": DIFFERENT if found else SAME if cobol else UNCHECKED,
        "kept": COBOL if cobol else TRANSLATED,
    }
    return ledger.add("run", **{**facts, **more})


def back(ledger: Ledger, program: str, because: str) -> None:
    """The program goes back to COBOL without asking anyone."""
    if ledger.mode(program) == TRANSLATED:
        ledger.move(program, COBOL, AUTOMATIC, because)


def _taken_over(ledger: Ledger, build: Entry, given: Given, database: Database | None) -> Outcome:
    """The COBOL, after a translation that gave no answer. What the translation has committed is not asked again: the COBOL
    receives the same answers up to there, then goes on with the database."""
    if database is None or given.desk is None:
        return by_cobol(ledger, build, given)
    database.end(False)
    first = given.desk
    if first.holding:
        raise MigrationError(f"{build['program']} stopped after a COMMIT, with a cursor WITH HOLD open: start it again by hand from there")
    given.desk = Desk(build, first.asked[: first.kept], database)
    old = by_cobol(ledger, build, given)
    if given.desk.apart:
        raise MigrationError(f"{build['program']}: the translation committed something else than the COBOL would have. Correct the database by hand")
    return old


def _refused(given: Given) -> None:
    if given.desk and given.desk.refused:
        raise given.desk.refused


def _decided(ledger: Ledger, build: Entry, mode: str, given: Given, database: Database | None) -> tuple[Outcome, str]:
    """Run what has to run. Returns the results to keep, and what to tell the operator."""
    given.desk = Desk(build, [], database) if database else None
    old = by_cobol(ledger, build, given) if mode != TRANSLATED else None
    if old:
        _refused(given)
        given.tape = old.sql
        given.desk = Desk(build, old.sql or []) if database else None  # the translation does not touch the database
    if old and mode == COBOL:
        return old, ""
    given.seconds = max(_patience(ledger, build), 50 * old.seconds if old else 0)
    new = by_translation(ledger, build, given)
    given.seconds, given.tape = 0, given.tape if old else new.sql
    if mode == TRANSLATED and not new.ended:  # no answer, or an abend, that only the COBOL can confirm
        if not build["cobol"]:
            run = written(ledger, build, given, mode, None, new)
            back(ledger, build["program"], f"run {run['run']}: {new.ending}")
            raise MigrationError(f"{build['program']}: {new.ending}. Its files are as they were: run the COBOL on your mainframe. {new.error[-300:]}")
        try:
            old = _taken_over(ledger, build, given, database)
            _refused(given)
        except MigrationError as error:
            back(ledger, build["program"], str(error))
            raise
        given.tape = old.sql
    run = written(ledger, build, given, mode, old, new)
    if old is None:
        return new, f"{build['program']}: run {run['run']}, translated, not checked yet"
    if not run["differences"]:
        return old, f"{build['program']}: run {run['run']}, identical"
    if mode == TRANSLATED:
        back(ledger, build["program"], f"run {run['run']}: {run['differences'][0]['where']}")
    said = "; ".join(map(told, run["differences"][:3]))
    return old, f"{build['program']}: run {run['run']}, DIFFERENT, the results of COBOL are kept: {said}"


def work(ledger: Ledger, identity: str, box: Path, typed: bytes) -> tuple[Outcome, str]:
    """One step of a job."""
    build = ledger.build(identity)
    mode = ledger.mode(build["program"])
    with _reserved(ledger, box, build["files"]):
        given = Given({dd: _content(box, about) for dd, about in build["files"].items()}, typed, running.now(mode == COBOL))
        database = Database(connected(), build["sql"]["held"]) if "sql" in build else None
        try:
            chosen, message = _decided(ledger, build, mode, given, database)
            if chosen.others:
                raise MigrationError(f"{build['program']} wrote {', '.join(chosen.others)}, which no DD statement names: no result is kept")
            publish(box, build["files"], given, chosen, database)
        except (MigrationError, OSError) as error:
            if database and database.commits:
                error = MigrationError(f"{error}. What was committed during the run stays in the database")
            ledger.add("dropped", program=build["program"], job=build["job"], because=str(error))
            raise error from None
        finally:
            if database:  # what was not committed is undone
                database.connection.close()
    return chosen, message
