"""DFHRESP(...) and DFHVALUE(...) in COBOL statements. TRUSTED (part of the COBOL -> Lean translator)."""

from __future__ import annotations

from cobolean.cics_options import RESP
from cobolean.source import Tok, Unsupported

#: after these, a DFHVALUE is the subject of a new relation
_RELATIONS = {"=", ">", "<", ">=", "<=", "<>", "IS", "NOT", "EQUAL", "EQUALS", "GREATER", "LESS"}


def resp_values(toks: list[Tok]) -> list[Tok]:
    """DFHRESP(NOTFND) is the number 13."""
    out, i = [], 0
    while i < len(toks):
        t = toks[i]
        if t.kind == "word" and t.text == "DFHRESP" and i + 3 < len(toks) and toks[i + 1].text == "(" and toks[i + 3].text == ")":
            name = toks[i + 2].text
            if name not in RESP:
                raise Unsupported(f"DFHRESP({name})", t.line)
            out.append(Tok(str(RESP[name]), t.line, "num", raw=str(RESP[name])))
            i += 4
        else:
            out.append(t)
            i += 1
    return out


def _is_fullword(toks: list[Tok], name: Tok) -> bool:
    """Whether every declaration of this name is PIC S9(8) COMP, the type that IBM gives to such a field."""
    found = 0
    for i in range(1, len(toks) - 3):
        if toks[i].text == name.text and toks[i - 1].kind == "num" and name.kind == "word":
            words = [t.text for t in toks[i + 1 : i + 7] if t.text not in ("IS", "USAGE")]
            if words[:2] not in (["PIC", "S9(8)"], ["PIC", "S9(08)"]) or words[2] not in ("COMP", "BINARY", "COMP-4", "COMPUTATIONAL"):
                return False
            found += 1
    return found == 1


def _other_side(toks: list[Tok], i: int) -> Tok | None:
    """The field that a DFHVALUE at `i` is moved to or compared with; None for any other statement."""
    if toks[i - 1].text == "MOVE" and i + 6 < len(toks) and toks[i + 4].text == "TO":
        return toks[i + 5] if toks[i + 6].kind == "dot" or toks[i + 6].text in ("EXEC", "END-IF", "ELSE") else None
    if toks[i - 1].text == "WHEN":
        return _evaluated(toks, i)
    if toks[i - 1].text in ("OR", "AND") and toks[i - 2].text.startswith("DFHVALUE-") and toks[i + 4].text not in _RELATIONS:
        return _other_side(toks, i - 2)  # the subject and the operator of the relation before
    if toks[i - 1].text != "=":
        return None
    at = i - 3 if toks[i - 2].text == "NOT" else i - 2
    return toks[at] if toks[at - 1].text in ("IF", "OR", "AND", "UNTIL") else None


def _evaluated(toks: list[Tok], i: int) -> Tok | None:
    """The only subject of the EVALUATE that has the WHEN before `i`, if the DFHVALUE is the whole object."""
    depth, k = 0, i - 2
    while k > 0 and toks[k].kind != "dot" and (depth or toks[k].text != "EVALUATE"):
        depth += {"END-EVALUATE": 1, "EVALUATE": -1}.get(toks[k].text, 0) if toks[k].kind == "word" else 0
        k -= 1
    return toks[k + 1] if toks[k].text == "EVALUATE" and toks[k + 2].text == "WHEN" and toks[i + 4].text not in ("THRU", "THROUGH") else None


def value_fields(toks: list[Tok]) -> list[str]:
    """Puts a field in place of each DFHVALUE(X) moved to a fullword or compared with one, and gives the names of these fields.

    The number of each name is left to the outside, that fills the fields when the task starts. Any other DFHVALUE stays, to
    be refused: the translator of CICS writes a literal, that a MOVE to a text would not treat as a field."""
    found, i = [], 0
    while i < len(toks) - 4:
        if toks[i].text == "DFHVALUE" and toks[i + 1].text == "(" and toks[i + 3].text == ")":
            other = _other_side(toks, i)
            if other is not None and _is_fullword(toks, other):
                name = f"DFHVALUE-{toks[i + 2].text}"
                toks[i : i + 4] = [Tok(name, toks[i].line, "word", raw=name)]
                found += [name] if name not in found else []
        i += 1
    return found


def declared_values(names: list[str]) -> str:
    """Their declaration."""
    return "".join(f"\n01 {name} PIC S9(8) COMP." for name in names)
