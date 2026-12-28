"""Records of a file that end with a table OCCURS DEPENDING ON."""

from __future__ import annotations

from typing import Any

from cobolean.parser.model import Item, descendants
from cobolean.parser.state import ParserState
from cobolean.source import Unsupported


class VariableRecordParser(ParserState):
    """The size of such a record, when it is written."""

    def variable_records(self, f: dict[str, Any]) -> None:
        """The records of FD that end with a table OCCURS DEPENDING ON. Without RECORD ... DEPENDING ON, a hidden field holds
        the size of the record that is read or written."""
        tables = [(r, t) for r in f.get("recs") or [] for t in descendants(r) if t.odo]
        if not tables:
            return
        line = tables[0][1].line
        if f.get("sd") or f["org"] not in ("sequential", "line") or any(self.last_table(r) is not t for r, t in tables):
            raise Unsupported("OCCURS DEPENDING ON in FILE", line)
        if self.ibm and (f["org"] == "line" or f.get("cmax") and not f.get("cmin") or not self.only_read(f)):
            raise Unsupported("WRITE of a record OCCURS DEPENDING ON (IBM)", line)
        least = min(r.size - (t.occurs - t.least) * t.size for r, t in tables)
        if not least or (f.get("cmin") or least) > least:
            raise Unsupported("OCCURS DEPENDING ON in FILE", line)
        f["least"] = least
        if not f["depending"] and f["org"] == "sequential":
            f["sized"] = self.hidden(f["cob"] + "-record-size", ("num", 9, 0, True, "comp5"), ("num", 0, 0))

    def record_sizes(self, f: dict[str, Any]) -> None:
        """RECORD CONTAINS and RECORD VARYING, in an FD."""
        self.i += 1
        self.opt("IS")
        self.opt("CONTAINS")
        var = self.opt("VARYING")
        self.opt("IN")
        self.opt("SIZE")
        self.opt("FROM")
        a = b = None
        if self.token().kind == "num":
            a = int(self.next().text)
        if self.opt("TO"):
            b = int(self.next().text)
        self.opt("CHARACTERS")
        if self.opt("DEPENDING"):
            self.opt("ON")
            f["depending"] = self.next().text
        f["cmin"], f["cmax"] = (a, b) if var or b is not None else (0, a)

    def may_be_short(self, record: Item, f: dict[str, Any]) -> bool:
        """The number of occurrences can be below the smallest one, without a RECORD ... DEPENDING ON that shows it."""
        table = self.last_table(record)
        if table is None or table.odo is None:
            return False
        count = self.resolve(table.odo, table.odo_in, record.line)
        if count is self.resolve(f["depending"], [], record.line) and table.least <= f["varying"]:
            return False
        return table.least > 0 or count.kind[3]

    def written_part(self, out: list[tuple], f: dict[str, Any], r: tuple) -> tuple:
        """The characters that WRITE takes from the record: those of the present occurrences. GnuCOBOL writes the smaller of
        this size and that of RECORD ... DEPENDING ON, and refuses with status 44 a size below the smallest of the file."""
        whole = self.load(r, "text")
        if not f.get("least") or f["org"] == "line":
            return whole
        size = self.present_size(r[0], self.line)
        if f.get("sized"):
            out.append(("assign", "move", f["sized"].name, (), size))
        elif size[0] != "num" and self.may_be_short(r[0], f):  # what GnuCOBOL does with two sizes, one of them too small, is not established: the program stops
            return ("prim", "overlay", (whole, ("num", 1, 0), ("num", f["least"], 0), whole))
        return whole
