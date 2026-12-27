"""Translate a job, compile its original COBOL, and write in the journal what both are."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Any

from cobolean.installed import installed
from cobolean.jcl import reader
from cobolean.jcl.model import Job
from cobolean.jcl.programs import Ready, Shelf, driver, gather
from cobolean.loading import ReadOptions, load, tokens
from cobolean.migration import mixing, reference
from cobolean.migration.compiling import compile_once
from cobolean.migration.ledger import Entry, Ledger, MigrationError, digest, fingerprint
from cobolean.migration.precompiling import Precompiled, precompiled, uses_sql
from cobolean.parser.model import Item
from cobolean.source import Tok

GNUCOBOL, RECORDED = "gnucobol", "recorded"
HERE = Path(__file__).resolve().parent
WRITES = {"output", "extend", "io"}


class Watched(Shelf):
    """Remembers which sources each program needs."""

    def __init__(self, folders: list[Path], options: ReadOptions) -> None:
        super().__init__(folders, options)
        self.used: dict[Path, None] = {}

    def find(self, main: Path, called_by_driver: bool) -> Callable[[str], list[Tok] | None]:
        inner = super().find(main, called_by_driver)

        def called(name: str) -> list[Tok] | None:
            found = inner(name)
            if found is not None:
                self.used[self.ids.get(name.upper()) or self.files[name.upper()]] = None
            return found

        return called


def _translated(args: argparse.Namespace, output: Path) -> list[str]:
    """Run `cobolean-job`. Returns the programs that Lean accepted."""
    options = [str(args.source.resolve()), "-o", str(output), "--target", args.target, *["--prove"] * args.prove]
    for option, values in (("--programs", args.programs), ("--procs", args.procs), ("-I", args.copybooks)):
        options += [x for v in values for x in (option, str(v.resolve()))]
    options += [x for option, values in (("--symbol", args.symbol), ("--assume-done", args.assume_done)) for v in values for x in (option, v)]
    options += [x for option, value in (("--ibm", args.ibm), ("--quote", args.quote)) if value for x in (option, value)]
    start = f"import sys; sys.path.insert(0, {str(HERE.parent.parent)!r}); from cobolean.jcl.cli import main; sys.exit(main())"
    done = subprocess.run([sys.executable, "-c", start, *options], capture_output=True, text=True, encoding="utf-8", check=False)
    print(done.stdout.replace(str(output), args.name), end="")
    # in two parts, EXEC SQL is only how one calls the other: there is no Db2 to speak of
    notes = [line for line in done.stderr.splitlines(True) if not args.in_cobol or not line.startswith("EXEC SQL is experimental")]
    print("".join(notes), end="", file=sys.stderr)
    if done.returncode == 2 or not (output / "job.py").exists():
        raise MigrationError(f"{args.source.name} is not translated: nothing is registered")
    return re.findall(r"^Proved by Lean: (\S+)$", done.stdout, re.M)


def _fields(item: Item, at: int = 0) -> list[list[Any]]:
    """[name, place, size] of each field of a record, to name what differs. A table counts as one field."""
    if not item.children or item.occurs:
        return [["" if item.cob == "FILLER" else item.cob, at, item.size * max(1, item.occurs)]]
    found, places = [], {}
    for child in item.children:
        start = places.get(child.redefines, at) if child.redefines else at
        places[child.name] = start
        if not child.redefines:
            found += _fields(child, at)
            at += child.size * max(1, child.occurs)
    return found


def _files(ready: Ready, unit: mixing.Unit | None) -> dict[str, Any]:
    """What `cobolean-job` says of the files, with the names of their fields. Refuses what cannot go from one side to the other."""
    files = {dd: dict(about) for dd, about in ready.files.items()}
    programs = [m.outline for m in unit.members.values()] if unit else [ready.program]
    for f in (f for program in programs for f in program.files.values()):
        about = next((a for a in files.values() if f.get("assign") and a["assign"] == f["assign"][1]), None)
        if not about:
            continue
        about["fields"] = _fields(f["rec"])
        if about["org"] not in ("sequential", "line", "indexed"):
            raise MigrationError(f"{ready.name}: file {about['assign']} is {about['org']}, a format that COBOL and the translation do not share")
        if WRITES & set(about["modes"]) and any(twice for _, twice in f.get("alt", [])):
            raise MigrationError(f"{ready.name} changes {about['assign']}, whose alternate keys can be equal: their order would be lost between the two")
    return files


def executed(folder: Path, target: str, name: str) -> dict[str, str]:
    """The fingerprints of the files that run, which nobody may change after the comparison."""
    places = {"python": [folder.glob("*.py")], "java": [(folder / "classes").rglob("*.class")], "rust": [(folder / "target" / "release").glob(name)]}
    return {str(f.relative_to(folder)): digest(f.read_bytes()) for group in places[target] for f in sorted(group)}


def _origins(sources: list[Path], copybooks: list[Path]) -> dict[str, str]:
    """The sources and the copybooks that they name, to see later that one of them was changed."""
    folders = [*dict.fromkeys(s.parent for s in sources), *copybooks]
    shelf = {f.stem.upper(): f for folder in reversed(folders) for f in sorted(folder.iterdir()) if f.is_file()}
    found, left = {}, list(sources)
    while left:
        f = left.pop()
        content = f.read_bytes()
        found[str(f.resolve())] = digest(content)
        named = {w.upper() for w in re.findall(r"\bCOPY\s+[\"']?([\w$#@-]+)", content.decode("latin-1"), re.I)}
        left += [shelf[n] for n in sorted(named) if n in shelf and str(shelf[n].resolve()) not in found]
    return found


def _main_and_driver(shelf: Shelf, ready: Ready, job: Job) -> tuple[Path, str]:
    """The source of a program, and the driver that gives it its PARM, the same as for the translation."""
    step = next(s for s in job.steps() if s.kind == "cobol" and (s.program, s.parm) == (ready.name, ready.parm))
    source = shelf.source(step)
    program, _ = load(source, shelf.options)
    assert program
    return source, driver(program, step, shelf.program_id(source, step)) if program.using else ""


def _sql(sources: list[Path], options: ReadOptions, args: argparse.Namespace, translation: Path) -> Precompiled:
    """What GnuCOBOL compiles instead of EXEC SQL: nothing for a program that has none. Puts beside the translation what it asks."""
    if not any(uses_sql(s, options) for s in sources):
        return Precompiled()
    if args.ibm or args.target == "rust":
        raise MigrationError("a program with EXEC SQL moves with its COBOL here: neither --ibm nor --target rust")
    if sys.platform == "win32":
        raise MigrationError("a program with EXEC SQL moves on Linux and macOS only")
    done = precompiled(sources, options)
    done.copybooks["asking.c"] = (mixing.CROSSING / "asking.c").read_text(encoding="ascii")
    mixing.join(translation, args.target, "asking")
    return done


def _build(ledger: Ledger, job: Job, ready: Ready, shelf: Watched, args: argparse.Namespace, folder: Path, unit: mixing.Unit | None) -> Entry:
    """What is registered of one program: its fingerprint changes with anything that could change a result."""
    if unit:
        step = next(s for s in job.steps() if s.kind == "cobol" and (s.program, s.parm) == (ready.name, ready.parm))
        sources, text = unit.sources, mixing.with_parm(unit, step)
    else:
        source, text = _main_and_driver(shelf, ready, job)
        sources = [source, *(f for f in shelf.used if f != source)]
    sql = _sql(sources, shelf.options, args, folder / "programs" / ready.folder)
    table = json.loads((folder / "programs.json").read_text(encoding="utf-8"))
    row = next(r for r in table if (r["name"], r["parm"]) == (ready.name, ready.parm))
    if unit and any(ready.files.get(dd) != about for dd, about in unit.files.items()):
        raise MigrationError(f"{ready.name}: the files of the part in COBOL were not understood in the same way twice")
    files = _files(ready, unit)
    place, binary = compile_once(ledger, ready.name, sources, shelf.options, text, sql.copybooks, sql.sources) if not args.ibm else ("", "")
    for about in files.values() if place else ():
        if about["org"] == "indexed":
            reference.make_loader(ledger.folder / "cobol" / place, about)
    part, part_binary = mixing.compiled(ledger, unit, text, shelf.options) if unit else ({}, "")
    facts = {
        "program": ready.name,
        "parm": ready.parm,
        "job": args.name,
        "place": ready.folder,
        "target": args.target,
        "ibm": args.ibm or "",
        "reference": RECORDED if args.ibm else GNUCOBOL,
        "compiler": "" if args.ibm else reference.version(),
        "sources": {s.name: digest(s.read_bytes()) for s in sources},
        "read": fingerprint([[t.text for t in tokens(s, shelf.options)] for s in sources]),
        "translation": executed(folder / "programs" / ready.folder, args.target, Path(row["command"][-1]).name),
        "command": row["command"],
        "files": files,
        "proved": ready.name in args.proved,
        "cobol": place,
        **({"part": part} if unit else {}),
        **({"sql": {"statements": sql.statements, "held": sql.held}} if sql.sources else {}),
    }
    origins = _origins(sources, args.copybooks)
    return {**facts, "id": fingerprint(facts), "binary": binary, **({"part_binary": part_binary} if unit else {}), "origins": origins}


def _gathered(args: argparse.Namespace, work: Path) -> tuple[Job, list[tuple[Ready, Watched]]]:
    """The programs of the job, each with the sources that it needs."""
    symbols = {n.upper(): v for n, _, v in (x.partition("=") for x in args.symbol)}
    found = reader.read_all(args.source, args.procs, symbols, args.assume_done)
    if len(found) != 1 or not found[0][0]:
        raise MigrationError(f"{args.source.name}: one job for each file is expected")
    job, options = found[0][0], ReadOptions(None, args.copybooks, args.ibm, args.quote)
    done = []
    first = Shelf([args.source.parent, *args.programs], options)
    first.add(job, work)
    ready, refused = gather(job, first)
    if refused:
        raise MigrationError("; ".join(map(str, refused)))
    for r in ready:
        shelf = Watched([args.source.parent, *args.programs], options)
        shelf.add(job, work)
        shelf.program(next(s for s in job.steps() if (s.program, s.parm) == (r.name, r.parm)))
        done.append((r, shelf))
    return job, done


def _wired(ledger: Ledger, folder: Path, builds: list[Entry]) -> None:
    """The script of the job, whose proof stays valid, now starts `step.py` for each program."""
    table = json.loads((folder / "programs.json").read_text(encoding="utf-8"))
    for row in table:
        build = next(b for b in builds if (b["program"], b["parm"]) == (row["name"], row["parm"]))
        row["command"] = ["{python}", str(HERE / "step.py"), str(ledger.folder), build["id"]]
    (folder / "programs.json").write_text(json.dumps(table, indent=1) + "\n", encoding="utf-8")


def register(ledger: Ledger, args: argparse.Namespace) -> list[Entry]:
    """Add a job, or a new version of it. Until the end, the version that was there keeps working."""
    if not args.ibm and not installed("cobc"):
        raise MigrationError("cobc is not found: GnuCOBOL runs the original program. With --ibm, its results come from your mainframe")
    args.name = args.source.stem.upper()
    (ledger.folder / "jobs").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ledger.folder / "jobs", prefix=".new-") as new:
        folder, work = Path(new, args.name), Path(new, "sources")
        work.mkdir()
        cut, units = mixing.cut(args, work) if args.in_cobol else (args, {})
        args.proved = _translated(cut, folder)
        job, programs = _gathered(cut, work)
        for ready in (r for r, _ in programs if r.name in units):
            mixing.join(folder / "programs" / ready.folder, args.target, "crossing")
        builds = [_build(ledger, job, ready, shelf, args, folder, units.get(ready.name)) for ready, shelf in programs]
        _wired(ledger, folder, builds)
        final = ledger.folder / "jobs" / args.name
        if final.exists():
            final.replace(Path(new, "old"))
        folder.replace(final)
        ledger.add("registered", job=args.name, builds=builds, jcl=digest(args.source.read_bytes()))
    return builds
