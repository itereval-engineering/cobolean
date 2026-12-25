"""Decimals of intermediate results: the IBM mode against `cobc -farithmetic-osvs`, on random COMPUTE statements.

    [GCFIX=FOLDER] python3 checks/ibm_arithmetic.py [number of computations]

GnuCOBOL follows the same documented rule, without the limit of 30 digits, but version 3.1.2 has two defects:
- a result with fewer decimals than expected is shifted the wrong way and loses digits: `A - (A - 1.5)` gives 0.00;
- the decimals of some literals are forgotten, and the result on their left is not aligned.
GCFIX is the build folder of a GnuCOBOL 3.1.2 where both are corrected: no difference is expected. Without GCFIX, the installed
version is the reference and these defects give differences, 69 in the first 1,500 computations."""

import os
import random
import subprocess
import sys
import tempfile
from pathlib import Path

from cobolean import python_writer
from cobolean.dialect import Ibm
from cobolean.lexer import tokenize
from cobolean.parser import Program, parse
from cobolean.paths import PYTHON_RUNTIME

Fields = dict[str, tuple[int, int]]  # name -> integer digits, decimals
Computation = tuple[str, int]  # expression, decimals of the result


def expression(rnd: random.Random, names: list[str], depth: int) -> str:
    """Draw an arithmetic expression over fields and literals."""
    if depth == 0 or rnd.random() < 0.15:
        return rnd.choice(names) if rnd.random() < 0.85 else rnd.choice(["2", "100", "1.5", "0.01", "12"])
    left, right = expression(rnd, names, depth - 1), expression(rnd, names, depth - 1)
    return f"({left} {rnd.choice('+-*//')} {right})"


def picture(digits: int, decimals: int) -> str:
    """Write the PICTURE of a signed number."""
    return f"PIC S9({digits})" + (f"V9({decimals})" if decimals else "")


def declarations(rnd: random.Random, fields: Fields) -> list[str]:
    """Declare the operands with a random value, and a result for each number of decimals."""
    lines = ["IDENTIFICATION DIVISION.", "PROGRAM-ID. T.", "DATA DIVISION.", "WORKING-STORAGE SECTION."]
    for name, (digits, decimals) in fields.items():
        value = str(rnd.randrange(1, 10 ** (digits + decimals))).rjust(decimals + 1, "0")
        sign = rnd.choice(["", "-"])
        value = value[:-decimals] + "." + value[-decimals:] if decimals else value
        lines.append(f"01 {name} {picture(digits, decimals)} COMP-3 VALUE {sign}{value}.")
    return lines + [f"01 R{d} {picture(15 - d, d)} SIGN LEADING SEPARATE." for d in range(5)] + ["PROCEDURE DIVISION."]


def computations(rnd: random.Random, names: list[str], n: int) -> list[Computation]:
    """Draw expressions that use at least one field."""
    found: list[Computation] = []
    while len(found) < n:
        text, decimals = expression(rnd, names, rnd.choice([1, 2, 2, 3])), rnd.randrange(5)
        if any(name in text for name in names):
            found.append((text, decimals))
    return found


def statements(asked: list[Computation]) -> list[str]:
    """Print each result after its number, or E for a SIZE ERROR."""
    lines = []
    for k, (text, d) in enumerate(asked):
        lines += [f"MOVE 0 TO R{d}", f"COMPUTE R{d} = {text}", f"  ON SIZE ERROR DISPLAY '{k} E' NOT ON SIZE ERROR DISPLAY '{k} ' R{d}", "END-COMPUTE"]
    return [*lines, "STOP RUN."]


def without_refused(source: list[str]) -> tuple[Program, set[str]]:
    """Neutralize, in place, the computations that the IBM mode refuses, until the program is accepted."""
    refused = set()
    while True:
        program = parse(tokenize("\n".join(source), True), None, Ibm("COMPAT"))
        if not program.issues:
            return program, refused
        for issue in program.issues:
            line = issue.line - 1
            while not source[line].startswith("COMPUTE"):
                line -= 1
            refused.add(source[line])
            source[line] = "COMPUTE R0 = A0"


def compiler() -> tuple[str, dict[str, str]]:
    """Give the command and the environment of the reference compiler."""
    fixed = os.environ.get("GCFIX")
    if not fixed:
        return "cobc", dict(os.environ)
    command = f"{fixed}/cobc/.libs/cobc"
    if not Path(command).exists():
        sys.exit(f"{command} is missing: GCFIX must be the folder where GnuCOBOL was built.")
    libraries = f"{fixed}/libcob/.libs"
    settings = {"LD_LIBRARY_PATH": libraries, "COB_CONFIG_DIR": f"{fixed}/config", "COB_CFLAGS": f"-I{fixed}", "COB_LDFLAGS": f"-L{libraries}"}
    return command, {**os.environ, **settings}


def run_both(source: list[str], program: Program) -> tuple[list[str], list[str]]:
    """Run the COBOL program and its translation, and return the lines that they print."""
    cobc, env = compiler()
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        (folder / "t.cob").write_text("\n".join(source) + "\n")
        (folder / "t.py").write_text(python_writer.generate(program))
        subprocess.run([cobc, "-x", "-w", "-free", "-farithmetic-osvs", "t.cob"], cwd=folder, check=True, capture_output=True, env=env)
        cobol = subprocess.run([folder / "t"], capture_output=True, text=True, env=env)
        python = subprocess.run([sys.executable, folder / "t.py"], capture_output=True, text=True, env={"PYTHONPATH": str(PYTHON_RUNTIME)})
    if python.returncode:
        print(python.stderr[-300:])
    return cobol.stdout.splitlines(), python.stdout.splitlines()


def main(n: int) -> None:
    """Compare `n` computations and show the first differences."""
    rnd = random.Random(7)
    fields: Fields = {f"A{k}": (rnd.choice([2, 3, 4]), rnd.choice([0, 0, 1, 2, 3])) for k in range(12)}
    source = declarations(rnd, fields)
    asked = computations(rnd, list(fields), n)
    source += statements(asked)
    program, refused = without_refused(source)
    cobol, python = run_both(source, program)
    differences = [(int(x.split()[0]), x, y) for x, y in zip(cobol, python, strict=False) if x.replace(".", "") != y]
    print(f"{n} computations, {len(refused)} refused, {len(differences)} differences, {len(cobol)} and {len(python)} lines")
    for k, x, y in differences[:15]:
        print(asked[k], x, "|", y)
    if differences:
        print(fields)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 400)
