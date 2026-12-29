"""The calculations that stand for a function on dates: the second reading tries them on real days."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date, timedelta
from fractions import Fraction

#: the day before 1601-01-01, that has the number 1
START = date(1600, 12, 31)
LAST = 3067671  # 9999-12-31
YEARS = (1601, 1602, 1604, 1700, 1800, 1899, 1900, 1999, 2000, 2004, 2023, 2024, 2100, 2400, 9996, 9999)
ENDS = [(date(year, month, day) - START).days + k for year in YEARS for month, day in ((1, 1), (3, 1), (12, 31)) for k in (-1, 0, 1)]
DAYS = [*dict.fromkeys([-(10**6), -366, -1, 0, *ENDS, 148000, LAST + 1, LAST + 400, 10**7])]


class Unknown(Exception):
    """A part that is not computed here."""


def date_of_integer(n: Fraction) -> int:
    d = START + timedelta(int(n)) if 1 <= n <= LAST else None
    return d.year * 10000 + d.month * 100 + d.day if d else 0


def integer_of_date(n: Fraction) -> int:
    try:
        found = (date(int(n) // 10000, int(n) // 100 % 100, int(n) % 100) - START).days
    except ValueError:
        return 0
    return max(found, 0)


def day_of_integer(n: Fraction) -> int:
    """What GnuCOBOL gives: the year, then the day of the year; 0 when there is no such day."""
    d = START + timedelta(int(n)) if 1 <= n <= LAST else None
    return d.year * 1000 + d.timetuple().tm_yday if d else 0


FUNCTIONS: dict[str, Callable] = {
    "DATE-OF-INTEGER": date_of_integer,
    "INTEGER-OF-DATE": integer_of_date,
    "INTEGER-PART": int,
    "MAX": max,
    "MIN": min,
}
OPERATIONS: dict[str, Callable] = {"add": lambda a, b: a + b, "sub": lambda a, b: a - b, "mul": lambda a, b: a * b}


def computed(e: tuple, n: tuple, day: int) -> Fraction:
    """The value of `e` where the operand `n` is `day`."""
    if e == n:
        return Fraction(day)
    if e[0] == "number":
        return e[1]
    if e[0] in OPERATIONS:
        return OPERATIONS[e[0]](computed(e[1], n, day), computed(e[2], n, day))
    if e[0] == "call" and e[1] in FUNCTIONS:
        return Fraction(FUNCTIONS[e[1]](*(computed(x, n, day) for x in e[2:])))
    raise Unknown


def day_asked(e: tuple) -> tuple | None:
    """The operand of the DATE-OF-INTEGER inside."""
    if e[:2] == ("call", "DATE-OF-INTEGER"):
        return e[2]
    return next((n for x in e[1:] if isinstance(x, tuple) and x and (n := day_asked(x))), None)


def named(e: tuple) -> tuple:
    """The function DAY-OF-INTEGER in place of a calculation that gives the same on each of the days tried."""
    n = day_asked(e) if e[0] == "add" and e[2][:2] == ("call", "MAX") else None
    if n is None:
        return e
    try:
        same = all(computed(e, n, day) == day_of_integer(Fraction(day)) for day in ([n[1]] if n[0] == "number" else DAYS))
    except Unknown:
        return e
    return ("call", "DAY-OF-INTEGER", n) if same else e
