"""SAME RECORD AREA: files whose records share their bytes."""

from __future__ import annotations

from cobolean.parser.state import ParserState
from cobolean.source import Unsupported


def share_records(q: ParserState) -> None:
    """Makes the records of these files redefine the first one, once the sizes are known."""
    for names, line in q.same:
        files = [q.p.files[n] for n in names]
        records = [r for f in files for r in f.get("recs") or []]
        if len({r.size for r in records}) != 1 or any(not f.get("recs") or f["varying"] or f["depending"] for f in files):
            # GnuCOBOL then writes and reads the wrong lengths
            q.p.issue(Unsupported("SAME RECORD AREA for records of several sizes", line))
            continue
        if len({f["org"] for f in files}) > 1:
            q.p.issue(Unsupported("SAME RECORD AREA for files of several organizations", line))  # a short line shortens the other record
            continue
        first = min((f["rec"] for f in files), key=q.p.items.index)
        for r in records:
            if r is not first:
                r.redefines = first.name
