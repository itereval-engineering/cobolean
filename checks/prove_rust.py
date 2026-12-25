"""Prove the translation to Rust of many programs: each is written, read back, and compared in Lean with the translation of the model.

    uv run python checks/prove_rust.py LIST.txt OUTPUT      # LIST: one COBOL source per line
    IBM=EXTEND uv run python checks/prove_rust.py ...       # the same check in IBM mode

Writes OUTPUT/report.json: for each source, "proved", "refused" (outside the supported COBOL) or what went wrong."""

import collections
import hashlib
import json
import sys
import time
from functools import partial
from multiprocessing import Pool
from pathlib import Path

import rust_batch as batch

from cobolean import proving, rust_writer, targets

GROUP_SIZE = 250_000


def write(output: Path, source: str) -> tuple[str, str, str]:
    """Write one program and its theorem. Returns the source, its name, and why there is nothing to prove."""
    name = "P" + hashlib.sha256(source.encode()).hexdigest()[:12]
    program = batch.load(Path(source))
    if program is None:
        return source, name, batch.REFUSED
    file = output / f"{name}.rs"
    try:
        file.write_text(rust_writer.generate(program, Path(source).name), encoding="utf-8")
        targets.format_rust(file)
        text = proving.statement(program, targets.read_rust(file), "RustProof", "rust")
    except Exception as error:  # any crash is a result of this check, and must not hide the others
        return source, name, f"{type(error).__name__}: {error}"[:300]
    body = text.split("set_option maxHeartbeats 0\n\n", 1)[1]
    (output / f"{name}.part").write_text(f"namespace {name}\n{body}end {name}\n", encoding="utf-8")
    return source, name, ""


def prove(output: Path, group: list[batch.Statement]) -> dict[str, str]:
    """The verdict of Lean on each program of a group."""
    answer = batch.ask_lean(output / f"{group[0].name}.lean", group)
    good = batch.accepted(answer)
    for line in [x for x in answer.splitlines() if "error" in x][:3]:
        print(line[:300])
    return {s.name: batch.PROVED if s.name in good else "REFUSED BY LEAN" for s in group}


def main() -> int:
    start = time.time()
    sources, output = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines(), Path(sys.argv[2]).resolve()
    output.mkdir(parents=True, exist_ok=True)
    batch.lean_environment()
    with Pool(4) as pool:
        written = pool.map(partial(write, output), sources, chunksize=4)
        parts = [batch.Statement(name, (output / f"{name}.part").read_text(encoding="utf-8")) for _, name, problem in written if not problem]
        lots = batch.groups(sorted(parts, key=lambda s: -len(s.text)), GROUP_SIZE)
        print(f"written in {time.time() - start:.0f} s, {len(lots)} groups", flush=True)
        state = {name: problem for _, name, problem in written}
        for verdicts in pool.imap_unordered(partial(prove, output), lots):
            state.update(verdicts)
    report = {source: [name, state[name]] for source, name, _ in written}
    (output / "report.json").write_text(json.dumps(report, indent=0, ensure_ascii=False), encoding="utf-8")
    print(f"{time.time() - start:.0f} s")
    for verdict, count in collections.Counter(state.values()).most_common(25):
        print(f"{count:5} {verdict}")
    return 0 if set(state.values()) <= {batch.PROVED, batch.REFUSED} else 1


if __name__ == "__main__":
    sys.exit(main())
