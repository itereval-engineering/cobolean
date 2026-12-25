"""Tell which programs of a folder can be translated, and what blocks the others."""

import collections
import csv
from pathlib import Path

from cobolean.loading import EXTENSIONS, ReadOptions, load
from cobolean.refusals import explain


def _causes(file: Path, options: ReadOptions) -> list[str]:
    try:
        _, refusals = load(file, options)
        return explain(refusals) if refusals else []
    except Exception as error:  # one unreadable source must not stop the survey
        return [f"program: analysis failed ({type(error).__name__})"]


def survey(folder: Path, table: Path, options: ReadOptions) -> None:
    """Write one line per program to `table`, and print the most frequent causes."""
    files = sorted(f for f in folder.rglob("*") if f.is_file() and f.suffix.lower() in EXTENSIONS)
    totals: collections.Counter[str] = collections.Counter()
    translatable = 0
    with open(table, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["program", "translatable", "causes"])
        for file in files:
            causes = _causes(file, options)
            translatable += not causes
            totals.update({c.split(": ", 1)[1].split(". ")[0].removesuffix(".") for c in causes if ": " in c})
            writer.writerow([file.relative_to(folder), "no" if causes else "yes", " | ".join(causes)])
    if not files:
        print(f"No COBOL source in {folder}: only {', '.join(sorted(EXTENSIONS))} files are read.")
        return
    print(f"{translatable} programs out of {len(files)} can be translated. Details: {table}")
    for cause, n in totals.most_common(10):
        print(f"  {n:4} program{'s' if n > 1 else ''}: {cause}")
