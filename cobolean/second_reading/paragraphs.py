"""The paragraphs of both readings, and where PERFORM and GO TO go."""

from __future__ import annotations

from itertools import pairwise

from cobolean.parser.model import Program
from cobolean.second_reading.comparison import Comparison, Difference
from cobolean.second_reading.procedure import Procedure
from cobolean.second_reading.tree import Tree


def compare_procedure(mine: Procedure, p: Program, tree: Tree, comparison: Comparison) -> None:
    """The first reading puts the DECLARATIVES last."""
    order = sorted(range(len(mine.paragraphs)), key=lambda k: mine.paragraphs[k].declarative)
    everything = [(python, cobol, tree.nodes(body)) for python, cobol, body in p.paras]
    theirs = everything
    theirs = [x for x in theirs if x[1] or x[2]]
    found = [mine.paragraphs[k] for k in order]
    if found and not found[0].name and (not theirs or theirs[0][1]):  # statements before the first name that do nothing
        comparison.bodies(found.pop(0).body, [])
    if [x.name for x in found] != [x[1] for x in theirs]:
        raise Difference(0, "the paragraphs are not the same")
    ranks = {id(x): k for k, x in enumerate(mine.paragraphs)}
    places = {python: ranks[id(x)] for x, (python, _, _) in zip(found, theirs, strict=True)}
    for (before, _, _), (python, _, _) in pairwise(everything):  # the end of a section, that the first reading adds
        places.setdefault(python, places.get(before, -1))
    comparison.operations.places = places
    for x, (_, _, nodes) in zip(found, theirs, strict=True):
        comparison.operations.section = x.section
        comparison.bodies(x.body, nodes)
