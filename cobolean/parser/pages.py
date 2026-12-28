"""Files with LINAGE: GnuCOBOL writes the blank lines that end a page and begin the next one, and counts the lines.

The file is a text file, whatever its ORGANIZATION. Each record ends with one new line; ADVANCING n adds n - 1 blank lines."""

from __future__ import annotations

from typing import Any

from cobolean.parser.relative_files import ZERO, put, value
from cobolean.parser.state import ParserState
from cobolean.source import Unsupported

ONE = ("num", 1, 0)
COUNTER = ("num", 9, 0, False, "comp5")
WHOLE = ("num", 9, 0, False, "disp")


def total(*terms: tuple) -> tuple:
    """Their sum, where the constants are added now."""
    constant = sum(t[1] for t in terms if t[0] == "num")
    others = [t for t in terms if t[0] != "num"]
    if constant or not others:
        others.append(("num", constant, 0))
    e = others[0]
    for t in others[1:]:
        e = ("add", e, t)
    return e


class PageParser(ParserState):
    """The LINAGE clause, and the statements on such a file."""

    def linage(self, f: dict[str, Any]) -> None:
        if self.ibm or self.prefix or f["org"] not in ("line", "sequential"):
            raise self.bad("FD LINAGE")
        self.next()
        self.opt("IS")
        page = {"LINES": self.lines_given(), "FOOTING": 0, "TOP": 0, "BOTTOM": 0}
        self.opt("LINES")
        while self.at("WITH", "FOOTING", "LINES", "AT", "TOP", "BOTTOM"):
            self.opt("WITH", "LINES")
            self.opt("AT")
            part = self.need("FOOTING", "TOP", "BOTTOM").text
            self.opt("AT")
            page[part] = self.lines_given()
            if part == "FOOTING" and not 1 <= page[part] <= page["LINES"]:
                raise self.bad("FD LINAGE")
        if not page["LINES"]:
            raise self.bad("FD LINAGE")
        f["page"], f["org"] = page, "line"
        f["counter"] = self.hidden("LINAGE-COUNTER", COUNTER, ZERO)
        self.p.by.setdefault("LINAGE-COUNTER", []).append(f["counter"])
        f["top"], f["blank"], f["next"], f["full"] = (
            self.hidden(f"{f['cob']}-{x}", WHOLE, ZERO) for x in ("TOP-LINES", "BLANK-LINES", "NEXT-LINE", "END-OF-PAGE")
        )

    def lines_given(self) -> int:
        t = self.next()
        if t.kind != "num" or not t.text.isdigit() or int(t.text) > 9999:
            raise Unsupported("LINAGE given by a field", t.line)
        return int(t.text)

    def opens_page(self, f: dict[str, Any], mode: str, ln: int) -> list[tuple]:
        """What follows its OPEN."""
        if "page" not in f:
            return []
        if self.use or mode not in ("output", "extend") or f["depending"] or f["varying"]:
            raise Unsupported("this use of a file with LINAGE", ln)
        return [("if", self.went_wrong(f), [], [put(f["counter"], ONE), put(f["top"], ("num", f["page"]["TOP"], 0))])]

    def went_wrong(self, f: dict[str, Any]) -> tuple:
        return ("test", ("prim", "failed", (("str", f["name"]),)))

    def end_of_page(self) -> tuple[list | None, list | None]:
        return self.overflow("END-WRITE", ("EOP", "END-OF-PAGE"))

    def page_phrase_ahead(self) -> bool:
        k = 0
        while self.up(k) in ("NOT", "AT"):
            k += 1
        return self.up(k) in ("EOP", "END-OF-PAGE")

    def no_page(self, out: list[tuple], f: dict[str, Any]) -> None:
        """The end of a WRITE in a file without LINAGE, that never comes to the end of a page."""
        _, no = self.end_of_page()
        if no:
            out.append(("if", self.went_wrong(f), [], no))

    def write_on_page(self, out: list[tuple], f: dict[str, Any], args: list[tuple], way: str, n: tuple, ln: int) -> None:
        page, here = f["page"], value(f["counter"])
        if n[0] == "load":
            kind = self.by_name()[n[2]].kind
            if n[1] != "value" or kind[0] != "num" or kind[2] or kind[3]:
                raise Unsupported("WRITE ADVANCING expression", ln)
        elif n != ("str", "PAGE") and n[1] < 0:
            raise Unsupported("WRITE ADVANCING expression", ln)
        blank, full = f["blank"], f["full"]
        margins = ("num", page["LINES"] + page["BOTTOM"] + page["TOP"], 0)
        new_page = [put(blank, ("sub", margins, here)), put(f["next"], ONE), put(full, ONE)]
        if n == ("str", "PAGE"):
            out += [*new_page[:2], put(full, ZERO)]
        else:
            there = total(here, n)
            foot = [("if", ("cmp", "ge", there, ("num", page["FOOTING"], 0)), [put(full, ONE)], [])] if page["FOOTING"] else []
            if n[0] == "num":
                extra = [put(blank, ("num", max(n[1] - 1, 0), 0))]
            else:
                extra = [("if", ("cmp", "gt", n, ZERO), [put(blank, ("sub", n, ONE))], [put(blank, ZERO)])]
            same_page = [*extra, put(f["next"], there), put(full, ZERO), *foot]
            out.append(("if", ("cmp", "gt", there, ("num", page["LINES"], 0)), new_page, same_page))
        name = args[0]
        ahead = total(value(f["top"]), value(blank)) if way == "after" else value(f["top"])
        after = ONE if way == "after" else total(value(blank), ONE)
        out.append(("if", ("cmp", "gt", ahead, ZERO), [("eff", "write_before", (name, ("str", ""), ahead))], []))
        out.append(("eff", "write_before", (*args, after)))
        on, no = self.end_of_page()
        done = [put(f["counter"], value(f["next"])), put(f["top"], ZERO)]
        if on is not None:
            done.append(("if", ("cmp", "ne", value(full), ZERO), on, no or []))
        else:
            done += no or []  # GnuCOBOL runs NOT AT EOP at the end of a page too, without AT EOP
        out.append(("if", self.went_wrong(f), [], done))
