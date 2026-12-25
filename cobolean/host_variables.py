"""The host variables of an SQL statement, with the indicators that say NULL. TRUSTED (part of the COBOL -> Lean translator)."""

from __future__ import annotations

import re

from cobolean.source import Unsupported

_NAME = r"[A-Za-z0-9][\w#@$-]*(?:\.[A-Za-z0-9][\w#@$-]*)?"
#: `:NAME`, then `:INDICATOR` or `INDICATOR :NAME`; what is glued to them (a third name, a subscript) is caught to be refused
HOST = re.compile(rf":\s*({_NAME})(?:\s*(?:INDICATOR\s*)?:\s*({_NAME}))?([.(][\w(]|\s+\(\s*[\w:]+\s*\))?", re.I)

LITERAL = re.compile(r"'(?:[^']|'')*'|\"(?:[^\"]|\"\")*\"")
#: statements whose fields after INTO are filled
_READS = {"SELECT", "WITH", "FETCH", "VALUES"}
#: statements that only read their fields; any other one is refused if it has one
_SENDS = {"INSERT", "UPDATE", "DELETE", "MERGE", "OPEN", "PREPARE", "EXECUTE", "CONNECT", "RELEASE", "SAVEPOINT"}
#: INTO, unless it names a table, and the words that end the list after it
_LIST = re.compile(r"(?<!INSERT )(?<!MERGE )(?<![\w-])INTO(?![\w-])|(?<![\w-])(?:FROM|WHERE|USING|WITH|FOR)(?![\w-])")


def way_of(verb: str, before: str, after: str) -> str | None:
    """Whether Db2 reads ("sent"), writes ("filled") or may do both with a host variable; None if we cannot say.

    `before` and `after`: the statement around the variable, in upper case, with one blank between words, and no literal
    nor name of a field: `:WS-FROM-STATUS` holds a word of SQL."""
    depth = before.count("(") - before.count(")")
    if verb == "CALL":
        return "both"
    if verb in _READS:
        outer = _outside_parentheses(before)
        return "filled" if not depth and (_LIST.findall(outer) or [""])[-1] == "INTO" else "sent"
    if verb == "SET":  # SET :A = ..., :B = ...; elsewhere `:B =` is a comparison
        if re.match(r"SET \(", before):
            return None
        return "filled" if not depth and re.search(r"(^SET|,) ?$", before) and re.match(r" ?=", after) else "sent"
    if verb == "GET":  # GET DIAGNOSTICS :A = ROW_COUNT; the number of a condition is read
        return "filled" if re.match(r" ?=", after) and not re.search(r"(CONDITION|EXCEPTION) ?:", before + ":") else None
    into = verb not in ("INSERT", "MERGE") and re.search(r"(?<![\w-])INTO(?![\w-])", before + after)
    return "sent" if verb in _SENDS and not into else None


def _outside_parentheses(sql: str) -> str:
    out, depth = [], 0
    for c in sql:
        depth -= c == ")"
        if depth < 1 and c not in "()":
            out.append(c)
        depth += c == "("
    return "".join(out)


def is_text(item) -> bool:
    """A group of items of level 49 is one VARCHAR."""
    return all(x.level == 49 for x in item.children)


class HostVariables:
    """The part of the parser that finds the fields named by a statement (mixed into `embedded.Outside`)."""

    def host_field(self, name: str, ln: int):
        """The field called `A` or `G.A`."""
        *group, name = name.upper().split(".")
        return self.resolve(name, group, ln)  # ty: ignore[missing-attribute]

    def host_variables(self, c, verb: str, sql: str, ln: int) -> str:
        """The statement, with the place of each host variable in the call instead of its name."""
        plain = LITERAL.sub(lambda x: "?" * len(x[0]), sql).upper()
        out, pos = [], 0
        for m in HOST.finditer(plain):
            before, after = (re.sub(r"\s+", " ", HOST.sub("?", x)) for x in (plain[: m.start()].lstrip(), plain[m.end() :]))
            way = way_of(verb, before, after)
            if way is None:
                raise Unsupported("EXEC SQL form", ln)
            out += [sql[pos : m.start()], self.host_variable(c, m, way, ln)]
            pos = m.end()
        return "".join(out) + sql[pos:]

    def host_variable(self, c, m: re.Match, way: str, ln: int) -> str:
        """One host variable or host structure of a statement, with its indicators."""

        def one(it, subs=()):
            r = ("load", "ref", it.name, subs)
            return (c.send(r) if way != "filled" else "") + (c.fill(r) if way != "sent" else "")

        if m[3]:  # Db2 takes no subscript there
            raise Unsupported("host variable with a subscript", ln, m[1])
        it = self.host_field(m[1], ln)
        if it.dims():
            raise Unsupported("table in EXEC SQL", ln, it.cob)
        null = self.host_field(m[2], ln) if m[2] else None
        if it.kind[0] == "group" and not is_text(it):
            parts = self.columns(it, null, ln)
            return ", ".join(one(x) + (f":{one(null, (('num', k, 0),))}" if null else "") for k, x in enumerate(parts, 1))
        if null is not None and (null.dims() or null.kind[0] != "num"):
            raise Unsupported("indicator that is not a number", ln, null.cob)
        return one(it) + (f":{one(null)}" if null is not None else "")

    def columns(self, it, null, ln: int) -> list:
        """The fields of a host structure, one per column; the n-th element of the indicator table goes with the n-th."""
        parts = it.children
        if any(x.occurs or x.redefines or x.kind[0] == "group" and not is_text(x) for x in parts):
            raise Unsupported("host structure", ln, it.cob)
        if null is not None and (null.kind[0] != "num" or null.dims() != [len(parts)]):
            raise Unsupported("host structure with another number of indicators", ln, null.cob)
        return parts
