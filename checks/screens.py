"""Compare the full screens of COBOL programs with GnuCOBOL, key by key, in a small terminal.

    python3 checks/screens.py PROGRAM.cob...             # translate, run both, and show the first difference
    python3 checks/screens.py --target rust PROGRAM.cob  # the same for the Rust program, or the Java one
    python3 checks/screens.py --record PROGRAM.cob...    # write what GnuCOBOL shows in PROGRAM.screens

A program says what is typed in a comment: `*> KEYS: 12 ENTER F1`. `cobc` must be in the PATH. The tests in
tests/integration/cobolean/screens/ replay the recorded screens without GnuCOBOL."""

import argparse
import difflib
import fcntl
import os
import pty
import re
import select
import shlex
import signal
import struct
import subprocess
import sys
import tempfile
import termios
import time
from pathlib import Path

LINES, COLUMNS = 24, 80
KEYS = {"ENTER": "\r", "TAB": "\t", "BACKSPACE": "\x7f", "LEFT": "\x1bOD", "RIGHT": "\x1bOC", "UP": "\x1bOA", "DOWN": "\x1bOB"}
KEYS |= {f"F{n}": "\x1bO" + "PQRS"[n - 1] for n in range(1, 5)}
CLOSING = re.compile(r"^(end of program,|Program finished\.) .* key to \w+\.?$")  # GnuCOBOL and Cobolean use their own words
LOOKS = {"1": "bold", "4": "underlined", "5": "blinking", "7": "reversed"}
SEQUENCE = re.compile(rb"\x1b\[([?\d;]*)([A-Za-z])|\x1b[()][A-Z0-9]|\x1b[=>78HDM]|[\x00-\x1f]|[^\x00-\x1f\x1b]+")


class Screen:
    """What a VT100 shows, for the sequences that curses sends to one."""

    def __init__(self) -> None:
        self.y = self.x = 0
        self.look = ""
        self.pending = b""
        self.ended = False
        self.cells = [[(" ", "")] * COLUMNS for _ in range(LINES)]

    def feed(self, data: bytes) -> None:
        """Show these bytes; an unfinished sequence waits for its end."""
        data, i = self.pending + data, 0
        while i < len(data) and (m := SEQUENCE.match(data, i)):
            i = m.end()
            if m[2]:
                self.command(m[2].decode(), m[1].decode())
            elif m[0][0] >= 32:
                self.write(m[0].decode("latin-1"))
            else:
                self.control(m[0])
        self.pending = data[i:]

    def write(self, text: str) -> None:
        """A character after the last column goes to the next line."""
        for c in text:
            if self.x == COLUMNS:
                self.x = 0
                self.control(b"\n")
            self.cells[self.y][self.x] = (c, self.look)
            self.x += 1

    def control(self, c: bytes) -> None:
        """A control character: return, backspace, line feed."""
        if c == b"\r":
            self.x = 0
        elif c == b"\b":
            self.x = max(min(self.x, COLUMNS - 1) - 1, 0)
        elif c == b"\n" and self.y < LINES - 1:
            self.y += 1
        elif c == b"\n":
            self.cells = [*self.cells[1:], [(" ", "")] * COLUMNS]

    def command(self, name: str, text: str) -> None:
        """A sequence `ESC [ text name`."""
        numbers = [int(x or 0) for x in text.strip("?").split(";")]
        n = numbers[0] or 1
        if name == "H":
            self.y, self.x = min(n, LINES) - 1, min((numbers[1] if len(numbers) > 1 else 1) or 1, COLUMNS) - 1
        elif name in "AB":
            self.y = max(min(self.y + (n if name == "B" else -n), LINES - 1), 0)
        elif name in "CD":
            self.x = max(min(self.x + (n if name == "C" else -n), COLUMNS - 1), 0)
        elif name in "JK":
            self.erase(numbers[0], name == "J")
        elif name == "m":
            for w in text.split(";"):
                self.look = " ".join(sorted({*self.look.split(), LOOKS[w]})) if w in LOOKS else ""
        elif name not in "hlr":
            raise ValueError(f"unknown sequence {text}{name}")

    def erase(self, how: int, screen: bool) -> None:
        """After the cursor (0), before it (1), or everything (2)."""
        first, last = (0 if how else self.x), (self.x if how == 1 else COLUMNS - 1)
        for y in range(LINES):
            for x in range(COLUMNS):
                after, before = screen and y > self.y and how != 1, screen and y < self.y and how
                if after or before or y == self.y and first <= x <= last:
                    self.cells[y][x] = (" ", "")

    def text(self) -> str:
        """The lines that are not empty, the looks, and the cursor."""
        out = []
        for y, line in enumerate(self.cells, 1):
            shown = CLOSING.sub("(waits for a key to close)", "".join(c for c, _ in line).rstrip())
            out += [f"{y:2}|{shown}"] if shown else []
            for look in sorted({look for c, look in line if look}):
                out.append("  |" + "".join("^" if x == look else " " for _, x in line).rstrip() + f" {look}")
        return "\n".join([*out, f"cursor {self.y + 1},{min(self.x, COLUMNS - 1) + 1}"])


def keys(source: Path) -> list[str]:
    """The keys that the program announces, and what each one sends."""
    found = re.search(r"\*> KEYS: (.*)", source.read_text())
    return found[1].split() if found else []


def session(command: list[str], typed: list[str], folder: Path, expected: list[str] | None = None) -> list[str]:
    """The screen at the start, after each key, and the exit code once the program ends. With `expected`, a key is typed as soon as the
    screen is the one expected, and the session ends at the first difference; without it, once nothing moves."""
    pid, fd = pty.fork()
    if not pid:
        os.chdir(folder)
        fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack("HHHH", LINES, COLUMNS, 0, 0))
        os.execvpe(command[0], command, {**os.environ, "TERM": "vt100", "LC_ALL": "C"})
    screen, shown = Screen(), []
    try:
        for step, key in enumerate(["", *typed]):
            os.write(fd, KEYS.get(key, key).encode())
            goal = expected[step] if expected and step < len(expected) else None
            shown.append(f"--- {key or 'start'}\n{settle(fd, screen, goal and goal.partition(chr(10))[2])}")
            if screen.ended or expected and shown[-1] != goal:
                break
        if expected and shown == expected[:-1]:
            settle(fd, screen, "the end")
        if screen.ended:
            shown.append(f"--- exit {os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])}")
            pid = 0
    finally:
        os.close(fd)
        if pid:
            os.kill(pid, signal.SIGKILL)
            os.waitpid(pid, 0)
    return shown


def settle(fd: int, screen: Screen, goal: str | None) -> str:
    """Read until the screen is the one expected, or until nothing comes any more."""
    end, quiet = time.monotonic() + 10, 10.0 if goal else 0.8
    while time.monotonic() < end and not (goal and screen.text() == goal):
        if not select.select([fd], [], [], quiet)[0]:
            break
        try:
            data = os.read(fd, 65536)
        except OSError:
            data = b""
        if not data:  # the program ended: Linux gives an error, macOS gives nothing
            screen.ended = True
            break
        screen.feed(data)
    return screen.text()


def translated(source: Path, folder: Path, target: str) -> list[str]:
    """Translate a program, and return the command that runs it."""
    command = [sys.executable, "-m", "cobolean", "--free", str(source), "-o", str(folder), "--target", target]
    written = subprocess.run(command, check=True, capture_output=True, text=True).stdout
    if target == "python":
        return [sys.executable, str(folder / f"{source.stem}.py")]
    return shlex.split(written.partition("To run it: ")[2].splitlines()[0])


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--record", action="store_true")
    a.add_argument("--target", choices=("python", "java", "rust"), default="python")
    a.add_argument("programs", nargs="+", type=Path)
    args, failed = a.parse_args(), 0
    for source in args.programs:
        with tempfile.TemporaryDirectory() as work:
            here = Path(work)
            subprocess.run(["cobc", "-x", "-w", "-free", "-o", here / "reference", source.resolve()], check=True)
            reference = session([str(here / "reference")], keys(source), here)
            if args.record:
                source.with_suffix(".screens").write_text("\n".join(reference) + "\n")
                continue
            ours = session(translated(source, here / "out", args.target), keys(source), here)
        same = ours == reference
        failed += not same
        print(source.name, "identical" if same else "\n".join(difflib.unified_diff(reference, ours, "GnuCOBOL", "Cobolean", lineterm="")))
    return min(failed, 1)


if __name__ == "__main__":
    sys.exit(main())
