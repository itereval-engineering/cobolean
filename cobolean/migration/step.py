"""What the script of a job starts instead of a program: python3 step.py MIGRATION BUILD, in the folder of the step."""

import os
import sys
from pathlib import Path

sys.path[0] = str(Path(__file__).resolve().parent.parent.parent)  # this folder has names that others may import

from cobolean.migration.ledger import Ledger, MigrationError  # noqa: E402
from cobolean.migration.working import work  # noqa: E402


def main() -> int:
    """Behaves like the program: its screen, its files, its return code."""
    folder, identity = sys.argv[1:]
    try:
        chosen, message = work(Ledger(Path(folder)), identity, Path.cwd(), sys.stdin.buffer.read())
    except (MigrationError, OSError) as error:
        print(f"MIGRATION: {error}", file=sys.stderr)
        return 77
    sys.stdout.buffer.write(chosen.screen)
    sys.stdout.flush()
    print(chosen.error, end="", file=sys.stderr)
    if message:
        print(f"MIGRATION: {message}", file=sys.stderr)
    if place := os.environ.get("COBOLEAN_ENDING"):
        Path(place).write_text(chosen.ending, encoding="ascii")
    return 1 if chosen.ending == "abend" else int(chosen.ending.split()[1]) & 255


if __name__ == "__main__":
    sys.exit(main())
