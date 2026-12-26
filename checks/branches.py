"""Which branches of a translated program a run takes: each IF, loop and size error counts twice, once for each way out.

The Python translation is measured, not the COBOL: Lean proves that it has the same tests as the COBOL program that the parser read."""

import ast
import os
from pathlib import Path

LOG = "COBOLEAN_BRANCHES"  # the environment variable that names the file where a run writes the branches it takes, and what it compares
OPERATORS = {ast.Eq: "eq", ast.NotEq: "ne", ast.Lt: "lt", ast.LtE: "le", ast.Gt: "gt", ast.GtE: "ge"}
Pair = tuple[str, str]
MAX_PAIRS = 400
PRELUDE = f'''
import operator as _operator
import os as _os
_seen, _pairs = set(), set()
_log = _os.open(_os.environ["{LOG}"], _os.O_WRONLY | _os.O_APPEND)
def _took(n):
    if n not in _seen:
        _seen.add(n)
        _os.write(_log, b"%d\\n" % n)
def _way(n, test):
    _took(2 * n + (not test))
    return test
def _note(a, b):
    if len(_pairs) < {MAX_PAIRS}:
        pair = "%s %s\\n" % tuple(str(getattr(x, "s", x)).encode("latin-1", "replace")[:40].hex() or "-" for x in (a, b))
        if pair not in _pairs:
            _pairs.add(pair)
            _os.write(_log, pair.encode())
def _numbers(name, a, b):
    _note(a, b)
    return getattr(_operator, name)(a, b)
_compare = compare
def compare(a, b):
    _note(a, b)
    return _compare(a, b)
'''


class _Marker(ast.NodeTransformer):
    """Number the decisions of a program, and record each way out of them."""

    def __init__(self) -> None:
        self.decisions = 0

    def _next(self) -> int:
        self.decisions += 1
        return self.decisions - 1

    def _test(self, node: ast.If | ast.While) -> ast.AST:
        if not isinstance(node.test, ast.Constant):
            node.test = ast.Call(ast.Name("_way", ast.Load()), [ast.Constant(self._next()), node.test], [])
        return self.generic_visit(node)

    visit_If = visit_While = _test

    def visit_Compare(self, node: ast.Compare) -> ast.AST:
        """Note the two numbers of a comparison: an input where one is replaced by the other may take the other branch."""
        operator = OPERATORS.get(type(node.ops[0]))
        if not operator or len(node.ops) > 1 or _is_text(node.left):
            return self.generic_visit(node)
        return ast.Call(ast.Name("_numbers", ast.Load()), [ast.Constant(operator), self.visit(node.left), self.visit(node.comparators[0])], [])

    def visit_Try(self, node: ast.Try) -> ast.AST:
        """Tell a calculation that fits from a size error."""
        if len(node.handlers) == 1 and isinstance(caught := node.handlers[0].type, ast.Name) and caught.id == "ArithmeticError":
            n = self._next()
            node.orelse.insert(0, _call(2 * n))
            node.handlers[0].body.insert(0, _call(2 * n + 1))
        return self.generic_visit(node)


def _is_text(node: ast.expr) -> bool:
    return isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "compare"


def _call(way: int) -> ast.stmt:
    return ast.Expr(ast.Call(ast.Name("_took", ast.Load()), [ast.Constant(way)], []))


def instrument(text: str) -> tuple[str, int]:
    """Give the program that records its branches, and how many it has."""
    tree, marker = ast.parse(text), _Marker()
    body = []
    for node in tree.body:
        is_start = isinstance(node, ast.If)  # if __name__ == "__main__"
        body.append(node if is_start else marker.visit(node))
    imports = max((n for n, node in enumerate(body) if isinstance(node, ast.Import | ast.ImportFrom)), default=0) + 1
    tree.body = [*body[:imports], *ast.parse(PRELUDE).body, *body[imports:]]
    return ast.unparse(ast.fix_missing_locations(tree)), 2 * marker.decisions


def empty_log(folder: Path) -> Path:
    """Make the file where a run, as nobody, will write."""
    path = folder / f"branches_{os.getpid()}"
    path.write_bytes(b"")
    path.chmod(0o666)
    return path


def taken(log: Path) -> set[int]:
    """Read the branches that a run took."""
    return {int(line) for line in log.read_bytes().splitlines() if line.isdigit()}


def compared(log: Path) -> set[Pair]:
    """Read the values that a run compared with each other, without the spaces around them."""
    pairs = (line.split() for line in log.read_text(encoding="ascii").splitlines() if " " in line)
    decoded = ((bytes.fromhex(x) if x != "-" else b"" for x in pair) for pair in pairs)
    return {(a.decode("latin-1").strip(), b.decode("latin-1").strip()) for a, b in decoded}
