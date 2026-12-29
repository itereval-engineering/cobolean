"""The number libraries of Python, Java and Rust against the Lean model, which lean/Spec proves right.

uv run python checks/numbers_vs_model.py [--random N] [--seed S] [--jobs J] [--small]

First every case of small domains: each USAGE of one or two digits with every number around its capacity, each content of
one or two bytes, small divisions, every rounding near a half. Then N random cases of any size, in both dialects.
--small: a tenth of the small domains. Needs Lean, Java 21 and cargo. Python answers twice: with the fast functions of the
fields, and with the general ones."""

import argparse
import itertools
import os
import subprocess
import sys
import tempfile
from collections import Counter
from collections.abc import Callable, Iterator
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numbers_cases
from java_library import compiled
from numbers_cases import rt
from numbers_vs_python import python, text, tried, val

from cobolean import paths
from cobolean.targets import JAVA_ENVIRONMENT

GNU = ["disp", "lead", "sepT", "sepL", "comp3", "comp", "comp5", "compx"]
IBM = ["zdisp", "zlead", "zcomp3", "zcomp", "zcomp5"]
MODES = ["value", "rounded", "checked", "checked_rounded"]
CHUNK = 4000  # numbers in one line
RUST = paths.RUST_RUNTIME
EXE = ".exe" if os.name == "nt" else ""


def written(usages: list[str]) -> Iterator[str]:
    """Every number stored in small fields, up to twice their capacity, with up to two more decimals."""
    for u, g, d in itertools.product(usages, "01", (1, 2)):
        if g == "0" and u in ("lead", "sepT", "sepL", "zlead"):
            continue
        for s, more, mode in itertools.product(range(d + 1), (0, 1, 2), MODES):
            top = 10 ** (d + more) * 2 + 60
            for lo in range(-top, top, CHUNK):
                yield f"W {mode} {d} {s} {g} {u} {s + more} {lo} {min(lo + CHUNK - 1, top)}"
        for s, mode in itertools.product(range(d + 1), MODES):
            if s:
                yield f"W {mode} {d} {s} {g} {u} {s - 1} -99 99"
    for u, g, d, mode in itertools.product([u for u in usages if "comp" in u], "01", (3, 4, 5), MODES):
        for near in (0, 999, 9999, 2**15, 2**16, 99999):  # the capacities of two and three bytes
            for sign in (1, -1):
                yield f"W {mode} {d} 0 {g} {u} 0 {sign * near - 130} {sign * near + 130}"


def read(usages: list[str]) -> Iterator[str]:
    """Every content of the fields of one or two bytes."""
    for u, g, d in itertools.product(usages, "01", range(1, 5)):
        if g == "0" and u in ("lead", "sepT", "sepL", "zlead"):
            continue
        size = rt.Num(d, 0, g == "1", u).size
        if size <= 2:
            for lo in range(0, 256**size, CHUNK):
                yield f"B {d} {d // 2} {g} {u} {lo} {min(lo + CHUNK, 256**size) - 1}"


def long_fields(usages: list[str]) -> Iterator[str]:
    """Every length of field, up to 38 digits, full and nearly empty: written, then read."""
    for u, g, d in itertools.product(usages, "01", range(1, 39)):
        if "comp" in u and u[-1] in "p5x" and d > 18:
            continue
        if g == "0" and u in ("lead", "sepT", "sepL", "zlead"):
            continue
        k = rt.Num(d, d // 3, g == "1", u)
        for v in {10**d - 1, 10 ** (d - 1), 5 * 10 ** (d - 1) + 1, 2**63 % 10**d, 2**64 % 10**d, 1}:
            for n in (v, -v):
                yield f"S checked {d} {d // 3} {g} {u} {n}e{d // 3}"
                yield f"L 0 {d} {d // 3} {g} {u} {bytes(rt._put_num(k, n)).hex()}"


def calculated() -> Iterator[str]:
    """Small divisions and remainders, and every way to round near a half."""
    yield "tree / * * / 4e5 1000e2 125e5 -3e5 / / / -1000e2 74913101288217106967e0 / 631976225293821e2 -125e5 / / 4e5 16e2 125e5"  # 40 decimals
    for a, b, s, t in itertools.product(range(-23, 24), range(-12, 13), range(3), range(3)):
        x, y = f"{a}e{s}", f"{b}e{t}"
        yield f"div {x} {y}"
        yield f"quotient {x} {y} {(a + b) % 5}e0"
        yield f"argument_quotient {x} {y} {(a - b) % 4}e0"
        yield f"remainder {x} {y} {(a + b) % 4}e0"
        yield f"cmp {x} {y}"
    for v, s, d in itertools.product(range(-260, 261), range(4), range(3)):
        for mode in numbers_cases.MODES:
            yield f"round_to {d} {mode} {v}e{s}"
        yield f"as_picture {d + 1} {d} {v}e{s}"
        yield f"as_picture_rounded {d + 1} {d} {v}e{s}"
        yield f"cut {v}e{s} 1e0 {d}e0"
        yield f"whole_within {v}e{s} {d}e0 {v % 2}e0"


def ibm_function() -> str:
    """The functions that only a program of IBM calls."""
    rnd, number = numbers_cases.rnd, numbers_cases.number
    f = rnd.choice(["quotient", "cut", "whole_within"])
    if f == "quotient":
        return f"quotient {number()} {number()} {rnd.randrange(30)}e0"
    if f == "cut":
        return f"cut {number()} {rnd.randrange(31)}e0 {rnd.randrange(20)}e0"
    return f"whole_within {number(20, rnd.choice([1, 1, 6]))} {rnd.randrange(1, 19)}e0 {rnd.randrange(2)}e0"


def drawn(n: int, seed: int, ibm: bool) -> list[str]:
    """Random cases of any size. DECIMAL-POINT IS COMMA holds for a whole group, as for a program."""
    numbers_cases.rnd.seed(f"{seed} {ibm}")
    n_c = numbers_cases
    n_c.USAGES = [*IBM, "zdisp", "zcomp3", "zcomp"] if ibm else [*GNU, "disp", "comp3", "comp", "index"]
    makers = (
        [n_c.store] * 8
        + [n_c.load] * 6
        + ([ibm_function] * 4 if ibm else [n_c.function] * 6 + [n_c.nested] * 5 + [n_c.kept] * 4 + [n_c.with_raw] * 6 + [n_c.real] * 2)
    )
    comma = f"L {int(seed % 3 == 0)} "
    return [comma + c[4:] if c.startswith("L ") else c for c in (n_c.rnd.choice(makers)() for _ in range(n))]


def both(fast: Callable[[], str], general: Callable[[], str]) -> str:
    """The answer of the library, whose fast and general functions must agree."""
    a, b = tried(fast), tried(general)
    return a if a == b else f"fast {a}, general {b}"


def ranged(f: list[str]) -> str:
    """The lines W and B, which hold many cases each."""
    writes = f[0] == "W"
    d, s, g, u = f[2:6] if writes else f[1:5]
    ws = rt.W.ws = rt.Storage([rt.Item("x", rt.Num(int(d), int(s), g == "1", u))], ibm=u[0] == "z")
    info, size, out = ws._items["x"], len(ws._mem), []
    view = ws if f[1] == "value" or not writes else getattr(ws, f[1])

    def fast(v) -> str:
        view.x = v
        return ws._mem.hex()

    def general(v) -> str:
        ws._put(info.kind, 0, v, f[1])
        return ws._mem.hex()

    for i in range(int(f[-2]), int(f[-1]) + 1):
        if writes:
            v = val(f"{i}e{f[6]}")
            out.append(both(lambda v=v: fast(v), lambda v=v: general(v)))
        else:
            ws._mem[:] = i.to_bytes(size, "big")
            numeric = "+" if rt.is_numeric_field(ws.ref.x) else "-"
            out.append(both(lambda: text(ws.x), lambda: text(ws._load(info, 0, "value"))) + numeric)
    return " ".join(out)


def of_python(line: str) -> str:
    f = line.split(" ")
    return ranged(f) if f[0] in "WB" else tried(lambda: python(line))


def compared(work: tuple[list[str], bool, str]) -> tuple[Counter[str], list[str]]:
    """One group of cases, by the four programs. The number of cases of each kind, and the differences."""
    cases, ibm, classes = work
    comma = any(c.startswith("L 1") for c in cases)
    with tempfile.TemporaryDirectory() as folder:
        given = Path(folder, "in")
        given.write_text("\n".join(cases) + "\n", "latin-1", newline="\n")
        commands = {
            "Lean": [str(paths.LEAN / f".lake/build/bin/numbersrun{EXE}"), str(given), f"{folder}/Lean"],
            "Java": ["java", "-Xshare:auto", "-XX:TieredStopAtLevel=1", "-cp", classes, "cobol.NumbersRun", str(given), f"{folder}/Java"],
            "Rust": [str(RUST / f"target/release/examples/model{EXE}"), str(given), f"{folder}/Rust", *(["ibm"] if ibm else []), *(["comma"] if comma else [])],
        }
        answers = {}
        for who, command in commands.items():
            result = subprocess.run(command, capture_output=True, text=True, env=JAVA_ENVIRONMENT)
            if result.returncode or not Path(folder, who).exists():
                return Counter(), [f"{who} stopped: {result.stderr[-500:]}"]
            answers[who] = Path(folder, who).read_text("latin-1").split("\n")[:-1]
    answers["Python"] = [of_python(c) for c in cases]
    count: Counter[str] = Counter()
    found = []
    for case, wanted, *others in zip(cases, answers.pop("Lean"), *answers.values(), strict=True):
        many = case[:2] in ("W ", "B ")
        parts = wanted.split(" ") if many else [wanted]
        count[case.split(" ")[0]] += len(parts)
        count["stopped"] += sum("model" in p for p in parts)
        count["size"] += parts.count("size")
        for who, answer in zip(answers, others, strict=True):
            if answer != wanted:
                own = answer.split(" ") if many else [answer]
                k = next((k for k, (x, y) in enumerate(zip(parts, own, strict=False)) if x != y), 0)
                found.append(
                    f"{who}: {case}{f' at {int(case.split()[-2]) + k}' if many else ''}\n    model {parts[k]}\n    {who:6}{own[k] if k < len(own) else answer[:80]}"
                )
    return count, found


def groups(options: argparse.Namespace) -> Iterator[tuple[list[str], bool]]:
    """The cases, a few seconds of work in each group. A group has one dialect."""
    for ibm in (False, True):
        usages = IBM if ibm else GNU
        small = [*written(usages), *read(usages)][:: 10 if options.small else 1]
        small += long_fields(usages)
        # neighbours have the same format: spread them
        n = max(1, len(small) // 60)
        yield from ((small[k::n], ibm) for k in range(n))
        one = max(1, min(20000, options.random // 2))
        yield from ((drawn(one, options.seed * 100000 + k, ibm), ibm) for k in range(options.random // 2 // one))
    plain = [*calculated()][:: 10 if options.small else 1]
    yield from ((plain[k : k + 20000], False) for k in range(0, len(plain), 20000))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--random", type=int, default=100000)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--small", action="store_true")
    parser.add_argument("--shown", type=int, default=20)
    options = parser.parse_args()
    subprocess.run(["lake", "build", "numbersrun"], cwd=paths.LEAN, check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["cargo", "build", "--release", "--quiet", "--example", "model"], cwd=RUST, check=True)
    classes = str(compiled(Path(__file__).with_name("NumbersRun.java")))
    count: Counter[str] = Counter()
    found: list[str] = []
    with ProcessPoolExecutor(options.jobs) as pool:
        for some, differences in pool.map(compared, [(*g, classes) for g in groups(options)]):
            count += some
            found += differences
    for d in found[: options.shown]:
        print(d)
    stopped, size = count.pop("stopped", 0), count.pop("size", 0)
    print(f"{count.total()} cases, {stopped} outside the model, {size} ON SIZE ERROR; {len(found)} lines where a library differs from the model")
    print(" ", ", ".join(f"{k} {n}" for k, n in sorted(count.items())))
    return bool(found)


if __name__ == "__main__":
    sys.exit(main())
