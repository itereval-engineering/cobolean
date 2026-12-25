"""Replays the scripts of fuzz_files.py on cobolrt.py: directory of cobolrt.py, script, results."""

import os
import sys

sys.path.insert(0, sys.argv[1])
import cobolrt as rt
from cobolrt import CobolError, FatalError, File, Item, Num, Storage, Text

verbose = len(sys.argv) > 4


def unhex(s):
    return b"" if s == "." else bytes.fromhex(s)


def latin(s):
    return unhex(s).decode("latin-1")


def kind(k, n, ibm):
    z = "z" if ibm else ""
    return Text(n) if k == "T" else Num(n, 0, k != "D", z + {"D": "disp", "S": "disp", "B": "comp", "P": "comp3"}[k])


def arg(a, name):
    if a[:2] == "s:":
        return a[2:]
    if a[:2] == "n:":
        return int(a[2:])
    if a[:4] == "loc:":
        return getattr(rt.W.ws.ref, a[4:])[1] if name == "sort_table" else getattr(rt.W.ws.ref, a[4:])
    _, it, n = a.split(":")
    return getattr(rt.W.ws.text, it)[: int(n)]


def state():
    ws = rt.W.ws
    h = 7
    for b in ws._mem:
        h = (h * 31 + b) & 0xFFFFFFFF
    return "".join(" " + f.code for f in ws._files.values() if f.assign != "SORTWK") + f" {h}" + (" " + ws._mem.hex() if verbose else "")


out = open(sys.argv[3], "w")


def say(s):
    return print(s, file=out)


for line in open(sys.argv[2]):
    w = line.split()
    c = w[0]
    if c == "CASE":
        say(line.strip())
        if sys.stdin.seekable():  # each case reads the standard input from its start
            sys.stdin.buffer.seek(0)
        rt._Screen.flush()
        sys.stdout.buffer.write(b"\x01CASE " + w[1].encode() + b"\n")
        ibm, items, files, ready, stopped, paths = w[2] == "1", [], [], False, False, []
    elif c == "DIR":
        os.makedirs(w[1], exist_ok=True)
    elif c == "R":
        items.append(Item(w[1], children=[Item(f"{w[1]}_{i}", kind(x.split(":")[0], int(x.split(":")[1]), ibm)) for i, x in enumerate(w[2:])]))
    elif c == "X":
        items += [Item("st" + w[1], Text(2), value="  "), Item("dp" + w[1], kind("D", 4, ibm), value=0), Item("nm" + w[1], Text(30), value=" ")]
    elif c == "T":
        items.append(Item("tab", children=[Item("el", occurs=6, children=[Item("ea", Text(2)), Item("eb", kind("S", 2, ibm)), Item("ec", kind("P", 3, ibm))])]))
    elif c == "F":
        i = w[1][1:]
        files.append(
            File(
                w[1],
                latin(w[2]),
                w[3],
                org=w[4],
                access=w[5],
                key=None if w[6] == "-" else w[6],
                alt=[] if w[7] == "-" else [(k.split(":")[0], k[-1] == "1") for k in w[7].split(",")],
                varying=int(w[8]),
                depending="dp" + i if w[9] == "1" else None,
                status="st" + i if w[10] == "1" else None,
                optional=w[11] == "1",
                declared=w[12] == "1",
                assign_to="nm" + i if w[13] == "1" else None,
            )
        )
    elif c == "I":
        open(w[1], "wb").write(unhex(w[2]))
    elif c == "P":
        paths.append(w[1])
    else:
        if not ready:
            rt.W.ws, ready = Storage(items, files=files, ibm=ibm), True
        ws = rt.W.ws
        if stopped:
            if c == "END":
                say("END")
            continue
        if c == "V":
            setattr(ws.raw, w[1], latin(w[2]))
            continue
        fin, show = False, c == "END"
        try:
            if c == "C":
                r = getattr(rt, w[1])(*[arg(a, w[1]) for a in w[2:]])
                say(("0" if r is False else "1") + state())
            else:
                fin = True
        except FatalError as e:
            say(f"FATAL {e}" + state())
            stopped = fin = show = True
        except CobolError as e:
            say(f"77 {e}")
            stopped = True
        except Exception as e:
            say(f"BUG {type(e).__name__} {e}")
            stopped = True
        if fin:
            try:
                for f in ws._files.values():
                    if f.mode and f.mode != "locked":
                        rt._finish(f)
            except Exception as e:
                say(f"BUG {type(e).__name__} {e}")
                show = False
        elif stopped:
            for f in ws._files.values():
                if f.handle and f.assign[:1] != "<":
                    f.handle.close()
        if show:
            for p in paths:
                say(f"FILE {p} " + ("=" + open(p, "rb").read().hex() if os.path.exists(p) else "none"))
        if c == "END":
            say("END")
rt._Screen.flush()
