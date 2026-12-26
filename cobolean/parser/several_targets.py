"""ADD, COMPUTE and the others: several receiving fields, and the edited ones with ON SIZE ERROR."""

from __future__ import annotations

import re
from collections.abc import Callable

from cobolean.parser.model import Item, counted_digits
from cobolean.parser.state import ParserState
from cobolean.parser.trees import loads
from cobolean.source import Unsupported


def replaced(e: tuple, old: dict[tuple, tuple]) -> tuple:
    """The expression where these fields are read from their copies."""
    if not isinstance(e, tuple):
        return e
    return old.get(e) or tuple(replaced(x, old) for x in e)


class SeveralTargetsParser(ParserState):
    """What a statement with several receiving fields reads."""

    def first_operands(self, out: list[tuple], ts: list[tuple], mk: Callable) -> Callable:
        """COMPUTE and GIVING compute one value for all the fields: a receiving field that is also an operand is copied first.
        IBM documents it for ADD ... TO and the others too: what does not depend on the field is computed first, and once."""
        zero = mk(("num", 0, 0))
        once = len({(it.name, tuple(subs)) for (it, subs, _), _ in ts}) == len(ts)
        if len(ts) == 1 or not (self.ibm and once) and (self.ibm or zero != mk(("num", 1, 0))):
            return mk
        old = {}
        for (it, subs, _), _ in ts[:-1]:
            read = ("load", "value", it.name, ())
            if it.kind[0] == "num" and not subs and read not in old and read in loads(zero):
                kind = (*it.kind[:4], "comp5") if it.kind[4] == "comp" else it.kind  # the copy keeps the digits over the PICTURE
                old[read] = ("load", "value", self.hidden("operand", kind).name, ())
        out += [("assign", "move", copy[2], (), read) for read, copy in old.items()]
        return (lambda own: replaced(mk(own), old)) if old else mk

    def check_order(self, before: list[tuple], it: Item, given: tuple, subs: list, e: tuple, line: int) -> None:
        """Refuses what would read the fields already written in an order that is not known."""
        for written, _ in before:
            if not self.reads_again(written, it, given, e, line):
                self.unread(written, it, (given, *subs), e, line)

    def reads_again(self, written: tuple, it: Item, given: tuple, e: tuple, line: int) -> bool:
        """ADD A TO A B: with one operand, GnuCOBOL reads it again for each field, and finds the new value."""
        read = self.load((written[0], written[1], None))
        if self.ibm or given == e or loads(given) != [read] or written[1] or it is written[0]:
            return False
        self.apart([read], [x for x in loads(e) if x != read], line)
        return True

    def checked_edited(self, it: Item, subs: tuple, e: tuple, rounding: bool | str, phrases: tuple, line: int) -> tuple:
        """ON SIZE ERROR on an edited field: the number goes first to a field of as many digits."""
        if it.kind[1].count("$") > 1 and (not self.ibm or re.search(r"[.V].*\$", it.kind[1].translate({44: 46, 46: 44}) if it.kind[6] else it.kind[1])):
            raise Unsupported("SIZE ERROR on edited", line)
        digits, decimals = counted_digits(it.kind[1].translate({44: 46, 46: 44}) if it.kind[6] else it.kind[1])
        if isinstance(rounding, str):
            e, rounding = ("prim", "round_to", (e, ("num", decimals, 0), ("str", rounding))), False
        number = self.hidden("number", ("num", digits, decimals, True, "zdisp" if self.ibm else "disp")).name
        put = ("assign", "move", it.name, subs, ("load", "value", number, ()))
        return ("try", "checkround" if rounding else "check", number, (), e, phrases[0], [put, *phrases[1]])
