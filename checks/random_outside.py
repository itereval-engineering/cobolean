"""An outside world that answers at random, in the form that CICS and Db2 respect, to reach the paths that depend on it.

cobolrt loads it with COBOLEAN_OUTSIDE=random_outside:RandomOutside. RANDOM_OUTSIDE=SEED:FOLDER gives the seed of the answers and
the folder where `replies` and `sent` note the answers and the commands, for lean_vs_cobol.py."""

import os
import random
import re
from collections.abc import Sequence
from pathlib import Path

import cobolrt

KEYS = b"'_13%78:"  # what EIBAID holds after Enter, Clear and the function keys
LAST_COMMANDS = ("RETURN", "XCTL", "ABEND")
LONGEST_DIALOGUE = 150  # commands, after which the program is stopped
FAILURE_RATES = (0.3, 0.02, 0.1, 0)  # the share of the commands that fail, by seed


def _number(kind: cobolrt.Num, value: int) -> bytes:
    return bytes(cobolrt._put_num(kind, value))


def _hexadecimal(data: bytes | None) -> str:
    return "-" if data is None else data.hex() or "."


class RandomOutside:
    """Answers every command of a program and notes the dialogue."""

    def __init__(self) -> None:
        seed, folder = os.environ["RANDOM_OUTSIDE"].split(":", 1)
        self.folder = Path(folder)
        self.random = random.Random(int(seed))
        self.commands = 0
        self.failure_rate = FAILURE_RATES[int(seed) % len(FAILURE_RATES)]

    def content(self, info: cobolrt.Item) -> bytes:
        """Give bytes that are valid for the field; a group is filled field by field."""
        kind, rnd, size = info.kind, self.random, info.size
        if kind is None:
            return self._group(info)
        if isinstance(kind, cobolrt.Num):
            value = rnd.choice([0, 1, 2, rnd.randrange(10 ** min(kind.digits, 9))]) % 10**kind.digits
            return _number(kind, -value if kind.signed and rnd.random() < 0.2 else value)
        text = bytes(rnd.choice(b"ABCYN019 ") for _ in range(size))
        return rnd.choice([b" " * size, b"0" * size, b"1".rjust(size, b"0"), b"\0" * size, text])[:size]

    def _group(self, info: cobolrt.Item) -> bytes:
        data, at = bytearray(b" " * info.size), 0
        for child in info.children:
            if child.redefines:
                continue
            item = cobolrt.W.ws._items[child.name]
            for _ in range(max(1, child.occurs)):
                data[at : at + item.size] = self.content(item)
                at += item.size
        return bytes(data)

    @staticmethod
    def _replaced(content: bytes, area: cobolrt.Item, name: str, value: bytes) -> bytes:
        field = cobolrt.W.ws._items[name]
        at = field.off - area.off
        return content[:at] + value + content[at + field.size :]

    def _eib(self, area: cobolrt.Item) -> bytes:
        """The key pressed and the length of the COMMAREA, which programs test first."""
        items, content = cobolrt.W.ws._items, self.content(area)
        key = bytes([self.random.choice(KEYS)])
        length = _number(items["eibcalen"].kind, self.random.choice([0, 100, 100])) if "eibcalen" in items else None
        if "eibaid" in items:
            content = self._replaced(content, area, "eibaid", key)
        return content if length is None else self._replaced(content, area, "eibcalen", length)

    def _answer(self, name: str, area: cobolrt.Item, failure: bool, command: str) -> bytes | None:
        """Give the areas with a meaning a value that agrees with the success or the failure; None for the others."""
        items, rnd = cobolrt.W.ws._items, self.random
        if name in ("RESP", "RESP2") and isinstance(area.kind, cobolrt.Num):
            return _number(area.kind, rnd.choice([13, 20, 12, 27]) if failure else 0)
        if name == "NEXT":
            return b"%04d" % (rnd.randrange(1, 3) if failure and "HANDLE" not in command else 0)
        if name == "EIB":
            return self._eib(area)
        if name in ("SQLCA", "SQLCODE") and "sqlcode" in items:
            content = self.content(area)
            code = _number(items["sqlcode"].kind, rnd.choice([100, 100, -803, -911, 1]) if failure else 0)
            return self._replaced(content, area, "sqlcode", code)
        return None

    def ask(self, command: str, given: Sequence[cobolrt.Passed], areas: Sequence[cobolrt.Item]) -> tuple[bool, list[bytes | None]]:
        """Answer a command: whether the program ends there, and the new content of each area (None if unchanged)."""
        self.commands += 1
        names = {int(m[2]): m[1] for m in re.finditer(r"([\w-]+)=(?:<\d+)?>(\d+)", command)}
        failure = self.random.random() < self.failure_rate
        replies = [None if failure and self.random.random() < 0.7 else self.content(area) for area in areas]
        for i, area in enumerate(areas):
            answer = self._answer(names.get(i, ""), area, failure, command)
            if answer is not None:
                replies[i] = answer
        ends = command.split()[1] in LAST_COMMANDS and command.startswith("CICS") or self.commands > LONGEST_DIALOGUE
        self._note("replies", ["1" if ends else "0", *map(_hexadecimal, replies)])
        self._note("sent", [_hexadecimal(command.encode("latin-1")), *(_hexadecimal(passed.data) for passed in given)])
        return ends, replies

    def _note(self, name: str, words: list[str]) -> None:
        with (self.folder / name).open("a") as file:
            file.write(" ".join(words) + "\n")
