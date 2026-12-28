"""Sentences and the statements in them."""

from __future__ import annotations

from cobolean.compiler_profile import rules
from cobolean.parser.model import ENDS, VERBS
from cobolean.parser.state import ParserState
from cobolean.parser.trees import contains, flat, mark_of, marked, walk_stmts
from cobolean.source import Unsupported


class SentenceParser(ParserState):
    """Sentences and the statements in them."""

    def sentence(self, out: list) -> None:
        body = self.stmts(set())
        t = self.peek()
        if t is not None and t.kind != "dot" and not t.area_a:
            if t.text in ("IDENTIFICATION", "ID", "END") and t.kind == "word":
                out.extend(self.next_sentence(body))
                return
            self.p.issue(Unsupported("syntax", t.line, f"unexpected {t.text!r}"))
            self.next()
            while self.peek() is not None and self.token().kind != "dot" and not (self.token().kind == "word" and self.token().text in VERBS):
                self.next()
        elif t is not None and t.kind == "dot":
            self.next()
        out.extend(self.next_sentence(body))

    def next_sentence(self, body: list) -> list:
        """NEXT SENTENCE disappears where nothing is left to skip in the sentence. Elsewhere the sentence becomes the
        body of a loop of one turn, that NEXT SENTENCE leaves."""
        if not contains(body, "nextsent"):
            return body
        if not skips(body):
            return without_last_jumps(body)
        once = ("num", 1, 0)
        if not any(s[0] in ("while", "times") and contains(s, "nextsent") for s in walk_stmts(body)):
            return [("times", once, flat(body, lambda s: [("break",)] if s[0] == "nextsent" else None))]
        # inside loops of the sentence: a field tells each of them to stop
        skip = self.hidden("next-sentence", ("num", 1, 0, False, "disp"), ("num", 0, 0)).name

        def leave(s: tuple) -> list[tuple] | None:
            if s[0] == "nextsent":
                return [("assign", "move", skip, (), once), ("break",)]
            if s[0] in ("while", "times") and contains(s, "nextsent"):
                loop = tuple(flat(x, leave) if isinstance(x, list) else x for x in s)
                return [marked(loop, mark_of(s)), ("if", ("cmp", "eq", ("load", "value", skip, ()), once), [("break",)], [])]
            return None

        return [("assign", "move", skip, (), ("num", 0, 0)), ("times", once, flat(body, leave))]

    def stmts(self, stop: set[str]) -> list:
        out: list = []
        last = ""
        while True:
            t = self.peek()
            if t is None or t.kind != "word" or t.text in stop or t.text in ENDS or t.text not in VERBS:
                self.last_verb = last
                return out
            start, last = self.i, t.text
            self.p.stmts += 1
            try:
                self.stmt(out)
            except Unsupported as e:
                self.p.issue(e)
                self.next_statement(start)
            except (IndexError, KeyError, AttributeError, TypeError, ValueError):
                self.p.issue(Unsupported("syntax", t.line, "this statement is incomplete or damaged"))
                self.next_statement(start)

    def next_statement(self, start: int) -> None:
        """After a refusal, go to what follows the statement at `start`, to tell all the refusals at once."""
        self.i = max(self.i, start + 1)
        while (t := self.peek()) is not None and t.kind != "dot" and not (t.kind == "word" and (t.text in VERBS or t.text in ENDS)):
            self.i += 1

    def stmt(self, out: list) -> None:
        t = self.next()
        f = getattr(self, "s_" + t.text.lower(), None)
        if f is None:
            raise Unsupported("statement " + t.text, t.line)
        first, known = len(out), set(self.p.rules)
        self.by_zero = False
        f(out, t.line)
        out[first:] = [marked(s, t) for s in out[first:]]
        if self.ibm:
            inner = {r for r, _ in self.p.rules - known}  # the statements inside this one have their own line
            fields, indexed = self.by_name(), {f["name"] for f in self.p.files.values() if f["org"] == "indexed"}
            self.p.rules |= {(r, t.line) for s in out[first:] for r in rules(s, fields, indexed) - inner}


def skips(body: list) -> bool:
    """NEXT SENTENCE is followed by statements of the same sentence."""
    for k, s in enumerate(body):
        if contains(s, "nextsent"):
            nested = skips(s[2]) or skips(s[3]) if s[0] == "if" else s[0] != "nextsent"
            if nested or k < len(body) - 1:
                return True
    return False


def without_last_jumps(body: list) -> list:
    """The same statements without the NEXT SENTENCE that end them."""
    kept = [s for s in body if s[0] != "nextsent"]
    return [marked(("if", s[1], without_last_jumps(s[2]), without_last_jumps(s[3])), mark_of(s)) if s[0] == "if" else s for s in kept]
