"""Comparisons of a field with a literal: GnuCOBOL against arithmetic, to know where GnuCOBOL itself is wrong.

    python3 checks/literal_comparisons.py

The only wrong case expected is a USAGE DISPLAY field with a negative literal that has more integer digits, for < > <= and >=:
cobolean/parser/conditions.py refuses it. The last lines show the usage, PICTURE and literal of every wrong answer."""

import collections
import itertools
import operator
import re
import subprocess
import sys
import tempfile
from collections.abc import Callable, Iterator
from decimal import Decimal
from pathlib import Path
from typing import NamedTuple

USAGES = ("", "COMP", "COMP-3", "COMP-5")
PICTURES = ("S9(3)V99", "9(3)V99", "S9(3)", "9(3)", "SV99", "V99", "S9V9(3)")
VALUES = ("0", "0.01", "-0.01", "0.5", "-0.5", "12.34", "-12.34", "999", "-999", "7")
LITERALS = (
    *("0.005", "-0.005", "0.010", "-0.010", "12.345", "-12.345", "1000", "-1000", "999.99", "-999.99", "-1", "-0.5", "0.5", "1.5"),
    *("-1.5", "12345.678", "-12345.678", "-7", "999.995", "-999.995", "-2.0"),
)
OPERATORS: dict[str, Callable[[Decimal, Decimal], bool]] = {
    "=": operator.eq,
    ">": operator.gt,
    "<": operator.lt,
    ">=": operator.ge,
    "<=": operator.le,
    "NOT =": operator.ne,
}
HEADER = "       IDENTIFICATION DIVISION.\n       PROGRAM-ID. X.\n       DATA DIVISION.\n       WORKING-STORAGE SECTION.\n"


class Comparison(NamedTuple):
    """One IF of the test program and the answer that arithmetic gives."""

    picture: str
    usage: str
    value: str
    literal: str
    operator: str
    literal_first: bool
    expected: bool


def fits(value: str, picture: str) -> bool:
    """Say whether the field holds the value exactly, since a truncated value would compare differently."""
    number = Decimal(value)
    if number < 0 and not picture.startswith("S"):
        return False
    digits = re.sub(r"9\((\d)\)", lambda m: "9" * int(m[1]), picture.lstrip("S"))
    whole, _, decimals = digits.partition("V")
    return abs(number) < 10 ** len(whole) and number == round(number, len(decimals))


def comparisons(picture: str, usage: str, value: str) -> Iterator[Comparison]:
    """Compare a value with every literal, on both sides of every operator."""
    for literal, (sign, holds), literal_first in itertools.product(LITERALS, OPERATORS.items(), (False, True)):
        field, constant = Decimal(value), Decimal(literal)
        expected = holds(constant, field) if literal_first else holds(field, constant)
        yield Comparison(picture, usage, value, literal, sign, literal_first, expected)


def program() -> tuple[str, list[Comparison]]:
    """Write the test program, which prints T or F for each comparison, in the order of the list."""
    data, statements, asked = [], [], []
    for k, (usage, picture) in enumerate(itertools.product(USAGES, PICTURES)):
        data.append(f"       01 F{k} PIC {picture} {usage}.")
        for value in (v for v in VALUES if fits(v, picture)):
            statements.append(f"           MOVE {value} TO F{k}.")
            for c in comparisons(picture, usage, value):
                condition = f"{c.literal} {c.operator} F{k}" if c.literal_first else f"F{k} {c.operator} {c.literal}"
                statements.append(f'           IF {condition} DISPLAY "T" ELSE DISPLAY "F".')
                asked.append(c)
    return "\n".join([HEADER + "\n".join(data), "       PROCEDURE DIVISION.", *statements, "           STOP RUN."]) + "\n", asked


def run_cobol(source: str) -> list[str]:
    """Compile and run the test program."""
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "cmp.cob").write_text(source)
        compilation = subprocess.run(["cobc", "-x", "-w", "-O0", "cmp.cob"], cwd=folder, capture_output=True, text=True)
        if compilation.returncode:
            sys.exit(compilation.stderr[-2000:])
        return subprocess.run([Path(folder) / "cmp"], capture_output=True, text=True).stdout.split()


def main() -> None:
    """Count the wrong answers of GnuCOBOL by usage, PICTURE and literal."""
    source, asked = program()
    answers = run_cobol(source)
    print(f"{len(answers)} answers for {len(asked)} comparisons")
    wrong = [c for c, answer in zip(asked, answers, strict=False) if (answer == "T") != c.expected]
    print(f"{len(wrong)} wrong")
    print(collections.Counter((c.usage, c.picture, c.literal) for c in wrong))
    for c in wrong[:8]:
        print(c)


if __name__ == "__main__":
    main()
