"""File statements."""

from __future__ import annotations

from typing import Any

from cobolean.parser.state import ParserState
from cobolean.source import Unsupported


class FileParser(ParserState):
    """File statements."""

    # files -----------------------------------------------------------------------------------------------
    def file(self) -> dict:
        t = self.next()
        f = self.p.files.get(t.text)
        if f is None:
            raise Unsupported("unknown name", t.line, t.text)
        return self.usable(f, t.line)  # ty: ignore[invalid-explicit-return]

    def usable(self, f: dict[str, Any], ln: int) -> dict[str, Any] | None:
        if f["rec"] is None or f["assign"] is None:
            raise Unsupported("file without record", ln)
        if f.get("issue"):
            raise f["issue"]
        if f.get("sd"):
            raise Unsupported("sort file used as a file", ln)
        self.used(f)
        if f["org"] == "relative":
            self.keep_as_indexed(f, ln)
        if f["org"] == "indexed" and "keys" not in f:
            if not f["key"]:
                raise Unsupported("INDEXED without RECORD KEY", ln)
            recs = self.file_items(f["cob"])
            f["keys"] = []
            for k in [f["key"]] + [a for a, _ in f["alt"]]:
                c = [x for x in recs if x.cob == k]
                if len(c) != 1 or c[0].dims():
                    raise Unsupported("RECORD KEY", ln)
                f["keys"].append(c[0])
        return f

    def alone(self) -> bool:
        """No other program can share an EXTERNAL file of this one."""
        return not (self.ibm or self.prefix or any(t.kind == "word" and t.text in ("CALL", "CHAIN", "LINKAGE") for t in self.t))

    def used(self, f: dict[str, Any]) -> None:
        f["used"] = True
        f["name"] = f["name"] or self.pyname(f["cob"], self.names)

    def checked(self, more: bool, before: int) -> int:
        """OPEN and CLOSE of several files: GnuCOBOL checks the errors once, after the last file (0: not here). With
        DECLARATIVES it then runs the USE procedure of each file for this only error (2). IBM checks each file (1)."""
        return 1 if self.ibm and self.ibm.checks_each_file else 0 if more else 2 if before and self.use else 1

    def s_open(self, out: list[tuple], ln: int) -> None:
        mode = None
        n = 0
        while True:
            if self.at("INPUT", "OUTPUT", "EXTEND", "I-O"):
                mode = self.next().text.lower().replace("-", "")
            elif self.peek() is not None and self.token().text in self.p.files and mode:
                f = self.file()
                if self.at("WITH") and self.up(1) == "LOCK" or self.at("SHARING"):
                    raise self.bad("OPEN WITH")
                if self.at("NO", "WITH") and "REWIND" in (self.up(1), self.up(2)):  # for a tape only
                    self.opt("WITH")
                    self.i += 2
                elif self.at("REVERSED") and not self.ibm:  # GnuCOBOL reads from the start
                    self.next()
                if self.at("NO", "WITH", "REVERSED"):
                    raise self.bad("OPEN WITH")
                if f.get("disk") and mode == "extend":
                    raise Unsupported("OPEN EXTEND of a RELATIVE file", ln)
                more = self.at("INPUT", "OUTPUT", "EXTEND", "I-O") or self.peek() is not None and self.token().text in self.p.files
                out.append(("eff", "open_" + mode, (("str", f["name"]), ("num", self.checked(more, n), 0))))
                out += self.opens_page(f, mode, ln)
                n += 1
            else:
                break
        if not n:
            raise Unsupported("syntax", ln)

    def s_close(self, out: list[tuple], ln: int) -> None:
        n = 0
        while self.peek() is not None and self.token().text in self.p.files:
            f = self.file()
            n += 1
            how = "close"
            if self.at("REEL", "UNIT"):
                self.next()
                how = "close_unit"
                if self.at("FOR", "REMOVAL") or f["org"] == "indexed":
                    raise self.bad("CLOSE WITH")
            elif self.at("WITH", "LOCK", "NO") and (self.up() != "WITH" or self.up(1) in ("LOCK", "NO")):
                self.opt("WITH")
                how = "close_lock" if self.need("LOCK", "NO").text == "LOCK" else "close_no_rewind"
                if how == "close_no_rewind":
                    self.need("REWIND")
            more = self.peek() is not None and self.token().text in self.p.files
            c = self.checked(more, n - 1)
            out.append(("eff", how, (("str", f["name"]),) + ((("num", c, 0),) if c != 1 else ())))
            out += self.forget(f)
        if not n:
            raise Unsupported("syntax", ln)
        if self.at("WITH", "REEL", "UNIT", "NO", "LOCK"):
            raise self.bad("CLOSE WITH")

    def handled(self, end: str, out: list[tuple], f: dict[str, Any], name: str, args: list, want: str, first: tuple | list = (), code: bool = True) -> tuple:
        """The statement `name(args)` with its AT END (want=END) or INVALID KEY phrases."""
        # the words of this statement only: NOT AT END after a WRITE belongs to the READ around it
        on, no = self.overflow(end, ("END", "INVALID") if end == "END-READ" else (want,))
        if (on is not None or no is not None) and self.word != want:
            on = None  # a phrase for the other class of errors never runs
        ok = list(first) + list(no or [])
        if code:
            args = args + [("num", int(on is not None), 0)]
        if on is None and not ok:
            out.append(("eff", name, tuple(args)))
            return on, ok
        test = ("test", ("prim", "at_end" if want == "END" else "invalid_key", (("str", f["name"]),)))
        out.append(("effif", name, tuple(args), ok, [("if", test, on, [])] if on else []))
        return on, ok

    def end_ahead(self) -> bool:
        k = 0
        while self.up(k) in ("NOT", "AT"):
            k += 1
        return self.up(k) == "END"

    def fits(self, target: tuple, size: int) -> bool:
        """Whether a field, whose size is known before the program runs, holds at most `size` characters."""
        n = target[2][1] if target[2] else self.present_size(target[0], target[0].line)
        return n[0] == "num" and n[1] <= size

    def into(self, f: dict, target: tuple, ln: int) -> tuple:
        """The MOVE of READ INTO and RETURN INTO. With RECORD ... DEPENDING ON, only the characters that were read move."""
        part = None
        several = f.get("sized") and (self.ibm or len(f["recs"]) > 1)
        if several or f.get("least") and f["org"] == "line":  # GnuCOBOL can then move characters left in the record too
            raise Unsupported("INTO after a record of variable size", ln)
        if f["depending"] or f.get("sized"):
            if target[2] is None and target[0].kind[0] not in ("group", "text"):
                raise Unsupported("INTO after a record of variable size", ln)
            if f.get("sd") and self.ibm:  # RETURN sets the size, and the translated program does not
                raise Unsupported("INTO after a record of variable size", ln)
            if not self.ibm and not f.get("sd") and f["org"] != "line" and self.fits(target, f["rec"].size):
                raise Unsupported("INTO a field that is not longer than a record of variable size", ln)  # GnuCOBOL moves the characters left in the record too
            if not f.get("sd"):  # GnuCOBOL: RETURN does not set the size
                part = (("num", 1, 0), ("load", "value", (f.get("sized") or self.resolve(f["depending"], [], ln)).name, ()))
        elif f["org"] != "line" and len({r.size for r in f["recs"]}) > 1 and not f.get("shorter"):
            raise Unsupported("INTO after records of several sizes", ln)
        elif not self.ibm and (target[2] is not None or target[0].mask or target[0].kind[0] not in ("group", "text")):
            if f["org"] == "line" and target[0].kind[0] == "textj":
                raise Unsupported("INTO a JUSTIFIED field from a LINE SEQUENTIAL file", ln)  # the length of the line decides
            part = (("num", 1, 0), ("num", f["rec"].size, 0))  # GnuCOBOL: the record is a text, whatever its description
        if f.get("whole") and (target[2] is not None or target[0].mask or target[0].kind[0] not in ("group", "text")):
            raise Unsupported("RECORD larger than its description", ln)
        return self.move(("ref", (f.get("whole") or f["rec"], [], part)), target, ln)

    def s_read(self, out: list[tuple], ln: int) -> None:
        f = self.file()
        way = self.next().text if self.at("NEXT", "PREVIOUS") else ""
        self.opt("RECORD")
        into = key = None
        if self.opt("INTO"):
            into = self.ref()
        while self.at("WITH", "NO", "KEPT", "LOCK", "IGNORING"):
            self.next()
        if self.opt("KEY"):
            self.opt("IS")
            key = self.ref()[0]
        if self.opt("INTO"):
            into = self.ref()
        if self.ibm and not way and f["org"] == "indexed" and f["access"] != "sequential" and self.end_ahead():
            self.p.issue(Unsupported("READ AT END without NEXT (IBM)", ln))  # GnuCOBOL reads the next record; IBM documents NEXT as required
        first = [self.into(f, into, ln)] if into is not None else []
        if f.get("disk") and key is None:
            return self.read_relative(out, f, way, first)
        F = ("str", f["name"])
        if f["org"] == "indexed" and not way and f["access"] == "dynamic" and self.end_ahead():
            way = "NEXT"  # READ ... AT END reads the next record
        if f["org"] == "indexed" and not way and f["access"] != "sequential":
            c = [i for i, x in enumerate([*f["keys"], None if self.ibm else key]) if x is key or key is None]  # GnuCOBOL finds no record for another field
            if not c or f.get("disk"):
                raise Unsupported("READ KEY", ln)
            k = c[0]
            self.handled("END-READ", out, f, "read_key", [F, ("num", k, 0)], "INVALID", first)
            return
        if key is not None and (self.ibm or f["org"] != "indexed"):  # GnuCOBOL ignores it when it reads the next record
            raise Unsupported("READ KEY", ln)
        if way == "PREVIOUS":
            if f["org"] != "indexed":
                raise Unsupported("READ PREVIOUS", ln)
            self.handled("END-READ", out, f, "read_previous", [F], "END", first)
            return
        k = len(out)
        on, _ = self.handled("END-READ", out, f, "read", [F], "END", first, code=False)
        if on is not None:
            out[k] = (out[k][0], "read_at_end", *out[k][2:])

    def record_of(self, ln: int) -> tuple | None:
        r = self.ref()
        f = next((f for f in self.p.files.values() if r[0] in f.get("recs", [])), None)
        if f is None:
            raise Unsupported("WRITE of a non-record", ln)
        return r, f

    def s_write(self, out: list[tuple], ln: int) -> None:
        r, f = self.record_of(ln)  # ty: ignore[not-iterable]
        self.usable(f, ln)
        if self.opt("FROM"):
            out.append(self.move(self.value(), r, ln))
        if f.get("disk") and not self.at("BEFORE", "AFTER"):
            self.write_relative(out, f, r[0])
            return
        args = [("str", f["name"]), self.written_part(out, f, r)]
        if self.at("BEFORE", "AFTER"):
            way = self.next().text.lower()
            self.opt("ADVANCING")
            if f["org"] == "indexed" or f["depending"] and not self.ibm:  # GnuCOBOL writes no line when the size is wrong
                raise Unsupported("WRITE ADVANCING for this file", ln)
            m = self.mnem.get(self.up(), "")
            if self.at("PAGE") or m in ("C01", "TOP", "FORMFEED"):
                self.next()
                n = ("str", "PAGE")
            else:
                n = self.operand()
                if n[0] not in ("num", "load") or n[0] == "num" and n[2]:
                    raise Unsupported("WRITE ADVANCING expression", ln)
                self.opt("LINE", "LINES")
            if "page" in f:
                return self.write_on_page(out, f, args, way, n, ln)
            out.append(("eff", "write_" + way, (*args, n)))
            self.no_page(out, f)
            return
        if "page" in f:
            return self.write_on_page(out, f, args, "before", ("num", 1, 0), ln)
        if f["org"] != "indexed" and self.page_phrase_ahead():
            out.append(("eff", "write", tuple(args)))
            return self.no_page(out, f)
        k = len(out)
        on, _ = self.handled("END-WRITE", out, f, "write", args, "INVALID", code=False)
        if on is not None:
            if f["org"] != "indexed":
                raise Unsupported("WRITE INVALID KEY", ln)
            out[k] = (out[k][0], "write_or", *out[k][2:])

    def s_rewrite(self, out: list, ln: int) -> None:
        r, f = self.record_of(ln)  # ty: ignore[not-iterable]
        self.usable(f, ln)
        if self.opt("FROM"):
            out.append(self.move(self.value(), r, ln))
        if f.get("disk"):
            self.change_relative(out, f, "REWRITE", r[0])
            return
        self.handled("END-REWRITE", out, f, "rewrite", [("str", f["name"]), ("load", "text", r[0].name, tuple(r[1]))], "INVALID")

    def s_delete(self, out: list, ln: int) -> None:
        if self.opt("FILE"):
            self.delete_files(out, ln)
            return
        f = self.file()
        self.opt("RECORD")
        if f["org"] != "indexed":
            raise Unsupported("syntax", ln)
        if f.get("disk"):
            self.change_relative(out, f, "DELETE")
            return
        self.handled("END-DELETE", out, f, "delete", [("str", f["name"])], "INVALID")

    def s_start(self, out: list, ln: int) -> None:
        self.starts += 1
        before = self.starts
        self.start_file(out, self.file(), ln)
        if self.starts != before and not self.ibm:
            raise Unsupported("START inside START", ln)  # GnuCOBOL compares the key with the relation of the inner one

    def start_file(self, out: list, f: dict[str, Any], ln: int) -> None:
        if f["org"] != "indexed":
            raise Unsupported("syntax", ln)
        if f.get("disk"):
            self.start_relative(out, f, ln)
            return
        op, k, n = "eq", 0, f["keys"][0].size
        if self.opt("KEY"):
            op = self.relop()
            if op is None or op == "ne":
                raise Unsupported("START relation", ln)
            it, subs, rm = self.ref()
            if rm:
                raise Unsupported("START relation", ln)
            c = [i for i, x in enumerate(f["keys"]) if self.offset(x) == self.offset(it) and it.size <= x.size]
            if not c or it not in self.file_items(f["cob"]):
                raise Unsupported("START key", ln)
            k, n = c[0], it.size
        if self.at("WITH", "FIRST", "LAST"):
            raise self.bad("START WITH")
        self.handled("END-START", out, f, "start", [("str", f["name"]), ("str", op), ("num", k, 0), ("num", n, 0)], "INVALID")
