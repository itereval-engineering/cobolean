"""Files of ORGANIZATION RELATIVE: the translation keeps them as indexed files, whose key is the number of the record.

A hidden record holds this number, then the bytes of the record of the program."""

from __future__ import annotations

from typing import Any

from cobolean.parser.model import Item
from cobolean.parser.scaled import IMPOSSIBLE
from cobolean.parser.state import ParserState
from cobolean.source import Unsupported

DIGITS = 10
ZERO = ("num", 0, 0)


def value(it: Item) -> tuple:
    return ("load", "value", it.name, ())


def text(it: Item) -> tuple:
    return ("load", "text", it.name, ())


def put(it: Item, e: tuple) -> tuple:
    return ("assign", "move", it.name, (), e)


class RelativeFileParser(ParserState):
    """Statements on the files of ORGANIZATION RELATIVE."""

    def keep_as_indexed(self, f: dict[str, Any], ln: int) -> None:
        """Gives the file its hidden record."""
        recs = f.get("recs") or []
        if not recs or f["alt"] or f["depending"] or f["varying"] or len({r.size for r in recs}) > 1 or f.get("sd"):
            raise Unsupported("RELATIVE with records of several sizes", ln)
        number = self.resolve(f["key"], [], ln) if f["key"] else None
        if number is None and f["access"] != "sequential":
            raise Unsupported("RELATIVE without RELATIVE KEY", ln)
        if number and (number.kind[0] != "num" or number.kind[2] or number.kind[3] or number.tens or number.dims() or number.section == "FILE"):
            raise Unsupported("RELATIVE KEY", ln)
        disk = Item(1, "FILLER", self.pyname(f["cob"] + "-DISK", self.names), section="FILE", size=DIGITS + recs[0].size, line=ln)
        key = Item(5, "FILLER", self.pyname(f["cob"] + "-NUMBER", self.names), ("num", DIGITS, 0, False, "disp"), parent=disk, section="FILE", size=DIGITS)
        data = Item(5, "FILLER", self.pyname(f["cob"] + "-DATA", self.names), ("text", recs[0].size), parent=disk, section="FILE", size=recs[0].size)
        disk.children = [key, data]
        area = Item(1, "FILLER", self.pyname(f["cob"] + "-AREA", self.names), ("text", recs[0].size), value=("fill", "\0"), section="FILE", size=recs[0].size)
        self.p.items[(first := min(map(self.p.items.index, recs))) : first] = [disk, area]
        self.p.all += [disk, key, data, area]
        for r in recs:
            r.redefines = area.name
        whole = ("num", DIGITS, 0, False, "disp")
        f.update(org="indexed", disk=disk, keys=[key], data=data, number=number)
        f["last"] = self.hidden("last-record", whole, ZERO)  # the last one written in sequence
        f["read"] = self.hidden("record-read", whole, ZERO)  # the last one read, 0 if there is none
        f["moved"] = self.hidden("position-lost", ("num", 1, 0, False, "disp"), ZERO)

    def forget(self, f: dict[str, Any]) -> list[tuple]:
        """After a CLOSE."""
        return [put(f[x], ZERO) for x in ("last", "read", "moved")] if f.get("disk") else []

    def number_given(self, f: dict[str, Any], least: int) -> list[tuple]:
        """Takes the number that the program gives. Under `least`, the status is not modelled: the program stops."""
        given = value(f["number"])
        return [("if", ("cmp", "lt", given, ("num", least, 0)), [put(f["moved"], IMPOSSIBLE)], []), put(f["keys"][0], given)]

    def moves_away(self, f: dict[str, Any], always: bool) -> list[tuple]:
        """GnuCOBOL: the statement may move the position from which READ NEXT goes on. The program stops if it needs it."""
        if self.ibm or f["access"] != "dynamic":
            return []
        lost = put(f["moved"], ("num", 1, 0))
        return [lost if always else ("if", ("cmp", "ne", value(f["read"]), value(f["keys"][0])), [lost], [])]

    def number_back(self, f: dict[str, Any], number: tuple) -> list[tuple]:
        """The RELATIVE KEY receives the number of the record. If it is too small, the program stops."""
        k = f["number"]
        return [put(k, ("prim", "within", (number, ("num", k.kind[1], 0))))] if k else []

    def read_relative(self, out: list[tuple], f: dict[str, Any], way: str, first: list[tuple]) -> None:
        name, key = ("str", f["name"]), f["keys"][0]
        found = [("assign", "raw", f["rec"].name, (), text(f["data"])), put(f["read"], value(key)), put(f["moved"], ZERO)]
        if way == "PREVIOUS":
            raise self.bad("READ PREVIOUS")
        if not way and f["access"] != "sequential" and not (f["access"] == "dynamic" and self.end_ahead()):
            out += [*self.number_given(f, 0), *self.moves_away(f, True)]
            self.handled("END-READ", out, f, "read_key", [name, ZERO], "INVALID", [*found, *first])
            return
        if not self.ibm and f["access"] == "dynamic":
            out.append(("if", ("cmp", "ne", value(f["moved"]), ZERO), [put(f["moved"], IMPOSSIBLE)], []))
        k = len(out)
        on, _ = self.handled("END-READ", out, f, "read", [name], "END", [*found, *self.number_back(f, value(key)), *first], code=False)
        if on is not None:
            out[k] = (out[k][0], "read_at_end", *out[k][2:])

    def write_relative(self, out: list[tuple], f: dict[str, Any], record: Item) -> None:
        key, done = f["keys"][0], []
        if f["access"] == "sequential":
            out.append(put(key, ("add", value(f["last"]), ("num", 1, 0))))
            done = [put(f["last"], value(key)), *self.number_back(f, value(key))]
        else:
            out += [*self.number_given(f, 1), *self.moves_away(f, True)]
        out.append(("assign", "raw", f["data"].name, (), text(record)))
        k = len(out)
        on, _ = self.handled("END-WRITE", out, f, "write", [("str", f["name"]), text(f["disk"])], "INVALID", done, code=False)
        if on is not None:
            out[k] = (out[k][0], "write_or", *out[k][2:])

    def change_relative(self, out: list[tuple], f: dict[str, Any], verb: str, record: Item | None = None) -> None:
        """REWRITE and DELETE."""
        by_number = f["access"] != "sequential"
        if by_number:
            out += [*self.number_given(f, 1), *self.moves_away(f, False)]
        args = [("str", f["name"])]
        if record:
            out.append(("assign", "raw", f["data"].name, (), text(record)))
            args.append(text(f["disk"]))
        k = len(out)
        self.handled("END-" + verb, out, f, verb.lower(), args, "INVALID")
        if by_number and not self.ibm:  # GnuCOBOL gives the status 00 for some records that do not exist: the program stops
            _, name, given, *rest = out[k]
            ok, failed = rest or ([], [])
            missing = ("if", ("test", ("prim", "invalid_key", (args[0],))), [put(f["moved"], IMPOSSIBLE)], [])
            out[k] = ("effif", name, (*given[:-1], ("num", 1, 0)), ok, [missing, *failed])

    def start_relative(self, out: list[tuple], f: dict[str, Any], ln: int) -> None:
        op = "eq"
        if f["number"] is None:
            raise Unsupported("RELATIVE without RELATIVE KEY", ln)
        if self.opt("KEY"):
            op = self.relop()
            if op in (None, "ne", *(("lt", "le") if self.ibm else ())) or self.ref() != (f["number"], [], None):
                raise Unsupported("START relation", ln)
        if self.at("WITH", "FIRST", "LAST"):
            raise self.bad("START WITH")
        out += self.number_given(f, 0)
        found = [put(f["read"], ZERO), put(f["moved"], ZERO)]
        self.handled("END-START", out, f, "start", [("str", f["name"]), ("str", op), ZERO, ("num", DIGITS, 0)], "INVALID", found)
