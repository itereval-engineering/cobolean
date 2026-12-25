"""python3 gnu.py script java-results directory: each case as a COBOL program, run by GnuCOBOL and compared with Java (verbose)."""

import collections
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

script, results, root = sys.argv[1:4]
OPS = {"eq": "=", "lt": "<", "le": "<=", "gt": ">", "ge": ">="}


def size(k, n):
    return n // 2 + 1 if k == "P" else (1 if n <= 2 else 2) if k == "B" else n


def pic(k, n):
    return {"T": f"X({n})", "D": f"9({n})", "S": f"S9({n})", "B": f"S9({n}) COMP", "P": f"S9({n}) COMP-3"}[k]


def load(p):
    r = {}
    for line in open(p):
        line = line.rstrip("\n")
        if line.startswith("CASE"):
            cur = r[line.split()[1]] = []
        elif line != "END":
            cur.append(line)
    return r


def program(lines):
    """-> source, layout [(name, size)] of what each DISPLAY shows, steps"""
    recs, files, _xs, lens, starts = {}, [], [], collections.defaultdict(set), collections.defaultdict(set)
    table = False
    for line in lines:
        w = line.split()
        if w[0] == "R":
            recs[w[1]] = [(x[0], int(x[2:])) for x in w[2:]]
        elif w[0] == "F":
            files.append(w)
        elif w[0] == "T":
            table = True
        elif w[0] == "C" and w[1] == "start":
            f = next(f for f in files if f[1] == w[2][2:])
            k = [f[6], *(a.split(":")[0] for a in f[7].split(","))][int(w[4][2:])]
            starts[k].add(int(w[5][2:]))
        elif w[0] == "C":
            for a in w[2:]:
                if a[:4] == "rec:":
                    lens[a.split(":")[1]].add(int(a.split(":")[2]))

    def dash(s):
        return s.replace("_", "-")

    o = ["IDENTIFICATION DIVISION.", "PROGRAM-ID. PROG.", "ENVIRONMENT DIVISION.", "INPUT-OUTPUT SECTION.", "FILE-CONTROL."]
    tot = {r: sum(size(*x) for x in f) for r, f in recs.items()}
    for f in files:
        path, i = bytes.fromhex(f[2]).decode(), f[1][1:]
        s = f"SELECT {'OPTIONAL ' * int(f[11])}{f[1]} ASSIGN TO " + (f"nm{i}" if f[13] == "1" else f'"{path}"')
        if path == "SORTWK":
            o.append(s + ".")
            continue
        s += {"line": " ORGANIZATION LINE SEQUENTIAL", "sequential": " ORGANIZATION SEQUENTIAL", "indexed": " ORGANIZATION INDEXED"}[f[4]]
        s += f"\n ACCESS MODE {f[5].upper()}"
        if f[6] != "-":
            s += f"\n RECORD KEY {dash(f[6])}"
        if f[7] != "-":
            for a in f[7].split(","):
                s += f"\n ALTERNATE RECORD KEY {dash(a.split(':')[0])}" + " WITH DUPLICATES" * int(a[-1])
        o.append(s + f"\n FILE STATUS st{i}.")
    o += ["DATA DIVISION.", "FILE SECTION."]
    for f in files:
        i, r = f[1][1:], f[3]
        if bytes.fromhex(f[2]) == b"SORTWK":
            o.append(f"SD {f[1]}.")
        elif f[9] == "1":
            o.append(f"FD {f[1]} RECORD IS VARYING IN SIZE FROM {f[8]} TO {tot[r]} CHARACTERS DEPENDING ON dp{i}.")
        else:
            o.append(f"FD {f[1]}.")
        o.append(f"01 {r}.")
        for j, (k, n) in enumerate(recs[r]):
            o.append(f"   05 {r}-{j} PIC {pic(k, n)}.")
            o.append(f"   05 {r}-{j}-x REDEFINES {r}-{j} PIC X({size(k, n)}).")
            for z in starts.get(f"{r}_{j}", ()):
                if z != size(k, n):
                    o.append(f"   05 {r}-{j}-g{z} REDEFINES {r}-{j}.")
                    o.append(f"      10 {r}-{j}-s{z} PIC X({z}).")
        ls = {z for z in lens[r] if z != tot[r]} | ({int(f[8])} - {0, tot[r]} if f[9] == "0" else set())
        o += [f"01 {r}-l{z} PIC X({z})." for z in sorted(ls)]
    o.append("WORKING-STORAGE SECTION.")
    for f in files:
        i = f[1][1:]
        o += [f"01 st{i} PIC XX VALUE SPACES.", f"01 dp{i} PIC 9(4) VALUE 0.", f"01 nm{i} PIC X(30) VALUE SPACES."]
    if table:
        o += ["01 t-tab.", " 05 t-el OCCURS 6.", "  10 t-ea PIC XX.", "  10 t-eb PIC S99.", "  10 t-ec PIC S9(3) COMP-3."]
    real = [f for f in files if bytes.fromhex(f[2]) != b"SORTWK"]
    shown = [("st" + f[1][1:], 2) for f in real] + [(f[3], tot[f[3]]) for f in real] + ([("tab", 36)] if table else [])
    show = ['DISPLAY "#" ' + " ".join(n if n != "tab" else "t-tab" for n, _ in shown)]
    main, procs = [], []
    it = iter([line.split() for line in lines if line[:2] in ("V ", "C ")])

    def move(w):
        n = "t-tab" if w[1] == "tab" else dash(w[1])
        return f'MOVE X"{w[2]}" TO {n}' + ("-x" if "-" in n and n[0] == "r" else "")

    def recname(a):
        _, r, z = a.split(":")
        return r if int(z) == tot[r] else f"{r}-l{z}"

    def stmt(w):
        n, f = w[1], w[2][2:]
        if n[:5] == "open_":
            return f"OPEN {'I-O' if n[5:] == 'io' else n[5:].upper()} {f}"
        if n[:5] == "close":
            return f"CLOSE {f}" + {"close": "", "close_lock": " WITH LOCK", "close_no_rewind": " WITH NO REWIND", "close_unit": " UNIT"}[n]
        d = next(x for x in files if x[1] == f)
        if n in ("read", "read_at_end"):
            return f"READ {f} NEXT"
        if n == "read_previous":
            return f"READ {f} PREVIOUS"
        keys = [d[6], *(a.split(":")[0] for a in d[7].split(","))]
        if n == "read_key":
            return f"READ {f} KEY IS {dash(keys[int(w[3][2:])])}"
        if n == "start":
            k, z = keys[int(w[4][2:])], int(w[5][2:])
            r, j = k.split("_")
            full = size(*recs[r][int(j)])
            return f"START {f} KEY {OPS[w[3][2:]]} {dash(k)}" + (f"-s{z}" if z != full else "")
        if n in ("write", "write_or"):
            return f"WRITE {recname(w[3])}"
        if n in ("write_after", "write_before"):
            return f"WRITE {recname(w[3])} {n[6:].upper()} ADVANCING " + ("PAGE" if w[4] == "s:PAGE" else w[4][2:] + " LINES")
        if n == "rewrite":
            return f"REWRITE {recname(w[3])}"
        return f"DELETE {f} RECORD"

    for w in it:
        if w[0] == "V":
            main.append(move(w))
        elif w[1] == "sort_begin":
            s, p = w[2][2:], len(procs)
            inp, out, giving = [], [], None
            w = next(it)
            using = None
            while w[1] != "sort_file":
                if w[0] == "V":
                    inp.append(move(w))
                elif w[1] == "sort_using":
                    using = [a[2:] for a in w[3:]]
                else:
                    inp.append(f"RELEASE {recname(w[3])}")
                w = next(it)
            keys = " ".join(f"{'ASCENDING' if a == 's:asc' else 'DESCENDING'} KEY {dash(b[4:])}" for a, b in zip(w[3::2], w[4::2], strict=False))
            r = next(x for x in files if x[1] == s)[3]
            while True:
                w = next(it)
                if w[1] == "sort_giving":
                    giving = [a[2:] for a in w[3:]]
                    break
                if w[1] == "sort_end":
                    break
                out.append(f'RETURN {s} AT END DISPLAY "$" NOT AT END DISPLAY "=" {r} END-RETURN')
            t = (
                f"SORT {s} {keys} "
                + (f"USING {' '.join(using)} " if using else f"INPUT PROCEDURE IN-{p} ")
                + (f"GIVING {' '.join(giving)}" if giving else f"OUTPUT PROCEDURE OUT-{p}")
            )
            main += [t, *show]
            procs.append([f"IN-{p}.", *(inp or ["CONTINUE"]), ".", f"OUT-{p}.", *(out or ["CONTINUE"]), "."])
        elif w[1] == "sort_table":
            main += [
                "SORT t-el " + " ".join(f"{'ASCENDING' if a == 's:asc' else 'DESCENDING'} KEY t-{b[4:]}" for a, b in zip(w[4::2], w[5::2], strict=False)),
                *show,
            ]
        else:
            main += [stmt(w), *show]
    o += [
        "PROCEDURE DIVISION.",
        "DECLARATIVES.",
        *(x for f in real for x in (f"D-{f[1]} SECTION.", f"    USE AFTER ERROR PROCEDURE ON {f[1]}.", f"P-{f[1]}.", "    CONTINUE.")),
        "END DECLARATIVES.",
        "MAIN-S SECTION.",
        "MAIN-P.",
        *main,
        "STOP RUN.",
    ]
    for p in procs:
        o += p
    return "\n".join(o) + "\n", shown


def one(c):
    lines = scripts[c]
    d = f"{root}/x{c}"
    src, shown = program(lines)
    for line in lines:
        w = line.split()
        if w[0] == "DIR":
            os.makedirs(f"{d}/{w[1]}", exist_ok=True)
        if w[0] == "I":
            open(f"{d}/{w[1]}", "wb").write(b"" if w[2] == "." else bytes.fromhex(w[2]))
    open(d + "/p.cob", "w").write(src)
    r = subprocess.run(["cobc", "-x", "-free", "-w", "-o", "prog", "p.cob"], cwd=d, capture_output=True, text=True)
    if r.returncode:
        return "refused by cobc", (0, r.stderr[:300], "")
    r = subprocess.run(["./prog"], cwd=d, capture_output=True, timeout=30, stdin=subprocess.DEVNULL)
    out, at = r.stdout, 0
    # layout of the memory in the results of Java
    offs, o = {}, 0
    for line in lines:
        w = line.split()
        if w[0] == "R":
            offs[w[1]] = o
            o += sum(size(int(x[2:]) and x[0], int(x[2:])) for x in w[2:])
        elif w[0] == "X":
            offs["st" + w[1]], offs["dp" + w[1]], offs["nm" + w[1]] = o, o + 2, o + 6
            o += 36
        elif w[0] == "T":
            offs["tab"] = o
    ops = [line for line in lines if line[:2] == "C "]
    total = sum(z for _, z in shown)
    skip = ("sort_begin", "release", "sort_file", "sort_using", "sort_end")
    java = results[c]
    n = 0
    for k, line in enumerate(ops):
        u = java[k] if k < len(java) else "<end>"
        name = line.split()[1]
        if u[:2] == "77":
            return "java 77: " + u[3:], None
        mem = bytes.fromhex(u.split()[-1])
        if name == "return_":
            r0 = next(x.split()[3] for x in lines if x.startswith("F") and x.split()[1] == line.split()[2][2:])
            z = sum(size(x[0], int(x[2:])) for x in next(x for x in lines if x.startswith("R " + r0 + " ")).split()[2:])
            want = b"$\n" if u[0] == "0" else b"=" + mem[offs[r0] : offs[r0] + z] + b"\n"
            got = out[at : at + len(want)]
            at += len(want)
            if got != want:
                return "DIFFERENT", (k, line, f"gnu {got!r} java {want!r}")
            if u[0] == "0":
                pass
            continue
        if name in skip and not (name == "sort_end"):
            continue
        want = b"".join(mem[offs[m] : offs[m] + z] for m, z in shown)
        got = out[at + 1 : at + 1 + total]
        at += total + 2
        if len(got) < total:
            return "DIFFERENT", (k, line, f"gnu stopped: {r.returncode} {r.stderr[-200:]!r} java {u[:30]}")
        if got != want:
            p = 0
            diff = []
            for m, z in shown:
                if got[p : p + z] != want[p : p + z]:
                    diff.append(f"{m}: gnu {got[p : p + z]!r} java {want[p : p + z]!r}")
                p += z
            return "DIFFERENT", (k, line, "; ".join(diff)[:400])
        n += 1
    for u in java[len(ops) :]:
        if u.startswith("FILE"):
            _, p, v = u.split(" ")
            q = f"{d}/{p}"
            org = [x.split()[4] for x in lines if x.startswith("F") and bytes.fromhex(x.split()[2]).decode().replace("./", "").replace("//", "/") == p]
            if "indexed" in org:
                continue
            w = "=" + open(q, "rb").read().hex() if os.path.exists(q) else "none"
            if w != v:
                return "DIFFERENT", (len(ops), "file " + p, f"gnu {w} java {v}")
    return "identical", n


scripts, results = load(script), load(results)
with ThreadPoolExecutor(4) as ex:
    res = list(zip(scripts, ex.map(one, scripts), strict=False))
n = collections.Counter(r[0] for _, r in res)
print(len(res), "cases", dict(n), "steps", sum(r[1] for _, r in res if r[0] == "identical"))
k = 0
for c, r in res:
    if r[0] in ("DIFFERENT", "refused by cobc"):
        k += 1
        if k <= 14:
            print(" case", c, *[str(x).replace("\n", " | ") for x in r[1]])
