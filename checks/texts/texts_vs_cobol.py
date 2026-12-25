"""Java text library against GnuCOBOL: random calls written as COBOL statements, compiled by cobc and run.
Same case generator as texts_vs_python.py; the cases where Java stops (code 77) are not compared.

uv run python checks/texts/texts_vs_cobol.py [programs per process] [first seed]"""

import collections
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import texts_vs_python as tp
from cobolrt import ALL

PER = 60  # calls in one program
FIG = {" ": "SPACES", "0": "ZEROS", "\xff": "HIGH-VALUES", "\0": "LOW-VALUES", '"': "QUOTES"}
FUN = dict(
    upper="UPPER-CASE",
    lower="LOWER-CASE",
    reverse="REVERSE",
    trim="TRIM",
    numval="NUMVAL",
    numval_c="NUMVAL-C",
    ord_="ORD",
    char="CHAR",
    test_numval="TEST-NUMVAL",
    numval_c_error="TEST-NUMVAL-C",
    test_date="TEST-DATE-YYYYMMDD",
    integer_of_date="INTEGER-OF-DATE",
    integer_of_day="INTEGER-OF-DAY",
    date_of_integer="DATE-OF-INTEGER",
    concatenate="CONCATENATE",
)


class Skip(Exception):
    pass


def lit(s):
    if isinstance(s, ALL):
        return FIG.get(s.s) or "ALL " + lit(s.s)
    if not s:
        raise Skip
    return 'X"' + s.encode("latin-1").hex() + '"'


def pic(f):
    if f[0] in "xg":
        return f"PIC X({f[1]})"
    if f[0] == "j":
        return f"PIC X({f[1]}) JUSTIFIED RIGHT"
    if f[0] == "e":
        return "PIC " + f[1]
    _, d, s, sg, u = f
    if u == "index":
        raise Skip
    w = "S" * sg + (f"9({d - s})" if d > s else "") + (f"V9({s})" if s else "")
    return (
        f"PIC {w}"
        + dict(disp="", lead=" SIGN LEADING", sepT=" SIGN TRAILING SEPARATE", sepL=" SIGN LEADING SEPARATE", comp=" COMP", comp3=" COMP-3", comp5=" COMP-5")[u]
    )


def cobol(k, c):
    """(data lines, statements): the statements display a truth value or a number of fixed size, then the memory."""
    flags, fs, mem, op, args = c
    if flags:
        raise Skip
    data, code, texts = [], [], []
    if fs:
        data += [f"01 M{k}."]
        for i, f in enumerate(fs):
            data += [f"  05 F{k}-{i}." if f[0] == "g" else f"  05 F{k}-{i} {pic(f)}."] + ([f"    10 G{k}-{i} {pic(f)}."] if f[0] == "g" else [])
        data += [f"01 R{k} REDEFINES M{k} PIC X({len(mem)})."]
        for i in range(0, len(mem), 60):
            code.append(f'MOVE X"{mem[i : i + 60].hex()}" TO R{k}({i + 1}:{len(mem[i : i + 60])})')

    def field(s):
        """A text as a field of its size."""
        if isinstance(s, ALL):
            return lit(s)
        if not s:
            raise Skip
        texts.append(s)
        n = f"T{k}-{len(texts)}"
        data.append(f"01 {n} PIC X({len(s)}).")
        code.extend(
            [f"MOVE {lit(s)} TO {n}"] if len(s) <= 60 else [f"MOVE {lit(s[i : i + 60])} TO {n}({i + 1}:{len(s[i : i + 60])})" for i in range(0, len(s), 60)]
        )
        return n

    def ref(a):
        return f"F{k}-{a[1]}"

    def val(a):
        return a[1] if isinstance(a, tuple) else a

    def ini(b, a):
        return (f" BEFORE INITIAL {lit(b)}" if b is not None else "") + (f" AFTER INITIAL {lit(a)}" if a is not None else "")

    def truth(head, end):
        """GnuCOBOL does not take the same branch when the statement has only one of the two."""
        yes, no = "\n NOT ON OVERFLOW MOVE 'T' TO OK", "\n ON OVERFLOW MOVE 'F' TO OK"
        first, branches = [("F", yes), ("T", no), ("?", no + yes)][k % 3]
        code.extend([f"MOVE '{first}' TO OK", f"{head}{branches} {end}", "DISPLAY OK NO ADVANCING"])

    if op == "compare":
        a, b = map(field, args)
        code += [
            f"EVALUATE TRUE WHEN {a} < {b} MOVE '<' TO OK WHEN {a} > {b} MOVE '>' TO OK WHEN {a} = {b} MOVE '=' TO OK WHEN OTHER MOVE '?' TO OK END-EVALUATE",
            "DISPLAY OK NO ADVANCING",
        ]
    elif op == "part":
        code += [f"MOVE {field(args[0])}({val(args[1])}:{val(args[2])}) TO TXT", "DISPLAY TXT NO ADVANCING"]
    elif op == "overlay":
        f = field(args[0])
        v = field(args[3])
        code += [f"MOVE {v} TO {f}({val(args[1])}:{val(args[2])})", f"MOVE {f} TO TXT", "DISPLAY TXT NO ADVANCING"]
    elif op in ("upper", "lower", "reverse", "trim", "trim_left", "trim_right", "concatenate"):
        a = [field(x) for x in args]
        if any(isinstance(x, ALL) and (x.s not in FIG or op != "concatenate" and x.s != " ") for x in args):
            raise Skip
        code += [
            f"MOVE FUNCTION {FUN.get(op, 'TRIM')}({' '.join(a)}{dict(trim_left=' LEADING', trim_right=' TRAILING').get(op, '')}) TO TXT",
            "DISPLAY TXT NO ADVANCING",
        ]
    elif op == "char":
        code += [f"MOVE {args[0]} TO N18", "MOVE FUNCTION CHAR(N18) TO TXT", "DISPLAY TXT NO ADVANCING"]
    elif op == "ord_":
        code += [f"COMPUTE N18 = FUNCTION ORD({field(args[0])})", "DISPLAY N18 NO ADVANCING"]
    elif op in ("numval", "numval_c"):
        code += [f"COMPUTE NUM = FUNCTION {FUN[op]}({field(args[0])})", "DISPLAY NUM NO ADVANCING"]
    elif op == "numval_c_error":
        code += [f"COMPUTE N18 = FUNCTION {FUN[op]}({field(args[0])})", "IF N18 NOT = 0 MOVE 1 TO N18 END-IF", "DISPLAY N18 NO ADVANCING"]
    elif op == "test_numval":
        code += [f"COMPUTE N18 = FUNCTION {FUN[op]}({field(args[0])})", "DISPLAY N18 NO ADVANCING"]
    elif op in ("test_date", "integer_of_date", "integer_of_day", "date_of_integer"):
        if abs(args[0]) > 10**18:
            raise Skip
        code += [f"MOVE {args[0]} TO N18", f"COMPUTE N18 = FUNCTION {FUN[op]}(N18)", "DISPLAY N18 NO ADVANCING"]
    elif op in ("is_numeric", "is_alpha", "is_upper", "is_lower"):
        code += [
            f"IF {field(args[0])} IS {dict(is_numeric='NUMERIC', is_alpha='ALPHABETIC', is_upper='ALPHABETIC-UPPER', is_lower='ALPHABETIC-LOWER')[op]} MOVE 'T' TO OK ELSE MOVE 'F' TO OK END-IF",
            "DISPLAY OK NO ADVANCING",
        ]
    elif op == "is_class":
        if isinstance(args[0], ALL):
            raise Skip
        data.append(f"CLASS C{k} IS {' '.join(lit(c) for c in args[1])}")
        code += [f"IF {field(args[0])} IS C{k} MOVE 'T' TO OK ELSE MOVE 'F' TO OK END-IF", "DISPLAY OK NO ADVANCING"]
    elif op == "edit_text":
        if isinstance(args[0], ALL) or not set(args[1]) & set("B0/") or not set(args[1]) & set("XA"):
            raise Skip
        data.append(f"01 V{k} PIC {args[1]}.")
        code += [f"MOVE {field(args[0])} TO V{k}", f"MOVE V{k} TO TXT", "DISPLAY TXT NO ADVANCING"]
    elif op == "text_to_num":
        i, s = args[1][1], args[2][1]
        if not 0 < i + s <= 38 or isinstance(args[0], ALL):
            raise Skip
        data.append(f"01 V{k} {pic(('n', i + s, s, 1, 'disp'))}.")
        code += [f"MOVE {field(args[0])} TO V{k}", f"MOVE V{k} TO NUM", "DISPLAY NUM NO ADVANCING"]
    elif op == "unedit":
        t = args[0]
        if isinstance(t, ALL) or t not in tp.IMAGES:
            raise Skip
        data += [f"01 V{k} PIC {tp.IMAGES[t]}.", f"01 W{k} REDEFINES V{k} PIC X({len(t)})."]
        code += [f"MOVE {lit(t)} TO W{k}", f"MOVE V{k} TO NUM", "DISPLAY NUM NO ADVANCING"]
    elif op == "_put_text":
        code += [f"MOVE {field(args[1])} TO {ref(args[0])}"]
    elif op in ("string_into", "string_into_part"):
        w, rest = (f"({val(args[1])}:{val(args[2])})", args[3:]) if op[-4:] == "part" else ("", args[1:])
        parts = "".join(f"\n {field(a)} DELIMITED BY {'SIZE' if b is None else lit(b)}" for a, b in zip(rest[1::2], rest[2::2], strict=False))
        if any(isinstance(a, ALL) for a in rest[1::2]):
            raise Skip
        truth(f"STRING {parts}\n INTO {ref(args[0])}{w}" + (f" WITH POINTER {ref(rest[0])}" if rest[0] else ""), "END-STRING")
    elif op == "unstring":
        nd = args[3][1]
        d = args[4 : 4 + 2 * nd]
        into = args[4 + 2 * nd :]
        t = " OR ".join(("ALL " if a[1] else "") + lit(b) for a, b in zip(d[::2], d[1::2], strict=False))
        t = f"UNSTRING {field(args[0])}" + (f"\n DELIMITED BY {t}" if t else "") + "\n INTO"
        for a, b, x in zip(into[::3], into[1::3], into[2::3], strict=False):
            if not nd and (b or x):
                raise Skip
            t += f"\n {ref(a)}" + (f" DELIMITER IN {ref(b)}" if b else "") + (f" COUNT IN {ref(x)}" if x else "")
        truth(t + (f"\n WITH POINTER {ref(args[1])}" if args[1] else "") + (f"\n TALLYING IN {ref(args[2])}" if args[2] else ""), "END-UNSTRING")
    elif op == "inspect_tally":
        t = f"INSPECT {ref(args[0]) if isinstance(args[0], tuple) else field(args[0])} TALLYING"
        for i in range(1, len(args), 5):
            m = args[i + 1][1]
            if m == "first":
                raise Skip
            t += f"\n {ref(args[i])} FOR {m.upper()} " + ("" if args[i + 2] is None else lit(args[i + 2])) + ini(args[i + 3], args[i + 4])
        code += [t]
    elif op in ("inspect_replace", "inspect_replace_part"):
        w, rest = (f"({val(args[1])}:{val(args[2])})", args[3:]) if op[-4:] == "part" else ("", args[1:])
        t = f"INSPECT {ref(args[0])}{w} REPLACING"
        for i in range(0, len(rest), 5):
            by = rest[i + 2]
            if isinstance(by, ALL) and by.s not in FIG or rest[i + 1] is None and not isinstance(by, ALL) and len(by) > 1:
                raise Skip
            t += f"\n {rest[i][1].upper()} " + ("" if rest[i + 1] is None else lit(rest[i + 1])) + f" BY {lit(by)}" + ini(rest[i + 3], rest[i + 4])
        code += [t]
    elif op in ("inspect_convert", "inspect_convert_part"):
        w, rest = (f"({val(args[1])}:{val(args[2])})", args[3:]) if op[-4:] == "part" else ("", args[1:])
        if isinstance(rest[1], ALL) and rest[1].s not in FIG:
            raise Skip
        code += [f"INSPECT {ref(args[0])}{w} CONVERTING {lit(rest[0])} TO {lit(rest[1])}" + ini(rest[2], rest[3])]
    else:
        raise Skip
    if fs:
        code += [f"DISPLAY R{k} NO ADVANCING"]
    return data, code + ["DISPLAY X'0D0A3C3E0A' NO ADVANCING"]


def expected(c, got):
    v, mem = got.split("\t")
    t = b""
    if v[0] == "s":
        t = bytes.fromhex(v[1:]).ljust(40)[:40]
    elif v[0] == "d":
        n, s = v[1:].rstrip("i").split("/")
        n, s = int(n), int(s)
        if c[3] in ("numval", "numval_c", "text_to_num", "unedit"):
            if s > 14 or abs(n) >= 10 ** (24 + s):
                return None
            t = str(abs(n) * 10 ** max(0, 14 - s)).rjust(38, "0")
            t = ("-" if n < 0 else "+") + t[:24] + "." + t[24:]
        else:
            t = ("-" if n < 0 else "+") + str(abs(n)).rjust(18, "0")
        t = t.encode()
    elif v in ("true", "false"):
        t = v[0].upper().encode()
    elif v != "-":
        t = b"<=>"[int(v) + 1 : int(v) + 2]
    return t + bytes.fromhex(mem)


def work(task):
    seed, programs, classes = task
    g, count, bad = tp.Gen(seed), collections.Counter(), []
    cases = []
    while len(cases) < programs * PER:
        c = g.case()
        try:
            cobol(0, c)
        except Skip:
            continue
        cases.append(c)
    text = "\n".join("\t".join([c[0], ";".join(",".join(map(str, f)) for f in c[1]), c[2].hex(), c[3], *map(tp.token, c[4])]) for c in cases) + "\n"
    java = subprocess.run(["java", "-cp", classes, "cobol.TextsProbe"], input=text, capture_output=True, text=True, env=tp.JAVA_ENVIRONMENT).stdout.splitlines()
    todo = []
    for c, j in zip(cases, java, strict=False):
        if j[:2] == "77" or (e := expected(c, j)) is None:
            count[c[3], "stop"] += 1
        else:
            todo.append((c, e))

    def run(batch):
        data, code = ["01 OK PIC X.", "01 TXT PIC X(40).", "01 N18 PIC S9(18) SIGN LEADING SEPARATE.", "01 NUM PIC S9(24)V9(14)."], []
        for k, (c, _) in enumerate(batch):
            d, s = cobol(k, c)
            data += d
            code += s
        with tempfile.TemporaryDirectory() as w:
            classes = [d for d in data if d[:6] == "CLASS "]
            data = [d for d in data if d[:6] != "CLASS "]
            special = "ENVIRONMENT DIVISION.\nCONFIGURATION SECTION.\nSPECIAL-NAMES.\n" + "\n".join(classes) + ".\n" if classes else ""
            Path(w, "p.cob").write_text(
                "IDENTIFICATION DIVISION.\nPROGRAM-ID. P.\n"
                + special
                + "DATA DIVISION.\nWORKING-STORAGE SECTION.\n"
                + "\n".join(data)
                + "\nPROCEDURE DIVISION.\n"
                + "\n".join(code)
                + "\nSTOP RUN.\n"
            )
            p = subprocess.run(["cobc", "-x", "-free", "-w", "-o", "p", "p.cob"], cwd=w, capture_output=True, text=True)
            if p.returncode:
                return None, p.stderr
            r = subprocess.run([w + "/p"], capture_output=True, stdin=subprocess.DEVNULL)
            return r.stdout.split(b"\r\n<>\n"), r.stderr

    def go(batch):
        out, err = run(batch)
        if out is None or len(out) != len(batch) + 1:  # refused by cobc, or crashed: one half at a time
            if len(batch) == 1:
                count[batch[0][0][3], "refused"] += 1
                refused.append((batch[0][0], str(err)[:200]))
                return
            h = len(batch) // 2
            go(batch[:h])
            go(batch[h:])
            return
        for (c, e), o in zip(batch, out, strict=False):
            count[c[3], "same" if o == e else "DIFFERENT"] += 1
            if o != e:
                bad.append((c, e, o))

    refused = []
    for i in range(0, len(todo), PER):
        go(todo[i : i + PER])
    return count, bad, refused


if __name__ == "__main__":
    total, bad, refused = collections.Counter(), [], []
    programs, first = int((sys.argv + ["20"])[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 1
    classes = str(tp.compiled(tp.HERE / "TextsProbe.java"))
    cores = os.cpu_count()
    with ProcessPoolExecutor(cores) as ex:
        for n, b, f in ex.map(work, [(seed, programs, classes) for seed in range(first, first + cores)]):
            total.update(n)
            bad += b
            refused += f
    kinds = ["same", "stop", "refused", "DIFFERENT"]
    print(f"{'':22}" + "".join(f"{k:>11}" for k in kinds))
    for op in dict.fromkeys(tp.OPS):
        print(f"{op:22}" + "".join(f"{total[op, k]:11}" for k in kinds))
    print(f"{'total':22}" + "".join(f"{sum(v for k, v in total.items() if k[1:] == (x,)):11}" for x in kinds))
    seen = collections.Counter()
    for c, *b in bad:
        seen[c[3]] += 1
        if seen[c[3]] <= int(os.environ.get("SHOW", 4)):
            print(c[3], c[1], c[2], [x.s if isinstance(x, ALL) else x for x in c[4]], *b, sep="\n   ")
    for (op, why), n in collections.Counter((f[0][3], f[1].split("error:")[-1].strip()[:90]) for f in refused).most_common(12):
        print("refused", n, op, why)
    sys.exit(bool(bad))
