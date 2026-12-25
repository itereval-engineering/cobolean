#!/usr/bin/env python3
"""Write the z/OS jobs of the kit with the settings of the site. Python 3.8 or later, nothing else.

    python3 jcl.py [--card FILE] [--jcllib IGY.V6R4M0.SIGYPROC] [--lngprfx IGY.V6R4M0] [--libprfx CEE] [--proc IGYWCLG]
                   [--prefix HLQ] [--unit SYSDA] [--options "ARITH(COMPAT),..."]
    python3 jcl.py --resume RES1 [RES2 ...]       # writes zos/KITS.jcl: the rest of the programs that abended

The jobs are sorted by interest: if time is short, the first ones matter most."""

import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent


@dataclass
class Settings:
    card: str = ""  # JOB card of the site; {name} is replaced by the name of the job
    jcllib: str = ""
    lngprfx: str = ""
    libprfx: str = ""
    proc: str = "IGYWCLG"
    prefix: str = "&SYSUID..KITIBM"
    unit: str = "SYSDA"
    options: str = "ARITH(COMPAT),TRUNC(STD),NUMPROC(NOPFD)"


# (name, title, programs or rules, one job per program, options)
JOBS = [
    (
        "KIT0",
        "**Mini-test**: access, compiler and options, probe, VSAM, SORT, a first answer on rounding",
        ["KSON01", "KVAL01", "KRND01", "KVSM02", "KSRF01"],
        False,
        "",
    ),
    ("KIT1", "Rounding and literals: the least documented arithmetic rules", ["RND", "DEC", "LIT", "LIU", "RST", "RSU", "LIM"], False, ""),
    ("KIT2", "Specific to the mainframe: signs, display, bytes, EBCDIC order", ["AFF", "SGN", "HEX", "OCT", "GRP", "ORD", "TRI", "ACC"], False, ""),
    ("KIT3", "Undecided cases and cases the translator refuses", ["MES", "MSI", "MSF", "JUS", "JUT", "TXT", "XPL", "REL"], False, ""),
    ("KITA", "Invalid numbers, files without DD, WRITE ADVANCING: what most often stops our translations. **Some jobs must abend**", ["INV", "ASG"], True, ""),
    ("KIT4", "Files and calls: VSAM, sequential, SORT, MERGE, CALL", ["FIC", "VSM", "SEQ", "SRF", "CAL"], False, ""),
    ("KIT5", "The remaining rules", ["ARR", "ARI", "CMP", "TRU", "EDI", "EDS", "NUM", "CHA", "FON", "CTL", "DEP", "DEQ", "SOM", "SOU"], False, ""),
    ("KIT6", "Edge cases: **some jobs must abend**", ["DZE", "RIS"], True, ""),
    ("KIT7", "Arithmetic again, with ARITH(EXTEND)", ["VAL", "SON", "LIM", "LIT", "LIU", "DEC", "RND"], False, "ARITH(EXTEND)"),
]


def header(name, title, g):
    t = re.sub(r"[^A-Z ]", "", title.upper())[:20].strip()
    j = (
        [x.replace("{name}", name) for x in g.card.rstrip("\n").split("\n")]
        if g.card
        else [f"//{name:<8} JOB (ACCOUNT),'{t}',CLASS=A,MSGCLASS=X,", "//         NOTIFY=&SYSUID,REGION=0M"]
    )
    if g.jcllib:
        j.append(f"//         JCLLIB ORDER=({g.jcllib})")
    return j + ["//         EXPORT SYMLIST=*", f"//         SET HLQ={g.prefix}"]


def idcams(name, f, g):
    ds = f"&HLQ..{f['dd']}"
    return [
        f"//D{name[1:]} EXEC PGM=IDCAMS,COND=EVEN",
        "//SYSPRINT DD SYSOUT=*",
        "//SYSIN DD *,SYMBOLS=JCLONLY",
        f"  DELETE {ds} CLUSTER PURGE",
        "  SET MAXCC = 0",
        f"  DEFINE CLUSTER (NAME({ds}) INDEXED -",
        f"    KEYS({f['key'][1]} {f['key'][0]}) RECORDSIZE({f['length']} {f['length']}) -",
        "    TRACKS(1 1) SHAREOPTIONS(2 3))",
        "/*",
    ]


def step(name, source, typed, files, g, options):
    """Compile, link and run. EVEN: a step that abends does not stop the next ones. Each program has its own SYSLIN and SYSLMOD:
    with those of the procedure, a rejected program would leave its object to the next one, and the library would fill up."""
    o = g.options
    if options:
        o = re.sub(options.split("(")[0] + r"\([^)]*\)", options, o)
    obj = "&&O" + name[1:]
    j = [x for f in files if f.get("key") for x in idcams(name, f, g)]
    params = [f"PARM.COBOL='{o},OUTDD(KITOUT)'", "COND.COBOL=EVEN", "COND.LKED=((8,LT,COBOL),EVEN)", "COND.GO=((8,LT,COBOL),(4,LT,LKED),EVEN)"]
    params += [f"LNGPRFX='{g.lngprfx}'"] * bool(g.lngprfx) + [f"LIBPRFX='{g.libprfx}'"] * bool(g.libprfx)
    j += [f"//{name} EXEC {g.proc},"] + [f"//  {x}{',' if k < len(params) - 1 else ''}" for k, x in enumerate(params)]
    j += [f"//COBOL.SYSLIN DD DSN={obj},DISP=(NEW,PASS),UNIT={g.unit},", "//            SPACE=(TRK,(15,15)),DCB=(RECFM=FB,LRECL=80,BLKSIZE=3200)"]
    j += ["//COBOL.SYSIN DD *", source.rstrip("\n"), "/*", f"//LKED.SYSLIN DD DSN={obj},DISP=(OLD,DELETE)", f"//LKED.SYSLMOD DD DSN=&&G{name[1:]}(GO)"]
    # one line per block: nothing is lost if the program abends
    j += [
        f"//GO.KITOUT DD DSN=&RES,DISP=(MOD,CATLG,CATLG),UNIT={g.unit},",
        "//            SPACE=(TRK,(30,30)),",
        "//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=133,BUFNO=1)",
    ]
    for f in files:
        if "lines" in f:
            j += f["lines"]
        elif f["key"]:
            j.append(f"//GO.{f['dd']} DD DSN=&HLQ..{f['dd']},DISP=SHR")
        else:
            j += [
                f"//GO.{f['dd']} DD DSN=&&{f['dd']},DISP=(NEW,DELETE),UNIT={g.unit},",
                "//            SPACE=(TRK,(1,1))" + (f",DCB=(RECFM=FB,LRECL={f['length']},BLKSIZE=0)" if f["length"] else ""),
            ]
    if "SORT FS" in source:
        j += [f"//GO.SORTWK0{k} DD UNIT={g.unit},SPACE=(TRK,(5,5))" for k in (1, 2, 3)]
    if typed:
        j += ["//GO.SYSIN DD *", typed.rstrip("\n"), "/*"]
    return j


def job(name, title, programs, g, separate=False, options=""):
    """programs: [(name, source, input, files)]. `separate`: one job per program, so that an abend stays isolated."""
    prologue = [f"//         SET RES=&HLQ..R{name}", "//CLEAN    EXEC PGM=IEFBR14", f"//D        DD DSN=&RES,DISP=(MOD,DELETE),UNIT={g.unit},SPACE=(TRK,1)"]
    j = header(name, title, g) + prologue
    for k, (n, s, e, f) in enumerate(programs):
        if separate and k:
            j += ["//"] + header(name, title, g) + prologue[:1]  # same job name: they run one after the other
        j += step(n, s, e, f, g, options)
    t = "\n".join(j) + "\n//\n"
    too_long = [x for x in t.split("\n") if len(x) > 80 or x.startswith("//") and len(x) > 71]
    assert not too_long, too_long[:3]
    return t


def real_program_job(g, job):
    """KIT8: the batch chain of CardDemo; KIT9: public programs. VSAM files are defined before the step that creates them, other files are passed from step to step."""
    d = json.loads((HERE / "real_programs" / f"{job}.json").read_text(encoding="utf-8"))
    j = header(job, "REAL PROGRAMS", g) + [
        f"//         SET RES=&HLQ..R{job}",
        "//CLEAN    EXEC PGM=IEFBR14",
        f"//D        DD DSN=&RES,DISP=(MOD,DELETE),UNIT={g.unit},SPACE=(TRK,1)",
    ]
    for e in d["steps"]:
        f, after = [], []
        for dd, name in e["dd"].items():
            x = d["files"][name]
            new = dd in e["creates"]
            if x["key"]:
                if new:
                    j += idcams(e["name"], {"dd": name, **x}, g)
                    if x["key2"]:
                        after = alternate_index(e["name"], name, x, g)
                f.append(f"//GO.{dd} DD DSN=&HLQ..{name},DISP=SHR")
                if x["key2"] and re.search(r"^ {7,}ALTERNATE RECORD", e["source"], re.M):
                    f.append(f"//GO.{dd[:7]}1 DD DSN=&HLQ..{name}.PATH,DISP=SHR")
            else:
                f.append(f"//GO.{dd} DD DSN=&&{name},DISP=({'NEW' if new else 'OLD'},PASS)" + (f",UNIT={g.unit}," if new else ""))
                if new:
                    f += [
                        "//            SPACE=(TRK,(15,15)),",
                        f"//            DCB=(RECFM={'VB' if x.get('variable') else 'FB'},LRECL={x['length']},BLKSIZE=0)",
                    ]
        if e["cards"]:
            f += ["//GO.CARDS DD *", *e["cards"], "/*"]
        j += step(e["name"], e["source"], "", [{"dd": "", "lines": f}], g, "") + after
    t = "\n".join(j) + "\n//\n"
    assert not [x for x in t.split("\n") if len(x) > 80 or x.startswith("//") and len(x) > 71]
    return t, sum(bool(e["title"]) for e in d["steps"])


def alternate_index(name, dd, x, g):
    ds, (p, n), l = f"&HLQ..{dd}", x["key2"], x["length"]
    return [
        f"//A{name[1:]} EXEC PGM=IDCAMS,COND=EVEN",
        "//SYSPRINT DD SYSOUT=*",
        "//SYSIN DD *,SYMBOLS=JCLONLY",
        f"  DEFINE ALTERNATEINDEX (NAME({ds}.AIX) RELATE({ds}) -",
        f"    KEYS({n} {p}) NONUNIQUEKEY UPGRADE RECORDSIZE({l} {l}) -",
        "    TRACKS(1 1) SHAREOPTIONS(2 3))",
        f"  DEFINE PATH (NAME({ds}.PATH) PATHENTRY({ds}.AIX))",
        f"  BLDINDEX INDATASET({ds}) OUTDATASET({ds}.AIX)",
        "/*",
    ]


def load(names, catalog):
    out = []
    for n in names:
        e = HERE / "programs" / f"{n}.in"
        out.append((n, (HERE / "programs" / f"{n}.cbl").read_text(), e.read_text() if e.exists() else "", catalog["files"].get(n, [])))
    return out


def write_jobs(g, output=None, jobs=JOBS):
    catalog = json.loads((HERE / "catalog.json").read_text(encoding="utf-8"))
    output = output or HERE / "zos"
    output.mkdir(exist_ok=True)
    counts = {}
    for x in list(catalog["tests"].values()) + list(catalog["recorded"].values()):
        counts[x["program"]] = counts.get(x["program"], 0) + 1
    r, placed = [], set()
    for name, title, chosen, separate_jobs, opt in jobs:
        names = [n for c in chosen for n in catalog["programs"] if n == c or n[1:4] == c]
        placed |= set(names)
        (output / f"{name}.jcl").write_text(job(name, title, load(names, catalog), g, separate_jobs, opt))
        r.append((f"zos/{name}.jcl", title, sum(counts[n] for n in names), f"`<prefix>.R{name}`"))
    missing = set(catalog["programs"]) - placed
    assert not missing, missing
    if jobs is JOBS and (HERE / "real_programs").exists():
        for name, title in (
            ("KIT8", "**Real programs**: the CardDemo batch chain with its data"),
            ("KIT9", "Real programs: public repositories under open source licences"),
        ):
            t, n = real_program_job(g, name)
            (output / f"{name}.jcl").write_text(t)
            r.append((f"zos/{name}.jcl", title, f"{n} steps", f"`<prefix>.R{name}`"))
    return r


def resume(results_files, g):
    """The rest of the programs that abended, without the tests already run nor the one that ended the program."""
    import compare

    catalog = json.loads((HERE / "catalog.json").read_text(encoding="utf-8"))
    programs, finished, _, headers = compare.parse_results([x for f in results_files for x in compare.read_lines(f)])
    out, lost = [], []
    for n, seen in programs.items():
        if n in finished:
            continue
        ((_, s, e, f),) = load([n], catalog)
        identifiers = re.findall(r"^      \*TEST (\S+)", s, re.M)
        if not identifiers or e:
            lost.append(n)
            continue
        k = max([identifiers.index(t) for t in [*seen, *headers["ABENDS"]] if t in identifiers], default=-1) + 1  # the one that ended the program
        if k >= len(identifiers):
            continue
        a, z = s.index(f"      *TEST {identifiers[0]}\n"), s.index("      *ENDTESTS")
        b = s.index(f"      *TEST {identifiers[k + 1]}\n") if k + 1 < len(identifiers) else z
        s = s[:a] + f"           DISPLAY '*ABEND {identifiers[k]} {n}'.\n" + s[b:]
        out.append((n, s.replace(f"'*START {n}'", f"'*NEXT {n}'"), "", f))
    return out, lost


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    d = Settings()
    a.add_argument("--card", type=Path, help="file with the JOB card of the site, with {name} in place of the job name")
    for x in ("jcllib", "lngprfx", "libprfx", "proc", "options"):
        a.add_argument("--" + x, default=getattr(d, x))
    a.add_argument("--prefix", default=d.prefix, help="first part of the data set names")
    a.add_argument("--unit", default=d.unit)
    a.add_argument("--resume", nargs="+", metavar="RES", help="results already obtained")
    o = a.parse_args()
    g = Settings(o.card.read_text() if o.card else "", *(getattr(o, x) for x in ("jcllib", "lngprfx", "libprfx", "proc", "prefix", "unit", "options")))
    if o.resume:
        programs, lost = resume(o.resume, g)
        if lost:
            print("Abended, cannot be resumed (read the job output):", ", ".join(lost))
        if not programs:
            print("No program to resume.")
            return
        (HERE / "zos" / "KITS.jcl").write_text(job("KITS", "RESUMED", programs, g, True))
        print(f"zos/KITS.jcl: {len(programs)} programs to resume, results in <prefix>.RKITS. Compare them together with the earlier results, given first.")
        return
    for f, t, n, x in write_jobs(g):
        print(f"{f}  {n}{' tests' if isinstance(n, int) else ''}  {x}")


if __name__ == "__main__":
    main()
