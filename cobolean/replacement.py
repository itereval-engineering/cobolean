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
            out += replace_in_program(toks[seg:i], reps)
            end = i
            while end < len(toks) and toks[end].kind != "dot":
                end += 1
            reps = [] if toks[i + 1].text == "OFF" else parse_replacing(toks[i + 1 : end], t.line)
            i = seg = end + 1
            continue
        i += 1
    return out + replace_in_program(toks[seg:], reps)


def replace_in_program(ts: list[Tok], reps: list) -> list[Tok]:
    """What a REPLACE statement changes. A mark such as ==:TAG:== that touches a word gives a part of a word: it is refused."""
    marks = [a for a, _ in reps if isinstance(a, list) and len(a) > 1 and a[0].kind == "op" and a[0].text in (":", "(")]
    for i, t in enumerate(ts):
        for a in marks:
            if matches(ts, i, a):
                after = ts[i + len(a)] if i + len(a) < len(ts) else None
                if t.glued and part_of_word(ts[i - 1]) or after and after.glued and part_of_word(after):
                    raise Unsupported("REPLACE of a part of a word", t.line)
    return replace_tokens(ts, reps)


def part_of_word(t: Tok) -> bool:
    return t.kind in ("word", "num") or t.kind == "op" and t.text in ("-", ":")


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


def replace_tokens(ts: list[Tok], reps: list) -> list[Tok]:
    if not reps:
        return ts
    out, i = [], 0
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
                out += [replace(x, line=ts[i].line, area_a=ts[i].area_a, before=x.before if k else ts[i].before) for k, x in enumerate(b)]  # its comma stays
                i += len(a)
                break
        else:
            out.append(ts[i])
            i += 1
    return out
