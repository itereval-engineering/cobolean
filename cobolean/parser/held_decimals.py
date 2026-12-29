"""A constant that GnuCOBOL 3.1.2 adds to a number with more decimals keeps these decimals for the rest of the run: after
`COMPUTE B = W + 3`, 3 is 3.000000 if W has six decimals. The number is the same, but a quotient by it has fewer digits after the
38th. So `IF A / 3 = C / 3` can depend on what ran before. The few calculations where this can show are refused."""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping

from cobolean.parser.model import FLOATS, NATIVE, Item, Program
from cobolean.parser.quotients import ends
from cobolean.parser.trees import mark_of
from cobolean.source import Unsupported

SUMS = ("add", "sub")
QUOTIENT = 38  # decimals of a quotient, at least
MANY = 1100  # more decimals than any number has
#: functions whose result has no decimals
WHOLE = {"floor", "intpart", "length", "ord_", "integer_of_date", "integer_of_day", "date_of_integer", "day_of_integer", "test_date"}

#: the arguments of these functions have constants of their own, that keep nothing
FUNCTIONS = WHOLE | {"fabs", "fmax", "fmin", "float_max", "float_min", "fmod", "frem", "sqrt", "real_function"}


def outside_functions(e) -> Iterator[tuple]:
    """The expression and all those that make it up, without the arguments of a function."""
    if isinstance(e, tuple) and e:
        if isinstance(e[0], str):
            yield e
        if e[0] != "prim" or e[1] not in FUNCTIONS:
            for x in e:
                yield from outside_functions(x)


class HeldDecimals:
    """The decimals that the constants of a program can keep, and the calculations that depend on them."""

    def __init__(self, items: Mapping[str, Item], sums: list[tuple]) -> None:
        self.items = items
        self.held: dict[tuple, int] = {}
        before = None
        while before != self.held and MANY not in self.held.values():
            before = dict(self.held)
            for e in sums:
                self.held[e[2]] = max(self.held.get(e[2], e[2][2]), self.most(e[1]))

    def kept(self, e: tuple) -> int:
        """The decimals that a constant can end with; -1 for anything else."""
        return self.held.get(e, e[2]) if e[0] == "num" else -1

    def fewest(self, e: tuple) -> int:
        return self.decimals(e, 0)

    def most(self, e: tuple) -> int:
        return min(MANY, self.decimals(e, 1))

    def decimals(self, e: tuple, end: int) -> int:
        """The fewest (`end` 0) or the most (1) decimals of `e`."""
        if e[0] == "num":
            return e[2]
        if e[0] == "load":
            kind = self.items[e[2]].kind if e[2] in self.items else ("",)
            return max(0, kind[2]) if kind[0] == "num" and kind[-1] not in FLOATS else MANY * end
        if e[0] in SUMS:
            return max(self.decimals(e[1], end), self.decimals(e[2], end), self.kept(e[2]) if end else 0)
        if e[0] == "mul":
            return self.decimals(e[1], end) + self.decimals(e[2], end)
        if e[0] == "div":
            return QUOTIENT + max(0, self.decimals(e[1], end) - max(self.decimals(e[2], 1 - end), 0 if end else self.kept(e[2])))
        if e[0] == "prim" and (e[1] in WHOLE or e[1] in ("fmod", "frem") and not any(map(self.most, e[2]))):
            return 0
        return self.decimals(e[1], end) if e[0] == "neg" else MANY * end

    def unsure(self, e: tuple) -> bool:
        """The decimals of the result depend on what ran before."""
        if e[0] in SUMS:
            own = max(self.fewest(e[1]), self.fewest(e[2]))
            return self.unsure(e[1]) or self.unsure(e[2]) or self.kept(e[2]) > own
        if e[0] == "div":
            return self.unsure_quotient(e)
        return any(self.unsure(x) for x in e[1:]) if e[0] in ("mul", "neg", "pow") else False

    def unsure_quotient(self, e: tuple) -> bool:
        _, a, b = e
        if self.most(a) <= self.fewest(b):
            return False
        return self.kept(b) > self.fewest(b) or self.unsure(a) or self.unsure(b)

    def quotients(self, tree) -> list[tuple]:
        """Those that what ran before can change; a quotient that ends before the 38th decimal is the same."""
        found = [x for x in outside_functions(tree) if x[0] == "div" and len(x) == 3 and self.unsure_quotient(x)]
        return [x for x in found if not ends(x[2]) or self.most(x[1]) + 24 > QUOTIENT]

    def written(self, e: tuple) -> int:
        """The most decimals of the number `e`, without the zeros that a constant can keep."""
        if e[0] == "num":
            return e[2]
        if e[0] in (*SUMS, "mul"):
            return min(MANY, (sum if e[0] == "mul" else max)(map(self.written, e[1:])))
        return self.most(e) if e[0] == "load" else MANY

    def digits(self, e: tuple) -> int:
        """The most digits of `e`, on both sides of the point."""
        if e[0] == "num":
            return max(len(str(abs(e[1]))), e[2])
        if e[0] == "load":
            kind = self.items[e[2]].kind if e[2] in self.items else ("",)
            if kind[0] != "num" or kind[-1] in FLOATS:
                return MANY
            return 20 if kind[4] in NATIVE else max(kind[1] - min(kind[2], 0), kind[2])
        if e[0] in SUMS:
            return max(self.digits(x) - self.written(x) for x in e[1:]) + 1 + self.written(e)
        return sum(map(self.digits, e[1:])) if e[0] == "mul" else MANY

    def cut_the_same(self, e: tuple, decimals: int) -> bool:
        """`e` = `a * q + b`, for one such quotient `q`, ends in a field with these decimals. The two values of `q` are both under the exact
        quotient, by less than 10 ** -38. The exact result is a fraction: either it is where the field cuts, and both results are on the
        same side of it, or it is further than the difference."""
        room = QUOTIENT - 1 - decimals
        while e[0] in (*SUMS, "mul"):
            sides = [x for x in e[1:] if self.quotients(x)]
            if len(sides) != 1:
                return False
            room -= self.digits(e[2] if sides[0] is e[1] else e[1])
            e = sides[0]
        if e[0] != "div" or self.quotients(e[1:]):
            return False
        above, below = self.written(e[1]), self.digits(e[2])
        return above + 4 * below <= QUOTIENT and above + below <= room  # a quotient that ends does so before the 38th decimal

    def shows(self, tree) -> bool:
        """A result of this statement can depend on what ran before."""
        if isinstance(tree, list) or not isinstance(tree, tuple) or not tree:
            return False  # the statements of a list are looked at by themselves
        if tree[0] in ("assign", "try"):
            _, mode, name, subs, e = tree[:5]
            kind = self.items[name].kind if name in self.items else ("",)
            if self.quotients(subs):
                return True
            if kind[-1] in FLOATS:
                return bool(self.quotients(e)) or "round" in mode and self.unsure(e)
            value = e[2][0] if e[:2] == ("prim", "round_to") else e
            decimals = {"num": lambda k: k[2], "edited": lambda k: k[4]}.get(kind[0], lambda _: MANY)(kind)
            return bool(self.quotients(e)) and not self.cut_the_same(value, max(0, decimals))
        return any(bool(self.quotients(x)) for x in tree if isinstance(x, tuple))


def statements(tree) -> Iterable[tuple]:
    if isinstance(tree, list):
        for x in tree:
            if isinstance(x, tuple):
                yield x
            yield from statements(x)
    elif isinstance(tree, tuple):
        for x in tree:
            yield from statements(x) if isinstance(x, tuple | list) else ()


def check_held_decimals(p: Program) -> None:
    """Once the whole program is read."""
    items = {x.name: x for x in [*p.items, *p.all]}
    every = [s for _, _, body in p.paras for s in statements(body)]
    terms = [x for s in every for x in outside_functions(s)]
    if not any(x[0] == "div" for x in terms) and not any(x.kind[-1] in FLOATS for x in items.values()):
        return
    held = HeldDecimals(items, [x for x in terms if x[0] in SUMS and len(x) == 3 and x[2][:1] == ("num",)])
    for s in every:
        if held.shows(s):
            at = mark_of(s)
            p.issue(Unsupported("digits of a quotient", at.line if at else 0))
