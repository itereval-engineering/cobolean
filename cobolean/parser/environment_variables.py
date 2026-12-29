"""The environment variables of the system: ENVIRONMENT-NAME, ENVIRONMENT-VALUE and SET ENVIRONMENT."""

from __future__ import annotations

from cobolean.parser.model import ZONED
from cobolean.parser.state import ParserState
from cobolean.parser.trees import marked
from cobolean.source import Unsupported


class EnvironmentVariableParser(ParserState):
    """Statements that name or change an environment variable."""

    def named_variable(self, out: list[tuple], name: tuple, ln: int) -> None:
        """DISPLAY name UPON ENVIRONMENT-NAME, then ACCEPT x FROM ENVIRONMENT-VALUE. GnuCOBOL keeps the name for the statements
        that follow and for the other programs, so it is refused when these two do not follow each other. A period may be
        between them if DISPLAY begins its sentence: it then ends no IF."""
        self.opt("END-DISPLAY")
        start = next(i for i in range(self.i - 1, 0, -1) if self.t[i].text == "DISPLAY")
        self.no_repetition(name, self.t[start + 1].text == "ALL", ln)
        if self.at(".") and self.t[start - 1].kind == "dot" and self.up(1) in ("ACCEPT", "DISPLAY"):
            self.next()
        accept = self.t[self.i]
        if value := self.value_given(ln):
            out.append(marked(("eff", "set_environment", (name, value)), accept))
            return
        if not self.opt("ACCEPT"):
            raise Unsupported("name of an environment variable", ln)
        r = self.ref()
        if not self.opt("FROM") or self.mnem.get(self.up(), self.up()) != "ENVIRONMENT-VALUE":
            raise Unsupported("name of an environment variable", ln)
        self.next()
        out += [marked(s, accept) for s in self.accept_environment((name,), r, ln)]

    def value_given(self, ln: int) -> tuple | None:
        """DISPLAY value UPON ENVIRONMENT-VALUE, that gives a value to the variable just named. None, and nothing read, for another statement."""
        save = self.i
        if self.opt("DISPLAY") and self.token().kind != "dot":
            every = self.at("ALL")
            v = self.value()
            if self.opt("UPON") and self.mnem.get(self.up(), self.up()) == "ENVIRONMENT-VALUE":
                self.next()
                self.opt("END-DISPLAY")
                return self.one_text(self.no_repetition(v, every, ln), ln)
        self.i = save
        return None

    def text_given(self, ln: int) -> tuple:
        """The name or the value that comes next."""
        every = self.at("ALL")
        return self.one_text(self.no_repetition(self.value(), every, ln), ln)

    def no_repetition(self, v: tuple, every: bool, ln: int) -> tuple:
        """GnuCOBOL refuses ALL (`every`) in a name and in a value."""
        if every:
            raise Unsupported("ALL in an environment variable", ln)
        return v

    def one_text(self, v: tuple, ln: int) -> tuple:
        """A name or a value: the bytes of a field, even a signed one. SPACES, ZEROS and QUOTES are one character."""
        if v[0] == "ref" and self.is_num(v[1]) and v[1][0].kind[4] not in ZONED:
            raise Unsupported("binary or packed field in an environment variable", ln)
        text = self.as_bytes(v, ln)
        return ("str", text[1]) if text[0] == "fill" else text

    def set_environment(self, out: list[tuple], ln: int) -> None:
        """SET ENVIRONMENT name TO value."""
        self.next()
        name = self.text_given(ln)
        self.need("TO")
        value = self.text_given(ln)
        if name[0] == "str" and (name[1][:3] == "COB" or name[1] == "TZ"):
            raise Unsupported("SET ENVIRONMENT of a name that changes how GnuCOBOL runs", ln)
        out.append(("eff", "set_environment", (name, value)))
