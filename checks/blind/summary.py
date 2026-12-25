"""Count again the published table from the verdict of each program.

    python3 checks/blind/summary.py

README.md, beside this file, says how the verdicts were obtained."""

import collections
import csv
from pathlib import Path

PROGRAMS = Path(__file__).with_name("programs.csv")
RUNS = 4  # how many inputs each program was tried with
Row = dict[str, str]


def read() -> list[Row]:
    """Read the verdicts, one row for each program."""
    with PROGRAMS.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def count(rows: list[Row], inputs: str, language: str, runs: int = 1, lines: int = 0) -> collections.Counter[str]:
    """Count the verdicts of the programs with at least so many comparable runs and lines."""
    chosen = [r for r in rows if int(r[f"{inputs}_comparable_runs"]) >= runs and int(r["lines"]) >= lines]
    return collections.Counter(r[f"{inputs}_{language}"] for r in chosen)


def main() -> None:
    """Print the published rule, then the strict one, for each language and way to make the input."""
    rows = read()
    print(len(rows), "programs")
    for inputs in ("random", "picture"):
        for language in ("python", "java", "rust"):
            for title, runs, lines in (("published", 1, 0), ("100 lines or more", 1, 100), ("all 4 runs", RUNS, 0)):
                verdicts = count(rows, inputs, language, runs, lines)
                total = verdicts.total()
                print(f"{inputs:8}{language:7} {title:18} {verdicts['same']}/{total} = {100 * verdicts['same'] / total:.0f}%", dict(verdicts))


if __name__ == "__main__":
    main()
