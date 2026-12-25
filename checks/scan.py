"""Measure which programs of a corpus are accepted, and which constructions block the others.

    CORPUS=FOLDER python3 checks/scan.py [number of lines]          # writes FOLDER/issues.json, read by the other scripts
    CORPUS=FOLDER IBM=COMPAT python3 checks/scan.py                 # the IBM dialect; writes FOLDER/issues_ibm.json

The scripts that read a corpus share these environment variables:

CORPUS          the folder of the corpus. `selection.jsonl` has one program per line: {"id", "repo", "path", "fmt"}, where
                `fmt` is "free", "fixed" or "auto". The results are written there too.
CORPUS_SOURCES  the folder of the sources, SOURCES/repo/path. Default: CORPUS/sources.
CORPUS_INDEX    the folder of `corpus.jsonl` and `compiled.jsonl`, which list the programs that a CALL may reach. Default: CORPUS.
CHECKS_WORK     the folder for compiled and translated programs, readable by every user. Default: cobolean-checks in the
                temporary folder. `bin/ID` is the program compiled by GnuCOBOL: constructs/prepare.py writes it for a small corpus.
IBM, QUOTE      COMPAT or EXTEND selects the IBM dialect; QUOTE is what the figurative constant QUOTE means there.
"""

import collections
import json
import multiprocessing
import os
import re
import signal
import sys
import tempfile
import traceback
from collections.abc import Callable, Iterable
from multiprocessing.pool import Pool
from pathlib import Path
from types import FrameType
from typing import Any, NoReturn

from cobolean.copying import expand_copy
from cobolean.dialect import Ibm
from cobolean.lexer import tokenize
from cobolean.parser import parse
from cobolean.source import Tok, Unsupported, read
from cobolean.source_format import free_format

Row = dict[str, Any]
Finder = Callable[[str], list[Tok] | None]

SET = Path(os.environ.get("CORPUS", "corpus"))
RAW = Path(os.environ.get("CORPUS_SOURCES", SET / "sources"))
INDEX = Path(os.environ.get("CORPUS_INDEX", SET))
WORK = Path(os.environ.get("CHECKS_WORK", Path(tempfile.gettempdir()) / "cobolean-checks")).resolve()
IBM = Ibm(os.environ["IBM"], quote=os.environ.get("QUOTE", "")) if os.environ.get("IBM") else None
SUFFIX = "_ibm" if IBM else ""  # the results of the two dialects live side by side
TIME_LIMIT = 60  # seconds to parse one program

_copybook_folders: dict[str, list[Path]] = {}
_programs: dict[str, list[Row]] = {}
_program_ids: dict[str, dict[str, list[Row]]] = {}


def pool(processes: int) -> Pool:
    """Fork the workers, because they rely on what the parent process has set up."""
    return multiprocessing.get_context("fork").Pool(processes)


def read_rows(file: Path) -> list[Row]:
    """Read one JSON object per line, the format of every list of the corpus."""
    return [json.loads(line) for line in file.read_text(encoding="utf-8").splitlines()]


def all_rows() -> list[Row]:
    """Read the selection, after a check in the parent: a worker could not report a missing folder."""
    if "CORPUS" not in os.environ:
        sys.exit("CORPUS is not set: give the folder of a corpus, or make a small one with checks/constructs/prepare.py (see checks/scan.py).")
    for needed in (SET / "selection.jsonl", RAW, INDEX / "corpus.jsonl", INDEX / "compiled.jsonl"):
        if not needed.exists():
            sys.exit(f"{needed} is missing: checks/scan.py describes the files of a corpus.")
    return read_rows(SET / "selection.jsonl")


def selection(ids: Iterable[str], suffix: str = SUFFIX) -> list[Row]:
    """Choose the programs whose id starts as asked or, without any, those that scan.py found accepted."""
    rows, starts = all_rows(), tuple(ids)
    if starts:
        return [r for r in rows if r["id"].startswith(starts)]
    file = SET / f"issues{suffix}.json"
    if not file.exists():
        sys.exit(f"{file} is missing: run checks/scan.py first{', with IBM set' if suffix else ''}.")
    issues = json.loads(file.read_text(encoding="utf-8"))
    return [r for r in rows if not issues[r["id"]]]


def save(name: str, results: object) -> None:
    """Keep the results beside the corpus, for the next script or a later comparison."""
    (SET / name).write_text(json.dumps(results, ensure_ascii=False), encoding="utf-8")


def source_file(row: Row) -> Path:
    """Locate the source of a program."""
    return RAW / row["repo"] / row["path"]


def clean(file: Path) -> bytes:
    """Drop the carriage returns and end-of-file marks of DOS, which the compilers do not all accept."""
    return file.read_bytes().replace(b"\r", b"").replace(b"\x1a", b"")


def clean_source(row: Row) -> bytes:
    """Read a program as the compilers get it."""
    return clean(source_file(row))


def incs(repo: str, source: Path) -> list[Path]:
    """List where copybooks may be: beside the source, then the folders of the repository with most of them."""
    if repo not in _copybook_folders:
        counts: collections.Counter[str] = collections.Counter()
        for folder, _, files in os.walk(RAW / repo):
            if n := sum(f.lower().endswith((".cpy", ".copy")) for f in files):
                counts[folder] = n
        _copybook_folders[repo] = [Path(folder) for folder, _ in counts.most_common(12)]
    return [source.parent, *_copybook_folders[repo]]


def include_options(row: Row) -> list[str]:
    """Give cobc the copybook folders that our own reader uses."""
    return [x for folder in incs(row["repo"], source_file(row)) for x in ("-I", str(folder))]


def _is_decimal_comma(line: str) -> bool:
    comment = line[6:7] in ("*", "/") or line.lstrip().startswith("*")
    return not comment and bool(re.search(r"DECIMAL-POINT\s+(IS\s+)?COMMA", line, re.I))


def load(row: Row, ibm: Ibm | None = IBM) -> list[Tok]:
    """Read a program into tokens, with its copybooks."""
    file = source_file(row)
    text = read(file, bool(ibm))
    directive = bool(re.match(r"\s*>>\s*SOURCE\b.*\bFREE\b", text, re.I))
    free = free_format(text) if row["fmt"] == "auto" else row["fmt"] == "free" or directive
    comma = any(map(_is_decimal_comma, text.split("\n")))
    return expand_copy(tokenize(text, free, comma), incs(row["repo"], file), free, comma, bool(ibm))


def programs(repo: str) -> list[Row]:
    """List the sources of a repository that compile, the only ones a CALL may reach."""
    if not _programs:
        formats = {d["id"]: d["fmt"] for d in read_rows(INDEX / "compiled.jsonl") if d.get("ok") or d.get("mod")}
        for row in read_rows(INDEX / "corpus.jsonl"):
            if row["id"] in formats:
                _programs.setdefault(row["repo"], []).append({**row, "fmt": formats[row["id"]]})
    return _programs.get(repo, [])


def _by_program_id(repo: str) -> dict[str, list[Row]]:
    if repo not in _program_ids:
        found = _program_ids[repo] = {}
        for row in programs(repo):
            text = source_file(row).read_bytes().decode("latin-1")
            for m in re.finditer(r"PROGRAM-ID\s*\.\s*[\"']?([\w$-]+)", text, re.I):
                found.setdefault(m[1].upper(), []).append(row)
    return _program_ids[repo]


def finder(row: Row, used: dict[str, Row] | None = None, ibm: Ibm | None = IBM) -> Finder:
    """Look for called programs in the same repository, the nearest first, and note them in `used`."""

    def nearness(other: Row) -> tuple[int, int, str]:
        return len(os.path.commonprefix([other["path"], row["path"]])), -len(other["path"]), other["id"]

    def find(name: str) -> list[Tok] | None:
        candidates = [q for q in _by_program_id(row["repo"]).get(name, []) if q["id"] != row["id"]]
        if not candidates:
            return None
        chosen = max(candidates, key=nearness)
        if used is not None:
            used[name] = chosen
        return load(chosen, ibm)

    return find


def _give_up(signum: int, frame: FrameType | None) -> NoReturn:
    raise TimeoutError


def one(row: Row) -> tuple[str, list[list[str]]]:
    """Say what refuses a program: an empty list means that it is accepted."""
    signal.signal(signal.SIGALRM, _give_up)
    signal.alarm(TIME_LIMIT)
    try:
        return row["id"], [[issue.tag, str(issue)] for issue in parse(load(row), finder(row), IBM).issues]
    except Unsupported as issue:
        return row["id"], [[issue.tag, str(issue)]]
    except TimeoutError:
        return row["id"], [["timeout", ""]]
    except Exception:
        return row["id"], [["crash", traceback.format_exc()[-300:]]]
    finally:
        signal.alarm(0)


def main() -> None:
    """Rank the constructions by the number of programs that they block."""
    rows = all_rows()
    with pool(4) as workers:
        results = dict(workers.map(one, rows, chunksize=8))
    save(f"issues{SUFFIX}.json", results)
    accepted = sum(not issues for issues in results.values())
    print(f"accepted {accepted}/{len(results)} = {100 * accepted / max(1, len(results)):.1f}%")
    touched: collections.Counter[str] = collections.Counter()
    alone: collections.Counter[str] = collections.Counter()
    for issues in results.values():
        tags = {tag for tag, _ in issues}
        touched.update(tags)
        if len(tags) == 1:
            alone.update(tags)
    print("construction | programs touched | only obstacle")
    for tag, n in touched.most_common(int(sys.argv[1]) if len(sys.argv) > 1 else 45):
        print(f"{tag:45} {n:5} {alone[tag]:5}")


if __name__ == "__main__":
    main()
