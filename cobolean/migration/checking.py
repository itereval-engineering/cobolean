"""Compare a run after it was done: with the original program, or with the files that a mainframe wrote."""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from cobolean.migration.comparison import Outcome, differences
from cobolean.migration.desk import Asked, Desk
from cobolean.migration.ledger import BOTH, Entry, Ledger, MigrationError, fingerprint
from cobolean.migration.reference import MARK
from cobolean.migration.rules import DIFFERENT, SAME, UNCHECKED, repeatable, verdict
from cobolean.migration.running import Given
from cobolean.migration.working import WRITES, back, by_cobol, by_translation, summary, written


def _kept(ledger: Ledger, told: Mapping[str, Any]) -> Outcome:
    files = {dd: None if c is None else ledger.kept(c[0]) for dd, c in told["files"].items()}
    return Outcome(told["ending"], ledger.kept(told["screen"][0]), told["error"], files, [], told["seconds"])


def given_to(ledger: Ledger, run: Entry) -> Given:
    """What the run received."""
    files = {dd: None if c is None else ledger.kept(c[0]) for dd, c in run["given"].items()}
    return Given(files, ledger.kept(run["typed"]), run["clock"], tape=_tape(ledger, run))


def _tape(ledger: Ledger, run: Entry) -> list[Asked] | None:
    return json.loads(ledger.kept(run["sql"])) if "sql" in run else None


def _answered(build: Entry, given: Given) -> Given:
    """The database is not asked again: the answers are those of that night."""
    given.desk = None if given.tape is None else Desk(build, given.tape)
    return given


def check(ledger: Ledger, run: Entry) -> list[dict[str, Any]]:
    """Run the COBOL on what the translation received that night, at the same time. A difference sends the program back to COBOL."""
    build = ledger.past_build(run["build"])
    old, new = by_cobol(ledger, build, _answered(build, given_to(ledger, run))), _kept(ledger, run["translated"])
    new.sql = _tape(ledger, run)
    found = differences(old, new, build["files"])
    ledger.add("checked", run=run["run"], program=run["program"], cobol=summary(ledger, old), differences=found, verdict=DIFFERENT if found else SAME)
    if found:
        back(ledger, run["program"], f"run {run['run']}, checked later: {found[0]['where']}")
    return found


def unchecked(ledger: Ledger) -> list[Entry]:
    """The runs of a translation alone that nobody has compared yet."""
    return [r for r in ledger.of("run") if verdict(ledger, r) == UNCHECKED and ledger.past_build(r["build"])["cobol"]]


def recorded(ledger: Ledger, build: Entry) -> list[Entry]:
    """One run for each different data that the program ever received, which its present registration has not seen."""
    seen = {r["entry"] for r in ledger.of("run", build=build["id"])}
    past = [r for r in ledger.of("run", program=build["program"], job=build["job"]) if r["entry"] not in seen and repeatable(ledger, build, r)]
    return list({r["entry"]: r for r in past}.values())


def replay(ledger: Ledger, build: Entry, run: Entry) -> Entry:
    """Both programs of today on the data of a past run. A night that once went wrong is a test for ever."""
    given, old = given_to(ledger, run), ledger.past_build(run["build"])
    if build["files"].keys() != old["files"].keys():
        raise MigrationError(f"{build['program']} no longer has the files of run {run['run']}")
    more = {"replay_of": run["run"], "cycle": run["cycle"]}
    if run.get("source"):  # the reference is what the mainframe wrote that night
        new = by_translation(ledger, build, given)
        new.files = {dd: without_ranks(c, build["files"][dd]) for dd, c in new.files.items()}
        cobol = _kept(ledger, run["cobol"])
        cobol.screen = cobol.screen if run["screen_compared"] else new.screen
        more |= {k: run[k] for k in ("source", "ignored", "screen_compared", "entry")}
        return written(ledger, build, given, BOTH, cobol, new, **more)
    cobol = by_cobol(ledger, build, _answered(build, given))
    if given.desk and given.desk.apart:
        raise MigrationError(f"{build['program']} no longer sends the SQL of run {run['run']}: it can only be compared with a database")
    return written(ledger, build, given, BOTH, cobol, by_translation(ledger, build, _answered(build, given)), **more)


def after(ledger: Ledger, run: Entry) -> list[Entry]:
    """Every run done since: any of them may have read a wrong file, directly or through a sort."""
    runs = ledger.of("run")
    return runs[runs.index(run) + 1 :]


# -- the files of a mainframe
def _read(folder: Path, dd: str) -> bytes | None:
    place = folder / dd
    return place.read_bytes() if place.is_file() else None


def without_ranks(content: bytes | None, about: Mapping[str, Any]) -> bytes | None:
    """A translation keeps the order of equal alternate keys after the records, where a mainframe has an index."""
    if content is None or not content.endswith(MARK):
        return content
    size, others = about["lrecl"][0], int.from_bytes(content[-12:-8], "big")
    return content[: (len(content) - 12) // (size + 4 * others) * size]


def record(ledger: Ledger, build: Entry, before: Path, after: Path, told: Mapping[str, Any]) -> Entry:
    """Run the translation on the files that the mainframe read, and compare with those that it wrote.

    `told`: code, screen, typed, clock, source and ignored. The columns ignored are written in the journal."""
    files = build["files"]
    if "sql" in build:
        raise MigrationError(f"{build['program']} uses SQL: files alone do not say what its database answered")
    if unknown := sorted({p.name for folder in (before, after) for p in folder.iterdir()} - files.keys()):
        raise MigrationError(f"{', '.join(unknown)}: a file has the name of its DD statement, one of {', '.join(files)}")
    if bad := next((dd for dd in told["ignored"] if dd not in files or files[dd].get("recfm") != "F"), ""):
        raise MigrationError(f"--ignore {bad}: only the columns of a file of fixed records of this program can be ignored")
    written_there = {dd for dd, about in files.items() if WRITES & set(about["modes"])}
    if lost := sorted(dd for dd in written_there if _read(after, dd) is None):
        raise MigrationError(f"{after} has no file {', '.join(lost)}, which the program writes")
    given = Given({dd: _read(before, dd) for dd in files}, told["typed"], told["clock"])
    new = by_translation(ledger, build, given)
    new.files = {dd: without_ranks(c, files[dd]) for dd, c in new.files.items()}
    screen = new.screen if told["screen"] is None else told["screen"]
    old = Outcome(f"code {told['code']}", screen, "", {dd: _read(after if dd in written_there else before, dd) for dd in files})
    more = {"source": told["source"], "ignored": told["ignored"], "screen_compared": told["screen"] is not None}
    more["entry"] = fingerprint([given.entry(), told["ignored"]]) if told["ignored"] else given.entry()
    return written(ledger, build, given, BOTH, old, new, **more)


def extract(ledger: Ledger, run: Entry, folder: Path) -> list[Path]:
    """Write the files of a run: what it received, and what each side gave. This is how a night is started again."""
    if folder.exists():
        raise MigrationError(f"{folder} exists already")
    checks = ledger.of("checked", run=run["run"])
    sides = {"given": run["given"], "cobol": (run["cobol"] or (checks[-1]["cobol"] if checks else None) or {}).get("files", {})}
    sides["translated"] = (run["translated"] or {}).get("files", {})
    done = []
    for side, files in sides.items():
        for dd, c in files.items():
            if c is not None:
                (folder / side).mkdir(parents=True, exist_ok=True)
                (folder / side / dd).write_bytes(ledger.kept(c[0]))
                done.append(folder / side / dd)
    return done
