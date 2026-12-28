"""The reader of the proof refuses a Python text that would run something else than its Lean term, wherever the difference is."""

import ast

import pytest

from cobolean.python_reader import Reader
from cobolean.python_syntax import Bad

TEXT = '''"""T.cbl"""
from cobolrt import *

ws = Storage([
    Item("a", Text(3), value="abc"),
    Item("n", Num(3, usage="comp3")),
    Item("g", children=[Item("b", Text(1)), Item("c", Text(1))], occurs=2),
], files=[File("f", "F", "a", org="line")])


def p():
    display(ws.text.a)
    ws.n = Decimal("1.50")


def main():
    perform(p, p)
    raise StopRun


if __name__ == "__main__":
    run(ws, [p], main)
'''


def term(text: str) -> str:
    """What Lean is told about a text."""
    return Reader(text).program("Prog")


def test_a_translation_is_read() -> None:
    """The other tests would prove nothing about a text that is always refused."""
    assert '.mk "a" (.text 3 false) 0 "" (.str "abc") []' in term(TEXT)


@pytest.mark.parametrize(
    ("old", "new"),
    [
        # what runs when the function is defined, or takes its place
        ("def p():", 'def p(*, extra=print("EXTRA")):'),
        ("def p():", "def p(x, /):"),
        ("def p():", "def p(*a):"),
        ("def p():", "def p(**a):"),
        ("def p():", 'def p() -> print("EXTRA"):'),
        ("def p():", "@print\ndef p():"),
        ("def p():", "async def p():"),
        # a paragraph with the name of something that the reader believes it knows
        ("def p():", "def Decimal():"),
        ("def p():", "def __name__():"),
        ("def p():", "def range():"),
        ("def p():", "def ws():"),
        # around the functions
        ("run(ws, [p], main)\n", 'run(ws, [p], main)\nelse:\n    print("EXTRA")\n'),
        ("run(ws, [p], main)", "run(ws, {p}, main)"),
        ("from cobolrt", "from .cobolrt"),
        ("import *", "import run"),
        ("ws = Storage", "ws = run = Storage"),
        ('"""T.cbl"""', '# coding: latin-1\n"""T.cbl"""'),
        ('"""T.cbl"""', 'f"""{print()}"""'),
        # in the data
        ('value="abc"', 'value=ALL("a", x=print("EXTRA"))'),
        ('children=[Item("b", Text(1)), Item("c", Text(1))]', 'children={Item("b", Text(1)), Item("c", Text(1))}'),
        ('usage="comp3"', 'usage="disp) 0 .none []"'),
        ('Item("b"', 'Item("a"'),
        ('Item("b"', 'Item("text"  "B"'),
        ('org="line")', 'org="line"), File("f", "G", "a", org="line")'),
        # in a statement
        ("ws.text.a", "ws.text.a[0,]"),
        ('"1.50"', '"-0.00"'),
        ('"1.50"', '"1.5_0"'),
    ],
)
def test_another_program_is_refused(old: str, new: str) -> None:
    """Each of these texts is another program for Python; for most of them, the term used to be that of the first text."""
    # GIVEN a translation with one part changed
    text = TEXT.replace(old, new, 1)
    if new.startswith("def ") and new.endswith("():"):
        name = new[4:-3]
        text = text.replace("perform(p, p)", f"perform({name}, {name})").replace("[p]", f"[{name}]")
    if "children={" in new:
        text = text.replace("])], occurs", "])}, occurs")
    assert text != TEXT
    ast.parse(text)
    # WHEN it is read
    # THEN it is refused
    with pytest.raises(Bad):
        term(text)


def test_no_part_of_the_tree_is_skipped() -> None:
    """A call is put in each empty place of the tree, whatever it is: the reader must see it."""
    tree = ast.parse(TEXT)
    seen = 0
    for node in list(ast.walk(tree)):
        for part, value in list(ast.iter_fields(node)):
            if value or part in ("kind", "level", "is_async", "type_comment", "type_ignores", "vararg", "kwarg") or isinstance(node, ast.Constant):
                continue
            call = ast.parse("print(1)").body[0]
            assert isinstance(call, ast.Expr)
            new = {"kw_defaults": None, "body": call, "orelse": call, "finalbody": call, "keywords": ast.keyword("x", call.value)}.get(part, call.value)
            setattr(node, part, [new] if isinstance(value, list) else new)
            try:
                text = ast.unparse(tree)
                ast.parse(text)
            except (SyntaxError, AttributeError, IndexError, TypeError, ValueError):
                continue  # Python has no text for this tree
            finally:
                setattr(node, part, value)
            if ast.dump(ast.parse(text)) == ast.dump(ast.parse(ast.unparse(tree))):
                continue
            seen += 1
            with pytest.raises(Bad):
                term(text)
    assert seen > 10
