"""Runs a translated program so that it can only touch the files of one folder.

    python confined.py PROGRAM.py

The current folder is the only place where the program can write. This guards against a COBOL program that names a file
elsewhere, on purpose or not. It relies on Python's audit events: it is a safety net, not a sandbox against hostile code."""

import os
import runpy
import sys
from pathlib import Path

BLOCKED = 78
FORBIDDEN = (
    "socket.",
    "subprocess.",
    "os.system",
    "os.exec",
    "os.posix_spawn",
    "os.fork",
    "os.remove",
    "os.rename",
    "os.mkdir",
    "os.rmdir",
    "os.link",
    "os.symlink",
    "shutil.",
    "ctypes.dlopen",
)


def refuse(reason: str) -> None:
    """End at once: the program must not go on as if the file did not exist."""
    sys.stdout.flush()
    os.write(2, f"BLOCKED: {reason}\n".encode())
    os._exit(BLOCKED)


def install(work: Path, program: Path) -> None:
    """Refuse what the program has no reason to do."""
    allowed = str(work.resolve()) + os.sep
    library = tuple(str(Path(p).resolve()) + os.sep for p in {sys.prefix, sys.base_prefix, program.parent, *sys.path} if p)
    changes = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND

    def hook(event: str, args: tuple) -> None:
        if event == "open" and isinstance(args[0], str | bytes | os.PathLike):
            path = os.path.realpath(os.fsdecode(args[0]))
            if path.startswith(allowed) or not (args[2] or 0) & changes and path.startswith(library):
                return
            refuse(f"the program tried to open {path}, outside its folder")
        elif event.startswith(FORBIDDEN):
            refuse(f"the program tried to use {event}")

    sys.addaudithook(hook)


def main() -> None:
    """Limit memory where the system can, then run the program as a script."""
    program = Path(sys.argv[1]).resolve()
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(program.parent))
    try:
        import resource

        limits = (2 * 1024**3, 2 * 1024**3)
        resource.setrlimit(resource.RLIMIT_DATA, limits)
        resource.setrlimit(resource.RLIMIT_FSIZE, (512 * 1024**2, 512 * 1024**2))
    except (ImportError, ValueError, OSError):
        pass
    sys.argv = [str(program)]
    install(Path.cwd(), program)
    runpy.run_path(str(program), run_name="__main__")


if __name__ == "__main__":
    main()
