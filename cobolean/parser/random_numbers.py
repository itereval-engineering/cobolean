"""COMPUTE with FUNCTION RANDOM in IBM mode -> a command sent to the world outside. TRUSTED (part of the COBOL -> Lean translator).

IBM gives the range of the numbers, not how they are drawn, so no translation can draw the same ones. The formula and the
values of its fields are sent as a command, `RANDOM ( ( 999 - 1 ) * RANDOM(<0) ) + 1 RESULT=>0`, and the answer fills the
field. As for SQL and CICS, the theorem holds for any answer: it does not say that the answer is the result of the formula."""

from __future__ import annotations

from cobolean.embedded import Command
from cobolean.parser.model import VERBS
from cobolean.parser.state import ParserState
from cobolean.source import Unsupported

#: functions that the outside applies to the number drawn
_WHOLE = ("INTEGER", "INTEGER-PART")


class RandomNumbersParser(ParserState):
    """The part of the parser for FUNCTION RANDOM in IBM mode."""

    def random_ahead(self) -> bool:
        """Whether the rest of the statement, up to the next verb, draws a number."""
        k = 0
        while (t := self.peek(k)) is not None and t.kind != "dot" and (t.kind != "word" or t.text not in VERBS):
            following = self.peek(k + 1)
            if t.kind == "word" and t.text == "FUNCTION" and following is not None and following.text == "RANDOM":
                return True
            k += 1
        return False

    def computed_outside(self, out: list[tuple], targets: list[tuple], ln: int) -> None:
        """The statement after `COMPUTE X =`: one field, filled with any answer."""
        (item, subscripts, part), rounded = targets[0]
        if len(targets) > 1 or rounded or part is not None or item.kind[0] != "num":
            raise Unsupported("FUNCTION RANDOM", ln)
        command = Command()
        formula = self.random_formula(command, ln)
        if self.at("ON", "SIZE", "NOT"):
            raise Unsupported("FUNCTION RANDOM", ln)
        self.opt("END-COMPUTE")
        out.append(command.effect(f"RANDOM {formula} RESULT={command.fill(('load', 'ref', item.name, tuple(subscripts)))}"))

    def random_formula(self, command: Command, ln: int) -> str:
        """Operands and operators, with `<k` in place of the k-th field."""
        text = self.random_operand(command, ln)
        while self.at("+", "-", "*", "/"):
            text += f" {self.next().text} {self.random_operand(command, ln)}"
        return text

    def random_operand(self, command: Command, ln: int) -> str:
        """A literal, a numeric field, a function of the number drawn, or a formula in parentheses, after any sign."""
        if self.at("+", "-"):
            return f"{self.next().text} {self.random_operand(command, ln)}"
        if self.opt("("):
            inside = self.random_formula(command, ln)
            self.need(")")
            return f"( {inside} )"
        if self.opt("FUNCTION"):
            name = self.next().text
            if name == "RANDOM":
                return self.random_seed(command, ln)
            if name not in _WHOLE:
                raise Unsupported("FUNCTION RANDOM", ln)
            self.need("(")
            inside = self.random_formula(command, ln)
            self.need(")")
            return f"{name}( {inside} )"
        return self.random_value(command, ln)

    def random_seed(self, command: Command, ln: int) -> str:
        """The seed is a whole number, sent like the other fields."""
        if not self.opt("("):
            return "RANDOM()"
        seed = "" if self.at(")") else self.random_value(command, ln)
        self.need(")")
        return f"RANDOM({seed})"

    def random_value(self, command: Command, ln: int) -> str:
        """The digits of a literal, or the place of a numeric field in the command."""
        v = self.value()
        if v[0] == "num" and isinstance(v[1], int):
            sign, digits = "-" if v[1] < 0 else "", str(abs(v[1])).rjust(v[2] + 1, "0")
            return sign + (f"{digits[: -v[2]]}.{digits[-v[2] :]}" if v[2] else digits)
        if v[0] != "ref" or v[1][2] is not None or v[1][0].kind[0] != "num":
            raise Unsupported("FUNCTION RANDOM", ln)
        return command.send(("load", "ref", v[1][0].name, tuple(v[1][1])))
