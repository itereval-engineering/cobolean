"""When a program may leave COBOL. The rule is that of the journal, written before the first run, and nobody can skip it."""

from __future__ import annotations

from pathlib import Path

from cobolean.migration.ledger import BOTH, Entry, Ledger, digest

SAME, DIFFERENT, UNCHECKED = "same", "different", "unchecked"
CAUSES = ("cobol", "translation", "environment")


def verdict(ledger: Ledger, run: Entry) -> str:
    """What is known of a run today: one that was not compared at the time may have been checked later."""
    checks = ledger.of("checked", run=run["run"])
    return checks[-1]["verdict"] if checks else run["verdict"]


def runs(ledger: Ledger, program: str) -> list[Entry]:
    """The runs of a program, whatever its registration."""
    return ledger.of("run", program=program)


def cause(ledger: Ledger, run: str) -> Entry | None:
    """How somebody explained a difference."""
    return next(iter(ledger.of("explained", run=run)[-1:]), None)


def changed_sources(build: Entry) -> list[str]:
    """The COBOL sources that are no longer those that were translated. One that is not on this computer is not looked at."""
    return [f for f, told in build["origins"].items() if Path(f).is_file() and digest(Path(f).read_bytes()) != told]


def compared_since_the_last_difference(ledger: Ledger, build: Entry) -> list[Entry]:
    """The runs that count: same registration, compared, identical, and no difference after them."""
    good: list[Entry] = []
    for run in ledger.of("run", build=build["id"]):
        now = verdict(ledger, run)
        good = [*good, run] if now == SAME else [] if now == DIFFERENT else good
    return good


def repeatable(ledger: Ledger, build: Entry, run: Entry) -> bool:
    """Whether a past run can be done again. The answers of its database are only good for the same COBOL."""
    return "sql" not in run or ledger.past_build(run["build"])["read"] == build["read"]


def _missing_for(ledger: Ledger, build: Entry) -> list[str]:
    where, policy = f"{build['program']} in {build['job']}", ledger.policy
    lacks = [] if build["proved"] else [f"{where}: Lean has not accepted the translation"]
    lacks += [f"{where}: {f} was changed since it was translated. Register the job again" for f in changed_sources(build)]
    for run in ledger.of("run", program=build["program"], job=build["job"]):
        why = cause(ledger, run["run"])
        if verdict(ledger, run) == DIFFERENT and why is None:
            lacks.append(f"{where}: run {run['run']} differs, and nobody has explained why: `cobolean-migrate explain`")
        elif verdict(ledger, run) == DIFFERENT and why and why["cause"] == "translation" and run["build"] == build["id"]:
            lacks.append(f"{where}: run {run['run']} differs because of this translation: register a corrected one")
    seen = {run["entry"] for run in ledger.of("run", build=build["id"])}
    past = {
        r["entry"]: r for r in ledger.of("run", program=build["program"], job=build["job"]) if verdict(ledger, r) == DIFFERENT and repeatable(ledger, build, r)
    }
    if left := [r["run"] for entry, r in past.items() if entry not in seen]:
        lacks.append(f"{where}: the data of run {', '.join(left)}, which differed before, were not tried again: `cobolean-migrate replay`")
    good = compared_since_the_last_difference(ledger, build)
    different = len({run["entry"] for run in good})
    if different < policy["runs"]:
        lacks.append(f"{where}: {different} of the {policy['runs']} identical runs on different data")
    if cycles := [c for c in policy["cycles"] if c not in {run["cycle"] for run in good}]:
        lacks.append(f"{where}: no identical run for {', '.join(cycles)}")
    return lacks


def missing(ledger: Ledger, program: str) -> list[str]:
    """Why a program may not leave COBOL yet. Empty when it may."""
    lacks = [x for build in ledger.builds(program) for x in _missing_for(ledger, build)]
    if ledger.mode(program) != BOTH:
        lacks.append(f"{program} is not running in both: `cobolean-migrate both`")
    return lacks
