"""What region.py knows by itself: the numbers of the conditions of CICS, the SQL that sqlite understands, and FUNCTION RANDOM."""

import random
import re
from decimal import Decimal

CONDITIONS = {
    "NORMAL": 0,
    "ERROR": 1,
    "FILENOTFOUND": 12,
    "NOTFND": 13,
    "DUPREC": 14,
    "DUPKEY": 15,
    "INVREQ": 16,
    "ENDFILE": 20,
    "LENGERR": 22,
    "QZERO": 23,
    "ITEMERR": 26,
    "PGMIDERR": 27,
    "TRANSIDERR": 28,
    "MAPFAIL": 36,
    "QIDERR": 44,
    "CONTAINERERR": 110,
}


def dialect(sql):
    """The forms of Db2 that sqlite does not have."""
    for a, b in (
        (r"\bWITH\s+(UR|CS|RS|RR)\b", ""),
        (r"\bFOR\s+(READ|FETCH)\s+ONLY\b", ""),
        (r"\bFOR\s+UPDATE(\s+OF\s+[\w, ]+)?", ""),
        (r"\bOPTIMIZE\s+FOR\s+\d+\s+ROWS?\b", ""),
        (r"\bFETCH\s+FIRST\s+(\d+)\s+ROWS?\s+ONLY\b", r"LIMIT \1"),
        (r"\bFETCH\s+FIRST\s+ROW\s+ONLY\b", "LIMIT 1"),
        (r"\bCURRENT\s+(DATE|TIME|TIMESTAMP)\b", r"CURRENT_\1"),
    ):
        sql = re.sub(a, b, sql, flags=re.I)
    return sql


class Draws:
    """The formulas with FUNCTION RANDOM. The numbers are those of Python: IBM does not say how its own are drawn."""

    def __init__(self):
        self.random = random.Random(0)  # IBM: the seed is 0 if the first call gives none

    def answer(self, command, sent):
        """The value of `RANDOM formula RESULT=>0`; `sent`: the numbers that `<k` stands for."""
        formula, _ = command[7:].rsplit(" ", 1)
        self.words, self.sent = re.findall(r"RANDOM\(|INTEGER(?:-PART)?\(|<\d+|[\d.]+|[-+*/()]", formula), sent
        return self.sum()

    def sum(self):
        v = self.product()
        while self.words[:1] in (["+"], ["-"]):
            v = v + self.product() if self.words.pop(0) == "+" else v - self.product()
        return v

    def product(self):
        v = self.operand()
        while self.words[:1] in (["*"], ["/"]):
            v = v * self.operand() if self.words.pop(0) == "*" else v / self.operand()
        return v

    def operand(self):
        w = self.words.pop(0)
        if w in "+-":
            return self.operand() if w == "+" else -self.operand()
        if w[0] == "<":
            return Decimal(self.sent[int(w[1:])])
        if w[-1] != "(":
            return Decimal(w)
        if w == "RANDOM(" and self.words[0] != ")":
            self.random = random.Random(int(self.sum()))
        v = Decimal(self.random.random()) if w == "RANDOM(" else self.sum()
        self.words.pop(0)
        return v.to_integral_value({"INTEGER(": "ROUND_FLOOR", "INTEGER-PART(": "ROUND_DOWN"}[w]) if w[0] == "I" else v
