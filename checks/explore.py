"""Differential test that looks for inputs: GnuCOBOL against the Python translation, on inputs chosen because they take new branches.

    CORPUS=FOLDER python3 checks/explore.py                 # the programs that scan.py accepts; writes FOLDER/explore.json
    CORPUS=FOLDER python3 checks/explore.py ID...           # the programs whose id starts so

For each program: three inputs made from its text alone (source_text.py), then small changes of those that took a new branch.
A program that reads nothing runs once.
An input is kept if the translation takes a branch that no other took. GnuCOBOL then runs the kept ones, and only those.
PATIENCE: how many changes to try in a row without a new branch (default 40). SEARCH_SECONDS: how long to try them (default 30).
difftest.py is quicker, and makes its inputs with the parser of Cobolean: the two do not have the same blind spots."""

import collections
import functools
import json
import os
import re
import shutil
import sys
import time
import traceback
from pathlib import Path
from typing import NamedTuple

import branches
import difftest
import indexed_loader
import scan
import source_text
from sandbox import Extra, Outcome, give_to_nobody, run
from scan import Row
from source_inputs import Inputs, Maker, typed

from cobolean.parser import parse
from cobolean.source import Unsupported
from cobolean.source_format import free_format

S = difftest.S
PATIENCE, SECONDS = int(os.environ.get("PATIENCE", "40")), float(os.environ.get("SEARCH_SECONDS", "30"))


class Result(NamedTuple):
    """What the search gives for a program."""

    verdicts: list[difftest.Verdict]
    branches: int  # how many the translation has
    first: int  # how many the first three inputs take
    found: int  # how many all the kept inputs take
    kept: list[dict]  # these inputs, to run them again


class Subject:
    """One program, compiled and translated, ready to run."""

    def __init__(self, row: Row) -> None:
        self.used: dict[str, Row] = {}
        self.row, self.program = row, parse(scan.load(row), scan.finder(row, self.used))
        if self.program.issues or not self.program.paras:
            raise Unsupported("refused")
        self.library = difftest.libs(row, self.used)
        self.python = S / "py" / f"{row['id']}.py"
        text = difftest.write_python(row, self.program, S / "py")
        marked, self.branches = branches.instrument(text)
        self.marked = S / "py" / f"b_{row['id']}.py"
        self.marked.write_text(marked)
        self.dated = b"WHEN-COMPILED" in scan.source_file(row).read_bytes().upper()
        self.compare_errors = "display_error(" in text
        self.log = branches.empty_log(S / "run")
        self.maker = self._maker()
        self.loaders = S / "loaders"
        self.loaders.mkdir(exist_ok=True)
        for old in self.loaders.glob(f"{row['id']}_*"):
            old.unlink()

    def _maker(self) -> Maker:
        source = scan.source_file(self.row)
        text = source.read_bytes().decode("latin-1")
        free = self.row["fmt"] == "free" or self.row["fmt"] == "auto" and free_format(text)
        text = source_text.with_copybooks(source_text.lines_of(text, free), scan.incs(self.row["repo"], source), free)
        files = source_text.input_files(text)
        return Maker(files, source_text.constants(text), samples(scan.RAW / self.row["repo"], source_text.names_read(text)), self._types(text), self.row["id"])

    def _types(self, text: str) -> bool:
        """Say if the program, or one that it calls, reads the keyboard."""
        called = [scan.source_file(r).read_bytes().decode("latin-1") for r in self.used.values()]
        return any(re.search(r"\bACCEPT\b", t, re.I) for t in (text, *called))

    def _index(self, inputs: Inputs, folder: Path) -> None:
        """Give GnuCOBOL its own format of the indexed files."""
        for n, file in enumerate(self.maker.files):
            if file.keys and file.name in inputs.rows:
                indexed_loader.convert(file, self.loaders / f"{self.row['id']}_{n}", folder)

    def run(self, command: list[str], inputs: Inputs, extra: Extra, reference: bool = False) -> Outcome:
        """Run a command on these inputs, in a folder of its own."""
        base, folder = difftest.workspace(f"{self.row['id']}_")
        try:
            self.maker.write(inputs, folder)
            if reference:
                self._index(inputs, folder)
            give_to_nobody(base)
            return run(command, folder, typed(inputs), (*extra, *self.library))
        finally:
            shutil.rmtree(base, ignore_errors=True)

    def _translated(self, program: Path, inputs: Inputs, *extra: tuple[str, str]) -> Outcome:
        return self.run(["python3", "-B", "-S", str(program)], inputs, (("PYTHONPATH", str(S / "py")), *extra))

    def taken(self, inputs: Inputs) -> tuple[set[int], list[branches.Pair]]:
        """List the branches that the translation takes on these inputs, and the values that it compares."""
        self.log.write_bytes(b"")
        self._translated(self.marked, inputs, (branches.LOG, str(self.log)))
        return branches.taken(self.log), sorted(branches.compared(self.log))

    def judge(self, inputs: Inputs) -> difftest.Verdict:
        """Compare the two programs, without any mark."""
        if self.dated:
            return "reference crash", "it shows when it was compiled"
        translated = self._translated(self.python, inputs)
        verdict = self._against(S / "bin" / self.row["id"], inputs, translated)
        if verdict[0] == "difference" and self._against(self._named_as_written(), inputs, translated)[0] == "ok":
            return "reference crash", difftest.NAME_LOST
        return verdict

    def _against(self, program: Path, inputs: Inputs, translated: Outcome) -> difftest.Verdict:
        return difftest.judge(self.run([str(program)], inputs, (), reference=True), translated, self.compare_errors)

    def _named_as_written(self) -> Path:
        """The reference without its defect on ASSIGN TO WORD, where WORD is not declared."""
        program = S / "bin" / f"{self.row['id']}_assign"
        if not program.exists():
            difftest.compile_cobol(self.row, program, "-x", "-fassign-clause=ibm")
        return program


def samples(repository: Path, names: list[str]) -> dict[str, bytes]:
    """Find in the repository the files that the program reads by name."""
    wanted = {name.lower().rsplit("/", 1)[-1]: name for name in names}
    found: dict[str, bytes] = {}
    for path in sorted(repository.rglob("*")) if wanted else ():
        name = wanted.get(path.name.lower())
        if name and name not in found and path.is_file() and path.stat().st_size < 200_000:
            found[name] = path.read_bytes()
    return found


def search(subject: Subject) -> tuple[list[Inputs], int, set[int]]:
    """Give the inputs to compare, the number of branches of the first ones, and all the branches taken."""
    maker = subject.maker
    known = [(inputs, *subject.taken(inputs)) for inputs in maker.first()]
    seen: set[int] = set().union(*(ways for _, ways, _ in known))
    first, end, failed = len(seen), time.monotonic() + SECONDS, 0
    while maker.useful and failed < PATIENCE and len(seen) < subject.branches and time.monotonic() < end:
        parent, _, pairs = maker.random.choice([*known, *known[-3:]])  # the last ones went the furthest
        inputs = maker.follow(parent, pairs) if pairs and maker.random.random() < 0.6 else maker.change(parent)
        ways, pairs = subject.taken(inputs)
        failed = 0 if ways - seen else failed + 1
        if ways - seen:
            seen |= ways
            known.append((inputs, ways, pairs))
    return [inputs for inputs, _, _ in known], first, seen


def as_text(inputs: Inputs) -> dict:
    return {
        "lines": inputs.lines,
        "rows": {name: [[f.decode("latin-1") for f in row] for row in rows] for name, rows in inputs.rows.items()},
        "samples": {name: content.decode("latin-1") for name, content in inputs.samples.items()},
    }


def from_text(kept: dict) -> Inputs:
    """Read back what `as_text` wrote."""
    rows = {name: tuple(tuple(f.encode("latin-1") for f in row) for row in rows) for name, rows in kept["rows"].items()}
    return Inputs(tuple(kept["lines"]), rows, {name: content.encode("latin-1") for name, content in kept["samples"].items()})


@functools.cache
def found() -> dict[str, dict]:
    return json.loads((scan.SET / "explore.json").read_text(encoding="utf-8"))


def replay(row: Row, translated: Path) -> list[difftest.Verdict]:
    """Judge another translation of a program on the inputs that a full run kept."""
    subject = Subject(row)
    subject.python = translated
    try:
        return [subject.judge(from_text(kept)) for kept in found().get(row["id"], {"kept": []})["kept"]]
    finally:
        subject.marked.unlink(missing_ok=True)


def one(row: Row) -> tuple[str, Result | None]:
    """Search for a program; None when it is refused."""
    try:
        subject = Subject(row)
    except Unsupported:
        return row["id"], None
    except Exception:
        return row["id"], Result([("tool error", traceback.format_exc()[-300:])], 0, 0, 0, [])
    try:
        kept, first, seen = search(subject)
        return row["id"], Result([subject.judge(i) for i in kept], subject.branches, first, len(seen), [as_text(i) for i in kept])
    except Exception:
        return row["id"], Result([("tool error", traceback.format_exc()[-300:])], 0, 0, 0, [])
    finally:
        subject.marked.unlink(missing_ok=True)


def report(results: dict[str, Result]) -> None:
    """Print the verdicts and how many branches were taken."""
    difftest.report({i: r.verdicts for i, r in results.items()})
    total = sum(r.branches for r in results.values())
    for title, n in (("first inputs", sum(r.first for r in results.values())), ("after the search", sum(r.found for r in results.values()))):
        print(f"branches taken, {title}: {n}/{total} = {100 * n / max(1, total):.1f}%")
    ranked = collections.Counter(10 * r.found // r.branches for r in results.values() if r.branches)
    print("programs by share of their branches taken, in tenths:", dict(sorted(ranked.items())))


def main() -> None:
    """Search the selection and keep the inputs found by a full run."""
    rows = scan.selection(sys.argv[1:], suffix="")
    difftest.prepare_work()
    with scan.pool(os.cpu_count() or 4) as workers:
        results = {i: r for i, r in workers.imap_unordered(one, rows) if r}
    if len(sys.argv) == 1:
        scan.save("explore.json", {i: r._asdict() for i, r in results.items()})
    report(results)


if __name__ == "__main__":
    main()
