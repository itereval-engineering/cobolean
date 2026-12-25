"""The reference of the fuzzer: cobolrt.py, and the build of examples/script.rs compared with it."""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


sys.path.insert(0, os.environ.get("COBOLRT", str(ROOT.parent / "python")))


import cobolrt as rt  # noqa: E402


def patch():
    """A stop of the library. The translator refuses a function of a figurative constant other than SPACE."""

    def stops(f):
        def new(s):
            if isinstance(s, rt.ALL) and s.s != " ":
                raise rt.CobolError("text function of a figurative constant")
            return f(s)

        return new

    for name in ("upper", "lower", "reverse", "trim", "trim_left", "trim_right"):
        setattr(rt, name, stops(getattr(rt, name)))


BIN = os.environ.get("SCRIPT_BIN", str(ROOT / "target/release/examples/script"))
