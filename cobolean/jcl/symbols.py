"""Symbols: &NAME in the operands, replaced by what SET, PROC or EXEC gives."""

from __future__ import annotations

import re

from cobolean.jcl.model import Refused
from cobolean.jcl.statements import unquoted

SYMBOL = re.compile(r"&(&?)([A-Z@#$][A-Z0-9@#$]{0,7})(\.?)")


def replaced(text: str, symbols: dict[str, str], line: int) -> str:
    """`&&NAME` is a temporary data set, not a symbol, unless a symbol has this name. A period after a symbol ends its name."""

    def value(m: re.Match[str]) -> str:
        double, name, period = m.groups()
        if double:
            return m.group()
        if name not in symbols:
            if re.search(rf"DSN(AME)?=&{re.escape(name)}(?![A-Z0-9@#$])", text):
                return f"&&{name}{period}"  # DSN=&NAME without a symbol of this name is a temporary data set too
            raise Refused(f"symbol &{name} without a value (add --symbol {name}=VALUE)", line)
        return symbols[name]

    return SYMBOL.sub(value, text)


def in_data(record: str, symbols: dict[str, str], line: int) -> str:
    """A record of DD *,SYMBOLS=: the other texts stay in their columns as long as there are blanks to take or to give."""

    def value(m: re.Match[str]) -> str:
        double, name, _ = m.groups()
        if double or name not in symbols:
            raise Refused(f"symbol {m.group()} inside the data, which no EXPORT and SET give (add --symbol {name}=VALUE if the system does)", line)
        return symbols[name]

    out, owed = "", 0  # owed: the blanks to take from the next gap, or to add to it if negative
    for text in re.findall(r" +|[^ ]+", record.rstrip()):
        if text[0] == " ":
            width = max(1, len(text) - owed)
            owed -= len(text) - width
            out += " " * width
        else:
            new = SYMBOL.sub(value, text)
            owed += len(new) - len(text)
            out += new
    if len(out) > 80:
        raise Refused("record longer than 80 characters once its symbols are replaced", line)
    return out.ljust(80)


def defined(words: dict[str, str], symbols: dict[str, str], line: int) -> dict[str, str]:
    """The values that a SET, PROC or EXEC statement gives to its symbols."""
    return {name: unquoted(replaced(value, symbols, line)) for name, value in words.items()}
