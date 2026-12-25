#!/usr/bin/env python3
"""Dry run of the z/OS jobs: reads the JCL as JES would, for the part the kit uses, and runs it with GnuCOBOL.

    python3 tools/rehearse_zos.py FOLDER [zos/KIT0.jcl ...]      # writes FOLDER/RKIT0..., in EBCDIC by blocks of 133

Checks the form (columns, continuations, symbols, DD names each program expects) and the whole path of the results.
Does not prove that z/OS will accept these jobs. COBC and LD_LIBRARY_PATH give the compiler."""

import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

OPTIONS = "-std=ibm -farithmetic-osvs -fsign=EBCDIC -fbinary-size=2-4-8 -fbinary-truncate".split()


def cards(text):
    """(name, operation, operands, in-stream lines); checks the form of the cards."""
    L, i, out = text.split("\n"), 0, []
    while i < len(L):
        x = L[i]
        i += 1
        if not x or x == "//":
            out.append(("", "END" if x else "", "", []))
            continue
        assert x.startswith("//"), f"line lost: {x}"
        assert len(x) <= 71, x
        m = re.match(r"//(\S*) +(JOB|EXEC|DD|SET|JCLLIB|EXPORT) *(.*)", x)
        assert m, x
        name, operation, operands = m[1], m[2], m[3]
        assert all(len(p) <= 8 and re.match(r"[A-Z@#$][A-Z0-9@#$]*$", p) for p in name.split(".") if p), name
        while operands.endswith(","):
            assert L[i].startswith("// ") and 4 <= len(L[i]) - len(L[i][2:].lstrip()) + 1 <= 16, L[i]
            operands += L[i][2:].strip()
            i += 1
        assert operands.count("(") == operands.count(")") and operands.count("'") % 2 == 0, operands
        body = []
        if operation == "DD" and re.match(r"\*", operands):
            while L[i] != "/*" and not L[i].startswith("//"):
                assert len(L[i]) <= 80, L[i]
                body.append(L[i])
                i += 1
            i += L[i] == "/*"
        out.append((name, operation, operands, body))
    return out


def execute(step, folder):
    name, dd = step
    d = Path(folder) / name
    d.mkdir()
    (d / "p.cbl").write_text("\n".join(dd["COBOL.SYSIN"][1]) + "\n")
    src = (d / "p.cbl").read_text()
    for x in re.findall(r"ASSIGN TO (\w+)", src):
        assert "GO." + x in dd or x.startswith("SORTWK") or x == "FICB" and name == "KFIC01" or name.startswith("KASG"), (name, x)
    r = subprocess.run([os.environ.get("COBC", "cobc"), "-x", *OPTIONS, "-o", "p", "p.cbl"], cwd=d, capture_output=True, text=True)
    if r.returncode:
        return name, "", "rejected"
    r = subprocess.run(["./p"], cwd=d, input="\n".join(dd.get("GO.SYSIN", ("", []))[1]).encode() + b"\n", capture_output=True, timeout=60)
    return name, r.stdout.decode("latin-1"), r.returncode


def run_chain(programs, d):
    """KIT8 and KIT9: the steps follow one another and share their files. Returns [(name, output, code)]."""
    d, out = Path(d), []
    for name, dd in programs:
        s = "\n".join(dd["COBOL.SYSIN"][1]) + "\n"
        env = {**os.environ, "COB_FILE_PATH": str(d)}
        for x in re.findall(r"ASSIGN TO +(\w+)", s):
            assert "GO." + x in dd or x.startswith("SORTWK"), (name, x)
        if re.search(r"^ {7,}ALTERNATE RECORD", s, re.M):
            assert "GO.XREFFIL1" in dd, name
        for k, (r, body) in dd.items():
            if k == "GO.CARDS":
                (d / "cards").write_text("".join(c.ljust(80) for c in body))
                env["DD_CARDS"] = str(d / "cards")
            elif k.startswith("GO.") and "DSN=" in r and k != "GO.KITOUT":
                env["DD_" + k[3:]] = str(d / re.search(r"DSN=([^,]+)", r)[1].replace("&", ""))
        (d / "p.cbl").write_text(s.replace("      *NOTZOS", "             "))
        r = subprocess.run([os.environ.get("COBC", "cobc"), "-x", *OPTIONS, "-o", "p", "p.cbl"], cwd=d, capture_output=True, text=True)
        assert r.returncode == 0, (name, r.stderr[:600])
        r = subprocess.run(["./p"], cwd=d, env=env, capture_output=True, timeout=60)
        out.append((name, r.stdout.decode("latin-1"), r.returncode))
    return out


def main():
    output = Path(sys.argv[1])
    output.mkdir(exist_ok=True)
    kit = Path(__file__).resolve().parent.parent
    for f in map(Path, sys.argv[2:] or sorted((kit / "zos").glob("KIT?.jcl"))):
        sym, steps, data_set, vsam = {"SYSUID": "IBMUSER"}, [], None, set()

        def resolve_symbols(t):
            return re.sub(r"(?<!&)&(\w+)\.?", lambda m: sym[m[1]], t)

        for name, operation, operands, body in cards(f.read_text()):
            if operation == "SET":
                k, v = operands.split("=", 1)
                sym[k] = resolve_symbols(v)
            elif operation == "EXEC":
                steps.append((name, {}))
                program = operands
            elif operation == "DD":
                r = resolve_symbols(operands) if not operands.startswith("*") else operands
                if body and "IDCAMS" in program:
                    vsam |= set(re.findall(r"NAME\((\S+?)\)", resolve_symbols("\n".join(body))))
                if "DISP=SHR" in r:
                    assert re.search(r"DSN=([^,]+)", r)[1].replace(".PATH", "") in vsam, r
                if name == "GO.KITOUT":
                    data_set = re.search(r"DSN=([^,]+)", r)[1]
                    assert len(data_set) <= 44
                assert name not in steps[-1][1], name
                steps[-1][1][name] = (r, body)
        programs = [e for e in steps if "COBOL.SYSIN" in e[1]]
        assert len({n for n, _ in steps if n != "CLEAN"}) == len(steps) - sum(n == "CLEAN" for n, _ in steps), "steps with the same name"
        steps_count = sum(3 if "COBOL.SYSIN" in e[1] else 1 for e in steps) if "JOB" in f.read_text() else 0
        if f.stem not in ("KIT6", "KITA"):
            assert steps_count <= 255, (f.name, steps_count)  # limit of z/OS for a job
        with tempfile.TemporaryDirectory() as w, ThreadPoolExecutor(4) as ex:
            R = run_chain(programs, w) if f.stem in ("KIT8", "KIT9") else list(ex.map(lambda e: execute(e, w), programs))
        (output / data_set.split(".")[-1]).write_bytes(
            b"".join(l[k : k + 133].ljust(133).encode("cp037", "replace") for _, o, _ in R for l in o.split("\n") for k in range(0, len(l), 133))
        )
        print(
            f"{f.name}: {len(programs)} programs, {len(vsam)} VSAM files, codes {sorted({str(c) for _, _, c in R})}, {[n for n, _, c in R if c != 0]}, {data_set}"
        )


if __name__ == "__main__":
    main()
