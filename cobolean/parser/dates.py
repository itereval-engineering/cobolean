"""Functions about dates that are written with other ones."""

from __future__ import annotations

from cobolean.parser.trees import subterms


def day_of_integer(n: tuple) -> tuple:
    """DAY-OF-INTEGER, the year then the day of the year, from DATE-OF-INTEGER, that gives 0 when there is no such day."""
    year = ("prim", "intpart", (("mul", ("prim", "date_of_integer", (n,)), ("num", 1, 4)),))
    thousands = ("mul", year, ("num", 1000, 0))
    first = ("prim", "integer_of_date", (("add", ("mul", year, ("num", 10000, 0)), ("num", 101, 0)),))
    day = ("add", ("sub", n, first), ("num", 1, 0))
    return ("add", thousands, ("prim", "fmax", (("num", 0, 0), ("prim", "fmin", (day, thousands)))))


def is_day(e: tuple) -> bool:
    """Is it the result of DAY-OF-INTEGER?"""
    dates = [x[2][0] for x in subterms(e) if x[:2] == ("prim", "date_of_integer")]
    return bool(dates) and e == day_of_integer(dates[0])
