#!/usr/bin/env python3
"""Compare the results of an IBM compiler with those the Lean model expects. Python 3.8 or later, nothing else.

    python3 compare.py results.txt [more.txt ...] [--system zos|linux] [--arith COMPAT|EXTEND] [-o report]

Writes report.md and report.json. Exit code: 0 if everything is verified, 1 if there is a difference, 2 if tests are missing."""

import argparse
import collections
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LINE = re.compile(r"[ 01+-]?(\*[A-Z]+ .*|[A-Z]{3}\d{4}( .*|$))")
#: Properties of the mainframe to check on any other system, and the line of the probe that shows them (never applied to z/OS).
PROBE = {
    "ebcdic": (0, "F0"),
    "big-endian": (1, "0001"),
    "comp-5 big-endian": (2, "0001"),
    "comp-3 F": (3, "001F"),
    "order": (4, "SEQ E"),
    "signs displayed as on z/OS": (5, "<1>"),
}

EXPECTED_ON_LINUX = "different, expected on Linux"

#: Configurations of run.sh, and properties, as the report names them.
LABELS = {
    "host": "CHAR(EBCDIC)",
    "native": "CHAR(NATIVE)",
    "ebcdic": "EBCDIC characters",
    "big-endian": "big-endian COMP",
    "comp-5 big-endian": "big-endian COMP-5",
    "comp-3 F": "sign F in unsigned COMP-3",
    "order": "EBCDIC order",
    "signs displayed as on z/OS": "signs displayed as on z/OS",
    "status": "FILE STATUS codes",
}


def read_lines(f):
    b = Path(f).read_bytes()
    if not re.search(rb"\*(START|NEXT|STEP) ", b) and any(m.encode("cp037") in b for m in ("*START ", "*NEXT ", "*STEP ")):  # binary transfer from z/OS
        t = b.decode("cp037")
        return t.splitlines() if "\n" in t[:133] or "\x85" in t[:133] else [t[i : i + 133] for i in range(0, len(t), 133)]
    try:
        return b.decode("utf-8").splitlines()
    except UnicodeDecodeError:
        return b.decode("latin-1").splitlines()


def parse_results(lines):
    """program -> {test: [lines]}, finished programs, rejected programs, headers (with ABENDS, the tests that ended their program abnormally).
    A new run replaces the previous one.

    The markers (*START, *END, *NEXT, *REJECT, *ABEND...) are printed by the COBOL programs of the kit and by run.sh."""
    programs, finished, refusal, header, current = {}, set(), set(), {"ABENDS": set()}, None
    for x in lines:
        m = LINE.match(x.rstrip())
        if not m:
            continue
        x = m[1]
        if x[0] == "*":
            word, _, rest = x[1:].partition(" ")
            if word == "START":
                current = rest.strip()
                programs[current] = collections.OrderedDict()
                finished.discard(current)
                refusal.discard(current)
            elif word == "NEXT":
                current = rest.strip()
                programs.setdefault(current, collections.OrderedDict())  # resumed after an abend: jcl.py --resume
            elif word == "END":
                finished.add(rest.strip())
                current = None
            elif word == "REJECT":
                refusal.add(rest.strip())
                current = None
            elif word == "ABEND":
                header["ABENDS"].add(rest.split()[0])
            elif word in ("SYSTEM", "OPTIONS"):
                header[word] = rest.strip()
        elif current is not None:
            programs[current].setdefault(x[:7], []).append(x[8:].rstrip())
    return programs, finished, refusal, header


def configurations(lines):
    """Parsed results per configuration: "host" and "native" on Linux, otherwise "single"."""
    blocks, name = {"": []}, ""
    for x in lines:
        if x.startswith("*CONFIG "):
            name = x.split()[1]
            blocks[name] = []
        else:
            blocks[name].append(x)
    header = parse_results(blocks[""])[3]
    out = {n: parse_results(b) for n, b in blocks.items() if any("*START" in x or "*REJECT" in x for x in b)}
    for v in out.values():
        v[3].setdefault("SYSTEM", header.get("SYSTEM", "zos"))
    return out


def known_differences():
    """expected/LINUX.txt, optional: differences you explained yourself on your Linux compiler, and sentences for the report (lines "#NOTE name text")."""
    f = HERE / "expected" / "LINUX.txt"
    lines = f.read_text(encoding="latin-1").split("\n") if f.exists() else []
    notes = dict(x[6:].split(" ", 1) for x in lines if x.startswith("#NOTE "))
    return parse_results(lines)[0].get("LINUX", {}), notes


def expected_values(arith):
    return parse_results((HERE / "expected" / f"{arith}.txt").read_text(encoding="latin-1").split("\n"))[0]


def visible(v):
    """Lines for a Markdown table; bytes that cannot be printed as \\xNN."""
    t = " / ".join(v).replace("|", "\\|")
    return "`" + "".join(c if c.isprintable() else f"\\x{ord(c):02X}" for c in t) + "`"


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("results_files", nargs="+", metavar="results", help="files written by run.sh, or RKIT files from z/OS")
    a.add_argument("--system", choices=["zos", "linux", "gnucobol"], help="where the results come from, if the files do not say")
    a.add_argument("--arith", choices=["COMPAT", "EXTEND"], help="recognised from the results by default")
    a.add_argument("-o", "--report", default="report", help="name of the report, without extension")
    o = a.parse_args()
    catalog = json.loads((HERE / "catalog.json").read_text(encoding="utf-8"))
    P = configurations([x for f in o.results_files for x in read_lines(f)])
    if not P:
        sys.exit("These files contain no result of the kit.")
    system = o.system or next(iter(P.values()))[3]["SYSTEM"]
    results = {n: {t: v for p in x[0].values() for t, v in p.items()} for n, x in P.items()}
    main_config = "host" if "host" in P else next(iter(P))
    expected_by_arith = {x: {t: v for p in expected_values(x).values() for t, v in p.items()} for x in ("COMPAT", "EXTEND")}
    telling = [t for t in catalog["tests"] if expected_by_arith["COMPAT"][t] != expected_by_arith["EXTEND"][t] and t in results[main_config]]
    votes = {x: sum(results[main_config][t] == expected_by_arith[x][t] for t in telling) for x in expected_by_arith}
    arith = o.arith or max(votes, key=votes.get)
    A = expected_by_arith[arith]
    foreseen, notes = known_differences() if system == "linux" and arith == "COMPAT" else ({}, {})
    lacking = {}
    for n in P:
        s = results[n].get("SON0001", []) + results[n].get("SON0002", [])
        lacking[n] = {k for k, (i, v) in PROBE.items() if len(s) <= i or s[i] != v} if system != "zos" else set()
        if system == "linux" and n != "native":
            lacking[n].add("status")  # FILE STATUS codes: judged with the tests in CHAR(NATIVE)

    def state(t, x, n):
        programs, finished, _, header = P[n]
        if lacking[n] & set(x["needs"]) or t.startswith("SON") and system != "zos":
            return "not applicable"
        if foreseen.get(t) == ["!"] and results[n].get(t) != A[t]:
            return EXPECTED_ON_LINUX
        if t in header["ABENDS"]:
            return "abended"
        if results[n].get(t) == A[t]:
            return "identical"
        if t not in results[n] or x["program"] not in finished and t == next(reversed(programs[x["program"]])):
            return "not run"
        return EXPECTED_ON_LINUX if foreseen.get(t) in (["?"], results[n][t]) else "different"

    def configuration_for(x):
        """The native configuration judges everything that does not depend on EBCDIC."""
        return "native" if "native" in P and not {"ebcdic", "order"} & set(x["needs"]) else main_config

    C = {t: configuration_for(x) for t, x in catalog["tests"].items()}
    E = {t: state(t, x, C[t]) for t, x in catalog["tests"].items()}
    received = {t: results[C[t]].get(t) for t in C}
    ebcdic_only = [
        t
        for t, x in catalog["tests"].items()
        if C[t] == "native" and "host" in P and E[t] == "identical" and state(t, x, "host") in ("different", "abended")
    ]
    lacking_everywhere = set.intersection(*lacking.values())
    refusal, finished = P[main_config][2], P[main_config][1]
    rules, L = {}, []
    disproved = [t for t in foreseen if E.get(t) in ("different", "abended") or foreseen[t] not in (["?"], ["!"]) and E.get(t) == "identical"]
    for r, name in catalog["rules"].items():
        c = collections.Counter(E[t] for t in catalog["tests"] if t.startswith(r))
        v = (
            "contradicted"
            if c["different"] or c["abended"]
            else "not tested"
            if not c["identical"]
            else "partial"
            if c[EXPECTED_ON_LINUX] or c["not run"] or c["not applicable"]
            else "verified"
        )
        rules[r] = {
            "name": name,
            "verdict": v,
            **{k: c[k] for k in ("identical", "different", EXPECTED_ON_LINUX, "abended", "not run", "not applicable")},
        }
    n = collections.Counter(E.values())
    linux = f"{n[EXPECTED_ON_LINUX]} different in the way expected on Linux, " if foreseen else ""
    L += [
        "# COBOL test kit: the model against the compiler",
        "",
        f"**{n['identical']} results identical to the model, {n['different']} different, {linux}{n['abended']} abended, {n['not run']} not run, {n['not applicable']} not applicable on this system**, out of {len(E)} tests.",
        "",
        f"- System: {system}. Declared options: {'; '.join(x[3].get('OPTIONS', 'those of the JCL') for x in P.values())}.",
        f"- Arithmetic compared: ARITH({arith}), {'as requested' if o.arith else 'recognised'}. Of the {len(telling)} tests that tell the two options apart, {votes['COMPAT']} agree with COMPAT and {votes['EXTEND']} with EXTEND.",
        f"- Model fingerprint: {catalog['model']}.",
    ]
    if system == "gnucobol":
        L.append("- **Dry run with GnuCOBOL: this report says nothing about IBM.**")
    if lacking_everywhere:
        L.append(
            f"- This system lacks these mainframe properties: {', '.join(LABELS[x] for x in sorted(lacking_everywhere))}. The tests that depend on them need z/OS."
        )
    L += [
        "",
        f"| Rule | Verdict | Identical | Different |{' Expected on Linux |' if foreseen else ''} Abended | Not run | Not applicable |",
        "|---|---|---|---|---|---|---|" + ("---|" if foreseen else ""),
    ]
    for r, x in rules.items():
        L.append(
            f"| {r} {x['name']} | {x['verdict'].upper() if x['verdict'] == 'contradicted' else x['verdict']} | {x['identical']} | {x['different']} |{f' {x[EXPECTED_ON_LINUX]} |' if foreseen else ''} {x['abended']} | {x['not run']} | {x['not applicable']} |"
        )
    if foreseen:
        L += [
            "",
            f"{n[EXPECTED_ON_LINUX]} differences follow the particularities of COBOL for Linux described in {notes.get('source', 'expected/LINUX.txt')}. They say nothing about z/OS."
            + (f" Predictions proved wrong: {', '.join(disproved)}." if disproved else " No prediction proved wrong."),
        ]
    if ebcdic_only:
        c = collections.Counter(t[:3] for t in ebcdic_only)
        L += [
            "",
            f"{len(ebcdic_only)} tests differ from the model only with CHAR(EBCDIC) and agree with CHAR(NATIVE): not counted ({', '.join(f'{r} {k}' for r, k in c.items())}).",
        ]
    y = [t for t in E if E[t] == "abended"]
    if y:
        L += [
            "",
            "Tests that end their program abnormally although the model gives a result: "
            + ", ".join(f"{t} ({catalog['tests'][t]['title']}, model `{' / '.join(A[t])}`)" for t in y[:40])
            + "."
            + (" " + notes["abends"] if "abends" in notes else ""),
        ]
    q = sorted(refusal | {x["program"] for t, x in catalog["tests"].items() if x["program"] not in P[C[t]][1]})
    if q:
        L += ["", f"Programs that did not end normally or that the compiler rejected: {', '.join(q)}."]
    d = [t for t in E if E[t] == "different"]
    if d:
        L += [
            "",
            "## Differences",
            "",
            "Each line is a rule of the model to correct, or a compiler option other than the one assumed. At most 15 per rule; the full list is in the JSON file.",
        ]
        for r in rules:
            x = [t for t in d if t.startswith(r)]
            if x:
                L += ["", f"### {r} {rules[r]['name']}: {len(x)}", "", "| Test | Subject | Model | Compiler |", "|---|---|---|---|"]
            L += [f"| {t} | {catalog['tests'][t]['title']} | {visible(A[t])} | {visible(received[t])} |" for t in x[:15]]
    L += [
        "",
        "## Recorded cases, without an expected value",
        "",
        "The model refuses these cases, or no public source gives the answer. What the compiler does helps to write the missing rule.",
        "",
        "| Test | Subject | Compiler |",
        "|---|---|---|",
    ]

    def recorded_answer(t, x, n):
        programs, finished, refusal, header = P[n]
        return (
            "program rejected by the compiler"
            if x["program"] in refusal
            else "abended"
            if t in header["ABENDS"]
            else visible(results[n][t])
            if t in results[n]
            else "abended"
            if x["program"] in programs and x["program"] not in finished
            else "not run"
        )

    for t, x in catalog["recorded"].items():
        v = {n: recorded_answer(t, x, n) for n in P}
        L.append(
            f"| {t} | {x['title']} | {next(iter(v.values())) if len(set(v.values())) == 1 else '; '.join(f'{LABELS.get(n, n)}: {y}' for n, y in v.items())} |"
        )
    Path(o.report + ".md").write_text("\n".join(L) + "\n", encoding="utf-8")
    json.dump(
        {
            "system": system,
            "arith": arith,
            "model": catalog["model"],
            "options": {n: x[3].get("OPTIONS") for n, x in P.items()},
            "rules": rules,
            "differences": {t: {"model": A[t], "compiler": received[t]} for t in d},
            "expected_on_linux": {t: {"model": A[t], "compiler": received[t]} for t in E if E[t] == EXPECTED_ON_LINUX},
            "disproved_predictions": disproved,
            "abends": [t for t in E if E[t] == "abended"],
            "char_ebcdic_only": {t: results["host"].get(t) for t in ebcdic_only},
            "states": E,
            "recorded": {t: {n: results[n].get(t) for n in P} for t in catalog["recorded"]},
        },
        open(o.report + ".json", "w", encoding="utf-8"),
        ensure_ascii=False,
        indent=1,
    )
    print("\n".join(L[2:3]), f"\nReport: {o.report}.md")
    sys.exit(1 if n["different"] or n["abended"] else 2 if n["not run"] else 0)


if __name__ == "__main__":
    main()
