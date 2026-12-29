"""STRING whose sources share bytes with the field that it writes, such as STRING X(1:4) "-" X(5:2) INTO X."""

from __future__ import annotations

from cobolean.parser.state import ParserState
from cobolean.parser.trees import loads
from cobolean.source import Unsupported


class StringOverlapParser(ParserState):
    """GnuCOBOL reads each source once the ones before it are written. A source that shares bytes with the target is read into
    a hidden field, after a STRING of the sources before it: the whole STRING then writes the same bytes again."""

    def read_in_turn(self, out: list[tuple], target: tuple, write: tuple, parts: list[tuple], ln: int) -> list[tuple]:
        """The parts of the STRING `write`, a function of the runtime and its first arguments, once `out` holds what must
        come before it. `parts`: each source, then its delimiter."""
        read = list(parts)
        shared = [self.shared_with(target, source, ln) for source in parts[::2]]
        for k in range(0, len(parts), 2):
            shares = shared[k // 2]
            if not shares:
                continue
            if not any(shared[1:]) and (self.same_start(target, parts[0]) or parts[0][0] == "prim" and parts[0][1] != "part"):
                continue  # GnuCOBOL calls the function of the first source before it writes anything
            size = max(self.by_name()[x[2]].size for x in shares)
            if self.ibm or len(shares) > 1 or parts[k][:1] == ("prim",) and parts[k][1] not in ("part", "trim", "trim_left", "trim_right"):
                raise Unsupported("overlapping fields", ln)
            if k:
                out.append(("eff", write[0], (*write[1], *read[:k])))
            n, copy = self.hidden("string length", ("num", 9, 0, False, "comp5")), self.hidden("string source", ("text", size))
            out.append(("assign", "move", n.name, (), ("prim", "length", (parts[k],))))
            out.append(("assign", "raw", copy.name, (), parts[k]))
            read[k] = ("prim", "part", (("load", "text", copy.name, ()), ("num", 1, 0), ("load", "value", n.name, ())))
        return read

    def shared_with(self, target: tuple, source: tuple, ln: int) -> list[tuple]:
        """The fields of a source that are sure to share bytes with the target. Refused if one of the others may."""
        where = self.area(target)
        shares = [x for x in loads(source) if where and (a := self.area(x)) and self.overlap(where, a)]
        self.apart([target], [x for x in loads(source) if x not in shares], ln)
        return shares

    @staticmethod
    def same_start(target: tuple, source: tuple) -> bool:
        """Copied onto itself, the first source does not change."""
        if source[:2] == ("prim", "part") and source[2][1] == ("num", 1, 0):
            source = source[2][0]
        return source[:2] == ("load", "text") and source[2:] == target[2:]

    def read_before(self, out: list[tuple], source: tuple, delimiters: list[tuple], into: list[tuple]) -> tuple:
        """The source of UNSTRING, that its last receiving field may write over: GnuCOBOL then
        reads nothing more, except after a delimiter with ALL, that it looks for again.
        `into`: three targets for each receiving field."""
        if self.ibm or ("num", 1, 0) in delimiters or source[:2] != ("load", "text") or into[-3][2:] != source[2:]:
            return source
        item = self.by_name()[source[2]]
        if item.kind[0] not in ("text", "group"):  # GnuCOBOL loses the digits that it moves onto themselves
            return source
        copy = self.hidden("string source", ("text", item.size))
        out.append(("assign", "raw", copy.name, (), source))
        return ("load", "text", copy.name, ())
