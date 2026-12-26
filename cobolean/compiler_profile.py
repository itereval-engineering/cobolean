"""What a given IBM compiler has confirmed, according to the report of the test kit.

Each translated statement relies on rules of the IBM mode, and each rule is tested by one or several families of the kit.
With a profile, a statement whose rule is not confirmed is refused instead of being guessed. This module only refuses:
it never changes a translation.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from cobolean.source import Unsupported

if TYPE_CHECKING:
    from cobolean.parser.model import Program

#: rule -> (families of the kit, what it says)
RULES = {
    "decimals": (("DEC",), "decimals kept during a division"),
    "rounded quotient": (("RND", "VAL"), "decimals of a quotient with ROUNDED"),
    "limit": (("LIM",), "intermediate result longer than the limit of ARITH"),
    "literal": (("LIT", "LIU"), "digits counted for a decimal literal"),
    "division by zero": (("DZE",), "division by zero under ON SIZE ERROR"),
    "rounding": (("ARR",), "rounding of a result"),
    "arithmetic": (("ARI",), "ADD, SUBTRACT, MULTIPLY, DIVIDE, COMPUTE"),
    "overflow": (("SOM", "SOU"), "ON SIZE ERROR with ROUNDED"),
    "remainder": (("RST", "RSU"), "DIVIDE ... REMAINDER"),
    "lost digits": (("DEP", "DEQ"), "MOVE of a COMP-3 that loses its first digits"),
    "editing": (("EDI", "EDS"), "edited number"),
    "text": (("TXT",), "MOVE of a text"),
    "justified": (("JUS", "JUT"), "MOVE ALL to a JUSTIFIED field"),
    "text and number": (("NUM",), "MOVE between a text and a number"),
    "comparison": (("CMP",), "comparison of numbers"),
    "text order": (("ORD",), "EBCDIC order of texts"),
    "sort": (("TRI",), "EBCDIC order of a sort"),
    "display": (("AFF",), "DISPLAY of a number"),
    "accept": (("ACC",), "ACCEPT"),
    "file sort": (("SRF",), "SORT of files"),
    "file": (("FIC", "SEQ"), "sequential file and FILE STATUS"),
    "indexed file": (("VSM",), "indexed file (VSAM KSDS)"),
    "call": (("CAL",), "CALL and its arguments"),
    "strings": (("CHA",), "STRING, UNSTRING, INSPECT, reference modification"),
    "function": (("FON",), "intrinsic function"),
    "group": (("GRP",), "group and INITIALIZE"),
    "control": (("CTL",), "PERFORM, EVALUATE, conditions"),
    "binary": (("TRU",), "binary cut to its PICTURE"),
}
ARITHMETIC = {"add", "sub", "mul", "div", "neg", "pow"}
CONVERSIONS = {"quotient", "cut", "remainder", "text_to_num", "unedit", "unedit_as", "overlay", "compare", "digits"}
FILE_EFFECTS = ("open", "close", "read", "write", "rewrite", "delete", "start")


def _nodes(tree: object) -> Iterator[tuple]:
    """Every node of a tree, without entering the blocks of statements, which are studied on their own."""
    if isinstance(tree, tuple) and tree:
        if isinstance(tree[0], str):
            yield tree
        for child in tree:
            if not isinstance(child, list):
                yield from _nodes(child)


def _loses_digits(kind: tuple, source: tuple, fields: dict) -> bool:
    """A COMP-3 field moved to a shorter one with more decimals."""
    item = fields.get(source[2]) if source[0] == "load" and source[1] == "value" else None
    if not item or item.kind[0] != "num" or item.kind[4] not in ("comp3", "zcomp3"):
        return False
    _, digits, scale = item.kind[:3]
    return digits - scale > kind[1] - kind[2] and kind[2] > scale


def _target_rules(mode: str, kind: tuple, source: tuple, fields: dict) -> set[str]:
    """The rules that depend on the kind of the field that receives the value."""
    if kind[0] == "edited":
        return {"editing"}
    if kind[0] == "num" and mode != "raw":
        return ({"binary"} if kind[4] in ("comp", "zcomp") else set()) | ({"lost digits"} if _loses_digits(kind, source, fields) else set())
    if kind[0] in ("text", "textj") and mode == "move":
        return {"justified" if kind[0] == "textj" and source[0] == "fill" else "text"}
    return {"group"} if kind[0] == "group" or mode == "raw" else set()


def _assignment_rules(statement: tuple, fields: dict, primitives: set[str], computes: bool) -> set[str]:
    tag, mode, name, _, source = statement[:5]
    item, rounded = fields.get(name), "round" in mode
    found = _target_rules(mode, item.kind if item else ("text",), source, fields)
    if "quotient" in primitives:
        found.add("rounded quotient" if rounded else "decimals")
        if tag == "try":
            found.add("division by zero")
    if computes:
        found.add("arithmetic")
    if rounded:
        found |= {"rounding"} | ({"overflow"} if tag == "try" and "check" in mode else set())
    if "remainder" in primitives:
        found.add("remainder")
    return found


def _effect_rules(name: str, arguments: tuple, indexed: set[str]) -> set[str]:
    """The rules behind a statement that acts outside the memory of the program."""
    if name == "display":
        return {"display"} if any(a[:2] == ("load", "show") for a in arguments) else set()
    if name.startswith("sort_") or name == "release":
        return {"sort" if name == "sort_table" else "file sort"}
    if name.startswith(("call_", "bind")):
        return {"call"}
    if name.startswith(FILE_EFFECTS):
        return {"indexed file" if arguments and arguments[0][0] == "str" and arguments[0][1] in indexed else "file"}
    if name.startswith(("string", "unstring", "inspect")):
        return {"strings"}
    return {"accept": {"accept"}, "initialize": {"group"}}.get(name, set())


def _comparison_rule(operator: str, left: tuple) -> str:
    if left[:2] != ("prim", "compare"):
        return "comparison"
    return "control" if operator in ("eq", "ne") else "text order"


def rules(statement: tuple, fields: dict, indexed: set[str]) -> set[str]:
    """The rules that a statement of the resolved tree relies on. `indexed`: the names of the indexed files."""
    nodes = list(_nodes(statement))
    primitives = {n[1] for n in nodes if n[0] == "prim"}
    computes = any(n[0] in ARITHMETIC for n in nodes) or "quotient" in primitives
    found = {"call"} if statement[0] == "callref" else set()
    if statement[0] in ("assign", "try"):
        found |= _assignment_rules(statement, fields, primitives, computes)
    if "cut" in primitives:
        found.add("limit")
    if primitives & {"text_to_num", "unedit", "unedit_as"}:
        found.add("text and number")
    if primitives & {"overlay", "sub"}:
        found.add("strings")
    if primitives - CONVERSIONS:
        found.add("function")
    for n in nodes:
        if n[0] == "cmp":
            found.add(_comparison_rule(n[1], n[2]))
        elif n[0] in ("eff", "effif"):
            found |= _effect_rules(n[1], n[2], indexed)
    return found


@dataclass
class CompilerProfile:
    """The state of each family of tests on one compiler."""

    system: str
    arith: str
    families: dict[str, str]  # family -> "confirmed", "partly confirmed", "contradicted" or "not tested"

    @staticmethod
    def read(file: Path) -> CompilerProfile:
        """Read `report.json`, written by compare.py of the kit."""
        report = json.loads(file.read_text(encoding="utf-8"))
        seen: dict[str, set[str]] = {}
        for test, state in report.get("states", {}).items():
            seen.setdefault(test[:3], set()).add(state)
        return CompilerProfile(report.get("system"), report["arith"], {family: _family_state(states) for family, states in seen.items()})

    def doubt(self, rule: str) -> str | None:
        """Why the rule is not safe on this compiler, or None when it is confirmed."""
        states = [self.families[f] for f in RULES[rule][0] if f in self.families]
        if "contradicted" in states:
            return "contradicted"
        return None if any(s in ("confirmed", "partly confirmed") for s in states) else "not tested"

    def reservations(self, program: Program) -> list[str]:
        """What this profile does not show for an accepted program: the user must know it."""
        found = []
        if self.system != "zos":
            found.append(f"Rules confirmed on IBM COBOL for {self.system.capitalize()}, not yet on z/OS.")
        partial = {RULES[rule][1] for rule, _ in program.rules if any(self.families.get(f) == "partly confirmed" for f in RULES[rule][0])}
        if partial:
            found.append(f"Only partly confirmed (some tests do not apply to this system): {'; '.join(sorted(partial))}.")
        return found

    def check(self, program: Program) -> None:
        """Refuse the statements whose rules this compiler does not confirm."""
        for rule, line in sorted(program.rules, key=lambda x: (x[1], x[0])):
            if doubt := self.doubt(rule):
                program.issue(Unsupported(f"rule {doubt} on the target compiler", line, RULES[rule][1]))


def _family_state(states: set[str]) -> str:
    if states & {"different", "abended"}:
        return "contradicted"
    if "identical" not in states:
        return "not tested"
    return "confirmed" if states <= {"identical", "not applicable"} else "partly confirmed"
