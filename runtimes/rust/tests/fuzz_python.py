"""Runs a script of library calls with cobolrt.py, as examples/script.rs does with the Rust library."""

import operator
from pathlib import Path

from fuzz_reference import rt
from fuzz_shapes import trimmed

PURE = set(
    "formula within as_picture as_picture_rounded round_to is_class edit_text get text show zoned digits set raw rounded checked checked_rounded add sub mul neg less equal div power quotient cut remainder fmax fmin floor "
    "intpart fabs fmod frem sqrt drawn test_date integer_of_date integer_of_day date_of_integer compare compare_ebcdic part overlay upper lower "
    "reverse trim trim_left trim_right concatenate length ord_ ord_ebcdic char char_ebcdic is_alpha is_upper is_lower text_to_num unedit numval "
    "numval_c numval_c_error test_numval is_numeric is_numeric_field clock environment command_line argument_count current_date at_end "
    "invalid_key failed opened_as".split()
)


OPERATORS = {"add": operator.add, "sub": operator.sub, "mul": operator.mul, "less": operator.lt, "equal": operator.eq, "neg": operator.neg}


UNARY = {"n": operator.neg, "i": rt.intpart, "b": rt.fabs}


POSTFIX = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": rt.div, "<": rt.fmin, "=": lambda x, y: int(x == y)}


def formula(steps, *values):
    """Several operations in postfix order; a digit is the rank of an operand."""
    stack = []
    for c in steps:
        if c.isdigit():
            stack.append(values[int(c)])
        elif c in UNARY:
            stack.append(UNARY[c](stack.pop()))
        else:
            y, x = stack.pop(), stack.pop()
            stack.append(POSTFIX[c](x, y))
    return stack.pop()


def python(sh, calls, result):
    """Runs the script with cobolrt.py (in a child process)."""
    ws = rt.Storage(sh.items, linkage=sh.linkage, files=sh.files, comma=sh.comma, ibm=sh.ibm)
    out = []

    def value(a, name=""):
        if a is None:
            return None
        if a[0] == "n":
            return rt._dec(a[1], a[2])
        if a[0] == "t":
            return a[1].decode("latin-1")
        if a[0] == "f":
            return rt.ALL(a[1].decode("latin-1"))
        if a[0] == "l":
            return access(ws.ref, a)
        return sh.names[a[1]] if a[0] == "r" else sh.files[a[1]].name

    def access(view, a):
        v = getattr(view, sh.names[a[1]])
        return v[tuple(a[2]) if len(a[2]) > 1 else a[2][0]] if a[2] else v

    def view(mode):
        return ws if mode == "value" else getattr(ws, mode)

    def call(op, args):
        if op in ("get", "text", "show", "zoned", "digits"):
            return access(view("value" if op == "get" else op), args[0])
        if op in ("set", "raw", "rounded", "checked", "checked_rounded"):
            v, a, x = view("value" if op == "set" else op), args[0], value(args[1])
            if a[2]:
                getattr(v, sh.names[a[1]])[tuple(a[2]) if len(a[2]) > 1 else a[2][0]] = x
            else:
                setattr(v, sh.names[a[1]], x)
            return True
        a = [value(x) for x in args]
        if op in OPERATORS:
            return OPERATORS[op](*a)
        if op == "formula":
            return formula(*a)
        if op.startswith("close"):
            op = op.removesuffix("_checked")
        return getattr(rt, op)(*a)

    def main():
        try:
            for op, *args in calls:
                try:
                    v = call(op, args)
                    if v is None or isinstance(v, bool):
                        out.append(f"b {int(v is None or v)}")
                    elif isinstance(v, str):
                        out.append("t " + v.encode("latin-1").hex())
                    else:
                        (c, s), whole = trimmed(*rt._num(v)), rt._num(v)[1]
                        out.append(f"n {c}e-{s} {whole}")  # the scale counts in the next division
                except rt.SizeError:
                    out.append("SIZE")
                except rt.FatalError:
                    out.append("FATAL")
                    raise
                except rt.CobolError:
                    out.append("MODEL")
                    if op not in PURE:
                        raise
                except (IndexError, OverflowError, ValueError, TypeError, AttributeError, MemoryError, OSError) as e:
                    out.append(f"CRASH {e!r}")
                    if op not in PURE:
                        raise rt.CobolError("crash") from e
            for i, name in enumerate(sh.names):
                info = ws._items[name]
                if info.dims:
                    continue
                if info.end is not None:
                    out.append(f"= {i} {bytes(ws._mem[info.off : info.off + info.size]).hex()}")
            raise rt.StopRun
        finally:
            Path(result).write_text("\n".join(out) + "\n")

    rt.run(ws, [], main)
