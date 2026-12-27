"""A program of which one part stays in COBOL: which program calls which, and the sources that let each part be built alone.

    cobolean-migrate add MIGRATION NIGHT.jcl --in-cobol RATES

RATES stays in COBOL and the programs that call it are translated; if RATES is the main program, those that it calls are."""

from __future__ import annotations

import argparse
import shutil
import subprocess
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from cobolean.jcl import reader
from cobolean.jcl.model import Job, Refused, Step
from cobolean.jcl.programs import Shelf, driver
from cobolean.loading import ReadOptions, tokens
from cobolean.migration import halves
from cobolean.migration.compiling import HERE, compile_once
from cobolean.migration.ledger import Ledger, MigrationError
from cobolean.migration.outline import arguments, called, files, outline, program_ids
from cobolean.parser import Program
from cobolean.source import Tok

CROSSING = HERE / "crossing"
#: what each part would do on its own, where the program does it once
ALONE = {"EXTERNAL": "EXTERNAL data", "RANDOM": "FUNCTION RANDOM", "ACCEPT": "ACCEPT"}


@dataclass
class Member:
    """One program of a unit."""

    name: str
    source: Path
    toks: list[Tok]
    outline: Program
    calls: list[str]


@dataclass
class Unit:
    """A main program with those that it calls, in two parts."""

    main: str
    members: dict[str, Member]
    in_cobol: list[str]
    files: dict[str, dict[str, Any]] = field(default_factory=dict)  # those that the COBOL part opens
    shared: list[str] = field(default_factory=list)  # those that both only read

    @property
    def translated(self) -> list[str]:
        """The other part."""
        return [n for n in self.members if n not in self.in_cobol]

    @property
    def sources(self) -> list[Path]:
        """The whole program, the main one first."""
        return [m.source for m in self.members.values()]

    def called(self, by: list[str], among: list[str]) -> list[str]:
        """The programs that one part calls in the other."""
        return [n for n in among if any(n in self.members[c].calls for c in by)]

    def sizes(self, names: Iterable[str]) -> dict[str, list[int]]:
        """The arguments of these programs."""
        return {n: arguments(self.members[n].outline, n) for n in names}


def _members(shelf: Shelf, main: Path) -> dict[str, Member]:
    """Every program that the main one may reach."""
    found: dict[str, Member] = {}
    left = [program_ids(main)[0]]
    places = {**shelf.ids, left[0]: main}
    while left:
        name = left.pop(0)
        if name in found:
            continue
        source = places[name]
        if len(program_ids(source)) != 1:
            raise MigrationError(f"{source.name} holds several programs: --in-cobol needs one in each file")
        toks = tokens(source, shelf.options)
        if any(t.kind == "sql" for t in toks):
            raise MigrationError(f"{source.name} uses EXEC SQL: --in-cobol does not go with it")
        calls = [n for n in called(toks, set(places)) if n != name]
        found[name] = Member(name, source, toks, outline(source, shelf.options), calls)
        left += calls
    return found


def _says(toks: list[Tok], word: str) -> bool:
    """The word is there. ACCEPT counts when it reads a line: not the date, nor a parameter."""
    places = [k for k, t in enumerate(toks) if t.kind == "word" and t.text == word]
    return any(word != "ACCEPT" or "FROM" not in [t.text for t in toks[k : k + 8]] for k in places)


def _alone(unit: Unit) -> None:
    """Refuse what each part would do for itself."""
    if by := next((m.name for m in unit.members.values() if any(t.kind == "word" and t.text == "CANCEL" for t in m.toks)), ""):
        raise MigrationError(f"{by}: CANCEL in a program with a part in COBOL")
    for word, what in ALONE.items():
        by = [[n for n in part if _says(unit.members[n].toks, word)] for part in (unit.in_cobol, unit.translated)]
        if all(by):
            raise MigrationError(f"{what} in {by[0][0]}, in COBOL, and in {by[1][0]}, translated: they would no longer share it")
    if unit.main not in unit.in_cobol and (entered := unit.called(unit.in_cobol, unit.translated)):
        by = next(n for n in unit.in_cobol if entered[0] in unit.members[n].calls)
        raise MigrationError(f"{by} stays in COBOL and calls {entered[0]}: a translation cannot be entered twice. Add --in-cobol {entered[0]}")


def _opened(unit: Unit, part: list[str]) -> dict[str, dict[str, Any]]:
    """The files of a part, by DD name."""
    found: dict[str, dict[str, Any]] = {}
    for name in part:
        for dd, about in files(unit.members[name].outline, name).items():
            if dd in found and {**about, "modes": 0} != {**found[dd], "modes": 0}:
                raise MigrationError(f"{name}: the file {dd} is described in another way by another program")
            found[dd] = {**about, "modes": sorted({*about["modes"], *found.get(dd, about)["modes"]})}
    return found


def _split(unit: Unit) -> dict[str, dict[str, Any]]:
    """Give each file to its part. Returns those that the translated part does not open itself."""
    ours, theirs = _opened(unit, unit.translated), _opened(unit, unit.in_cobol)
    for dd in ours.keys() & theirs.keys():
        if ours[dd] != theirs[dd] or ours[dd]["modes"] != ["input"]:
            raise MigrationError(f"{unit.main}: both parts open {dd}, and one of them changes it or reads it in another way: keep them on the same side")
    unit.files, unit.shared = theirs, sorted(ours.keys() & theirs.keys())
    return {dd: about for dd, about in theirs.items() if dd not in ours}


def _write(folder: Path, name: str, content: bytes) -> None:
    file = folder / f"{name}.cbl"
    if file.exists() and file.read_bytes() != content:
        raise MigrationError(f"{name} is not cut in the same way in two programs of this job")
    file.write_bytes(content)


def _written(unit: Unit, folder: Path) -> None:
    """The sources of the translated part: its programs, and what stands for the others."""
    others = _split(unit)
    if unit.main in unit.in_cobol:
        entered = unit.called(unit.in_cobol, unit.translated)
        if not entered:
            raise MigrationError(f"{unit.main} stays in COBOL, and nothing that it calls is translated")
        _write(folder, unit.main, halves.host(unit.main, unit.sizes(entered), others).encode("ascii"))
        others = {}
    for name, sizes in unit.sizes(unit.called(unit.translated, unit.in_cobol)).items():
        _write(folder, name, halves.stub(name, sizes, others).encode("ascii"))
        others = {}
    for name in unit.translated:
        _write(folder, name, unit.members[name].source.read_bytes())


def cut(args: argparse.Namespace, work: Path) -> tuple[argparse.Namespace, dict[str, Unit]]:
    """What to translate instead of the job as it is, and the programs of the job that are in two parts."""
    if args.ibm:
        raise MigrationError("--in-cobol runs both parts here, so it does not go with --ibm")
    if args.target == "rust":
        raise MigrationError("--in-cobol: only for a translation to Python or Java")
    symbols = {n.upper(): v for n, _, v in (x.partition("=") for x in args.symbol)}
    jobs = reader.read_all(args.source, args.procs, symbols, args.assume_done)
    job = jobs[0][0]
    if job is None:
        raise MigrationError("; ".join(map(str, jobs[0][1])))
    folder, instream = work / "cut", work / "instream"
    folder.mkdir()
    instream.mkdir()
    shelf = Shelf([args.source.parent, *args.programs], ReadOptions(None, args.copybooks, None, args.quote))
    shelf.add(job, instream)
    units = _units(job, shelf, {n.upper() for n in args.in_cobol})
    if job.sources:
        raise MigrationError("--in-cobol: the programs must be in files, not in the job")
    for unit in units.values():
        _alone(unit)
        _written(unit, folder)
    shutil.copy(args.source, folder / args.source.name)
    beside = list(dict.fromkeys(s.parent for u in units.values() for s in u.sources))
    more = {"source": folder / args.source.name, "programs": [args.source.parent, *args.programs], "copybooks": [*args.copybooks, *beside]}
    return argparse.Namespace(**{**vars(args), **more}), units


def _units(job: Job, shelf: Shelf, wanted: set[str]) -> dict[str, Unit]:
    units: dict[str, Unit] = {}
    try:
        mains = {s.program: shelf.source(s) for s in job.steps() if s.kind == "cobol"}
    except Refused as refusal:
        raise MigrationError(str(refusal)) from None
    left = set(wanted)
    for program, source in mains.items():
        reached = {n for n in program_ids(source)} | _reached(shelf, source)
        if wanted & reached:
            members = _members(shelf, source)
            main = next(iter(members))
            if main != program:
                raise MigrationError(f"{program}: --in-cobol needs the PROGRAM-ID that the job names, not {main}")
            units[program] = Unit(main, members, [n for n in members if n in wanted])
            left -= wanted & reached
    if left:
        raise MigrationError(f"--in-cobol {min(left)}: no program of this job calls it")
    return units


def _reached(shelf: Shelf, source: Path) -> set[str]:
    """The names of the programs that this one may reach, without reading their data."""
    found: set[str] = set()
    left = [source]
    while left:
        new = [n for n in called(tokens(left.pop(), shelf.options), set(shelf.ids)) if n not in found]
        found |= set(new)
        left += [shelf.ids[n] for n in new]
    return found


def with_parm(unit: Unit, step: Step) -> str:
    """The driver that gives its PARM to the original main program."""
    program = unit.members[unit.main].outline
    return driver(program, step, unit.main) if program.using else ""


def compiled(ledger: Ledger, unit: Unit, parm: str, options: ReadOptions) -> tuple[dict[str, Any], str]:
    """The part that stays in COBOL. What is registered of it, and its fingerprint."""
    main = unit.main in unit.in_cobol
    entered = unit.sizes(unit.called(unit.in_cobol, unit.translated)) if main else {}
    texts = {"calls.c": halves.in_c(entered), **{f: (CROSSING / f).read_text(encoding="ascii") for f in ("crossing.c", "crossing.h")}}
    sources = [unit.members[n].source for n in unit.in_cobol]
    place, binary = compile_once(ledger, f"{unit.main}-part", sources, options, parm if main else halves.SERVER, texts)
    parts = {"in_cobol": unit.in_cobol, "translated": unit.translated, "main": main}
    return {"place": place, **parts, "files": sorted(unit.files), "shared": unit.shared}, binary


def join(folder: Path, target: str, name: str) -> None:
    """Put beside a translation what answers it: `crossing` or `asking`."""
    if target == "python":
        shutil.copy(CROSSING / f"{name}.py", folder)
        return
    classes, source = str(folder / "classes"), CROSSING / f"{name.capitalize()}.java"
    done = subprocess.run(["javac", "-nowarn", "-encoding", "UTF-8", "-cp", classes, "-d", classes, str(source)], capture_output=True, text=True, check=False)
    if done.returncode:
        raise MigrationError(f"javac refuses {source.name}:\n{done.stderr[-2000:]}")
