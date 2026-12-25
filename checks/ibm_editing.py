"""Edited numbers (PIC Z, *, $, +, -, CR, DB, insertions) of the IBM mode against ironwork.

    IRONWORK=COMMAND python3 checks/ibm_editing.py [number of formats]

ironwork.py says what IRONWORK is and what an agreement is worth."""

import collections
import random
import subprocess
import sys
import tempfile
from pathlib import Path

import ironwork

from cobolean import python_writer
from cobolean.dialect import Ibm
from cobolean.lexer import tokenize
from cobolean.parser import parse
from cobolean.paths import PYTHON_RUNTIME

sys.path.insert(0, str(PYTHON_RUNTIME))
import cobolrt

HEADER = ["IDENTIFICATION DIVISION.", "PROGRAM-ID. TESTE.", "DATA DIVISION.", "WORKING-STORAGE SECTION.", "01 N PIC S9(6)V99."]


def picture(rnd: random.Random) -> str:
    """Draw an edited PICTURE in the form that the standard allows."""
    end = rnd.choice(["", "", "", "+", "-", "CR", "DB"])
    sign = "" if end else rnd.choice(["", "", "+", "-"])
    currency = rnd.choice(["", "", "$"])
    body = rnd.choice(["9", "Z", "Z", "*", "$", "+", "-"])
    if body in "+-" and (end or sign):
        body = "Z"
    if body == "$":
        currency = ""
    if body in "+-":
        sign = ""
    size, floating = rnd.randrange(2, 7), rnd.randrange(1, 7)
    characters = [body if k < floating else "9" for k in range(size)]
    if body in "$+-":
        characters = [body, *characters]
    for _ in range(rnd.choice([0, 0, 1, 1, 2])):
        characters.insert(rnd.randrange(0, len(characters)), rnd.choice(",,,B0/"))
    if not sign + currency:
        characters[0] = characters[0].replace(",", "B")  # a comma after PIC would be a separator
    decimals = rnd.choice(["", "", ".9", ".99", ".99", ".ZZ" if body == "Z" and floating >= size else ".99"])
    return sign + currency + "".join(characters) + decimals + end


def in_model(edited: str, value: int) -> bool:
    """Say whether the runtime answers: it refuses a negative number whose image keeps only zeros."""
    try:
        return bool(cobolrt._edit_ibm(edited, False, value, 2))
    except cobolrt.CobolError:
        return False


def source(edited: str, values: list[int]) -> str:
    """Write a program that prints each value in the edited format; the values are in hundredths."""
    statements = []
    for value in values:
        statements += [f"MOVE {'-' * (value < 0)}{abs(value) // 100}.{abs(value) % 100:02} TO N", "MOVE N TO E DISPLAY E '|'"]
    lines = [*HEADER, f"01 E PIC {edited}.", "PROCEDURE DIVISION."]
    return "".join(f"       {line}\n" for line in lines) + "".join(f"           {line}\n" for line in [*statements, "STOP RUN."])


def compare(edited: str, values: list[int]) -> str:
    """Compare one format, and print its first differences."""
    text = source(edited, values)
    try:
        program = parse(tokenize(text, False), None, Ibm("COMPAT"))
    except Exception:
        return "refused by us"
    if program.issues:
        return "refused by us"
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "t.cbl").write_text(text)
        theirs = ironwork.run(folder)
    if theirs.returncode:
        return "refused by ironwork"
    command = [sys.executable, "-c", python_writer.generate(program)]
    ours = subprocess.run(command, capture_output=True, text=True, env={"PYTHONPATH": str(PYTHON_RUNTIME)})
    if theirs.stdout == ours.stdout:
        return "identical"
    lines = zip(values, theirs.stdout.split("\n"), ours.stdout.split("\n") + [""] * 9, strict=False)
    print(edited, [(value, x, y) for value, x, y in lines if x != y][:2], ours.stderr[-80:])
    return "different"


def main(n: int) -> None:
    """Compare `n` formats, each with six values."""
    ironwork.command()
    rnd = random.Random(11)
    results: collections.Counter[str] = collections.Counter()
    outside = 0
    cases = []
    for _ in range(n):
        edited = picture(rnd)
        cases.append((edited, [0, 7, -7] + [rnd.choice([1, -1]) * rnd.randrange(10 ** rnd.randrange(1, 9)) for _ in range(3)]))
    for edited, values in cases:
        kept = [value for value in values if in_model(edited, value)]
        outside += len(values) - len(kept)
        results[compare(edited, kept)] += 1
    counts = ", ".join(f"{results[state]} {state}" for state in ("identical", "different", "refused by us", "refused by ironwork"))
    print(f"{n} formats: {counts}; {outside} values outside the model (negative number edited as zeros)")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 300)
