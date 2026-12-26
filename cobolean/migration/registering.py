"""Translate a job, compile its original COBOL, and write in the journal what both are."""

from __future__ import annotations

import argparse
import json
import re
import shutil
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
from cobolean.migration import reference
from cobolean.migration.ledger import Entry, Ledger, MigrationError, digest, fingerprint
from cobolean.parser.model import Item
from cobolean.source import Tok, read
from cobolean.source_format import free_format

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
    done = subprocess.run([sys.executable, "-c", start, *options], stdout=subprocess.PIPE, text=True, encoding="utf-8", check=False)
    print(done.stdout.replace(str(output), args.name), end="")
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


def _files(ready: Ready) -> dict[str, Any]:
    """What `cobolean-job` says of the files, with the names of their fields. Refuses what cannot go from one side to the other."""
    files = {dd: dict(about) for dd, about in ready.files.items()}
    for f in ready.program.files.values():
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


def _compile(ledger: Ledger, ready: Ready, sources: list[Path], text: str, options: ReadOptions) -> tuple[str, str]:
    """The original program with those it calls: its folder and its fingerprint. The same sources are compiled once."""
    read_by_both = [[t.text for t in tokens(s, options)] for s in sources]
    key = fingerprint([reference.version(), reference.FLAGS, text, read_by_both, [digest(s.read_bytes()) for s in sources]])
    place = ledger.folder / "cobol" / f"{ready.name}-{key[:12]}"
    program = place / "program"
    known = {b["binary"] for e in ledger.of("registered") for b in e["builds"] if b["cobol"] == place.name}
    if program.exists() and known:
        if digest(program.read_bytes()) not in known:
            raise MigrationError(f"{program} was changed after it was registered. Delete {place} and register again")
        return place.name, digest(program.read_bytes())
    formats = {free_format(read(s, False)) for s in sources}
    if len(formats) > 1:
        raise MigrationError(f"{ready.name}: fixed and free sources in the same program")
    shutil.rmtree(place, ignore_errors=True)
    place.mkdir(parents=True)
    copies = [Path(shutil.copy(s, place / f"{s.stem}.cbl")) for s in sources]
    if text:
        (place / "JCLPARM.cbl").write_text(text, encoding="latin-1")
        copies.insert(0, place / "JCLPARM.cbl")
    folders = [*dict.fromkeys(s.parent for s in sources), *options.copybooks]
    reference.compiled(program, [*copies, HERE / "ending.c"], folders, *["-free"] * formats.pop())
    for about in ready.files.values():
        if about["org"] == "indexed":
            reference.make_loader(place, about)
    return place.name, digest(program.read_bytes())


def _build(ledger: Ledger, job: Job, ready: Ready, shelf: Watched, args: argparse.Namespace, folder: Path, proved: list[str]) -> Entry:
    """What is registered of one program: its fingerprint changes with anything that could change a result."""
    source, text = _main_and_driver(shelf, ready, job)
    sources = [source, *(f for f in shelf.used if f != source)]
    table = json.loads((folder / "programs.json").read_text(encoding="utf-8"))
    row = next(r for r in table if (r["name"], r["parm"]) == (ready.name, ready.parm))
    name = Path(row["command"][-1]).name
    place, binary = _compile(ledger, ready, sources, text, shelf.options) if not args.ibm else ("", "")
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
        "translation": executed(folder / "programs" / ready.folder, args.target, name),
        "command": row["command"],
        "files": _files(ready),
        "proved": ready.name in proved,
        "cobol": place,
    }
    return {**facts, "id": fingerprint(facts), "binary": binary, "origins": _origins(sources, args.copybooks)}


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
        proved = _translated(args, folder)
        job, programs = _gathered(args, work)
        builds = [_build(ledger, job, ready, shelf, args, folder, proved) for ready, shelf in programs]
        _wired(ledger, folder, builds)
        final = ledger.folder / "jobs" / args.name
        if final.exists():
            final.replace(Path(new, "old"))
        folder.replace(final)
        ledger.add("registered", job=args.name, builds=builds, jcl=digest(args.source.read_bytes()))
    return builds
