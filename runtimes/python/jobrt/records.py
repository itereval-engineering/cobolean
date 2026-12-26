"""The records of data sets, and the numbers that they hold. TRUSTED: tested, not proved."""

from jobrt.catalog import Outside

MARK = b"COBOLEAN"  # see _Indexed in cobolrt.py: the ranks of the alternate keys follow the records


# -- records -----------------------------------------------------------------------------------------------
class Records:
    """Records in memory. Those of variable size keep their 4-byte descriptor, which counts in the positions."""

    def __init__(self, rows, variable, lrecl):
        self.rows, self.variable, self.lrecl = rows, variable, lrecl


def _form(f):
    """recfm and lrecl of a data set, from the catalog or else from the DD statement."""
    recfm, lrecl = f.entry.get("recfm") or f.place.recfm, f.entry.get("lrecl") or f.place.lrecl
    if not lrecl:
        raise Outside(f"{f.name or 'data set'}: length of the records unknown. Add --describe {f.name or 'NAME'}=FB,80 with the real RECFM and LRECL")
    return recfm or "F", lrecl


def _split_variable(raw, header):
    rows, at = [], 0
    while at < len(raw):
        size = int.from_bytes(raw[at : at + 2], "big") - header
        if size < 0 or at + 4 + size > len(raw):
            raise Outside("record descriptor")
        rows.append((size + 4).to_bytes(2, "big") + b"\0\0" + raw[at + 4 : at + 4 + size])
        at += 4 + size
    return rows


def load_one(step, f):
    if f.entry.get("print") or f.place.mode == "sysout":
        raise Outside(f"{f.name}: a printed report, whose control characters are not modelled")
    if f.entry.get("recfm") == "L":
        raise Outside(f"{f.name}: a text file")
    if f.entry.get("absent"):
        raise Outside(f"{f.name} is not in its library")
    if f.entry["kind"] == "library":
        raise Outside(f"{f.name}: a whole library read as one file")
    raw = f.path.read_bytes()
    if f.place.mode == "dummy":
        return Records([], (f.place.recfm or "F")[0] == "V", f.place.lrecl)
    recfm, lrecl = _form(f)
    if recfm == "U":
        raise Outside(f"{f.name} has records without a form (RECFM=U)")
    if recfm[0] == "V":
        return Records(_split_variable(raw, 4 if step.job.ibm else 0), True, lrecl)
    if f.entry["kind"] == "indexed" and raw[-8:] == MARK:
        n = int.from_bytes(raw[-12:-8], "big")
        raw = raw[: (len(raw) - 12) // (lrecl + 4 * n) * lrecl]
    if len(raw) % lrecl:
        raise Outside(f"{f.name}: {len(raw)} bytes are not records of {lrecl}")
    return Records([raw[i : i + lrecl] for i in range(0, len(raw), lrecl)], False, lrecl)


def load(step, dd):
    """The records of a DD statement, its concatenation in order."""
    if dd not in step.files:
        raise Outside(f"no DD {dd}")
    parts = [load_one(step, f) for f in step.files[dd]]
    forms = {(p.variable, p.lrecl) for p, f in zip(parts, step.files[dd], strict=True) if f.place.mode != "dummy"}
    if len(forms) > 1:
        raise Outside(f"{dd}: a concatenation of data sets with different records")
    first = next((p for p, f in zip(parts, step.files[dd], strict=True) if f.place.mode != "dummy"), parts[0])
    return Records([r for p in parts for r in p.rows], first.variable, first.lrecl)


def store(step, f, records):
    """Write the records. Those of an existing data set are replaced, unless DISP=MOD."""
    if f.place.mode in ("dummy",):
        return
    if f.entry["kind"] == "indexed":
        insert(f, records, False)
        return
    if f.entry["kind"] == "library":
        raise Outside(f"{f.name}: records written to a library, without a member")
    asked = f.place.lrecl or (0 if f.created else f.entry.get("lrecl", 0))
    recfm = f.place.recfm or ("" if f.created else f.entry.get("recfm", ""))
    if asked and records.lrecl and asked != records.lrecl:
        raise Outside(f"{f.name or f.place.mode}: LRECL={asked}, and records of {records.lrecl}")
    if recfm and (recfm[0] == "V") != records.variable:
        raise Outside(f"{f.name or f.place.mode}: RECFM={recfm}, and {'variable' if records.variable else 'fixed'} records")
    rows = records.rows
    if records.variable and not step.job.ibm:
        rows = [(len(r) - 4).to_bytes(2, "big") + r[2:] for r in rows]
    if f.place.mode == "sysout":
        rows = [step.job.decode(r[4 if records.variable else 0 :]).rstrip().encode("latin-1") + b"\n" for r in records.rows]
    with open(f.path, "ab" if f.append else "wb") as h:
        h.write(b"".join(rows))
    f.entry.pop("absent", None)
    f.entry.update(kind="sequential", recfm=recfm or ("V" if records.variable else "F"), lrecl=records.lrecl or asked, print=False)


def insert(f, records, replace):
    """Add records to an indexed file, by key."""
    size, (at, n) = f.entry["lrecl"], f.entry["key"]
    if records.variable or records.rows and records.lrecl != size:
        raise Outside(f"{f.name}: records of another size than {size}")
    raw = f.path.read_bytes()
    if raw[-8:] == MARK:
        raise Outside(f"{f.name}: adding to a file whose alternate keys have been updated")
    known = {raw[i + at : i + at + n]: raw[i : i + size] for i in range(0, len(raw), size)}
    before = None
    for r in records.rows:
        key = r[at : at + n]
        if not raw and before is not None and key <= before:
            raise Outside(f"{f.name}: records out of order, or twice the same key")
        if key in known and not replace:
            raise Outside(f"{f.name}: a key that is already there")
        known[key], before = r, key
    f.path.write_bytes(b"".join(known[k] for k in sorted(known)))


# -- numbers -------------------------------------------------------------------------------------------------
def _zoned(b, ibm):
    digits = "".join(chr(48 + (c & 15)) for c in b)
    zones = {c >> 4 for c in b[:-1]}
    last = b[-1] >> 4
    if any(c & 15 > 9 for c in b) or zones - ({15} if ibm else {3}) or last not in ((12, 13, 15) if ibm else (3, 7)):
        raise Outside("sort: invalid digits in a ZD field")
    return -int(digits) if last == (13 if ibm else 7) else int(digits)


def _packed(b, ibm):
    text = b.hex()
    if not text[:-1].isdigit() or text[-1] not in "abcdef":
        raise Outside("sort: invalid digits in a PD field")
    return -int(text[:-1]) if text[-1] in "bd" else int(text[:-1])


def number(b, kind, ibm):
    """The value of a field."""
    if kind == "ZD":
        return _zoned(b, ibm)
    if kind == "PD":
        return _packed(b, ibm)
    return int.from_bytes(b, "big", signed=kind == "FI")


def written(n, size, kind, ibm):
    """The field that holds the sum. DFSORT leaves two records when it does not fit: this stops instead."""
    try:
        if kind in ("BI", "FI"):
            return n.to_bytes(size, "big", signed=kind == "FI")
    except OverflowError:
        raise Outside("sort: a total or a converted number does not fit in its field") from None
    digits = size if kind == "ZD" else 2 * size - 1
    text = str(abs(n)).rjust(digits, "0")
    if len(text) > digits:
        raise Outside("sort: a total or a converted number does not fit in its field")
    if kind == "PD":
        return bytes.fromhex(text + ("d" if n < 0 else "c"))
    if ibm:
        raw = bytearray(0xF0 + int(c) for c in text)
        raw[-1] = (0xD0 if n < 0 else 0xF0) + int(text[-1])  # ZDPRINT, the default of IBM
    else:
        raw = bytearray(text.encode("ascii"))
        raw[-1] += 0x40 if n < 0 else 0
    return bytes(raw)
