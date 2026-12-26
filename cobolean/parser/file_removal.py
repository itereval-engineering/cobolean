"""DELETE FILE."""

from __future__ import annotations

from cobolean.parser.state import ParserState
from cobolean.source import Unsupported


class FileRemovalParser(ParserState):
    """DELETE FILE."""

    def delete_files(self, out: list, ln: int) -> None:
        """DELETE FILE: the status is 00, or 35 when there is no such file. The program stops if a file is open."""
        if self.ibm or self.ndecl or any(t.text == "LOCK" for t in self.t):
            raise Unsupported("DELETE FILE", ln)
        while self.is_file():
            f = self.file()
            kind, name = f["assign"]
            fields = self.p.by.get(name.upper(), []) if kind == "word" else []
            path = self.load((fields[0], (), None), "text") if fields else ("str", name)
            if name.startswith("<") or len(fields) > 1:
                raise Unsupported("DELETE FILE", ln)
            answer = self.hidden("answer", ("num", 9, 0, True, "comp5"))
            out.append(("eff", "system_routine", (("load", "ref", answer.name, ()), ("str", "DELETE FILE"), path, ("str", ""))))
            if f["status"]:
                status = self.resolve(f["status"], [], ln).name
                gone = ("cmp", "eq", ("load", "value", answer.name, ()), ("num", 0, 0))
                out.append(("if", gone, *([("assign", "raw", status, (), ("str", code))] for code in ("00", "35"))))
        self.opt("END-DELETE")

    def is_file(self) -> bool:
        t = self.peek()
        return t is not None and t.kind == "word" and t.text in self.p.files
