"""A division in the argument of a function, that GnuCOBOL computes in its own way."""

from cobolean.parser.trees import subterms
from cobolean.source import Unsupported

OPERATIONS = ("add", "sub", "mul", "div", "pow", "neg")
OURS = ("prim", "argument_quotient")
#: EXP, LOG and the functions of an angle (lean/Cobol/Real.lean)
REAL_FUNCTIONS = ("EXP", "EXP10", "LOG", "LOG10", "SIN", "COS", "TAN", "ASIN", "ACOS", "ATAN")
#: functions whose result has the decimals of their argument, or none
KNOWN_DECIMALS = ("argument_quotient", "fabs", "floor", "intpart", "length")


def completed(name: str, args: list) -> list:
    """The arguments of the library for this function of COBOL."""
    if name == "STORED-CHAR-LENGTH":
        return [("prim", "trim_right", tuple(args))]
    return [*args, ("str", name)] if name in REAL_FUNCTIONS else args


def ends(divisor: tuple) -> bool:
    """A division by this constant has few decimals: GnuCOBOL keeps them all."""
    n = divisor[1] if divisor[0] == "num" else 0
    for p in (2, 5):
        while n and n % p == 0:
            n //= p
    return abs(n) == 1 and abs(divisor[1]) <= 2**24


def divided(e: tuple, ln: int) -> tuple:
    """The argument `e` with its divisions as GnuCOBOL computes them there: 0 by zero, and an operand that is itself the result
    of an operation first loses the zeros that end its decimals, which decide how many the quotient has."""
    if e[0] in OPERATIONS:
        e = (e[0], *(divided(x, ln) for x in e[1:]))
    if e[0] != "div" or ends(e[2]) and not any(x[:2] == OURS for x in subterms(e)):
        return e
    if any(x[0] == "prim" and x[1] not in KNOWN_DECIMALS for x in e[1:]):
        raise Unsupported("division of or by the result of this function in the argument of a function", ln)
    results = sum(rank for rank, x in ((1, e[1]), (2, e[2])) if x[0] in OPERATIONS or x[:2] == OURS)
    if not results and e[2][0] == "num" and e[2][1]:
        return e  # the same calculation as in COMPUTE
    return (*OURS, (e[1], e[2], ("num", results, 0)))


def may_be_by_zero(e: tuple) -> bool:
    return e[:2] == OURS and (e[2][1][0] != "num" or not e[2][1][1])
