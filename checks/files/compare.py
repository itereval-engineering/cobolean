"""python3 compare.py reference results reference-screen screen [lean]: cases that differ. A stop of Java is accepted for the reasons below."""

import collections
import sys

SAFE = ("file opened twice",)


def cases(p):
    r = {}
    for line in open(p):
        line = line.rstrip("\n")
        if line.startswith("CASE"):
            cur = r[line.split()[1]] = []
        elif line != "END":
            cur.append(line)
    return r


def screens(p):
    """What each case wrote on the standard output."""
    return {k.decode(): v for k, _, v in (c.partition(b"\n") for c in open(p, "rb").read().split(b"\1CASE ")[1:])}


a, b = cases(sys.argv[1]), cases(sys.argv[2])
s, t = screens(sys.argv[3]), screens(sys.argv[4])
lean = "lean" in sys.argv
KIND = ("77 indexed file out of order", "77 indexed file with other alternate keys", "77 not an indexed file of cobolrt")
n = collections.Counter()
bad = []
for c in a:
    x, y = a[c], b.get(c, ["missing"])
    for i in range(max(len(x), len(y))):
        u, v = x[i] if i < len(x) else "<end>", y[i] if i < len(y) else "<end>"
        if u[:2] == "77" and v[:2] == "77":
            n["both 77"] += 1
            break
        if v[:2] == "77" and v[3:].startswith(SAFE):
            n["java 77: " + v[3:]] += 1
            break
        if lean and u[:5] == v[:5] == "FATAL":
            n["fatal"] += 1
            break
        if lean and v in ("77 invalid digits", "77 invalid packed data"):
            n["java and Python 77, sort key that Lean does not compare"] += 1
            break
        if lean and v in KIND:
            n["java and Python 77, OPEN OUTPUT over a file of another kind"] += 1
            break
        if u != v:
            bad.append((c, i, u, v))
            n["DIFFERENT"] += 1
            break
        n["steps"] += 1
    else:
        if s[c] != t.get(c):
            bad.append((c, len(x), "screen " + repr(s[c]), "screen " + repr(t.get(c))))
            n["DIFFERENT"] += 1
        else:
            n["identical to the end"] += 1
print(len(a), "cases", dict(n))
for x in bad[:6]:
    print(f" case {x[0]}, result {x[1]}\n   ref  {x[2][:220]}\n   java {x[3][:220]}")
sys.exit(bool(bad))
