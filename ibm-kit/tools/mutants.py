"""Does the kit catch a wrong model? Each mutant plays a compiler that breaks one rule, and its results go through
compare.py like those of a customer. Also checks the transfer formats and incomplete files.

    python3 tools/mutants.py [--cobolean REPOSITORY]"""

import argparse
import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

K = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(K / "tools"))
from generate import Model

ASCII = "_TO_EBCDIC = _OF_EBCDIC = bytes(range(256))\n"
#: rule expected to fail -> (description, code added at the end of cobolrt.py, digit limit of the translator)
MUTANTS = [
    ("DEC", "decimals never cut in a quotient", "def quotient(a, b, d): return div(a, b)\n", None),
    ("DEC", "one decimal too many in a quotient", "_q = quotient\ndef quotient(a, b, d): return _q(a, b, d + 1)\n", None),
    ("LIM", "limit of 31 digits instead of 30", "", 31),
    ("LIM", "limit of 29 digits", "", 29),
    ("LIM", "no limit", "", 400),
    ("ARR", "ROUNDED ignored", "def _round(n, s, t): return n, s\n", None),
    (
        "ARR",
        "rounding half to even",
        "def _round(n, s, t):\n    if s <= t: return n, s\n    q, r = divmod(abs(n), 10 ** (s - t)); h = 5 * 10 ** (s - t - 1)\n"
        "    q += r > h or (r == h and q % 2); return (-q if n < 0 else q), t\n",
        None,
    ),
    ("RST", "remainder computed with the exact quotient", "def remainder(a, b, scale): return _dec(*_num(0))\n", None),
    (
        "OCT",
        "sign F instead of C in a positive COMP-3",
        "_p = _put_num\ndef _put_num(k, n):\n    b = _p(k, n)\n    if k.usage == 'zcomp3' and k.signed and n >= 0:\n"
        "        e = bytearray(b.translate(_TO_EBCDIC)); e[-1] |= 15; return bytes(e).translate(_OF_EBCDIC)\n    return b\n",
        None,
    ),
    (
        "OCT",
        "little-endian binary",
        "_p = _put_num\ndef _put_num(k, n):\n    b = _p(k, n)\n    return b[::-1] if k.usage in ('zcomp', 'zcomp5') else b\n"
        "_g = _get_num\ndef _get_num(k, b): return _g(k, b[::-1] if k.usage in ('zcomp', 'zcomp5') else b)\n",
        None,
    ),
    (
        "TRU",
        "binary not cut, TRUNC(BIN)",
        "_p = _put_num\ndef _put_num(k, n):\n    if k.usage != 'zcomp': return _p(k, n)\n"
        "    return (n % 256 ** k.size).to_bytes(k.size, 'big').translate(_OF_EBCDIC)\n"
        "_g = _get_num\ndef _get_num(k, b): return _g(k, b) if k.usage != 'zcomp' else int.from_bytes(b.translate(_TO_EBCDIC), 'big', signed=k.signed)\n",
        None,
    ),
    (
        "SGN",
        "zone C read as negative",
        "_g = _get_num\ndef _get_num(k, b):\n    v = _g(k, b)\n    return -v if k.usage == 'zdisp' and k.signed and b[-1] in _PLUS else v\n_ZONE_LAST.update({c: (-1, d) for d, c in enumerate(_PLUS)})\n",
        None,
    ),
    ("AFF", "sign displayed in front, as GnuCOBOL does", "_zoned = lambda k, v, b: _show(k, v)\n", None),
    ("AFF", "sign lost", "_z = _zoned\ndef _zoned(k, v, b): return _z(k, abs(v), _put_num(k, abs(v)))\n", None),
    (
        "EDI",
        "CR also displayed for a positive number",
        "_e = _edit_ibm\ndef _edit_ibm(p, w, n, s):\n    r = _e(p, w, n, s)\n    return r[:-2] + 'CR' if p.endswith('CR') else r\n",
        None,
    ),
    ("EDI", "asterisks replaced by spaces", "_e = _edit_ibm\ndef _edit_ibm(p, w, n, s): return _e(p, w, n, s).replace('*', ' ')\n", None),
    ("ORD", "ASCII order", "compare_ebcdic = compare\n", None),
    ("TRI", "ASCII sort", "_order = lambda b: b\n", None),
    ("HEX", "storage in ASCII", "ord_ebcdic = ord_\n", None),
    ("TXT", "JUSTIFIED RIGHT ignored", "_f = _fit\ndef _fit(v, size, right=False): return _f(v, size, False)\n", None),
    ("NUM", "text aligned to the left in a number", "_t = text_to_num\ndef text_to_num(s, i, d): return _t(s.ljust(i, '0'), i, d)\n", None),
    (
        "CHA",
        "STRING pointer shifted",
        "_s = _string\ndef _string(at, size, ptr, parts):\n    r = _s(at, size, ptr, parts); _put_int(ptr, _get_int(ptr) + 1) if ptr is not None else 0; return r\n",
        None,
    ),
    ("FON", "MOD taken for REM", "fmod = frem\n", None),
    ("GRP", "group without a sign zone", "_p = _put_num\ndef _put_num(k, n):\n    return _p(k, n) if k.usage != 'zcomp3' else _p(k, abs(n))\n", None),
    (
        "ACC",
        "ACCEPT padded with zeros on the right",
        "def accept_raw(loc):\n    l = sys.stdin.buffer.readline().rstrip(b'\\n')\n"
        "    W.ws._mem[loc.off:loc.off + loc.info.size] = l[:loc.info.size].ljust(loc.info.size, b'0')\n",
        None,
    ),
    ("CMP", "comparison without the decimals", None, None),
    ("CTL", "strict comparison in EVALUATE and PERFORM", None, None),
]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--cobolean", type=Path, default=K.parent)
    o = a.parse_args()
    sys.path.insert(0, str(o.cobolean.resolve()))
    expected = (K / "expected/COMPAT.txt").read_text(encoding="latin-1")
    blocks = {m[1]: m[0] for m in re.finditer(r"\*START (\w+)\n.*?\*END \1\n", expected, re.S)}

    def compare(content, w, *opt):
        (w / "r.txt").write_bytes(content)
        r = subprocess.run([sys.executable, str(K / "compare.py"), str(w / "r.txt"), "-o", str(w / "report"), *opt], capture_output=True, text=True)
        return r.returncode, json.loads((w / "report.json").read_text(encoding="utf-8"))

    def run_mutant(m):
        rule, name, code, digits = m
        with tempfile.TemporaryDirectory() as w:
            w = Path(w)
            out = dict(blocks)
            rt = (o.cobolean / "runtimes/python/cobolrt.py").read_text()
            (w / "cobolrt.py").write_text(rt + "\n\n" + (code or ""))
            mod = Model(o.cobolean.resolve(), "COMPAT", digits)
            for n in blocks:
                if n[1:4] != rule:
                    continue
                p, refusal = mod.analyze((K / "programs" / f"{n}.cbl").read_text())
                py = mod.translate(p)
                if rule == "CMP":
                    py = re.sub(r"(if|elif) (.*?) < ", r"\1 \2 <= ", py)
                if rule == "CTL":
                    py = py.replace(" > ", " >= ")
                (w / f"{n}.py").write_text(py)
                e = K / "programs" / f"{n}.in"
                r = subprocess.run([sys.executable, str(w / f"{n}.py")], capture_output=True, input=e.read_bytes() if e.exists() else b"", cwd=w)
                out[n] = r.stdout.decode("latin-1") + "\n"
            code, j = compare("".join(out.values()).encode("latin-1"), w, "--arith", "COMPAT")
        c = j["rules"][rule]
        others = [r for r, x in j["rules"].items() if r != rule and x["verdict"] == "contradicted"]
        return rule, name, c["different"], c["not run"], code == 1 and c["verdict"] == "contradicted" and not others

    with ThreadPoolExecutor(4) as pool:
        R = list(pool.map(run_mutant, MUTANTS))
    for r, name, d, not_run, ok in R:
        print("caught    " if ok else "NOT CAUGHT", r, f"{d:4d} differences {not_run:4d} not run  {name}")
    ok = all(x[-1] for x in R)
    formats = {
        "text": expected.encode("latin-1"),
        "CRLF": expected.replace("\n", "\r\n").encode("latin-1"),
        "ASA column": "".join(" " + l + "\n" for l in expected.split("\n")).encode("latin-1"),
        "EBCDIC, blocks of 133": "".join(l.ljust(133) for l in expected.split("\n")).encode("cp037"),
    }
    for name, b in formats.items():
        with tempfile.TemporaryDirectory() as w:
            code, j = compare(b, Path(w), "--system", "zos")
        good = code == 0 and j["arith"] == "COMPAT" and all(x["verdict"] == "verified" for x in j["rules"].values())
        print("read      " if good else "MISREAD   ", name)
        ok &= good
    extended = (K / "expected/EXTEND.txt").read_bytes()
    with tempfile.TemporaryDirectory() as w:
        code, j = compare(extended, Path(w))
    good = code == 0 and j["arith"] == "EXTEND"
    print("recognised" if good else "NO        ", "ARITH(EXTEND)")
    ok &= good
    cut_short = expected[: expected.index("*END KORD02") - 700]  # interrupted run
    with tempfile.TemporaryDirectory() as w:
        code, j = compare(cut_short.encode("latin-1"), Path(w))
    good = code == 2 and j["rules"]["ORD"]["verdict"] == "partial" and not j["differences"]
    print("reported  " if good else "MISREPORTED", "interrupted result file")
    ok &= good
    sys.exit(not ok)


if __name__ == "__main__":
    main()
