"""What a translated program asks instead of a database: cobolean-migrate answers. `asking.c` describes the messages.

A translation sends `T LENGTH SIZE...`, then the text of the command and the bytes of the values sent."""

import os
import re

from cobolrt import CobolError


class Asking:
    """The two pipes."""

    def __init__(self):
        coming, going = map(int, os.environ["COBOLEAN_CROSSING"].split(","))
        self.coming, self.going = os.fdopen(coming, "rb"), os.fdopen(going, "wb")

    def ask(self, command, values, areas):
        """See `exchange` in cobolrt.py."""
        if command.startswith("SQL DECLARE "):
            return False, [None] * len(areas)
        if not command.startswith("SQL "):
            raise CobolError("only EXEC SQL is answered here")
        text = re.sub(r" RETURN-CODE=>\d+ [\w-]+=>\d+$", "", command).encode("latin-1")
        try:
            self.going.write(" ".join(["T", str(len(text)), *(str(len(v.data)) for v in values)]).encode() + b"\n" + text + b"".join(v.data for v in values))
            self.going.flush()
        except BrokenPipeError:
            pass
        kind, *sizes = self.coming.readline().decode().split() or ["X"]
        if kind != "A" or len(sizes) != len(areas) - 1:
            raise CobolError("no answer to EXEC SQL")
        found = [None if size == "-" else self.coming.read(int(size)) for size in sizes]
        return False, [*found[:-1], None, found[-1]]  # the area before the last is RETURN-CODE, which does not change
