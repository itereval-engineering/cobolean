"""The operands of a DD statement -> a data set, its disposition and the form of its records."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import replace

from cobolean.jcl.model import DD, Part, Refused
from cobolean.jcl.procedures import RawDD
from cobolean.jcl.statements import Statement, inside, parameters, pieces, unquoted

#: they choose a place, a device or a cost, and change nothing in the records
NO_EFFECT = {
    *("UNIT", "SPACE", "VOL", "VOLUME", "OUTLIM", "HOLD", "FREE", "COPIES", "DEST", "DATACLAS", "STORCLAS", "MGMTCLAS", "EXPDT", "RETPD", "AVGREC"),
    *(
        "BLKSIZE",
        "DSNTYPE",
        "DSORG",
        "AMP",
        "FCB",
        "OUTPUT",
        "BUFNO",
        "DLM",
        "EATTR",
        "CHARS",
        "LGSTREAM",
        "UCS",
        "BURST",
        "FLASH",
        "MODIFY",
        "SPIN",
        "SEGMENT",
    ),
}
NAME = r"[A-Z@#$][A-Z0-9@#$-]{0,7}"
DATASET = re.compile(rf"({NAME}(?:\.{NAME})*)(?:\(([^()]*)\))?$")
#: the data set of an earlier DD statement: DSN=*.STEP.DD
Earlier = Callable[[str, int], Part]


def _disposition(text: str | None, line: int) -> tuple[str, str, str]:
    found = pieces(inside(text or ""), line)
    status, normal, abnormal = [*found, "", "", ""][:3]
    if status not in ("", "NEW", "OLD", "SHR", "MOD") or normal not in ("", "KEEP", "DELETE", "CATLG", "PASS") or len(found) > 3:
        raise Refused(f"DISP={text}", line)
    if abnormal not in ("", "KEEP", "DELETE", "CATLG"):
        raise Refused(f"DISP={text}", line)
    return status, normal, abnormal


def _named(text: str, line: int) -> dict:
    """DSN= -> the name, with the number of a generation or a member."""
    text = unquoted(text)
    if text == "NULLFILE":
        return {"kind": "dummy"}
    if text.startswith("&&"):
        if not re.fullmatch(rf"&&{NAME}(\({NAME}\))?", text):
            raise Refused(f"DSN={text}", line)
        return {"kind": "temp", "name": text[2:]}
    m = DATASET.match(text)
    if re.fullmatch(r"[A-Z@#$][A-Z0-9@#$-]*(\.[A-Z@#$][A-Z0-9@#$-]*)*(\(.*\))?", text) and any(len(q) > 8 for q in text.partition("(")[0].split(".")):
        raise Refused(f"DSN={text}: more than 8 characters between two periods, which z/OS refuses too", line)
    if not m or len(m.group(1)) > 44:
        raise Refused(f"DSN={text}", line)
    name, bracket = m.groups()
    if bracket is None:
        return {"kind": "dataset", "name": name}
    if re.fullmatch(r"[+-]?\d{1,3}", bracket):
        return {"kind": "dataset", "name": name, "generation": int(bracket)}
    if not re.fullmatch(NAME, bracket):
        raise Refused(f"DSN={text}", line)
    return {"kind": "dataset", "name": f"{name}({bracket})"}


def _form(words: dict[str, str], line: int, earlier: Earlier) -> dict:
    """RECFM and LRECL, given alone, in DCB, or by another DD statement."""
    dcb = pieces(inside(words.get("DCB", "")), line)
    given = dict(p.split("=", 1) for p in dcb if "=" in p)
    form = {}
    for place in (p for p in dcb if "=" not in p and p):
        if not place.startswith("*."):
            raise Refused(f"DCB={place}: the form of the records comes from another data set", line)
        found = earlier(place[2:], line)
        form = {"recfm": found.recfm, "lrecl": found.lrecl}
    given |= {k: words[k] for k in ("RECFM", "LRECL") if k in words}
    if "RECFM" in given:
        if not re.fullmatch(r"(F|FB|FBA|FA|V|VB|VBA|VA|FBS|FS|U)", given["RECFM"]):
            raise Refused(f"RECFM={given['RECFM']}", line)
        form["recfm"] = given["RECFM"]
    if "LRECL" in given:
        if not given["LRECL"].isdigit():
            raise Refused(f"LRECL={given['LRECL']}", line)
        form["lrecl"] = int(given["LRECL"])
    return form


def _part(s: Statement, earlier: Earlier) -> Part:
    places, words = parameters(s)
    line = s.line
    for k in words:
        if k not in NO_EFFECT and k not in ("DSN", "DSNAME", "DISP", "SYSOUT", "DCB", "RECFM", "LRECL", "LABEL", "REFDD", "DDNAME", "SYMBOLS"):
            raise Refused(f"DD parameter {k}", line)
    if "LABEL" in words and re.search(r"\b(NL|BLP|NSL|AL|IN|OUT)\b", words["LABEL"]) or "REFDD" in words:
        raise Refused("DD parameter LABEL or REFDD", line)
    form = _form(words, line, earlier)
    if "*" in places or "DATA" in places:
        return Part("inline", lines=tuple(s.data), recfm="F", lrecl=80)
    if "DUMMY" in places:
        return Part("dummy", **form)
    if [p for p in places if p]:
        raise Refused(f"DD {places[0]}", line)
    if "SYSOUT" in words:
        return Part("sysout", **form)
    status, normal, abnormal = _disposition(words.get("DISP"), line)
    name = words.get("DSN", words.get("DSNAME"))
    if name is None:  # a temporary data set that has no name
        if status not in ("", "NEW", "MOD") or normal not in ("", "DELETE"):
            if "VOL" in words or "VOLUME" in words:
                return Part("volume")
            raise Refused("DD without DSN", line)
        return Part("temp", f"#{line}", None, "NEW", "DELETE", "DELETE", **form)
    if name.startswith("*."):
        found = earlier(name[2:], line)
        _supported(found.kind, status, normal, abnormal, line)
        return Part(found.kind, found.name, found.generation, status, normal, abnormal, **({"recfm": found.recfm, "lrecl": found.lrecl} | form))  # ty: ignore[invalid-argument-type]
    named = _named(name, line)
    if named["kind"] == "dummy":
        return Part("dummy", **form)
    _supported(named["kind"], status, normal, abnormal, line, "VOL" in words or "VOLUME" in words)
    whole = status in ("", "NEW", "MOD") and "(" not in named["name"] and "generation" not in named and _directory(words, line)
    return Part(**named, status=status, normal=normal, abnormal=abnormal, **form, library=whole)


def _directory(words: dict[str, str], line: int) -> bool:
    """Whether a new data set is a library: DSORG=PO, DSNTYPE=LIBRARY, or SPACE with blocks for a directory."""
    dcb = [p for p in pieces(inside(words.get("DCB", "")), line) if p.startswith("DSORG=PO")]
    if dcb or words.get("DSORG", "").startswith("PO") or words.get("DSNTYPE", "").strip("()").split(",")[0] in ("LIBRARY", "PDS"):
        return True
    space = [*pieces(inside(words.get("SPACE", "")), line), "", ""]
    blocks = [*pieces(inside(space[1]), line), "", "", ""][2] if space[1].startswith("(") else ""
    return blocks.isdigit() and int(blocks) > 0


def cataloged(p: Part) -> Part:
    """DISP=(NEW,KEEP) without a volume: SMS catalogs the data set, and KEEP means CATLG."""
    if p.kind != "dataset" or p.status not in ("", "NEW") or "KEEP" not in (p.normal, p.abnormal):
        return p
    return replace(p, normal=p.normal.replace("KEEP", "CATLG"), abnormal=p.abnormal.replace("KEEP", "CATLG"))


def _supported(kind: str, status: str, normal: str, abnormal: str, line: int, volume: bool = True) -> None:
    """The dispositions whose effect depends on a volume are refused. Without a volume, see `cataloged`."""
    if kind == "temp":
        return
    if volume and status in ("", "NEW") and "KEEP" in (normal, abnormal):
        raise Refused("DISP=(NEW,KEEP): the data set is on a volume, without a name in the catalog", line)


def dd(raw: RawDD, earlier: Earlier) -> DD:
    """A DD statement with its concatenation."""
    line = raw.parts[0].line
    parts = tuple(_part(s, earlier) for s in raw.parts)
    if len(parts) > 1 and any(p.kind == "sysout" or p.status in ("", "NEW", "MOD") and p.kind in ("dataset", "temp") for p in parts):
        raise Refused(f"DD {raw.name}: a concatenation can only be read", line)
    return DD(raw.name, parts, line)
