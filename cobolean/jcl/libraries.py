"""What IEBCOPY, IEBUPDTE and IEBGENER are asked, as z/OS DFSMSdfp Utilities documents it -> arguments for the script."""

from __future__ import annotations

import re
from collections.abc import Sequence

from cobolean.jcl.model import Refused, Value
from cobolean.jcl.sorting import statements
from cobolean.jcl.statements import inside, pieces

MEMBER = re.compile(r"[A-Z@#$][A-Z0-9@#$]{0,7}")
WORDS = {"O": "OUTDD", "I": "INDD", "M": "MEMBER"}


def _words(text: str, who: str, line: int, *allowed: str) -> dict[str, str]:
    found = {}
    for p in pieces(text, line):
        key, eq, value = p.partition("=")
        key = WORDS.get(key, key)
        if not eq or key not in allowed or key in found:
            raise Refused(f"{who} {p}", line)
        found[key] = value
    return found


def _inputs(text: str, line: int) -> list[Value]:
    """A, (A,B) or ((A,R),B): R replaces the members that are already there."""
    out: list[Value] = []
    for p in pieces(inside(text), line):
        name, *more = pieces(inside(p), line)
        if not MEMBER.fullmatch(name) or more not in ([], ["R"]):
            raise Refused(f"IEBCOPY INDD={text}", line)
        out.append([name, int(bool(more))])
    return out


def _members(text: str, line: int, plain: bool) -> list[Value]:
    """A, (A,B) or ((A,NEW,R),B)."""
    out: list[Value] = []
    for p in pieces(inside(text), line):
        name, new, replace, *more = [*pieces(inside(p), line), "", ""] if p.startswith("(") else [p, "", ""]
        if not MEMBER.fullmatch(name) or new and not MEMBER.fullmatch(new) or replace not in ("", "R") or any(more) or plain and (new or replace):
            raise Refused(f"IEBCOPY MEMBER={text}", line)
        out.append(name if plain else [name, new or name, int(replace == "R")])
    return out


def copies(control: Sequence[str], line: int) -> list[Value]:
    """IEBCOPY -> [output, [[input, replace]...], "select" or "exclude", members] for each COPY."""
    groups: list[list[Value]] = []
    for name, text in statements(control, line):
        if name in ("COPY", "C"):
            words = _words(text, "IEBCOPY", line, "OUTDD", "INDD", "LIST")
            groups.append([words.get("OUTDD", "SYSUT2"), _inputs(words.get("INDD", "SYSUT1"), line), "", []])
        elif name in ("SELECT", "S", "EXCLUDE", "E") and groups:
            way = "select" if name[0] == "S" else "exclude"
            if groups[-1][2] not in ("", way):
                raise Refused("IEBCOPY SELECT and EXCLUDE for the same COPY", line)
            found = _members(_words(text, "IEBCOPY", line, "MEMBER").get("MEMBER", ""), line, way == "exclude")
            groups[-1][2:] = [way, [*groups[-1][3], *found]]  # ty: ignore[not-iterable]
        else:
            raise Refused(f"IEBCOPY {name}", line)
    return [*groups] or [["SYSUT2", [["SYSUT1", 0]], "", []]]


def updates(control: Sequence[str], line: int) -> list[Value]:
    """IEBUPDTE -> [member, first record, end, number of the first record, increment, replace] for each ADD and REPL."""
    out: list[list[Value]] = []
    for k, record in enumerate(control):
        if not record.startswith("./"):
            if not out and record.strip():
                raise Refused("IEBUPDTE: records before ./ ADD", line)
            continue
        command, text = [*record[2:71].split(), "", ""][:2]
        if out and out[-1][2] == 0 and command != "NUMBER":
            out[-1][2] = k
        if command in ("ADD", "REPL"):
            words = _words(text, "IEBUPDTE", line, "NAME", "LIST", "LEVEL", "SOURCE")
            if not MEMBER.fullmatch(words.get("NAME", "")):
                raise Refused(f"IEBUPDTE ./ {command} without NAME", line)
            out.append([words["NAME"], k + 1, 0, 0, 0, int(command == "REPL")])
        elif command == "NUMBER" and out and out[-1][1] == k and out[-1][2] == 0:
            words = _words(text, "IEBUPDTE", line, "NEW1", "INCR")
            if not all(words.get(x, "").isdigit() for x in ("NEW1", "INCR")):
                raise Refused(f"IEBUPDTE ./ NUMBER {text}", line)
            out[-1][1], out[-1][3:5] = k + 1, [int(words["NEW1"]), int(words["INCR"])]
        elif command == "ENDUP":
            break
        else:
            raise Refused(f"IEBUPDTE ./ {command}", line)
    if not out:
        raise Refused("IEBUPDTE without ./ ADD", line)
    out[-1][2] = out[-1][2] or len(control)
    return [*out]


def fields(control: Sequence[str], line: int) -> list[Value]:
    """IEBGENER -> [fields, member]. A field: its length, where it comes from or its text, and its column in the new record."""
    found: list[Value] = []
    member = ""
    for name, text in statements(control, line):
        if name == "GENERATE":
            _words(text, "IEBGENER GENERATE", line, "MAXNAME", "MAXFLDS", "MAXGPS", "MAXLITS")
        elif name == "MEMBER" and not member and MEMBER.fullmatch(text.removeprefix("NAME=")):
            member = text.removeprefix("NAME=")
        elif name == "RECORD" and not found:
            for p in pieces(text, line):
                if not p.startswith("FIELD=("):
                    raise Refused(f"IEBGENER RECORD {p}", line)
                found.append(_field(p, line))
        else:
            raise Refused(f"IEBGENER {name} {text}", line)
    return [found, member]


def _field(text: str, line: int) -> Value:
    length, source, conversion, column, *more = [*pieces(inside(text[6:]), line), "", "", "", ""]
    if conversion or any(more) or not (length or "80").isdigit() or not (column or "1").isdigit():
        raise Refused(f"IEBGENER RECORD {text}", line)
    size = int(length or 80)
    if m := re.fullmatch(r"'((?:[^']|'')*)'", source):
        words = m.group(1).replace("''", "'")
        if len(words) != size:
            raise Refused(f"IEBGENER RECORD {text}: a text of another length", line)
        return [size, words, int(column or 1)]
    if not (source or "1").isdigit():
        raise Refused(f"IEBGENER RECORD {text}", line)
    return [size, int(source or 1), int(column or 1)]
