"""Runs a translated COBOL program: its files are the data sets of the step. TRUSTED: tested, not proved."""

import contextlib
import os
import subprocess
import sys
from pathlib import Path

from jobrt.catalog import Outside


def run_cobol(step, name, parm):
    job = step.job
    program = next((p for p in job.programs if p["name"] == name and p["parm"] == parm), None)
    if not program:
        raise Outside(f"program {name} is not in programs.json")
    folder = Path(sys.argv[0]).resolve().parent
    box = step.box / "run"
    box.mkdir()
    later = [_give(step, box, dd, file) for dd, file in program["files"].items()]
    command = [sys.executable if c == "{python}" else c.replace("{here}", str(folder)) for c in program["command"]]
    ending = step.box / "ending"
    environment = {**os.environ, "COBOLEAN_ENDING": str(ending)}
    report = job.sysout / f"{job.unique(step.name)}.SYSOUT"
    with open(report, "wb") as screen:
        done = subprocess.run(command, cwd=box, input=_typed(step, program), stdout=screen, stderr=subprocess.PIPE, env=environment)
    sys.stderr.write(done.stderr.decode("latin-1"))
    how = ending.read_text(encoding="ascii") if ending.exists() else ""
    if not how:
        raise Outside(f"{step.name}: {name} stopped with exit code {done.returncode}")
    for action in later:
        action()
    if how == "abend" and program["under_tso"]:
        raise Outside(f"{step.name}: {name} abended under IKJEFT01, which gives a return code instead")
    if how == "abend":
        return None
    code = int(how.split()[1])
    if not 0 <= code <= 4095:
        raise Outside(f"{step.name}: return code {code}")
    return code


def _typed(step, program):
    """What ACCEPT reads: the records of SYSIN, unless the program declares a file there."""
    files = step.files.get("SYSIN", [])
    if "SYSIN" in program["files"] or not files:
        return b""
    lines = []
    for f in files:
        size = f.entry.get("lrecl") or f.place.lrecl
        raw = f.path.read_bytes()
        if raw and (not size or f.entry.get("recfm", "F")[:1] == "V" or len(raw) % size):
            raise Outside(f"SYSIN: records of unknown length in {f.name}")
        lines += [step.job.decode(raw[i : i + size]).rstrip() for i in range(0, len(raw), size or 1)]
    return "".join(x + "\n" for x in lines).encode("latin-1")


def _give(step, box, dd, file):
    """Put the data set where the program looks for its file. Returns what to do after the run."""
    files, target = step.files[dd], box / file["assign"]
    modes = set(file["modes"])
    for f in files:
        _agrees(step, dd, f, file, modes)
    f = files[0]
    if len(files) > 1:
        if modes != {"input"} or file["org"] != "sequential":
            raise Outside(f"{dd}: a concatenation that is not only read")
        target.write_bytes(b"".join(x.path.read_bytes() for x in files))
        return lambda: None
    if f.append and f.path.exists() and "output" in modes:  # DISP=MOD: OPEN OUTPUT adds at the end
        if modes != {"output"} or file["org"] == "indexed":
            raise Outside(f"{dd}: DISP=MOD, and a program that does more than OPEN OUTPUT")
        return lambda: _added(f, target)
    if file["org"] == "line" and f.place.mode == "data":
        target.write_bytes("".join(x.rstrip() + "\n" for x in f.place.lines).encode("latin-1"))
        return lambda: None
    with contextlib.suppress(FileNotFoundError):
        f.path = f.path.resolve()
    target.symlink_to(f.path)
    return lambda: None


def _added(f, target):
    if target.exists():
        with open(f.path, "ab") as h:
            h.write(target.read_bytes())


def _agrees(step, dd, f, file, modes):
    """The records of the data set are those that the program describes. On z/OS, OPEN fails with file status 39 otherwise."""
    entry, reads = f.entry, modes - {"output"}
    if entry.get("absent") and reads:
        raise Outside(f"{dd}: {f.name} is not in its library")
    if f.place.mode == "sysout" and reads:
        raise Outside(f"{dd}: a report that the program reads")
    if entry.get("print") and reads:
        raise Outside(f"{dd}: {f.name} holds a printed report, whose control characters are not modelled")
    if (file["org"] == "indexed") != (entry["kind"] == "indexed"):
        raise Outside(f"{dd}: {f.name or f.place.mode} is not {'an indexed' if file['org'] == 'indexed' else 'a sequential'} file")
    if file["org"] == "indexed":
        return _agrees_indexed(step, dd, f, file, modes)
    if entry["kind"] == "library":
        raise Outside(f"{dd}: {f.name} is a library, and the program opens it without a member")
    if entry.get("esds") and "output" in modes and not entry["reuse"] and f.path.stat().st_size:
        raise Outside(f"{dd}: OPEN OUTPUT of {f.name}, which holds records")
    known = {n for n in (entry.get("lrecl"), f.place.lrecl) if n}
    if known and not known & set(file["lrecl"]) or len(known) > 1:
        raise Outside(f"{dd}: records of {'/'.join(map(str, sorted(known)))} in {f.name or 'the job'}, of {file['lrecl'][0]} in the program")
    recfm = entry.get("recfm") or f.place.recfm
    if recfm == "U":
        raise Outside(f"{dd}: {f.name} has records without a form (RECFM=U)")
    if recfm and (recfm[0] == "V") != (file["recfm"] == "V"):
        raise Outside(f"{dd}: RECFM={recfm}, and {'variable' if file['recfm'] == 'V' else 'fixed'} records in the program")
    if f.created or "output" in modes and not f.append:
        entry.update(recfm=file["recfm"], lrecl=file["lrecl"][0], print=file["print"])
    elif file["print"]:
        entry["print"] = True
    return None


def _agrees_indexed(step, dd, f, file, modes):
    entry, loaded = f.entry, f.path.stat().st_size > 0
    if entry["lrecl"] != file["lrecl"][0] or entry["key"] != file["key"]:
        raise Outside(f"{dd}: {f.name} has records of {entry['lrecl']} and its key at {entry['key']}, the program {file['lrecl'][0]} and {file['key']}")
    base = step.job.catalog.base(f.name)
    indexes = [e["key"] for e in step.job.catalog.entries.values() if e["kind"] == "index" and e["of"] == base]
    for key in file["alternate"]:
        if key not in indexes:
            raise Outside(f"{dd}: {f.name} has no alternate index at {key} (IDCAMS: DEFINE ALTERNATEINDEX)")
    if "output" in modes and loaded and not entry.get("reuse"):
        raise Outside(f"{dd}: OPEN OUTPUT of {f.name}, which holds records")
    if "output" not in modes and not loaded:
        raise Outside(f"{dd}: {f.name} was never loaded, and the program reads it")
