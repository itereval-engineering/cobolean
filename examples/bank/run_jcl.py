#!/usr/bin/env python3
"""Run the night from CardDemo's own JCL, unchanged, and compare its files with GnuCOBOL's, byte for byte.

    python3 examples/bank/run_jcl.py                    # the programs in Python, everything proved
    python3 examples/bank/run_jcl.py --target rust      # or java
    python3 examples/bank/run_jcl.py --no-proofs        # without Lean

Here Cobolean does everything that the JCL asks: IDCAMS loads the files, SORT sorts them, each step looks at the return codes.
GnuCOBOL runs the same programs, with the sorts of nightly.py. Needs Linux, Python 3.10, GnuCOBOL 3 and libfaketime.
Exit code 0 when everything is proved and identical, 1 otherwise."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import engines
import nightly
import records
from translations import CARDDEMO, HERE, ROOT, Workshop

#: the loading of the files, then the night, in the order that CardDemo gives; TRANBKP empties the transactions twice
LOADS = "ACCTFILE CARDFILE XREFFILE CUSTFILE TRANFILE DEFGDGB DEFGDGD DALYREJS TRANCATG TRANTYPE DISCGRP TCATBALF".split()
NIGHT = "TRANBKP POSTTRAN INTCALC TRANBKP COMBTRAN TRANREPT CREASTMT".split()
#: the day after the interest, that the JCL asks a report for
CLOCK, LAST_DAY = "2022-07-05 09:26:53", "2022-07-06"
PREFIX = "AWS.M2.CARDDEMO."
SIZES = {"ACCTDATA": 300, "CARDDATA": 150, "CARDXREF": 50, "CUSTDATA": 500, "DALYTRAN": 350, "DISCGRP": 50, "TCATBALF": 50, "TRANCATG": 60, "TRANTYPE": 60}
#: job -> the name of a file in nightly.py, and its data set
RESULTS = {
    "POSTTRAN": {"TRAN": "TRANSACT.VSAM.KSDS", "ACCT": "ACCTDATA.VSAM.KSDS", "TCAT": "TCATBALF.VSAM.KSDS", "REJS": "DALYREJS.G0001V00"},
    "INTCALC": {"ACCT": "ACCTDATA.VSAM.KSDS", "INTEREST": "SYSTRAN.G0001V00"},
    "TRANREPT": {"REPORT": "TRANREPT.G0001V00"},
    "CREASTMT": {"STATEMENT.TXT": "STATEMNT.PS", "STATEMENT.HTML": "STATEMNT.HTML"},
}


def translate(job: str, work: Path, *options: str) -> subprocess.CompletedProcess[str]:
    """One job and its programs. SDSF only closes and opens files for the online programs: its steps are taken as done."""
    source = next(f for f in (CARDDEMO / "jcl").iterdir() if f.stem == job)
    folders = [("--programs", "repaired"), ("--programs", "glue"), ("--programs", "carddemo/cbl"), ("-I", "repaired"), ("-I", "carddemo/cpy")]
    folders += [("--procs", "carddemo/proc"), ("--procs", "carddemo/ctl")]
    places = [x for option, folder in folders for x in (option, str(HERE / folder))]
    command = [sys.executable, "-m", "cobolean.jcl.cli", str(source), "-o", str(work / job), *places, "--ibm", "COMPAT", "--assume-done", "SDSF", *options]
    return subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)


def run(work: Path, environment: dict[str, str]) -> dict[str, dict[str, object]]:
    """The jobs one after the other, on the EBCDIC files as shipped. What the jobs of RESULTS leave, converted to ASCII."""
    data, found = work / "data", {}
    shutil.rmtree(data, ignore_errors=True)
    shutil.copytree(CARDDEMO / "data", data)
    (data / f"{PREFIX}DATEPARM").write_bytes(f"{nightly.FIRST_DAY} {LAST_DAY}".ljust(80).encode("cp037"))
    forms = [x for name, size in SIZES.items() for x in ("--describe", f"{PREFIX}{name}.PS=FB,{size}")]
    forms += ["--describe", f"{PREFIX}DALYTRAN.PS.INIT=FB,350", "--describe", f"{PREFIX}DATEPARM=FB,80"]
    for job in LOADS + NIGHT:
        command = [sys.executable, str(work / job / "job.py"), "--data", str(data), "--sysout", str(work / "sysout" / job), *forms]
        done = subprocess.run(command, env=environment, capture_output=True, text=True, check=False)
        forms = []  # the catalog remembers
        if done.returncode not in nightly.GOOD_CODES:
            raise RuntimeError(f"{job}: {done.stdout}{done.stderr}")
        files = {f: records.from_ebcdic(f, (data / f"{PREFIX}{name}").read_bytes()) for f, name in RESULTS.get(job, {}).items()}
        if files:
            found[job] = {"code": done.returncode, "files": files}
    return found


def by_gnucobol(work: Path) -> dict[str, dict[str, object]]:
    """The same files, from the COBOL compiled by GnuCOBOL. As IBM's compiler, it fills storage without a VALUE with zeros."""
    engines.CLOCK, nightly.LAST_DAY = CLOCK, LAST_DAY
    workshop = Workshop(work / "gnucobol", False, os.cpu_count() or 1)
    workshop.compile_cobol(workshop.gather(), "cobol-zero", "-fdefaultbyte=0")
    night = nightly.Night(engines.Engine("cobol", work / "gnucobol" / "cobol-zero"), work / "gnucobol" / "state", records.load(CARDDEMO / "data"))
    done = nightly.play(night, listings=False)
    return {job: {"code": done[job].code, "files": {f: done[job].files[f] for f in files}} for job, files in RESULTS.items()}


def fingerprints(found: dict) -> dict:
    """Small enough to be kept with the tests."""
    return {job: {"code": r["code"], "files": {f: hashlib.sha256(c).hexdigest() for f, c in r["files"].items()}} for job, r in found.items()}


def compared(mine: dict, theirs: dict) -> int:
    """How many results differ."""
    wrong = 0
    for job, r in theirs.items():
        same = [mine[job]["code"] == r["code"], *(mine[job]["files"][f] == c for f, c in r["files"].items())]
        wrong += same.count(False)
        size = sum(map(len, r["files"].values()))
        print(f"   {job:9} code {r['code']}, {len(r['files'])} files, {size:,} bytes: {'identical' if all(same) else 'DIFFERENT'}")
    return wrong


def main() -> int:
    """Translate, run, compare."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", choices=engines.LANGUAGES, default="python")
    parser.add_argument("--no-proofs", action="store_true", help="translate and run, without asking Lean")
    parser.add_argument("--work", type=Path, default=Path("bank-jobs"), help="folder that receives everything")
    parser.add_argument("--expected", type=Path, help="write the fingerprints of GnuCOBOL's results, for the tests")
    args = parser.parse_args()
    work = args.work.resolve()
    (work / "gnucobol").mkdir(parents=True, exist_ok=True)
    jobs = sorted(set(LOADS + NIGHT))
    options = ["--target", args.target, *([] if args.no_proofs else ["--prove"])]
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        done = dict(zip(jobs, pool.map(lambda job: translate(job, work, *options), jobs), strict=True))
    failed = [job for job in jobs if done[job].returncode]
    proofs = sum(d.stdout.count("Proved by Lean") for d in done.values())
    print(f"1. {len(jobs) - len(failed)} of {len(jobs)} jobs translated to {args.target}, {proofs} proofs accepted by Lean")
    for job in failed:
        print(f"   FAILED {job}: {done[job].stderr.strip()}")
    if failed:
        return 1
    kept = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME")}
    mine = run(work, {**kept, "TZ": "UTC", "LANG": "C.UTF-8", "LD_PRELOAD": str(engines.fake_clock()), "FAKETIME": CLOCK})
    print(f"2. {len(LOADS + NIGHT)} jobs run, compared with GnuCOBOL:")
    theirs = by_gnucobol(work)
    if args.expected:
        args.expected.write_text(json.dumps(fingerprints(theirs), indent=1) + "\n", encoding="utf-8")
    return 1 if compared(mine, theirs) else 0


if __name__ == "__main__":
    sys.exit(main())
