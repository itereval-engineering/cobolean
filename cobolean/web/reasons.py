"""Prepares refusals for the screen: grouped by cause, with their lines, and with a button when a setting can help.

The words come from `cobolean.refusals`, except the advice that names an option of the command line."""

import re
from typing import Any

from cobolean.refusals import CASCADE, explanation
from cobolean.source import Unsupported
from cobolean.web.linemap import FILE_STEP

Action = dict[str, Any]
IBM_MODE: Action = {"label": "Use IBM mode", "set": {"dialect": "ibm-compat"}}
GNU_MODE: Action = {"label": "Use GnuCOBOL mode", "set": {"dialect": "gnucobol"}}
EXTENDED: Action = {"label": "Use IBM mode with ARITH(EXTEND)", "set": {"dialect": "ibm-extend"}}
FREE: Action = {"label": "Read as free format", "set": {"format": "free"}}
FIXED: Action = {"label": "Read as fixed format", "set": {"format": "fixed"}}
DOUBLE: Action = {"label": 'QUOTE is "', "set": {"quote": "double"}}
SINGLE: Action = {"label": "QUOTE is '", "set": {"quote": "single"}}

#: (pattern of the refusal, advice for the screen, settings that can help). The first that matches wins.
SCREEN: tuple[tuple[str, str, tuple[Action, ...]], ...] = (
    (r"^COPY not found", "Drop the file on this page, or start Cobolean with -I and the folder that holds it.", ()),
    (r"^COPY recursion", "Two files may have the same name. Check the copybook folders in the settings.", ()),
    (r"^EXEC without --ibm", "EXEC SQL and EXEC CICS only exist in IBM's dialect.", (IBM_MODE,)),
    (r"^QUOTE in a CICS program", "Choose the one that the program was compiled with.", (DOUBLE, SINGLE)),
    (r"^PIC over 18 digits", "IBM accepts it only with the option ARITH(EXTEND).", (EXTENDED,)),
    (r"^no PROCEDURE DIVISION", "Check the spelling of this header, the period before it, and the format.", (FREE, FIXED)),
    (r"^(unterminated|continued) (literal|word)|^character", "Check the format, and that no code goes past column 72.", (FREE, FIXED)),
    (r"^source that cannot be read", "Check that the program compiles, and its format.", (FREE, FIXED)),
    (r"^target ", "The other languages may still accept it.", ()),
)
DOES_NOT_EXIST = "does not exist in IBM"
PLACES = 200
#: causes that a survey counts together: their titles hold a name, so each would look like a cause of its own
FAMILIES = {"COPY not found": "Copybooks are missing", "unknown name": "Names are not declared", "character": "The text of the source cannot be read"}


def family(tag: str, title: str) -> str:
    """The name of the cause in a survey."""
    return next((name for start, name in FAMILIES.items() if tag.startswith(start)), title)


def words(tag: str, detail: str) -> dict[str, Any]:
    """The title, the advice and the buttons for one refusal."""
    detail = "" if re.search(r"\w(Error|Exception)\b", detail) and not tag.startswith("target ") else detail
    text, advice = explanation(Unsupported(tag, 0, detail))
    title = re.sub(r" without --ibm\b", " outside IBM mode", text).replace(" ()", "").strip()
    actions: tuple[Action, ...] = (GNU_MODE,) if DOES_NOT_EXIST in text else ()
    for pattern, better, helpful in SCREEN:
        if re.search(pattern, tag):
            advice, actions = better, helpful
            break
    if DOES_NOT_EXIST in text:
        advice = "If the program comes from GnuCOBOL or Micro Focus, leave IBM mode."
    return {"title": title[:1].upper() + title[1:], "advice": advice, "actions": list(actions)}


def explain(refusals: list[dict[str, Any]]) -> dict[str, Any]:
    """Group the refusals by cause. Those that follow from others are only counted, with their lines."""
    causes = [r for r in refusals if not CASCADE.match(r["tag"])] or refusals
    groups: dict[str, dict[str, Any]] = {}
    for refusal in causes:
        said = words(refusal["tag"], refusal["detail"])
        group = groups.setdefault(said["title"], {**said, "family": family(refusal["tag"], said["title"]), "places": []})
        file, line = divmod(refusal["line"], FILE_STEP)
        place = {"file": file, "line": line}
        if line and place not in group["places"] and len(group["places"]) < PLACES:
            group["places"].append(place)
    rest = [r for r in refusals if r not in causes]
    lines = sorted({r["line"] for r in rest if 0 < r["line"] < FILE_STEP})[:PLACES]
    return {"causes": list(groups.values()), "others": len(rest), "other_lines": lines}
