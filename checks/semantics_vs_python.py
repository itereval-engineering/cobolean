"""Asks Python and lean/Library/Semantics.lean what each operation used by the numbers of cobolrt.py does.

uv run python checks/semantics_vs_python.py [cases of each operation] [seed]

The proof of lean/Library supposes that this file describes Python: here the two are run on the same cases. Where Lean gives
no answer, the proof shows that the library never goes there: Python may then do anything. Needs Lean."""

import random
import subprocess
import sys
import tempfile
from collections.abc import Callable
from decimal import Decimal
from pathlib import Path

from numbers_cases import rt

from cobolean import paths

EXE = ".exe" if sys.platform == "win32" else ""
Case = tuple[object, ...]


# -- values


class Other:
    """Neither a whole number nor a Decimal."""


def shown(v: object) -> str:
    """As SemanticsRun.lean writes and reads them; whole numbers of a typed value are in `Typed`."""
    match v:
        case bool():
            return "01"[v]
        case Typed():
            return f"i{v.v}" if type(v.v) is int else shown(v.v)
        case None:
            return "-"
        case int():
            return str(v)
        case bytes() | bytearray():
            return "x" + v.hex()
        case str():
            return shown(v.encode("latin-1"))
        case Name():
            return v.v
        case Decimal():
            sign, digits, exponent = v.as_tuple()
            return f"d{sign}:{int(''.join(map(str, digits)))}:{-int(exponent)}"
        case tuple():
            return ",".join(map(shown, v))
    return "other"


class Typed:
    """A value whose type counts."""

    def __init__(self, v: object) -> None:
        self.v = v


class Name:
    """A word that is not a text of the program."""

    def __init__(self, v: str) -> None:
        self.v = v


# -- the operations of Python


def changed(b: bytes, change: Callable[[bytearray], object]) -> bytearray:
    new = bytearray(b)
    change(new)
    return new


def popped(b: bytes, i: int) -> tuple[int, bytearray]:
    new = bytearray(b)
    return new.pop(i), new


def character(c: str) -> str:
    if len(c) != 1:
        raise ValueError(c)
    return c


PYTHON: dict[str, Callable] = {
    "floordiv": lambda a, b: a // b,
    "mod": lambda a, b: a % b,
    "divmod": divmod,
    "pow": lambda a, b: a**b,
    "abs": abs,
    "bit_length": int.bit_length,
    "dec": lambda n, s: rt._num(rt._dec(n, s)),
    "str": str,
    "to_bytes": lambda n, k, order, signed: n.to_bytes(k, order.v, signed=signed),
    "one_byte": lambda n: bytes((n,)),
    "item": lambda b, i: b[i],
    "slice": lambda b, i, j: b[i:j],
    "set_byte": lambda b, i, v: changed(b, lambda x: x.__setitem__(i, v)),
    "pop": popped,
    "byte_in": lambda b, v: v in b,
    "index": lambda b, v: b.index(v),
    "translate": lambda b, t: b.translate(t),
    "from_bytes": lambda b, order, signed: int.from_bytes(b, order.v, signed=signed),
    "bytes_isdigit": lambda b: b.isdigit(),
    "decode": lambda b: b.decode(),
    "bytes_int": int,
    "hex": lambda b: b.hex(),
    "set_memory": lambda m, i, j, b: changed(m, lambda x: x.__setitem__(slice(i, j), b)),
    "text_item": lambda t, i: t[i],
    "text_slice": lambda t, i, j: t[i:j],
    "char_in": lambda c, t: character(c) in t,
    "text_isdigit": lambda t: t.isdigit(),
    "text_int": int,
    "encode": lambda t: t.encode(),
    "rjust": lambda t, w, c: t.rjust(w, c),
    "zfill": lambda t, w: t.zfill(w),
    "lstrip": lambda t, c: t.lstrip(c),
    "fromhex": bytes.fromhex,
    "decimal_text": Decimal,
    "is_int": lambda v: type(v.v) is int,
    "is_decimal": lambda v: type(v.v) is Decimal,
    "num": lambda v: rt._num(v.v),
    "bool": lambda v: bool(v.v),
    "decimal": lambda v: Decimal(v.v),
    "scaleb": lambda v, e: v.v.scaleb(e),
    "quantize": lambda v, unit, how: v.v.quantize(unit.v, how.v),
    "format_f": lambda v: f"{v.v:f}",
    "str_value": lambda v: str(v.v),
}


# -- the cases


class Cases:
    """Random arguments, often near the limits, where the errors are."""

    def __init__(self, seed: int) -> None:
        self.r = random.Random(seed)

    def number(self) -> int:
        r = self.r
        n = r.choice([r.randint(0, 12), r.randint(0, 300), r.randrange(10 ** r.randint(1, 45)), 10 ** r.randint(0, 40), 2 ** r.randint(0, 130)])
        return (n + r.choice([0, 0, -1, 1])) * r.choice([1, -1])

    def small(self) -> int:
        return self.r.randint(-6, 45)

    def place(self) -> int:
        return self.r.randint(-9, 9)

    def bound(self) -> int | None:
        return self.r.choice([None, self.place(), self.place()])

    def bytes(self) -> bytes:
        r = self.r
        source = r.choice([b"0123456789", b"0123456789", b"0123456789 +-p\x7f{}", bytes(range(256)), b"\x00\xff\x7f\x80\x01"])
        return bytes(r.choice(source) for _ in range(r.randint(0, 9)))

    def text(self) -> str:
        source = self.r.choice(["0123456789", "0123456789", "00012", "0123456789abcdef", "0123456789ABCDEFabcdef", "-+0123.E ", "xyzpqr}~"])
        return "".join(self.r.choice(source) for _ in range(self.r.randint(0, 12)))

    def typed(self) -> Typed:
        n, r = self.number(), self.r
        if r.random() < 0.3:
            return Typed(n)
        if r.random() < 0.03:
            return Typed(Other())
        return Typed(Decimal((r.randint(0, 1), tuple(map(int, str(abs(n)))), -r.randint(-4, 45))))

    def exact(self, name: str) -> Case:
        """The arguments of this operation."""
        r = self.r
        order = Name(r.choice(["big", "little"]))
        match name:
            case "abs" | "bit_length" | "str":
                return (self.number(),)
            case "one_byte":
                return (r.randint(-3, 260),)
            case "floordiv" | "mod" | "divmod":
                return self.number(), self.number()
            case "pow" | "dec":
                return self.number(), self.small()
            case "to_bytes":
                return self.number(), r.randint(-1, 17), order, r.random() < 0.5
            case "from_bytes":
                return self.bytes(), order, r.random() < 0.5
            case "item" | "pop":
                return self.bytes(), self.place()
            case "byte_in" | "index":
                return self.bytes(), r.choice([r.randint(-3, 260), 48 + r.randint(0, 9)])
            case "slice":
                return self.bytes(), self.bound(), self.bound()
            case "set_byte":
                return self.bytes(), self.place(), r.randint(-3, 260)
            case "set_memory":
                return self.bytes(), self.place(), self.place(), self.bytes()
            case "translate":
                return self.bytes(), bytes(r.randrange(256) for _ in range(r.choice([256, 256, 256, 255])))
            case "bytes_isdigit" | "decode" | "bytes_int" | "hex":
                return (self.bytes(),)
        return self.of_texts(name)

    def of_texts(self, name: str) -> Case:
        r = self.r
        match name:
            case "text_item":
                return self.text(), self.place()
            case "text_slice":
                return self.text(), self.bound(), self.bound()
            case "char_in":
                return self.text()[: r.choice([1, 1, 1, 2])], self.text()
            case "rjust":
                return self.text(), self.small(), "0"
            case "zfill":
                return self.text(), self.small()
            case "lstrip":
                return self.text(), "0"
            case "decimal_text":
                return (r.choice([self.text(), f"{self.text()}E-{abs(self.small())}", f"{abs(self.number())}E-{abs(self.small())}"]),)
            case "text_isdigit" | "text_int" | "encode" | "fromhex":
                return (self.text(),)
            case "scaleb":
                return self.typed(), self.small()
            case "quantize":
                return self.typed(), Typed(Decimal((0, (1,), -r.randint(-3, 45)))), Name(r.choice(["ROUND_DOWN", "ROUND_HALF_UP"]))
        return (self.typed(),)


def python(name: str, case: Case) -> str:
    """What Python does, or its exception."""
    try:
        v = PYTHON[name](*case)
    except Exception as why:
        return f"raises {type(why).__name__}"
    return shown(Typed(v)) if name in ("decimal", "scaleb", "quantize", "decimal_text") else shown(v)


def main() -> int:
    each, seed = (int(x) for x in [*sys.argv[1:], "20000", "1"][:2]) if len(sys.argv) != 2 else (int(sys.argv[1]), 1)
    subprocess.run(["lake", "build", "semanticsrun"], cwd=paths.LEAN, check=True, stdout=subprocess.DEVNULL)
    cases = Cases(seed)
    asked = [(name, cases.exact(name)) for name in PYTHON for _ in range(each)]
    with tempfile.TemporaryDirectory() as folder:
        given, answers = Path(folder, "cases"), Path(folder, "answers")
        given.write_text("".join("\t".join([name, *map(shown, case)]) + "\n" for name, case in asked), "utf-8", newline="\n")
        subprocess.run([paths.LEAN / f".lake/build/bin/semanticsrun{EXE}", given, answers], check=True)
        lean = answers.read_text("utf-8").splitlines()
    answered, differences = dict.fromkeys(PYTHON, 0), 0
    for (name, case), a in zip(asked, lean, strict=True):
        if a == "none":
            continue
        answered[name] += 1
        if a != (b := python(name, case)):
            differences += 1
            if differences <= 20:
                print(f"{name} {' '.join(map(shown, case))}: Lean {a}, Python {b}")
    silent = [name for name, n in answered.items() if not n]
    print(f"{len(asked)} cases of {len(PYTHON)} operations, {len(asked) - sum(answered.values())} without an answer of Lean; {differences} differences")
    if silent:
        print("Never answered by Lean:", *silent)
    return 1 if differences or silent else 0


if __name__ == "__main__":
    sys.exit(main())
