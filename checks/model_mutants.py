"""Plants an error in a number primitive of the Lean model, and asks which proof refuses it.

uv run python checks/model_mutants.py [--jobs 3] [--only TEXT]

The two sides of the equivalence theorem share these primitives, so that theorem cannot see such an error. The proofs of
lean/Spec/ compare the primitives with a definition written apart, and must refuse every one of them."""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import NamedTuple

from cobolean import paths


class Mutant(NamedTuple):
    what: str
    file: str
    old: str
    new: str


NUMBERS, RUNTIME, TEXT = "Cobol/Numbers.lean", "Cobol/Runtime.lean", "Cobol/Text.lean"
MUTANTS = [
    Mutant("ROUNDED: a half goes down", NUMBERS, "near v.natAbs (10 ^ (s - t))", "near (v.natAbs - 1) (10 ^ (s - t))"),
    Mutant("ROUNDED: a negative number loses its sign", NUMBERS, "(if v < 0 then -q else q, t)", "(q, t)"),
    Mutant("ROUNDED: one decimal too few", NUMBERS, "near v.natAbs (10 ^ (s - t))", "near v.natAbs (10 ^ (s - t + 1))"),
    Mutant("division: 37 decimals", NUMBERS, "def quotientDecimals : Nat := 38", "def quotientDecimals : Nat := 37"),
    Mutant("division: cut downward, not toward zero", NUMBERS, "(scale + t - s)).tdiv m)", "(scale + t - s)).fdiv m)"),
    Mutant("division: the decimals of the divisor forgotten", NUMBERS, "10 ^ (scale + t - s)).tdiv m", "10 ^ (scale - s)).tdiv m"),
    Mutant("IBM: a division by zero gives zero", RUNTIME, "if w = 0 then .error .size else", "if w = 0 then .ok (.num 0 d) else"),
    Mutant("REMAINDER with the whole quotient", NUMBERS, "if u > scale then (q.tdiv (10 ^ (u - scale)), scale) else (q, u)", "(q, u)"),
    Mutant("power: one factor too many", NUMBERS, ".ok (.num (n ^ e) (s * e))", ".ok (.num (n ^ (e + 1)) (s * (e + 1)))"),
    Mutant("fewer decimals: cut downward, not toward zero", RUNTIME, "else v.tdiv (10 ^ (s - t))", "else v.fdiv (10 ^ (s - t))"),
    Mutant("addition: decimals not aligned", RUNTIME, "v * 10 ^ (max s t - s) + w * 10 ^ (max s t - t)", "v * 10 ^ (max s t - s) + w"),
    Mutant("multiplication: decimals of one side only", RUNTIME, ".ok (.num (v * w) (s + t))", ".ok (.num (v * w) (max s t))"),
    Mutant("comparison: decimals not aligned", RUNTIME, "(op.holds (v * 10 ^ (max s t - s)) (w * 10 ^ (max s t - t)))", "(op.holds v w)"),
    Mutant("ON SIZE ERROR: the largest power of ten accepted", RUNTIME, "| _ => decide (n.natAbs < 10 ^ d)", "| _ => decide (n.natAbs ≤ 10 ^ d)"),
    Mutant("ON SIZE ERROR of COMP-5: the sign bit forgotten", RUNTIME, "size * 8 - (if signed then 1 else 0)", "size * 8"),
    Mutant("ON SIZE ERROR never raised", RUNTIME, "∧ !fits d sg u size w then .error .size", "∧ !fits d sg u size w ∧ d = 0 then .error .size"),
    Mutant("store: the high-order digits kept, not the low-order ones", RUNTIME, "let m := n.natAbs % 10 ^ d\n", "let m := n.natAbs / 10 ^ d\n"),
    Mutant(
        "COMP-3: C for a negative number",
        RUNTIME,
        "packNibbles (ds ++ [if neg then 13 else if signed then 12 else 15])\n  | .sepT",
        "packNibbles (ds ++ [if signed then 12 else 15])\n  | .sepT",
    ),
    Mutant(
        "COMP-3 on IBM: sign F for a field with S",
        RUNTIME,
        "ofEbcdic (packNibbles (ds ++ [if neg then 13 else if signed then 12 else 15]))",
        "ofEbcdic (packNibbles (ds ++ [if neg then 13 else 15]))",
    ),
    Mutant("COMP-3: the half bytes swapped", RUNTIME, "(a * 16 + b) :: packNibbles r", "(b * 16 + a) :: packNibbles r"),
    Mutant("COMP-3: a negative number read as positive", RUNTIME, ".ok (if sg == 13 && signed then -(n : Int) else n)", ".ok (n : Int)"),
    Mutant(
        "COMP: the smallest byte first",
        RUNTIME,
        "| .comp => (leBytes size ((if neg then -(m : Int) else m) % (256 ^ size : Nat)).toNat).reverse",
        "| .comp => leBytes size ((if neg then -(m : Int) else m) % (256 ^ size : Nat)).toNat",
    ),
    Mutant(
        "DISPLAY on IBM: the zones of + and - swapped",
        RUNTIME,
        "if neg then (if c = 48 then 125 else c + 25) else if c = 48 then 123 else c + 16",
        "if !neg then (if c = 48 then 125 else c + 25) else if c = 48 then 123 else c + 16",
    ),
    Mutant("SIGN SEPARATE: + for a negative number", RUNTIME, "| .sepT => digitsOf m d ++ [if neg then 45 else 43]", "| .sepT => digitsOf m d ++ [43]"),
    Mutant(
        "a store that writes one byte too far",
        RUNTIME,
        "(ByteArray.mk b.toArray).copySlice 0 st.mem off b.length",
        "(ByteArray.mk (b ++ [0]).toArray).copySlice 0 st.mem off (b.length + 1)",
    ),
    Mutant("NEAREST-EVEN: the odd one chosen", RUNTIME, "2 * r == unit && q % 2 == 1", "2 * r == unit && q % 2 == 0"),
    Mutant("AWAY-FROM-ZERO: nothing added", RUNTIME, 'if mode = bytes "away" then go (r > 0)', 'if mode = bytes "away" then go false'),
    Mutant("TOWARD-GREATER: up for negative numbers too", RUNTIME, "go (r > 0 && v > 0)", "go (r > 0)"),
    Mutant("IBM: a quotient with the decimals of the dividend counted twice", RUNTIME, ".tdiv (w * 10 ^ s)) d)", ".tdiv (w * 10 ^ (2 * s))) d)"),
    Mutant("IBM: an intermediate result too large is accepted", RUNTIME, "if 10 ^ (i + d) ≤ w.natAbs then bad", "if 10 ^ (i + d) < w.natAbs then bad"),
    Mutant(
        "edited field ROUNDED: a half goes down",
        TEXT,
        "((2 * n.natAbs * 10 ^ decimals + 10 ^ s) / (2 * 10 ^ s)",
        "((2 * n.natAbs * 10 ^ decimals + 10 ^ s - 1) / (2 * 10 ^ s)",
    ),
]


def refused(folder: Path, library: str) -> str | None:
    """The first error of a build, or None when it succeeds."""
    result = subprocess.run(["lake", "build", library], cwd=folder, capture_output=True, text=True)
    if not result.returncode:
        return None
    found = re.search(r"^error: (\S+\.lean:\d+)", result.stdout + result.stderr, re.MULTILINE)
    return found[1] if found else "error"


def tried(mutant: Mutant) -> tuple[Mutant, str | None, str | None, str | None]:
    """The error in the model itself (there must be none), in Spec, and in the equivalence proof."""
    with tempfile.TemporaryDirectory(prefix="cobolean-model-") as place:
        folder = Path(place, "lean")
        shutil.copytree(paths.LEAN, folder)
        file = folder / mutant.file
        text = file.read_text("utf-8")
        if text.count(mutant.old) != 1:
            sys.exit(f"{mutant.what}: the text to change is found {text.count(mutant.old)} times in {mutant.file}")
        file.write_text(text.replace(mutant.old, mutant.new), "utf-8")
        return mutant, refused(folder, "Cobol"), refused(folder, "Spec"), refused(folder, "Proof")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--only", default="", help="the errors whose name has this text")
    options = parser.parse_args()
    subprocess.run(["lake", "build", "Cobol", "Spec", "Proof"], cwd=paths.LEAN, check=True, stdout=subprocess.DEVNULL)
    missed = unseen = 0
    mutants = [m for m in MUTANTS if options.only in m.what]
    with ThreadPoolExecutor(options.jobs) as pool:
        for mutant, model, spec, proof in pool.map(tried, mutants):
            verdict = f"does not compile ({model})" if model else f"refused at {spec}" if spec else "MISSED"
            missed += bool(model) or not spec
            unseen += not proof
            print(f"{verdict:42} {'accepted' if not proof else 'refused'} by the equivalence proof   {mutant.what}", flush=True)
    print(f"{len(mutants)} errors planted, {len(mutants) - missed} refused by lean/Spec, {unseen} accepted by the equivalence proof")
    return bool(missed)


if __name__ == "__main__":
    sys.exit(main())
