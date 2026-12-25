"""Does ibm_unit.py see an error? Each mutant changes one detail of the IBM mode in the Java library, and must be caught.

uv run python checks/ibm_mutants.py"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from java_library import SOURCES

HERE = Path(__file__).resolve().parent
#: class, text of the source, its replacement
MUTANTS = [
    ("Ebcdic", '"00010203372D', '"00010203372E'),
    ("Ibm", "decimals + b.scale() - a.scale()", "decimals + a.scale() - b.scale()"),
    ("Ibm", "b.isZero()", "a.isZero()"),
    ("Ibm", "toScale(decimals, false)", "toScale(decimals, true)"),
    ("Ibm", "digits + decimals)) >= 0", "digits + decimals)) > 0"),
    ("Ibm", ": ' ';\n    }\n\n    /** FUNCTION ORD", ": '0';\n    }\n\n    /** FUNCTION ORD"),
    ("Ibm", "f.signed ? 19 : 20", "20"),
    ("Ibm", "v.sign() < 0", "f.signed"),
    ("Ibm", "n.le(256)", "n.le(255)"),
    ("Ibm", "Dec v = f.load(off);", "Dec v = f.format.zoned() ? null : f.load(off);"),
    ("IbmFormats", "n < 0 && a != 0", "n < 0"),
    ("IbmFormats", "n.signum() < 0 && a.signum() != 0", "n.signum() < 0"),
    ("IbmFormats", "c <= 'R'", "c <= 'Q'"),
    ("IbmFormats", "i == at && f.signed", "i == at"),
    ("IbmFormats", "digits <= 9 ? 4", "digits < 9 ? 4"),
    ("IbmFormats", "f.digits % 2 == 0", "false"),
    ("IbmFormats", "&& sign != 15", ""),
    ("IbmFormats", "sign == 13 && !f.signed", "false"),
    ("IbmFormats", "!f.signed ? 15", "!f.signed ? 12"),
    ("IbmFormats", "if (!whole && (big", "if (false && (big"),
    ("IbmFormats", "(f.signed ? 1 : 0)", "0"),
    ("IbmFormats", "f.signed ? (byte) first : first", "first"),
    ("IbmFormats", "whole ? v : v %", "v %"),
    ("IbmFormats", "digits - 18", "digits - 17"),
    ("IbmEdit", "floating != 0 ? 1 : 0", "0"),
    ("IbmEdit", "negative && zero && any", "false && any"),
    ("IbmEdit", "if (zone) placeSign(out, floating, negative);\n                zone", "zone"),
    ("IbmEdit", "c == '.' ? c : fill", "fill"),
    ("IbmEdit", "out.append(zone ? fill : c == 'B'", "out.append(c == 'B'"),
    ("IbmEdit", "&& !(i > 0 && pic.charAt(i - 1) == 'D')", ""),
    ("IbmEdit", "negative ? '-' : c == '+' ? '+' : ' '", "negative ? '-' : '+'"),
    ("IbmEdit", "c == '9' || d != '0'", "d != '0'"),
]


def caught(name: str, text: str, replacement: str) -> bool:
    """A mutant that no longer matches the source must fail loudly, or the count would lie."""
    with tempfile.TemporaryDirectory() as folder:
        sources = Path(shutil.copytree(SOURCES, Path(folder) / "cobol"))
        file = sources / f"{name}.java"
        original = file.read_text(encoding="utf-8")
        assert text in original, (name, text)
        file.write_text(original.replace(text, replacement), encoding="utf-8")
        result = subprocess.run([sys.executable, str(HERE / "ibm_unit.py"), "20000", "--sources", str(sources)], capture_output=True, text=True)
        if "does not compile" in result.stderr:
            sys.exit(f"{name}: {text} -> {replacement}\n{result.stderr}")
        return result.returncode != 0


def main() -> int:
    missed = [m for m in MUTANTS if not caught(*m)]
    for name, text, replacement in missed:
        print("Not seen:", name, text, "->", replacement)
    print(f"{len(MUTANTS)} mutants, {len(MUTANTS) - len(missed)} caught")
    return bool(missed)


if __name__ == "__main__":
    sys.exit(main())
