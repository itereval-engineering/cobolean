"""The symbolic map of a BMS source, as its assembly with TYPE=DSECT and LANG=COBOL writes it: the copybook of a program
that uses the map. TRUSTED, like the parser. An option that would change the layout in a way not listed here is refused."""

from __future__ import annotations

import re

from cobolean.source import Unsupported

#: attribute -> (order in the map, suffix of its byte)
ATTRIBUTES = {"COLOR": (0, "C"), "PS": (1, "P"), "HILIGHT": (2, "H"), "VALIDN": (3, "V"), "OUTLINE": (4, "U"), "SOSI": (5, "M"), "TRANSP": (6, "T")}

#: statements of the assembler that add nothing to the map; DFHMSD TYPE=FINAL ends it
_SILENT = {"DFHMSD", "EJECT", "END", "PRINT", "SPACE", "TITLE"}


def is_bms(text: str) -> bool:
    """A map is often kept among the copybooks, under any extension."""
    return re.search(r"^ ?(?:[A-Z][A-Z0-9]*)?[ \t]+DFHMSD[ \t]", text, re.M | re.I) is not None


def in_column_one(lines: list[str]) -> list[str]:
    """A source whose labels are all in column 2 was shifted by its transfer: no assembler could read it as it is."""
    macro = re.compile(r" [A-Z]\S*\s+DFHM(SD|DI|DF)\s", re.I)
    return [x[1:] for x in lines] if any(map(macro.match, lines)) and all(x[:1] in ("", " ") for x in lines) else lines


def marked(lines: list[str]) -> list[str]:
    """The mark of a continuation belongs in column 72, and an editor may move it. After a comma and blanks, one character alone is
    a mark when the next line starts like a continuation: the assembler would refuse that line for any other reading."""
    out = []
    for x, after in zip(lines, [*lines[1:], ""], strict=True):
        moved = re.fullmatch(r"([^*].*,)\s+(\S)", x.rstrip()) if x[71:72] in ("", " ") and re.match(r" {15}\S", after) else None
        out.append(moved[1].ljust(71) + moved[2] if moved and moved[1].count("'") % 2 == 0 else x)
    return out


def statements(text: str) -> list[tuple]:
    """[(line, label, operation, operands)], with the continuations joined."""
    lines, i, out = marked(in_column_one(text.replace("\r", "").expandtabs().split("\n"))), 0, []
    while i < len(lines):
        first, card = i + 1, lines[i].ljust(80)
        i += 1
        if card[0] == "*" or card[:2] == ".*" or not card[:71].strip():
            continue
        body = card[:71]
        while card[71] != " " and i < len(lines):
            card = lines[i].ljust(80)
            i += 1
            head, rest = body, card[15:71]
            quoted = head.count("'") % 2 == 1
            body = head + rest if quoted else re.sub(r"('[^']*')|(,)\s.*$", lambda m: m[1] or m[2], head.rstrip() + " ").rstrip() + rest
        m = re.match(r"(\S*)\s+(\S+)\s*(.*)", body)
        if m:
            out.append((first, m[1].upper(), m[2].upper(), m[3]))
    return out


def operands(text: str, line: int) -> dict[str, str]:
    """KEY=value of a macro; the text after the first blank outside quotes is a remark."""
    parts, now, depth, quoted, remark = [], "", 0, False, ""
    for k, c in enumerate(text):
        if c == "'":
            quoted = not quoted
        elif not quoted:
            if c == " ":
                remark = text[k:].strip()
                break
            depth += {"(": 1, ")": -1}.get(c, 0)
            if c == "," and not depth:
                parts.append(now)
                now = ""
                continue
        now += c
    # after a last comma, the operands go on with a line that is not marked as such, unless a remark ends this one
    if quoted or depth or text and not now and not remark:
        raise Unsupported("BMS operands", line)
    return {k.upper(): v if "'" in v else v.upper() for k, _, v in (p.partition("=") for p in [*parts, now] if p)}


def symbolic(text: str) -> str:
    """The COBOL structures of all the maps of a mapset."""
    mapset, maps = {}, []
    for line, label, op, rest in statements(text):
        o = operands(rest, line) if op in ("DFHMSD", "DFHMDI", "DFHMDF") else {}
        if op == "DFHMSD" and o.get("TYPE") != "FINAL":
            mapset = {"TIOAPFX": "YES", **o} if o.get("STORAGE") == "AUTO" else o  # "TIOAPFX=YES is assumed"
        elif op == "DFHMDI":
            maps.append((line, label, {**{k: v for k, v in mapset.items() if k not in ("TYPE", "BASE", "STORAGE")}, **o}, []))
        elif op == "DFHMDF":
            if not maps:
                raise Unsupported("BMS field outside a map", line)
            maps[-1][3].append((line, label, o))
        elif op not in _SILENT:
            raise Unsupported("statement in a BMS source", line, op)
    if not maps:
        raise Unsupported("BMS source without a map", 0)
    if (
        mapset.get("MODE", "OUT") != "INOUT"
        or mapset.get("LANG", "ASM") not in ("COBOL", "COBOL2")
        or "BASE" in mapset
        or any(o.get("DATA", "FIELD") != "FIELD" for o in (mapset, *(m[2] for m in maps)))
    ):
        raise Unsupported("BMS mapset other than MODE=INOUT, LANG=COBOL", 0)
    out = []
    for number, (line, name, o, fields) in enumerate(maps):
        shares = number and mapset.get("STORAGE") != "AUTO"
        out += one_map(name, o, fields, f" REDEFINES {maps[0][1]}I" if shares else "", line)
    return "\n".join(" " * 7 + x for x in out) + "\n"


#: https://www.ibm.com/docs/SSNAQ8_10.1.0/com.ibm.cics.tx.doc/reference/r_dfhmsd.html
#: "If DSATTS or MAPATTS is specified in addition to EXTATT, the attribute types are combined."
def one_map(name: str, o: dict[str, str], fields: list[tuple], over: str, line: int) -> list[str]:
    chosen = o.get("DSATTS", "") + (",COLOR,PS,HILIGHT,VALIDN" if o.get("EXTATT") == "YES" else "")
    names = [x for x in re.split(r"[(),]", chosen) if x and x != "NO"]
    if "YES" in names or any(x not in ATTRIBUTES for x in names) or not name:
        raise Unsupported("BMS attributes", line)
    marks = [m for _, m in sorted(ATTRIBUTES[x] for x in set(names))]
    prefix = ["    02  FILLER PIC X(12)."] if o.get("TIOAPFX") == "YES" else []
    into, outof = [f"01  {name}I{over}.", *prefix], [f"01  {name}O REDEFINES {name}I.", *prefix]
    for at, label, f in fields:
        if not label:
            continue
        if "GRPNAME" in f or "OCCURS" in f and not f["OCCURS"].isdigit():
            raise Unsupported("BMS option GRPNAME or OCCURS", at)
        length = f.get("LENGTH") or str(len(re.sub(r"''|&&", "x", f["INITIAL"][1:-1])) if "INITIAL" in f else "")
        if not length.isdigit():
            raise Unsupported("BMS field without LENGTH", at)
        level, gap = "02", ""
        if "OCCURS" in f:
            level, gap = "03", "    "
            into.append(f"    02  {label}D OCCURS {f['OCCURS']} TIMES.")
            outof.append(f"    02  DFHMS{at} OCCURS {f['OCCURS']} TIMES.")
        below = f"{int(level) + 1:02}"
        picture = {k: f[k].strip("'") if k in f else f"X({length})" for k in ("PICIN", "PICOUT")}
        into += [
            gap + x
            for x in (
                f"    {level}  {label}L COMP PIC S9(4).",
                f"    {level}  {label}F PICTURE X.",
                f"    {level}  FILLER REDEFINES {label}F.",
                f"      {below} {label}A PICTURE X.",
                *([f"    {level}  FILLER PICTURE X({len(marks)})."] if marks else []),
                f"    {level}  {label}I PIC {picture['PICIN']}.",
            )
        ]
        outof += [
            gap + x
            for x in (
                f"    {level}  FILLER PICTURE X(3).",
                *(f"    {level}  {label}{m} PICTURE X." for m in marks),
                f"    {level}  {label}O PIC {picture['PICOUT']}.",
            )
        ]
    return into + outof
