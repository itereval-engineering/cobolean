#!/usr/bin/env python3
"""Compare the real programs run by IBM (results of jobs KIT8 and KIT9) with their translation. Python 3.8 or later.

    python3 compare_programs.py RKIT8 [RKIT9]        # writes report-programs.json; exit code 0 if everything is identical

In the expected lines, a ? accepts any byte: the time of the run, or an area the program never filled."""

import difflib
import json
import sys
from pathlib import Path

from compare import read_lines

HERE = Path(__file__).resolve().parent


def steps(lines):
    """[(title, lines)]; the same title can come back."""
    out = []
    for x in lines:
        if x.startswith("*STEP "):
            out.append((x[7:].strip(), []))
        elif out:
            out[-1][1].append(x.rstrip())
    return out


def cut(lines, width):
    return [x[k : k + width].rstrip() for x in lines for k in range(0, len(x), width)]


def same(a, b):
    return a == b or "?" in a and len(b) <= len(a) and all(p in ("?", q) for p, q in zip(a, b.ljust(len(a))))


def compare(expected, actual, width):
    """(identical, [(number, expected, actual)]). Empty lines do not count: a file can miss the ones shown on a screen."""
    A, B = [x for x in cut(expected, width) if x], [x for x in actual if x]
    if len(A) == len(B):
        d = [(k + 1, a, b) for k, (a, b) in enumerate(zip(A, B)) if not same(a, b)]
        return len(A) - len(d), d
    # extra or missing lines: the ? areas take the value read when a single line fits
    A = [next((b for b in B if same(a, b)), a) if "?" in a else a for a in A]
    d = []
    for op, i, j, k, l in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if op != "equal":
            d += [(i + n + 1, A[i + n] if i + n < j else None, B[k + n] if k + n < l else None) for n in range(max(j - i, l - k))]
    return len(A) - sum(a is not None for _, a, _ in d), d


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    seen, R, wrong, total = {}, [e for f in sys.argv[1:] for e in steps(read_lines(f))], 0, 0
    A = []
    for f in ("KIT8", "KIT9"):  # only the jobs we have a result for
        E = steps((HERE / "expected" / f"{f}.txt").read_text(encoding="utf-8").split("\n"))
        if {t for t, _ in E} & {t for t, _ in R}:
            A += E
    if not A:
        sys.exit("No step recognised in these files.")
    actual_steps, details = {}, []
    for t, l in R:
        k = seen[t] = seen.get(t, 0) + 1
        actual_steps[t, k] = l
    # width at which DISPLAY cuts long lines: the one of the KITOUT file, otherwise the most likely
    width = max((133, 132, 121, 120, 10**6), key=lambda w: sum(len(l) == w for _, x in R for l in x) if w < 10**6 else 0.5)
    seen, recorded = {}, 0
    for t, l in A:
        k = seen[t] = seen.get(t, 0) + 1
        name = t + (f" ({k})" if k > 1 else "")
        if (t, k) not in actual_steps:
            print(f"  MISSING    {name}")
            details.append({"step": name, "state": "missing"})
            wrong += 1
            continue
        if l and l[0].startswith("*NO EXPECTED VALUE"):  # the translator refuses this program: the answer of IBM is only recorded
            print(f"  recorded   {name}")
            recorded += 1
            details.append({"step": name, "state": "recorded", "reason": l[0][len("*NO EXPECTED VALUE ") :], "actual": actual_steps[t, k]})
            continue
        n, d = compare(l, actual_steps[t, k], width)
        total += n
        wrong += bool(d)
        print(f"  {'DIFFERENT' if d else 'identical':<10} {name}: {n} identical lines" + (f", {len(d)} different" if d else ""))
        for line, a, b in d[:3]:
            print(f"      line {line}\n        expected {a!r}\n        read     {b!r}")
        details.append(
            {"step": name, "state": "different" if d else "identical", "identical": n, "differences": [{"line": x, "expected": a, "actual": b} for x, a, b in d]}
        )
    Path("report-programs.json").write_text(json.dumps({"steps": details}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(
        f"{len(A) - recorded - wrong} of {len(A) - recorded} steps identical, {total} lines" + (f"; {recorded} without an expected value." if recorded else ".")
    )
    sys.exit(bool(wrong))


if __name__ == "__main__":
    main()
