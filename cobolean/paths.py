"""Where the parts that are not Python live, so that moving a folder changes one file."""

from pathlib import Path

_PACKAGE = Path(__file__).resolve().parent
#: an installed package carries its own copy in `data`; a checkout uses the folders of the repository
INSTALLED = (_PACKAGE / "data").is_dir()
ROOT = _PACKAGE / "data" if INSTALLED else _PACKAGE.parent
LEAN = ROOT / "lean"
PYTHON_RUNTIME = ROOT / "runtimes" / "python"
JAVA_RUNTIME = ROOT / "runtimes" / "java"
RUST_RUNTIME = ROOT / "runtimes" / "rust"
READERS = ROOT / "readers"
BANK = ROOT / "examples" / "bank" / "carddemo"
