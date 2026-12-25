"""Random COMPUTE statements of the IBM mode against ironwork.

    IRONWORK=COMMAND python3 checks/ibm_vs_ironwork.py [number of computations] [COMPAT|EXTEND] [short|long|small]

`long`: enough digits to go past the limit of the intermediate results. `small`: the same, with literals and fields that have no
integer digit. ironwork.py says what IRONWORK is and what an agreement is worth."""

import random
import subprocess
import sys
import tempfile
from functools import partial
from pathlib import Path
from typing import NamedTuple

import ironwork
import scan
from ibm_arithmetic import expression

from cobolean import python_writer
from cobolean.dialect import Ibm
from cobolean.lexer import tokenize
from cobolean.parser import parse
from cobolean.paths import PYTHON_RUNTIME

BATCH = 200  # computations in one COBOL program
OUTSIDE = "outside the model"
SMALL_LITERALS = ["0.01", "0.5", ".02", "00.01", "01.5", "0.001", "0.075", "1.05"]
Fields = dict[str, tuple[int, int, str]]  # name -> integer digits, decimals, value
Computation = tuple[str, int, bool]  # expression, decimals of the result, ROUNDED


class Result(NamedTuple):
    """The answers of the two sides; ours is None when we refuse the statement."""

    computation: Computation
    fields: Fields
    theirs: str
    ours: str | None


def largest(arith: str) -> int:
    """Give the digits of the largest PICTURE."""
    return 18 if arith == "COMPAT" else 31


def operands(rnd: random.Random, arith: str, sizes: str) -> Fields:
    """Draw the fields that the expressions use."""
    fields: Fields = {}
    for k in range(12):
        decimals = rnd.choice([0, 0, 1, 2, 3] if sizes == "short" else [0, 2, 4, 7, 9])
        digits = rnd.choice([2, 3, 4]) if sizes == "short" else rnd.randrange(3, largest(arith) - decimals + 1)
        if sizes == "small" and decimals and rnd.random() < 0.3:
            digits = 0
        value = str(rnd.randrange(1, 10 ** (digits + decimals))).rjust(decimals + 1, "0")
        sign = rnd.choice(["", "-"])
        fields[f"A{k}"] = digits, decimals, sign + (value[:-decimals] + "." + value[-decimals:] if decimals else value)
    return fields


def picture(digits: int, decimals: int) -> str:
    """Write the PICTURE of a signed number, which may have no integer digit."""
    return "PIC S" + (f"9({digits})" if digits else "") + (f"V9({decimals})" if decimals else "")


def source(arith: str, fields: Fields, computations: list[Computation]) -> str:
    """Write a program that prints each result after its number, or E for a SIZE ERROR. The words of a line stay before column 73."""
    lines = [f"CBL ARITH({arith})", "       IDENTIFICATION DIVISION.", "       PROGRAM-ID. TESTA."]
    lines += ["       DATA DIVISION.", "       WORKING-STORAGE SECTION."]
    for name, (digits, decimals, value) in fields.items():
        lines += [f"       01 {name} {picture(digits, decimals)} COMP-3 VALUE", f"           {value}."]
    for d in range(5):
        lines += [f"       01 R{d} {picture(largest(arith) - d, d)}", "           SIGN LEADING SEPARATE."]
    lines += ["       PROCEDURE DIVISION.", "       MAIN-LINE."]
    for k, (text, d, rounded) in enumerate(computations):
        lines += [f"           MOVE 0 TO R{d}", f"           COMPUTE R{d} {'ROUNDED ' * rounded}="]
        lines += [f"             {word}" for word in text.split(" ")]
        lines += [f"             ON SIZE ERROR DISPLAY '{k} E'", f"             NOT ON SIZE ERROR DISPLAY '{k} ' R{d}", "           END-COMPUTE"]
    return "\n".join([*lines, "           STOP RUN.", ""])


def our_answer(arith: str, fields: Fields, numbered: tuple[int, Computation]) -> str | None:
    """Run one computation per program, because a result outside the model stops the program."""
    k, computation = numbered
    program = parse(tokenize(source(arith, fields, [computation]).split("\n", 1)[1], False), None, Ibm(arith))
    if program.issues:
        return None
    command = [sys.executable, "-c", python_writer.generate(program)]
    r = subprocess.run(command, capture_output=True, text=True, env={"PYTHONPATH": str(PYTHON_RUNTIME)})
    if r.returncode == 77:
        return OUTSIDE
    return r.stderr[-300:] if r.returncode else r.stdout.strip().replace("0 ", f"{k} ", 1)


def draw(rnd: random.Random, fields: Fields, sizes: str, n: int) -> list[Computation]:
    """Draw expressions that use at least one field."""
    found: list[Computation] = []
    while len(found) < n:
        text = expression(rnd, list(fields), rnd.choice([1, 2, 2, 3])).replace("(", "( ").replace(")", " )")
        if sizes == "small":
            text = " ".join(rnd.choice(SMALL_LITERALS) if word[0] == "A" and rnd.random() < 0.35 else word for word in text.split(" "))
        if "A" in text:
            found.append((text, rnd.randrange(5), rnd.random() < 0.3))
    return found


def batch(rnd: random.Random, arith: str, sizes: str, n: int) -> list[Result]:
    """Compare `n` computations over the same fields."""
    fields = operands(rnd, arith, sizes)
    computations = draw(rnd, fields, sizes, n)
    with scan.pool(4) as workers:
        ours = workers.map(partial(our_answer, arith, fields), enumerate(computations), chunksize=8)
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "t.cbl").write_text(source(arith, fields, computations))
        r = ironwork.run(folder)
    if r.returncode:
        sys.exit(f"ironwork: {r.returncode} {r.stderr[-600:]}")
    theirs = r.stdout.splitlines()
    if len(theirs) != n:
        sys.exit(f"ironwork gave {len(theirs)} answers for {n} computations")
    return [Result(c, fields, x, y) for c, x, y in zip(computations, theirs, ours, strict=True)]


def main(n: int, arith: str = "COMPAT", sizes: str = "short") -> None:
    """Compare `n` computations and show the first differences."""
    if arith not in ("COMPAT", "EXTEND") or sizes not in ("short", "long", "small"):
        sys.exit(__doc__)
    ironwork.command()
    rnd = random.Random(7)
    results: list[Result] = []
    while len(results) < n:
        results += batch(rnd, arith, sizes, min(BATCH, n - len(results)))
    refused, outside = sum(r.ours is None for r in results), sum(r.ours == OUTSIDE for r in results)
    errors = sum((r.ours or "").endswith(" E") for r in results)
    different = [r for r in results if r.ours not in (None, OUTSIDE, r.theirs)]
    print(f"{arith} {sizes}: {n} computations, {refused} refused, {outside} outside the model, {n - refused - outside} compared", end=" ")
    print(f"of which {errors} SIZE ERROR; {len(different)} differences")
    for (text, d, rounded), fields, theirs, ours in different[:12]:
        used = {name: field for name, field in fields.items() if name in text.split()}
        print(f"R{d}{' ROUNDED' * rounded} = {text} | ironwork {theirs} | Python {ours} |", used)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 400, *sys.argv[2:])
