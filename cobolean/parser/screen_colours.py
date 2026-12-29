"""The colours of a screen, from 0 to 7."""

from __future__ import annotations

from cobolean.embedded import Command
from cobolean.parser.state import ParserState
from cobolean.source import Unsupported


class ColourParser(ParserState):
    """FOREGROUND-COLOR and BACKGROUND-COLOR."""

    def colour(self, side: str, c: Command | None, ln: int) -> str:
        """The number of a colour: a literal, or a field. `c` is None in the SCREEN SECTION: "@" and where the field is named."""
        t = self.token()
        if t.kind == "num" and t.text.isdigit() and int(t.text) < 16:
            n = int(self.next().text)
            return str(n) if n < 8 else "7" if side == "FG" else "0"  # GnuCOBOL has no colours from 8 to 15
        start = self.i
        if not self.is_data():
            raise Unsupported("screen colour", ln)
        r = self.ref()
        if not self.is_num(r) or r[0].kind[2:4] != (0, False):
            raise Unsupported("screen colour", ln)
        return c.send(self.load(r)) if c else f"@{start}"
