"""The parser is one class made of parts: a name defined twice would silently replace the other one."""

import ast
from collections import Counter
from pathlib import Path

from cobolean import paths


def names(tree: ast.Module) -> tuple[list[str], set[str]]:
    """The methods of the parts, and the attributes that they set."""
    methods, attributes = [], set()
    for part in tree.body:
        if isinstance(part, ast.ClassDef) and part.name.endswith(("Parser", "ParserState", "Outside")):
            methods += [x.name for x in part.body if isinstance(x, ast.FunctionDef)]
            stored = (x for x in ast.walk(part) if isinstance(x, ast.Attribute) and isinstance(x.ctx, ast.Store))
            attributes |= {x.attr for x in stored if isinstance(x.value, ast.Name) and x.value.id == "self"}
    return methods, attributes


def test_no_part_of_the_parser_hides_another() -> None:
    """Python would keep the first definition without a word."""
    # GIVEN every part of the parser
    package = Path(paths.__file__).parent
    parts = [names(ast.parse(f.read_text(encoding="utf-8"))) for f in (*sorted((package / "parser").glob("*.py")), package / "embedded.py")]
    # WHEN their names are put together
    methods = Counter(name for found, _ in parts for name in found)
    attributes = set().union(*(found for _, found in parts))
    # THEN each method has one definition, and no attribute has its name
    assert [name for name, times in methods.items() if times > 1] == []
    assert sorted(set(methods) & attributes) == []
