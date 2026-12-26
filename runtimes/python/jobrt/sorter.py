"""SORT. TRUSTED: tested against its documentation, not proved, and never compared with a mainframe."""

from jobrt.catalog import Outside
from jobrt.forms import Former, cut
from jobrt.records import Records, load, number, store, written


class _Sorter(Former):
    """The keys, the choices and the sums."""

    def key(self, start, size, kind):
        if kind == "CH" or kind == "BI":
            return lambda row: cut(row, start, size)
        return lambda row: number(cut(row, start, size), kind, self.ibm)

    def chosen(self, tree, row):
        """INCLUDE and OMIT."""
        op, left, *right = tree
        if op == "not":
            return not self.chosen(left, row)
        if op in ("and", "or"):
            a = self.chosen(left, row)
            return a if a == (op == "or") else self.chosen(right[0], row)
        a, b = self.pair(left, right[0], row)
        return {"eq": a == b, "ne": a != b, "gt": a > b, "ge": a >= b, "lt": a < b, "le": a <= b}[op]

    def pair(self, left, right, row):
        """The two sides of a comparison: numbers, or texts brought to the same length."""
        a = cut(row, left[1], left[2])
        if left[3] not in ("CH", "BI"):
            b = right[1] if right[0] == "number" else number(cut(row, right[1], right[2]), right[3], self.ibm)
            return number(a, left[3], self.ibm), b
        b = cut(row, right[1], right[2]) if right[0] == "field" else self.constant(right)
        size = max(len(a), len(b)) if right[0] == "field" else len(a)  # a constant takes the length of the field
        b = b[:size]
        fill = self.encode(" ") if left[3] == "CH" else b"\0"
        return a.ljust(size, fill), b.ljust(size, fill)

    def summed(self, total, keys, rows):
        """SUM: one record for each key, the first."""
        out, last = [], None
        for r in rows:
            k = [f(r) for f in keys]
            if out and k == last:
                if total != ["none"]:
                    out[-1] = self.added(total, out[-1], r)
            else:
                out.append(r)
                last = k
        return out

    def added(self, total, a, b):
        a = bytearray(a)
        for start, size, kind in total:
            n = number(cut(a, start, size), kind, self.ibm) + number(cut(b, start, size), kind, self.ibm)
            a[start - 1 : start - 1 + size] = written(n, size, kind, self.ibm)
        return bytes(a)


def run(step, keys, mode, include, before, total, after, limits, outputs):
    """In the order that DFSORT documents: SKIPREC, INCLUDE, STOPAFT, INREC, the sort, SUM, OUTREC, OUTFIL."""
    s = _Sorter(step)
    names = sorted(d for d in step.files if d == "SORTIN" or d.startswith("SORTIN") and d[6:].isdigit())
    if (mode == ["merge"]) == (names == ["SORTIN"]):
        raise Outside("sort: SORT reads SORTIN, and MERGE reads SORTIN01, SORTIN02...")
    parts = [load(step, d) for d in names]
    if len({(p.variable, p.lrecl) for p in parts}) != 1:
        raise Outside("sort: inputs with different records")
    bounds = dict(limits)
    getters = [(s.key(*k[:3]), k[3] == "D") for k in keys]
    if mode == ["merge"]:
        for p in parts:
            if _ordered(p.rows, getters) != p.rows:
                raise Outside("sort: MERGE of a data set that is not in order")
    records = Records([r for p in parts for r in p.rows], parts[0].variable, parts[0].lrecl)
    records.rows = records.rows[bounds.get("skiprec", 0) :]
    if include:
        records.rows = [r for r in records.rows if s.chosen(include, r)]
    if bounds.get("stopaft"):
        records.rows = records.rows[: bounds["stopaft"]]
    records = s.reformed(before, records)
    records.rows = _ordered(records.rows, getters)
    if total:
        records.rows = s.summed(total, [g for g, _ in getters], records.rows)
    records = s.reformed(after, records)
    if "SORTOUT" in step.files and not any("SORTOUT" in dds for dds, _, _ in outputs):
        store(step, step.files["SORTOUT"][0], _fitted(step.files["SORTOUT"][0], records, mode))
    for dds, chosen, form in outputs:
        some = Records([r for r in records.rows if not chosen or s.chosen(chosen, r)], records.variable, records.lrecl)
        for d in dds:
            if d not in step.files:
                raise Outside(f"sort: no DD {d}")
            store(step, step.files[d][0], s.reformed(form, some))
    return 0


def _fitted(f, records, mode):
    """DFSORT, options PAD=RC0 and TRUNC=RC0: records of fixed size take the LRECL of SORTOUT, with binary zeros at the end."""
    size = f.place.lrecl or (0 if f.created else f.entry.get("lrecl", 0))
    if not size or records.variable or mode == ["merge"] or f.entry["kind"] == "indexed" or size == records.lrecl:
        return records
    return Records([r[:size].ljust(size, b"\0") for r in records.rows], False, size)


def _ordered(rows, getters):
    """The last key first: each pass keeps the order of the equal keys."""
    rows = list(rows)
    for get, down in reversed(getters):
        rows.sort(key=get, reverse=down)
    return rows
