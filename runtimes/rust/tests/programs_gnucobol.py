"""Compares the Rust library with GnuCOBOL 3.1.2 on random programs: texts, STRING, UNSTRING, INSPECT, files, SORT.

    cargo build --release --example script
    python3 tests/programs_gnucobol.py [programs] [seed]        (cobc must be installed; VERBOSE=1 shows more)

Each program is written twice: in COBOL, and as a script of library calls (examples/script.rs). What each statement leaves
in the fields must be the same, and so must the files at the end. When the library stops (77), only what precedes is compared.
"""

import collections
import os
import random
import subprocess
import sys
import tempfile
from multiprocessing import Pool
from pathlib import Path

from programs_files import files, sorts
from programs_strings import strings

BIN = os.environ.get("SCRIPT_BIN", str(Path(__file__).resolve().parent.parent / "target/release/examples/script"))


KINDS = {"strings": strings, "files": files, "sorts": sorts}


def agrees(how, y, v):
    """Is the answer `v` of the library what GnuCOBOL displays, `y`?"""
    if how == "flag":
        return v == "b " + y.decode()
    if how == "zero":  # the library only says whether it is zero
        return (y.strip(b"+-0.") == b"") == v.startswith("n 0e")
    if how == "number":
        c, s = v[2:].split(" ")[0].split("e-")
        m = int(c) * 10**6 // 10 ** int(s) if int(c) >= 0 else -(-int(c) * 10**6 // 10 ** int(s))
        return y == (b"-" if m < 0 else b"+") + b"%09d.%06d" % divmod(abs(m) % 10**15, 10**6)
    if how in "<=>":
        c = int(v[2:].split(" ")[0].split("e-")[0])
        return y == (b"1" if {"<": c < 0, "=": c == 0, ">": c > 0}[how] else b"0")
    return bytes.fromhex(v[2:]) == y


def one(job):
    kind, seed = job
    p = KINDS[kind](random.Random(f"{kind}/{seed}"))
    stats = collections.Counter()
    with tempfile.TemporaryDirectory(dir="/dev/shm" if os.path.isdir("/dev/shm") else None) as w:
        w = Path(w)
        (w / "t.cbl").write_text(p.cobol(), "latin-1")
        (w / "script").write_text(p.script())
        c = subprocess.run(["cobc", "-x", "-w", "-free", "-o", "t", "t.cbl"], capture_output=True, text=True, cwd=w)
        if c.returncode:
            return kind, seed, "cobc: " + c.stderr[:600], stats
        got = []
        for who, command in (("cobol", [str(w / "t")]), ("rust", [BIN])):
            d = w / who
            d.mkdir()
            for k, v in p.initial.items():
                (d / k).write_bytes(v)
            o = subprocess.run(command, cwd=d, capture_output=True, env={**os.environ, "SCRIPT": str(w / "script"), "RESULT": str(w / "result")})
            got.append((o, {k: (d / k).read_bytes() if (d / k).exists() else None for k in p.kept}))
        (cob, there), (rust, here) = got
        want = cob.stdout.split(b"~")
        lines = (w / "result").read_text().splitlines()
    for j, (i, how, what) in enumerate(p.compared):
        if i >= len(lines) or lines[i] in ("MODEL", "FATAL"):
            stats["(stops)"] += 1
            if i < len(lines) and how not in ("flag", "text"):
                continue  # a function: the script goes on
            return kind, seed, "", stats
        if j >= len(want) - 1:
            return kind, seed, f"GnuCOBOL ended before: {what} {cob.stderr[-200:]}", stats
        stats[what.removeprefix("MOVE '1' TO FLAG ").removeprefix("MOVE '0' TO FLAG ").split(" ")[0]] += 1
        y, v = want[j], lines[i]
        if not agrees(how, y, v):
            before = int(os.environ.get("VERBOSE", "0"))  # what comes before, with the answers
            for k in range(max(0, j - before), j):
                print(f"  {p.compared[k][2]} {want[k]}", flush=True)
            return kind, seed, f"{what}\n    GnuCOBOL {y}\n    Rust     {v if not v.startswith('t ') else bytes.fromhex(v[2:])}", stats
    if rust.returncode == 0 and here != there:
        return kind, seed, f"files\n    GnuCOBOL {there}\n    Rust     {here}", stats
    return kind, seed, "", stats


def main():
    count, seed = int(sys.argv[1]) if len(sys.argv) > 1 else 300, int(sys.argv[2]) if len(sys.argv) > 2 else 1
    if len(sys.argv) > 3:  # one program
        p = KINDS[sys.argv[3]](random.Random(f"{sys.argv[3]}/{seed}"))
        print(p.cobol() + "\n" + p.script())
        return 0
    bad, stats, shown = collections.Counter(), collections.Counter(), 0
    with Pool() as pool:
        for kind, s, detail, st in pool.imap_unordered(one, [(k, seed + i) for i in range(count) for k in KINDS], chunksize=4):
            stats.update(st)
            if detail:
                bad[kind] += 1
                shown += 1
                if shown <= 12:
                    print(f"DIFFERENT {kind} {s}: {detail}")
    print(f"{count} programs of each kind, different: {dict(bad) or 0}")
    print("  " + ", ".join(f"{k} {v}" for k, v in stats.most_common()))
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
