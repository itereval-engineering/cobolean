"""The new form of records in SORT: BUILD, OVERLAY and IFTHEN. TRUSTED: tested against its documentation, not proved."""

from jobrt.catalog import Outside
from jobrt.records import Records, number, written


def cut(row, start, size):
    """A field of a record, which has to be there."""
    if start - 1 + size > len(row):
        raise Outside(f"sort: field {start},{size} after the end of a record of {len(row)}")
    return row[start - 1 : start - 1 + size]


class Former:
    """`chosen`, the conditions, comes from the class that sorts."""

    def __init__(self, step):
        self.ibm, self.encode, self.decode = step.job.ibm, step.job.encode, step.job.decode

    def chosen(self, tree, row):
        """Whether a condition holds for a record."""
        raise NotImplementedError

    def constant(self, v):
        return self.encode(v[1]) if v[0] == "text" else bytes.fromhex(v[1])

    def reformed(self, form, records):
        """The records in their new form, all of the same length."""
        if not form:
            return records
        if records.variable:
            raise Outside("sort: a new form for records of variable size")
        lrecl = self.size(form, records.lrecl)
        rows = [self.changed(form, r, k).ljust(lrecl, self.encode(" ")) for k, r in enumerate(records.rows)]
        if any(len(r) != lrecl for r in rows):
            raise Outside(f"sort: a record longer than {lrecl}")
        return Records(rows, False, lrecl)

    def size(self, form, lrecl):
        """The length of the new records. With IFTHEN, that of the longest one that a clause can make."""
        way, cells, *clauses = form
        if way == "ifthen":
            longest = 0
            for when, inner in clauses[0]:
                new = self.size(inner, lrecl)
                lrecl = new if when == ["init"] else lrecl
                longest = max(longest, new) if when != ["init"] else 0
            return cells or max(longest, lrecl)
        at = longest = lrecl if way == "overlay" else 0
        at = 0
        for kind, *v in cells:
            at = v[0] - 1 if kind == "at" else at + self.width(kind, v)
            longest = max(longest, at)
        return longest

    @staticmethod
    def width(kind, v):
        """The length of an item."""
        return len(v[0]) if kind == "text" else len(v[0]) // 2 if kind == "hex" else v[1] if kind == "field" else v[-1] if kind in ("to", "edit") else v[0]

    def changed(self, form, row, k):
        """One record. IFTHEN: every INIT, then the first condition that holds, or NONE."""
        if form[0] != "ifthen":
            return self.formed(form, row, k)
        done = False
        for when, inner in form[2]:
            if when == ["init"] or not done and (when == ["none"] or self.chosen(when, row)):
                if when != ["init"] and self.counts(inner):
                    raise Outside("sort: SEQNUM under a condition")
                row, done = self.formed(inner, row, k), when != ["init"]
        return row

    @staticmethod
    def counts(form):
        """Whether the form numbers the records."""
        return any(c[0] == "count" for c in form[1])

    def formed(self, form, row, k):
        """BUILD and OVERLAY."""
        way, cells = form
        out = bytearray(row if way == "overlay" else b"")
        at = 0
        for kind, *v in cells:
            if kind == "at":
                if way == "build" and v[0] - 1 < at:
                    raise Outside(f"sort: column {v[0]} is already filled")
                at = v[0] - 1
                out += self.encode(" ") * (at - len(out))
                continue
            piece = self.piece(kind, v, row, k)
            out[at : at + len(piece)] = piece
            at += len(piece)
        return bytes(out)

    def piece(self, kind, v, row, k):
        """What an item puts in the record."""
        if kind == "field":
            return cut(row, *v)
        if kind in ("spaces", "zeros"):
            return self.encode(" ") * v[0] if kind == "spaces" else bytes(v[0])
        if kind == "count":
            size, into, start, step = v
            return written(start + k * step, size, into, self.ibm)
        if kind == "to":
            return written(self.value(cut(row, *v[:2]), v[2]), v[4], v[3], self.ibm)
        if kind == "edit":
            return self.encode(self.edited(self.value(cut(row, *v[:2]), v[2]), v[3]).rjust(v[4])[-v[4] :])
        return self.constant([kind, *v])

    def value(self, b, kind):
        """A number. UFF and SFF: the digits of a text, whatever is between them."""
        if kind not in ("UFF", "SFF"):
            return number(b, kind, self.ibm)
        text = self.decode(b)
        n = int("".join(c for c in text if c in "0123456789") or "0")
        return -n if kind == "SFF" and ("-" in text or ")" in text) else n

    @staticmethod
    def edited(n, pattern):
        """EDIT=(I,IIT.TT): blanks until the first digit that counts. A pattern without S does not show the sign."""
        digits = str(abs(n)).rjust(sum(c in "IT" for c in pattern), "0")
        if len(digits) > sum(c in "IT" for c in pattern):
            raise Outside(f"sort: {n} does not fit in EDIT=({pattern})")
        out, seen, left = "", False, iter(digits)
        for c in pattern:
            d = next(left) if c in "IT" else c
            seen = seen or c == "T" or c == "I" and d != "0"
            out += d if seen else " "
        return out
