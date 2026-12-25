"""Compares the Rust library with cobolrt.py, call by call, on random programs of library calls.

    cargo build --release --example script
    python3 tests/fuzz.py [numbers|edited|texts|strings|files|sorts|all] [scripts] [seed]

Each script has its own fields and files. Both sides run it as a whole program (`run`), and must give the same result for
each call, the same storage, screen, files and exit code. Rust may stop (77) where Python fails without a model error;
any other difference is reported.

Environment: COBOLRT, another folder of cobolrt.py; SCRIPT_BIN, another build of examples/script.rs; STATS=1, calls by name.
"""

import collections
import os
import random
import shutil
import subprocess
import sys
import tempfile
from multiprocessing import Pool
from pathlib import Path

from fuzz_files import gen_files, gen_sorts
from fuzz_python import PURE, python
from fuzz_reference import BIN, patch
from fuzz_shapes import write
from fuzz_strings import gen_strings
from fuzz_values import gen_edited, gen_numbers, gen_texts

GENS = {"numbers": gen_numbers, "edited": gen_edited, "texts": gen_texts, "strings": gen_strings, "files": gen_files, "sorts": gen_sorts}


INPUT = b"12\n  HELLO WORLD\n\n-3.5\nABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789\n0001\n1,5\nx\n7"


def files_in(d):
    return {p.name: p.read_bytes() for p in sorted(d.iterdir()) if p.is_file()}


def one(job):
    name, seed = job
    r = random.Random(f"{name}/{seed}")
    sh, calls = GENS[name](r)
    initial = getattr(sh, "initial", {})
    text = [" ".join(w) for w in sh.lines] + ["comma"] * sh.comma + ["ibm"] * sh.ibm + [" ".join(["do", op, *map(write, a)]) for op, *a in calls]
    base = Path(tempfile.mkdtemp(prefix="fuzz", dir=os.environ.get("TMP_FAST", "/dev/shm" if os.path.isdir("/dev/shm") else None)))
    try:
        (base / "script").write_text("\n".join(text) + "\n")
        got = []
        for who in ("py", "rs"):
            d = base / who / "work"  # the scripts also open files of the folder above
            d.mkdir(parents=True)
            for k, v in initial.items():
                (d / k).write_bytes(v)
            res = base / (who + ".result")
            with open(base / "in", "wb") as h:
                h.write(INPUT)
            with open(base / "in", "rb") as i, open(base / (who + ".out"), "wb") as o, open(base / (who + ".err"), "wb") as e:
                if who == "rs":
                    code = subprocess.run(
                        [BIN], cwd=d, stdin=i, stdout=o, stderr=e, env={**os.environ, "SCRIPT": str(base / "script"), "RESULT": str(res)}
                    ).returncode
                else:
                    pid = os.fork()
                    if not pid:
                        try:
                            os.dup2(i.fileno(), 0), os.dup2(o.fileno(), 1), os.dup2(e.fileno(), 2)
                            sys.stdin, sys.stdout, sys.stderr = open(0, closefd=False), open(1, "w", closefd=False), open(2, "w", closefd=False)
                            os.chdir(d)
                            sys.argv = ["x"]
                            python(sh, calls, res)
                        except SystemExit as x:
                            sys.stdout.flush(), sys.stderr.flush()
                            os._exit(x.code or 0)
                        except BaseException:
                            import traceback

                            traceback.print_exc()
                            sys.stderr.flush()
                            os._exit(99)
                    code = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
            err = (base / (who + ".err")).read_bytes()
            got.append(
                (
                    res.read_text().splitlines() if res.exists() else [],
                    code,
                    (base / (who + ".out")).read_bytes(),
                    files_in(d) | {"../" + k: v for k, v in files_in(d.parent).items()},
                    err,
                )
            )
        return name, seed, *judge(calls, *got)
    finally:
        shutil.rmtree(base, ignore_errors=True)


#: Where Rust stops on purpose and Python goes on, and why
KNOWN = {
    "INSPECT TRAILING on IBM": "not in the Language Reference",
    "OUT OF MODEL: cannot open": "a file name that ends with /",
    "file already open under another name": "two files of the program share their data: neither buffering nor locks are modelled",
}


def judge(calls, py, rs):
    """-> (verdict, detail, statistics)"""
    (a, ca, oa, fa, ea), (b, cb, ob, fb, eb) = py, rs
    stats = collections.Counter()
    for i in range(max(len(a), len(b))):
        x, y = a[i] if i < len(a) else "nothing", b[i] if i < len(b) else "nothing"
        op = calls[i][0] if i < len(calls) else "storage"
        stats[op, "stops" if y in ("MODEL", "FATAL") else "size" if y == "SIZE" else "value"] += 1
        if x == y:
            continue
        if x.startswith("CRASH") and y == "MODEL":
            stats[op, "python crash"] += 1
            if op in PURE:
                continue
            return "same", "", stats
        for why in KNOWN:
            if y == "MODEL" and why.encode() in eb:
                stats["(known)", why] += 1
                return "known", "", stats
        return (
            ("stricter" if y == "MODEL" else "different"),
            f"{op} {[write(z) for z in calls[i][1:]] if i < len(calls) else ''}\n    python {x}\n    rust   {y}   {eb[-120:]}",
            stats,
        )
    if ca == 99 and cb == 77 and any(w in ea and w in eb for w in (b"negative zero", b"binary overflow")):
        return "same", "", stats  # an initial value refused by both, before `run` in Python
    if ca != cb:
        return "different", f"exit code {ca} {cb} {ea[-300:]} {eb[-300:]}", stats
    if oa != ob:
        return "different", f"screen {oa} {ob}", stats
    if ca != 77 and fa != fb:
        return "different", f"files {fa} {fb}", stats
    if ca == 0 and ea != eb:
        return "different", f"stderr {ea} {eb}", stats
    return "same", "", stats


def main():
    """Prints the differences, and fails if there are any."""
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    count, seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1000, int(sys.argv[3]) if len(sys.argv) > 3 else 0
    names = list(GENS) if which == "all" else [which]
    bad = 0
    with Pool(initializer=patch) as pool:
        for name in names:
            c, stats, shown = collections.Counter(), collections.Counter(), collections.Counter()
            for _, s, verdict, detail, st in pool.imap_unordered(one, [(name, seed + i) for i in range(count)], chunksize=8):
                c[verdict] += 1
                stats.update(st)
                if verdict not in ("same", "known"):
                    key = detail.split(" ")[0]
                    shown[key] += 1
                    if shown[key] <= 2:
                        print(f"  {verdict} {name} {s}: {detail}")
            bad += c["different"] + c["stricter"]
            calls = sum(v for (_, k), v in stats.items() if k != "python crash")
            print(f"{name}: {count} scripts, {calls} calls, {dict(c)}")
            if os.environ.get("STATS"):
                for op in sorted({o for o, _ in stats}):
                    print("   ", op, {k: v for (o, k), v in sorted(stats.items()) if o == op})
    sys.exit(bad > 0)


if __name__ == "__main__":
    main()
