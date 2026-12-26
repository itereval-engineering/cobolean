"""Run unknown programs without network, as nobody, with limits and a frozen clock, and collect all that they produce.

It needs root, util-linux (unshare, setpriv, prlimit) and libfaketime. LIBFAKETIME gives the path of libfaketime.so.1 when it
is not in the folder where Debian installs it. CPU_SECONDS: the limit of each run (default 1)."""

import os
import shutil
import stat
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import NamedTuple

NOBODY = 65534
CLOCK = "2026-03-14 09:26:53"
FAKETIME = Path(os.environ.get("LIBFAKETIME", "/usr/lib/x86_64-linux-gnu/faketime/libfaketime.so.1"))
OUTPUT_LIMIT = 3_000_000
JAIL = [
    *["unshare", "-n", "setpriv", f"--reuid={NOBODY}", f"--regid={NOBODY}", "--clear-groups"],
    *["prlimit", f"--fsize={OUTPUT_LIMIT}", "--as=2000000000", f"--cpu={os.environ.get('CPU_SECONDS', '1')}", "--core=0"],
    *["env", f"LD_PRELOAD={FAKETIME}", f"FAKETIME={CLOCK}"],
]
Extra = tuple[tuple[str, str], ...]
Files = dict[str, bytes]


class Outcome(NamedTuple):
    """What a run leaves: its return code (or "timeout"), its screen, its files and the end of its error output."""

    code: int | str
    screen: bytes
    files: Files
    errors: str


def check_ready(work: Path) -> None:
    """Stop before the first run: a jail that cannot start would fail alike for both programs, which would look like an agreement."""
    if os.geteuid():
        sys.exit("The sandbox needs root, to run the programs as nobody.")
    if missing := [tool for tool in ("unshare", "setpriv", "prlimit") if not shutil.which(tool)]:
        sys.exit(f"The sandbox needs {', '.join(missing)} (package util-linux).")
    if not FAKETIME.exists():
        sys.exit(f"{FAKETIME} is missing: install faketime, or give the path of libfaketime.so.1 in LIBFAKETIME.")
    for path in (work.resolve(), FAKETIME.resolve()):
        if closed := [folder for folder in path.parents if not folder.stat().st_mode & stat.S_IXOTH]:
            sys.exit(f"The programs run as nobody, who cannot enter {closed[-1]}: move {path} elsewhere.")


def give_to_nobody(folder: Path) -> None:
    """Let the program write in its folder."""
    for path in (folder, *folder.rglob("*")):
        os.chown(path, NOBODY, NOBODY, follow_symlinks=False)


def files_under(base: Path, folder: Path) -> dict[str, Path]:
    """Name the files under `base` as a program that runs in `folder` does."""
    return {os.path.relpath(path, folder): path for path in sorted(base.rglob("*")) if path.is_file()}


def run(command: list[str], folder: Path, stdin: bytes, extra: Extra = ()) -> Outcome:
    """Run a command in a folder made by difftest.workspace, whose base is four levels above."""
    env = {"PATH": "/usr/bin:/bin:/usr/local/bin", "TZ": "UTC", "LANG": "C.UTF-8", "HOME": "/tmp", **dict(extra)}
    screen = folder.parent / (folder.name + ".out")
    code: int | str = "timeout"
    errors = ""
    with screen.open("wb") as output:
        try:
            r = subprocess.run([*JAIL, *command], cwd=folder, input=stdin, stdout=output, stderr=subprocess.PIPE, env=env, timeout=2)
            code, errors = r.returncode, r.stderr[-300:].decode("latin-1")
        except subprocess.TimeoutExpired:
            pass
    written = screen.read_bytes()[:OUTPUT_LIMIT]
    screen.unlink()
    files = {name: path.read_bytes()[:OUTPUT_LIMIT] for name, path in files_under(folder.parents[3], folder).items()}
    return Outcome(code, written, files, errors)


def same_start(a: bytes, b: bytes) -> bool:
    """Compare two screens cut at different moments, but for the last byte, which may be half written."""
    n = max(0, min(len(a), len(b), OUTPUT_LIMIT - 100_000) - 1)
    return a[:n] == b[:n]


def screens_apart(names: tuple[str, str], a: bytes, b: bytes) -> str:
    """Show two screens around their first difference."""
    at = next((k for k, (x, y) in enumerate(zip(a, b, strict=False)) if x != y), min(len(a), len(b)))
    around = slice(max(0, at - 40), at + 40)
    return f"{names[0]} {a[around]!r} | {names[1]} {b[around]!r}"


def files_apart(a: Mapping[str, bytes], b: Mapping[str, bytes]) -> str:
    """Show the start of the first two files that differ."""
    return "files " + str([(name, a.get(name, b"-")[:60], b.get(name, b"-")[:60]) for name in sorted({*a, *b}) if a.get(name) != b.get(name)][:2])
