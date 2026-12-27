"""The original COBOL in the folder of the migration, compiled once for the same sources."""

from __future__ import annotations

import shutil
from collections.abc import Mapping, Sequence
from pathlib import Path

from cobolean.loading import ReadOptions, tokens
from cobolean.migration import reference
from cobolean.migration.ledger import Ledger, MigrationError, digest, fingerprint
from cobolean.source import read
from cobolean.source_format import free_format

HERE = Path(__file__).resolve().parent


def compile_once(
    ledger: Ledger,
    name: str,
    sources: Sequence[Path],
    options: ReadOptions,
    first: str = "",
    more: Mapping[str, str] | None = None,
    rewritten: Mapping[Path, str] | None = None,
) -> tuple[str, str]:
    """A program with those it calls: its folder and its fingerprint. `first` is a COBOL text that comes before, `more` the C files and
    the copybooks to put beside, `rewritten` the sources that are not compiled as they are."""
    read_by_both = [[t.text for t in tokens(s, options)] for s in sources]
    known_by = [
        reference.version(),
        reference.FLAGS,
        first,
        read_by_both,
        [digest(s.read_bytes()) for s in sources],
        *([dict(more)] if more else []),
        *(rewritten or {}).values(),
    ]
    key = fingerprint(known_by)
    place = ledger.folder / "cobol" / f"{name}-{key[:12]}"
    program = place / "program"
    known = {b.get(binary) for e in ledger.of("registered") for b in e["builds"] for binary in ("binary", "part_binary") if place.name in _places(b)}
    if program.exists() and known:
        if digest(program.read_bytes()) not in known:
            raise MigrationError(f"{program} was changed after it was registered. Delete {place} and register again")
        return place.name, digest(program.read_bytes())
    formats = {free_format(read(s, False)) for s in sources}
    if len(formats) > 1:
        raise MigrationError(f"{name}: fixed and free sources in the same program")
    shutil.rmtree(place, ignore_errors=True)
    place.mkdir(parents=True)
    texts = _copied(place, sources, first, more or {}, rewritten or {})
    folders = [*([place] if more else []), *dict.fromkeys(s.parent for s in sources), *options.copybooks]
    reference.compiled(program, [*texts, HERE / "ending.c"], folders, *["-free"] * formats.pop())
    return place.name, digest(program.read_bytes())


def _copied(place: Path, sources: Sequence[Path], first: str, more: Mapping[str, str], rewritten: Mapping[Path, str]) -> list[Path]:
    """What the compiler reads, in the folder where it stays."""
    copies = [Path(shutil.copy(s, place / f"{s.stem}.cbl")) for s in sources]
    for copy, source in zip(copies, sources, strict=True):
        if source in rewritten:
            copy.write_text(rewritten[source], encoding="latin-1")
    if first:
        (place / "JCLPARM.cbl").write_text(first, encoding="latin-1")
        copies.insert(0, place / "JCLPARM.cbl")
    for file, text in more.items():
        (place / file).write_text(text, encoding="latin-1")
    return [*copies, *(place / file for file in more if file.endswith(".c"))]


def _places(build: Mapping) -> tuple[str, str]:
    return build["cobol"], build.get("part", {}).get("place", "")
