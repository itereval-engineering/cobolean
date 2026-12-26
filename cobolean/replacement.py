"""COPY ... REPLACING and REPLACE: which tokens are replaced. TRUSTED."""

from __future__ import annotations

import re
from dataclasses import replace

from cobolean.source import Tok, Unsupported


def replaces(toks: list[Tok], i: int) -> bool:
    """Does a REPLACE statement begin at `i`?"""
    return (
        i + 1 < len(toks)
        and toks[i].kind == "word"
        and toks[i].text == "REPLACE"
        and (i == 0 or toks[i - 1].kind == "dot")
        and toks[i + 1].kind != "str"
        and toks[i + 1].text in ("==", "OFF", "LEADING", "TRAILING")
    )


def apply_replace(toks: list[Tok]) -> list[Tok]:
    """REPLACE ==a== BY ==b==. ... REPLACE OFF."""
    out: list[Tok] = []
    reps: list = []
    i = seg = 0
    while i < len(toks):
        t = toks[i]
        if replaces(toks, i):
            out += replace_tokens(toks[seg:i], reps)
            end = i
            while end < len(toks) and toks[end].kind != "dot":
                end += 1
            reps = [] if toks[i + 1].text == "OFF" else parse_replacing(toks[i + 1 : end], t.line)
            i = seg = end + 1
            continue
        i += 1
    return out + replace_tokens(toks[seg:], reps)


def parse_replacing(ts: list[Tok], line: int) -> list[tuple]:
    """[(replaced tokens, tokens put in their place)], or ((LEADING or TRAILING, part of a word), its replacement)."""

    def group(i):
        if ts[i].text == "==" and ts[i].kind == "op":
            j = i + 1
            while j < len(ts) and not (ts[j].text == "==" and ts[j].kind == "op"):
                j += 1
            return ts[i + 1 : j], j + 1
        return [ts[i]], i + 1

    reps, i = [], 0
    try:
        while i < len(ts):
            part = ""
            if ts[i].kind == "word" and ts[i].text in ("LEADING", "TRAILING"):
                part = ts[i].text
                i += 1
            a, i = group(i)
            if ts[i].text != "BY":
                raise Unsupported("COPY REPLACING", line)
            b, i = group(i + 1)
            if part:
                texts = ["".join(x.raw or x.text for x in y) for y in (a, b)]
                if not re.fullmatch(r"[\w-]+", texts[0]) or not re.fullmatch(r"[\w-]*", texts[1]) or any(x.kind not in ("word", "num", "op") for x in a + b):
                    raise Unsupported("COPY REPLACING LEADING", line)
                reps.append(((part, texts[0].upper()), texts[1]))
                continue
            reps.append((a, b))
    except IndexError:
        raise Unsupported("COPY REPLACING", line)
    if any(isinstance(a, tuple) for a, _ in reps) and any(isinstance(a, list) and len(a) > 1 for a, _ in reps):
        raise Unsupported("REPLACING of parts of words and of several words", line)  # GnuCOBOL then forgets the parts
    return reps


def text_words(t: Tok) -> list[tuple]:
    """The words that REPLACE compares: those of a PICTURE and of a decimal number are several."""
    if t.kind == "str":
        return [("str", t.text)]
    if t.kind in ("pic", "num", "sql"):
        return [("", w.upper()) for w in re.findall(r"[\w-]+|\S", t.raw or t.text)]
    return [("", t.text)]


def matches(ts: list[Tok], i: int, a: list[Tok]) -> bool:
    """The tokens `a` are at the place `i`. Refuses the cases where only a part of a token would be replaced."""
    wanted = [w for x in a for w in text_words(x)]
    found, j = [], i
    while j < len(ts) and len(found) < len(wanted):
        found += text_words(ts[j])
        j += 1
    if not wanted:
        return False
    first = text_words(ts[i])
    for k in range(1, len(first)):  # `5` in PIC 9(5)
        rest = first[k : k + len(wanted)]
        if rest == wanted[: len(rest)]:
            raise Unsupported("REPLACING a part of a PICTURE or of a number", ts[i].line)
    same = found[: len(wanted)]
    if [(k, w.upper()) for k, w in same] != [(k, w.upper()) for k, w in wanted]:
        return False
    if len(found) != len(wanted):
        raise Unsupported("REPLACING a part of a PICTURE or of a number", ts[i].line)
    if same != wanted or [x.quote for x in ts[i:j] if x.kind == "str"] != [x.quote for x in a if x.kind == "str"]:
        raise Unsupported("REPLACING a literal written otherwise", ts[i].line)
    return True


def started(ts: list[Tok], i: int, a: list[Tok]) -> bool:
    """`a` begins before the place `i` and goes on until it: GnuCOBOL may then miss another replacement."""
    return any([x.text for x in ts[k:i]] == [x.text for x in a[: i - k]] for k in range(max(0, i - len(a) + 1), i))


def repeated(t: Tok, reps: list) -> Tok:
    """A PICTURE whose repeat factor is a mark, as in X(:SIZE:), with the number that replaces it."""
    for a, b in reps:
        if isinstance(a, list) and [x.text for x in a[::2]] == [":", ":"] and [x.kind for x in b] == ["num"] and b[0].text.isdigit():
            t = replace(t, text=t.text.replace(f"(:{a[1].text}:)", f"({b[0].text})"), raw="")
    return t


def rejoined(out: list[Tok], ts: list[Tok], i: int, a: list[Tok], new: list[Tok]) -> int:
    """Puts `new` in place of the mark `a`, as ==:T:== in A-:T:-B: with what touches it, one name. The place of what follows."""
    first, last = (new[0], new[-1]) if new else (None, None)
    if first and ts[i].touches and out and out[-1].kind in ("word", "num") and first.kind in ("word", "num"):
        out[-1] = longer(out[-1], first.raw or first.text)
        new = new[1:]
    out += new
    i += len(a)
    while last and last.kind in ("word", "num") and i < len(ts) and ts[i].touches and (ts[i].kind in ("word", "num") or ts[i].text == "-"):
        out[-1] = longer(out[-1], ts[i].raw or ts[i].text)
        i += 1
    return i


def longer(t: Tok, end: str) -> Tok:
    raw = (t.raw or t.text) + end
    return replace(t, text=raw.upper(), raw=raw, kind="word")


def replace_tokens(ts: list[Tok], reps: list) -> list[Tok]:
    if not reps:
        return ts
    out, i = [], 0
    ts = [repeated(t, reps) if t.kind == "pic" else t for t in ts]
    while i < len(ts):
        for a, b in reps:
            if isinstance(a, tuple):
                t = ts[i]
                if t.kind == "word" and (t.text.startswith(a[1]) if a[0] == "LEADING" else t.text.endswith(a[1])):
                    w = b + (t.raw or t.text)[len(a[1]) :] if a[0] == "LEADING" else (t.raw or t.text)[: -len(a[1])] + b
                    out.append(replace(t, text=w.upper(), raw=w))
                    i += 1
                    break
                continue
            if matches(ts, i, a):
                if any(isinstance(q, list) and (q is not a and matches(ts, i, q) or started(ts, i, q)) for q, _ in reps):
                    raise Unsupported("REPLACING with texts that begin alike", ts[i].line)
                if ts[i].kind == "pic":  # it stays one PICTURE
                    b = [Tok("".join(x.raw or x.text for x in b).upper(), 0, "pic")] if b else []
                b = [replace(x, line=ts[i].line, area_a=ts[i].area_a, before=x.before if k else ts[i].before) for k, x in enumerate(b)]  # its comma stays
                if a[0].text == ":" and a[0].kind == "op":
                    i = rejoined(out, ts, i, a, b)
                else:
                    out += b
                    i += len(a)
                break
        else:
            out.append(ts[i])
            i += 1
    return out
