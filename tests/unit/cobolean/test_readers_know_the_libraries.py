"""A function or a format that a writer uses and that its reader does not know makes --prove refuse a correct translation."""

import re
from pathlib import Path

import pytest

from cobolean import java_writer, rust_writer

NAMES = [f.partition(":")[0] for functions in java_writer.LIBRARY.values() for f in functions.split()]


@pytest.mark.parametrize("name", NAMES)
def test_the_functions_are_known(root: Path, name: str) -> None:
    """The list of the writers is compared with the text of the readers."""
    java = (root / "readers" / "Java2Lean.java").read_text(encoding="utf-8")
    rust = (root / "readers" / "rust2lean" / "src" / "main.rs").read_text(encoding="utf-8")
    in_java = java_writer.RENAMED.get(name, re.sub(r"_(\w)", lambda m: m[1].upper(), name))
    assert re.search(rf"\b{in_java}\b", " ".join(re.findall(r'names\("""(.*?)"""\)', java, re.DOTALL)))
    assert re.search(rf"\b{name}\b", " ".join(re.findall(r'const (?:FREE|METHODS|EFFECTS): &str = "(.*?)"', rust, re.DOTALL)))


def test_the_formats_are_known(root: Path) -> None:
    """The same for the formats of the numbers."""
    java = (root / "readers" / "Java2Lean.java").read_text(encoding="utf-8")
    rust = (root / "readers" / "rust2lean" / "src" / "main.rs").read_text(encoding="utf-8")
    methods = {m for usages in (java_writer.USAGES, java_writer.IBM_USAGES) for m in usages.values()}
    assert [m for m in methods if f'"{m[1:-2]}", List.of(' not in java] == []
    assert [u for u in rust_writer.USAGES.values() if u != "Disp" and f'"Usage::{u}" =>' not in rust] == []
