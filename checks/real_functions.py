"""EXP, LOG and the functions of an angle: GnuCOBOL 3.1.2 against runtimes/python/cobolrt.py, to the last digit.

    uv run python checks/real_functions.py [--cases N] [--seed S]

GnuCOBOL displays the 96 digits of each result. The library may stop, never give another number. checks/numbers_vs_model.py compares
the same cases between the Lean model and the libraries of Python, Java and Rust."""

import argparse
import collections
import random
import subprocess
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

import numbers_cases
from numbers_cases import rt

PROGRAM = "       IDENTIFICATION DIVISION.\n       PROGRAM-ID. REALS.\n       PROCEDURE DIVISION.\n{}           STOP RUN.\n"
CHUNK = 2000  # calls in one program


def call(r: random.Random, operand: str, argument: str) -> str:
    """One of these functions, for checks/floats_vs_cobol.py. GnuCOBOL does not end EXP10 of 150 million."""
    name = r.choice(numbers_cases.REALS)
    small = f"{operand} / 10 ** 17", f"FUNCTION SIN ( {argument} ) * {r.choice((1, 30))}", f"FUNCTION ATAN ( {argument} )"
    return f"FUNCTION {name} ( {argument if name[0] in 'LSCT' or name == 'ATAN' else r.choice(small)} )"


def case() -> tuple[str, Decimal]:
    """A function and its argument, that a literal of 38 digits can hold."""
    while True:
        name, number = numbers_cases.real().split(" ")
        value, scale = map(int, number.split("e"))
        # GnuCOBOL 3.1.2 displays 10 ** 9 as 0
        if abs(value) < 10**38 and (name, value) != ("EXP10", 9 * 10**scale):
            return name, Decimal(value).scaleb(-scale)


def displayed(cases: list[tuple[str, Decimal]]) -> list[str]:
    with tempfile.TemporaryDirectory() as folder:
        source = PROGRAM.format("".join(f"           DISPLAY FUNCTION {name}(\n             {x:f}).\n" for name, x in cases))
        Path(folder, "reals.cob").write_text(source)
        subprocess.run(["cobc", "-x", "-w", "reals.cob"], cwd=folder, check=True, capture_output=True)
        return subprocess.run(["./reals"], cwd=folder, check=True, capture_output=True, text=True).stdout.splitlines()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--cases", type=int, default=20000)
    parser.add_argument("--seed", type=int, default=1)
    options = parser.parse_args()
    numbers_cases.rnd.seed(options.seed)
    count: collections.Counter[str] = collections.Counter()
    for _ in range(0, options.cases, CHUNK):
        cases = [case() for _ in range(CHUNK)]
        for (name, x), wanted in zip(cases, displayed(cases), strict=True):
            try:
                same = rt.real_function(x, name) == Decimal(wanted)
            except rt.CobolError:
                count["stopped"] += 1
                continue
            count["same" if same else "wrong"] += 1
            if not same:
                print(f"{name}({x}): GnuCOBOL {wanted}, library {rt.real_function(x, name)}")
    print(", ".join(f"{n} {what}" for what, n in sorted(count.items())))
    return bool(count["wrong"])


if __name__ == "__main__":
    sys.exit(main())
