"""Plant one random bug in each translated program, to measure what the proof and the differential test detect.

    CORPUS=FOLDER python3 checks/mutants.py [number of programs]      # writes FOLDER/mutants.json

Run scan.py then difftest.py first: the bugs are planted in the Python programs that difftest.py writes. The proof must refuse
every bug; the differential test misses those that the inputs do not reach.

EXPLORED=1: test with the inputs that explore.py kept, instead of those of difftest.py. Run explore.py first."""

import ast
import collections
import os
import random
import sys
import time
from collections.abc import Callable, Iterator
from typing import NamedTuple

import difftest
import explore
import prove
import scan
from difftest import S
from scan import Row

from cobolean import python_reader
from cobolean.parser import parse

SWAP: dict[type, Callable[[], ast.AST]] = {
    ast.Eq: ast.NotEq,
    ast.NotEq: ast.Eq,
    ast.Lt: ast.LtE,
    ast.LtE: ast.Lt,
    ast.Gt: ast.GtE,
    ast.GtE: ast.Gt,
    ast.Add: ast.Sub,
    ast.Sub: ast.Add,
    ast.Mult: ast.Add,
    ast.And: ast.Or,
    ast.Or: ast.And,
}
EXPLORED = bool(os.environ.get("EXPLORED"))
VERDICTS = ("detected", "missed", "inconclusive")
Bug = tuple[str, Callable[[], object]]  # its nature, and what plants it


class Planted(NamedTuple):
    """A program with its bug; no namespace when the reader of the translation already refused it."""

    identifier: str
    nature: str
    namespace: str | None
    test: str


def _swap_branches(node: ast.If) -> None:
    node.body, node.orelse = node.orelse, node.body


def _expression_bugs(node: ast.AST) -> Iterator[Bug]:
    if isinstance(node, ast.Compare) and type(node.ops[0]) in SWAP:
        yield "comparison", lambda: node.ops.__setitem__(0, SWAP[type(node.ops[0])]())
    elif isinstance(node, ast.BinOp | ast.BoolOp) and type(node.op) in SWAP:
        yield "operator", lambda: setattr(node, "op", SWAP[type(node.op)]())
    elif isinstance(node, ast.Constant) and type(node.value) is int:
        yield "constant", lambda: setattr(node, "value", node.value + 1)
    elif isinstance(node, ast.Constant) and type(node.value) is str and node.value:
        yield "text", lambda: setattr(node, "value", node.value[:-1])
    elif isinstance(node, ast.If) and node.orelse:
        yield "branches swapped", lambda: _swap_branches(node)


def _block_bugs(block: list[ast.stmt]) -> Iterator[Bug]:
    k = random.randrange(len(block))
    yield "instruction dropped", lambda: block.pop(k)
    if k and ast.dump(block[k]) != ast.dump(block[k - 1]):
        yield "order swapped", lambda: block.__setitem__(slice(k - 1, k + 1), [block[k], block[k - 1]])


def mutations(tree: ast.Module) -> Iterator[Bug]:
    """List every bug that can be planted in the paragraphs."""
    for function in (n for n in tree.body if isinstance(n, ast.FunctionDef)):
        for node in ast.walk(function):
            yield from _expression_bugs(node)
            for field in ("body", "orelse"):
                block = getattr(node, field, None)
                if isinstance(block, list) and len(block) > 1:
                    yield from _block_bugs(block)


def _plant(tree: ast.Module) -> str | None:
    """Choose a nature first, so that the rare ones are tried too."""
    natures = collections.defaultdict(list)
    for nature, plant in mutations(tree):
        natures[nature].append(plant)
    if not natures:
        return None
    nature = random.choice(sorted(natures))
    random.choice(natures[nature])()
    return nature


def one(row: Row) -> Planted | None:
    """Plant a bug, write its theorem for Lean, and run the differential test."""
    random.seed(row["id"])
    used: dict[str, Row] = {}
    program = parse(scan.load(row), scan.finder(row, used))
    if program.issues or not program.paras:
        return None
    tree = ast.parse((S / "py" / f"{row['id']}.py").read_text())
    if not (nature := _plant(tree)):
        return None
    text = ast.unparse(ast.fix_missing_locations(tree)) + "\n"
    mutant = S / "py" / f"m_{row['id']}.py"
    mutant.write_text(text)
    ns: str | None = "P" + row["id"]
    try:
        (prove.L / f"{ns}.lean").write_text(prove.HEADER + prove.theorem(program, text, "P" + row["id"]))
    except python_reader.Bad:
        ns = None
    seen = {status for status, _ in (explore.replay(row, mutant) if EXPLORED else difftest.test(row, program, used, py=mutant))}
    mutant.unlink()
    return Planted(row["id"], nature, ns, "detected" if "difference" in seen else "missed" if "ok" in seen else "inconclusive")


def report(planted: list[Planted], accepted: list[str], seconds: float) -> None:
    """Print the results by nature of bug, then the totals."""
    by_nature = collections.Counter((bug.nature, bug.test) for bug in planted)
    for nature in sorted({bug.nature for bug in planted}):
        counts = [by_nature[nature, verdict] for verdict in VERDICTS]
        print(f"{nature:22} {sum(counts):4}  test: " + ", ".join(f"{n} {verdict}" for n, verdict in zip(counts, VERDICTS, strict=True)))
    totals = dict(collections.Counter(bug.test for bug in planted))
    print(f"{len(planted)} bugs planted, wrongly accepted by Lean: {len(accepted)} {accepted[:5]}, differential test: {totals}, {seconds:.0f} s")
    natures = collections.Counter(bug.nature for bug in planted)
    scan.save("mutants.json", {"bugs": len(planted), "accepted_by_lean": accepted, "test": totals, "natures": natures})


def main() -> None:
    """Plant bugs in a random part of the accepted programs."""
    start = time.time()
    rows = scan.selection([], suffix="")
    if not (S / "py" / "cobolrt.py").exists():
        sys.exit(f"{S / 'py'} has no translated programs: run checks/difftest.py first.")
    prove.prepare_lean("Proof.Check")
    prove.L.mkdir(parents=True, exist_ok=True)
    difftest.prepare_work()
    random.Random(7).shuffle(rows)
    with scan.pool(6) as workers:
        planted = [bug for bug in workers.map(one, rows[: int(sys.argv[1]) if len(sys.argv) > 1 else 300], chunksize=2) if bug]
    namespaces = [bug.namespace for bug in planted if bug.namespace]
    proved, _ = prove.check_all([namespaces[i : i + 8] for i in range(0, len(namespaces), 8)], show_errors=False)
    report(planted, sorted(i for i, ok in proved.items() if ok), time.time() - start)


if __name__ == "__main__":
    main()
