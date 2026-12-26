"""A number with SIGN SEPARATE that redefines another item. GnuCOBOL gives it the value zero when the program starts, over the VALUE
of the item that it redefines."""

from __future__ import annotations

from collections.abc import Callable

from cobolean.parser.model import Item, Program
from cobolean.source import Unsupported


def refusal(line: int) -> Unsupported:
    return Unsupported("REDEFINES with SIGN SEPARATE", line)


def zero(it: Item) -> str:
    digits = "0" * it.kind[1]
    return "+" + digits if it.kind[4] == "sepL" else digits + "+"


def first_text(it: Item) -> str | None:
    """The bytes that VALUE gives to a simple text."""
    if it.kind[0] != "text" or it.mask or it.value is None or it.value[0] not in ("str", "fill"):
        return None
    return it.value[1] * it.kind[1] if it.value[0] == "fill" else it.value[1].ljust(it.kind[1])


def start_with_zero(p: Program, it: Item, name: Callable[[str], str]) -> None:
    """Puts a text that holds this zero under the redefined item, which then redefines it too."""
    base = next(x for x in p.items if x.name == it.redefines)
    if it.section != "WORKING-STORAGE" or it.occurs or base.occurs or base.odo or base.length_field or getattr(base, "external", False):
        raise refusal(it.line)
    text, start = zero(it), first_text(base)
    if len(text) < base.size:  # what follows the zero keeps its first value
        if start is None:
            raise refusal(it.line)
        text += start[len(text) :]
    if base.redefines:
        raise refusal(it.line)
    holder = Item(1, base.cob, name(base.cob + "-START"), ("text", len(text)), value=("str", text), section=base.section, line=base.line)
    holder.size, base.redefines, base.value = len(text), holder.name, None
    for x in p.items:
        if x.redefines == base.name:
            x.redefines = holder.name
    p.items.insert(p.items.index(base), holder)
    p.all.insert(p.all.index(base), holder)
