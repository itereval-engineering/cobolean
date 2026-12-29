"""Explain a refusal to someone who knows COBOL but not this tool: what blocks, and what to do about it."""

import re

from cobolean.library import SUPPLIED
from cobolean.source import Unsupported

#: (pattern of the refusal, explanation, advice). The first that matches wins.
EXPLANATIONS = [
    (re.compile(pattern), text, advice)
    for pattern, text, advice in (
        (
            r"^two readings differ$",
            "the source is read twice, and the two readings do not agree here ({msg}): one of them is wrong, so nothing is translated",
            "This is a defect of the tool, not of the program: report it with this statement. Adding the END- of the statements, or parentheses, often helps.",
        ),
        (
            r"^second reading$",
            "the source is read twice, and the second reading does not know this form ({msg})",
            "Write the statement more simply, or report the form.",
        ),
        (r"^rule (contradicted|not tested)", "{tag}: {msg}", "Run the test kit on this compiler, or check this statement by hand."),
        (
            r"^QUOTE in a CICS program",
            "the constant QUOTE is a double or a single quote depending on the option QUOTE or APOST of the compiler",
            "Add --quote double or --quote single, as when the program is compiled.",
        ),
        (r"^COPY recursion", "a copybook includes itself", "Check the folders given with -I: two files may have the same name."),
        (r"^PIC over 18 digits", "a number has more than 18 digits", "If the program is compiled with ARITH(EXTEND), use --ibm EXTEND."),
        (
            r"^USAGE (BINARY-|UNSIGNED|SIGNED|COMP-X|COMP-6|COMP-N)|^(ASSIGN|DISPLAY UPON|ACCEPT FROM|SET) (KEYBOARD|DISPLAY|PRINTER|CRT|ENVIRONMENT)"
            r"|^FUNCTION SUBSTITUTE|^DELETE FILE",
            "{tag} is not supported, and does not exist in IBM Enterprise COBOL",
            "If you use --ibm and the program comes from GnuCOBOL or Micro Focus, try without it.",
        ),
        (
            r"^screen statement \(IBM\)|^SCREEN SECTION$",
            "full-screen forms (SCREEN SECTION, AT, CRT) do not exist in IBM Enterprise COBOL",
            "If the program comes from GnuCOBOL or Micro Focus, remove --ibm.",
        ),
        (
            r"^name of an environment variable",
            "DISPLAY UPON ENVIRONMENT-NAME and the ACCEPT FROM or DISPLAY UPON ENVIRONMENT-VALUE are only supported one right after the other",
            "Put the two statements together, or write ACCEPT ... FROM ENVIRONMENT or SET ENVIRONMENT with the name.",
        ),
        (
            r"^READ AT END without NEXT",
            "with ACCESS RANDOM or DYNAMIC, IBM reads the next record only if the statement says NEXT",
            "Write READ ... NEXT RECORD, or INVALID KEY to read by key.",
        ),
        (
            r"^CALL of a CICS program without",
            "the program {msg} has EXEC CICS, so CICS makes DFHEIBLK and DFHCOMMAREA its first two arguments, and this CALL does not give them",
            "Write CALL ... USING DFHEIBLK DFHCOMMAREA, then the other arguments.",
        ),
        (
            r"^CALL with DFHEIBLK of a program",
            "the program {msg} receives DFHEIBLK but has no EXEC CICS, so we cannot tell which argument it takes first",
            "Write DFHEIBLK and DFHCOMMAREA in its LINKAGE SECTION and in its PROCEDURE DIVISION USING.",
        ),
        (
            r"^HANDLE in CICS programs",
            "HANDLE is not supported when CICS programs reach each other by CALL",
            "Test RESP after each command instead of HANDLE.",
        ),
        (
            r"^FUNCTION RANDOM",
            "this form of FUNCTION RANDOM is not supported",
            "Write it in a COMPUTE of one field, with only numbers, fields, + - * / and no ON SIZE ERROR.",
        ),
        (
            r"screen|SCREEN|CRT|CURSOR|^ACCEPT ON EXCEPTION",
            "this form of a full screen is not supported: {tag}",
            "Write the statement more simply, or replace the interface by hand.",
        ),
        (
            r"\(IBM\)$",
            "what IBM does exactly is not established for this form: {tag}",
            "Write the statement more simply, or check it on a mainframe.",
        ),
        (
            r"^no PROCEDURE DIVISION",
            "no COBOL statement found, because no PROCEDURE DIVISION could be read",
            "Check the spelling of this header, the period before it, and the format with --free or --fixed.",
        ),
        (
            r"^syntax$",
            "form not recognised ({msg})",
            "Check the spelling and the end of the statement before. If the program compiles, this form is not supported.",
        ),
        (r"^unknown name$", "{msg} is not declared", "Check the spelling, or a COPY that declares it."),
        (r"^unknown paragraph", "the paragraph {msg} does not exist", "Check the spelling."),
        (r"^ambiguous name", "{msg} is declared several times", "Say which one with OF, or remove the duplicate."),
        (r"^PIC with constant", "this PICTURE cannot be read", "Check its parentheses. A constant as a length is not supported."),
        (r"^VALUE text on numeric", "a number has a text as its VALUE", "Write the VALUE without quotes."),
        (r"^data clause [A-Z]+$", "{tag} is not a supported clause here", "Check that the declaration before it ends with a period."),
        (
            r"^operation between constants",
            "GnuCOBOL calculates between two constants in its own way, which is not modelled",
            "Write the result itself, or put one of the constants in a field.",
        ),
        (r"^EXEC without --ibm", "EXEC CICS needs the IBM mode", "Add --ibm COMPAT, or --ibm EXTEND."),
        (
            r"^EXEC SQL without SQLCA",
            "a program with EXEC SQL needs the SQLCA, where Db2 puts its answer",
            "Add EXEC SQL INCLUDE SQLCA END-EXEC to the WORKING-STORAGE SECTION.",
        ),
        (
            r"^EXEC CICS .* (SET|CWA|TWA|TCTUA|COMMAREA|EIB|ENTRY)$",
            "{tag}: what an address points to is not modelled",
            "Use INTO instead of SET, so that the data comes into a field of the program.",
        ),
        (r"^EXEC", "{tag} is not supported", ""),
        (r"^CALL of a system routine", "the system routine {msg} is not modelled", "Replace the call with a module of yours, which will be translated."),
        (r"^CALL variable", "the name of the called program depends on the data", "The possible values must be literals of the source."),
        (
            r"^(address given away|POINTER in a shared area)",
            "an address could leave the program: its value changes from one run to the next, and nobody else could use it",
            "Take the pointer out of the group that is moved, displayed, sent or shared.",
        ),
        (
            r"^record of a file that is never opened",
            "{msg} belongs to a file that the program never opens: GnuCOBOL leaves binary zeros in it, not spaces or zeros",
            "Move this record to the WORKING-STORAGE SECTION.",
        ),
        (r"^VALUE NULL of", "NULL is the value of a pointer only", "Check that the program compiles."),
        (r"POINTER|ADDRESS|BASED|ALLOCATE|statement FREE", "pointers are not modelled", "Convert this part by hand."),
        (
            r"^COMP-1/COMP-2 in IBM mode",
            "floating-point numbers are not modelled in the IBM mode",
            "A COMP-3 decimal number gives the same calculation without binary rounding.",
        ),
        (
            r"^COMP-1/COMP-2|^USAGE FLOAT",
            "this use of a floating-point number was not compared with GnuCOBOL ({whole})",
            "docs/supported-cobol.md lists what COMP-1 and COMP-2 can do. A COMP-3 decimal number has no such limit.",
        ),
        (
            r"^digits of a quotient$",
            "the last digits of this quotient depend on what ran before, because GnuCOBOL keeps in a constant the decimals of the numbers it was added to",
            "Put the constant in a field.",
        ),
        (r"^report: ", "the report is not one that was compared with GnuCOBOL ({whole})", "docs/supported-cobol.md lists what a report can have."),
        (r"^(FD REPORT|statement (INITIATE|GENERATE|TERMINATE))|USE FOR DEBUGGING, REPORTING", "a report is used without its REPORT SECTION", ""),
        (r"^statement ALTER", "ALTER of a paragraph that is not a single GO TO", "Replace it with a flag and a GO TO ... DEPENDING ON."),
        (
            r"^(unterminated|continued) (literal|word)|^character",
            "the text of the source cannot be read: {tag}",
            "Check the format, with --free or --fixed, and column 72.",
        ),
        (
            r"^(data entry|data level|item without PIC|record without FD|FD without SELECT|REDEFINES target)",
            "the declaration is malformed or incomplete: {tag}",
            "Check that the program compiles.",
        ),
        (r"^recursive CALL", "a program calls itself, directly or not", ""),
    )
]
#: copybooks that no source folder holds: (names, where they come from). They are not supplied here, since they belong to IBM.
_DELIVERED = [
    (re.compile(pattern, re.I), origin)
    for pattern, origin in (
        (r"CMQ\w+", "IBM MQ delivers it"),
        (r"SQLDA", "Db2 delivers it"),
        (r"DLIUIB", "IMS delivers it"),
        (r"CEE\w+", "Language Environment delivers it"),
        (r"DFH\w+", "CICS delivers it"),
    )
]
#: refusals that almost always follow from another one
CASCADE = re.compile(
    r"^(syntax|unknown (name|paragraph)|EVALUATE condition|condition|WRITE of a non-record|condition without any field|data clause \W?\w+|"
    r"USING of a non-LINKAGE item|file without record|item without PIC|FD without SELECT|record without FD|data entry|REDEFINES target)$"
)


def _ibm_copybook(name: str) -> str:
    """The copybook of IBM that declares this name: a program that uses a key or a color without its COPY."""
    if name.startswith("DFH"):
        for book in ("DFHAID", "DFHBMSCA"):
            if re.search(rf"\b{re.escape(name)}\b", (SUPPLIED / f"{book}.cpy").read_text(encoding="utf-8")):
                return book
    return ""


def _missing_copybook(name: str) -> tuple[str, str]:
    """The name of the file to ask for, and who has it."""
    text = f"the copybook {name} is not found, under this name or as {name}.cpy, {name}.cbl or the screen {name}.bms"
    origin = next((o for pattern, o in _DELIVERED if pattern.fullmatch(name)), "")
    if origin:
        return text, f"{origin}: copy the member {name} from your mainframe, then add its folder with -I."
    return text, "Ask for this member with the program, then add its folder with -I."


def explanation(refusal: Unsupported) -> tuple[str, str]:
    """(what blocks, what to do). The web interface shows each one beside its line."""
    detail = str(refusal).split(refusal.tag, 1)[1].removeprefix(": ")
    if refusal.tag == "COPY not found":
        return _missing_copybook(detail)
    if refusal.tag == "unknown name" and detail == "DFHCOMMAREA":
        return "DFHCOMMAREA is not declared, and IBM does not say how long it is then", "Declare it in the LINKAGE SECTION, with its real length."
    if refusal.tag == "unknown name" and (book := _ibm_copybook(detail)):
        return f"{detail} is not declared", f"IBM declares it in {book}: add COPY {book} to the WORKING-STORAGE SECTION."
    text, advice = next(((t, a) for pattern, t, a in EXPLANATIONS if pattern.search(refusal.tag)), ("", ""))
    if not text:
        text = "not supported: {tag}" + (" ({msg})" if detail else "")
    tag = refusal.tag.removesuffix(" (IBM)")
    return text.format(tag=tag, msg=detail, whole=f"{tag}: {detail}" if detail else tag), advice


def _place(lines: list[int]) -> str:
    known = sorted(set(lines) - {0})
    if len(known) < 2:
        return f"line {known[0]}" if known else "program"
    return f"lines {', '.join(map(str, known[:5]))}{'...' if len(known) > 5 else ''}"


def explain(refusals: list[Unsupported]) -> list[str]:
    """One line per cause, with its advice; refusals that follow from another are only counted."""
    causes = [r for r in refusals if not CASCADE.match(r.tag)] or refusals
    lines: dict[tuple[str, str], list[int]] = {}
    for refusal in causes:
        lines.setdefault(explanation(refusal), []).append(refusal.line)
    found = [f"{_place(where)}: {text}." + (f" {advice}" if advice else "") for (text, advice), where in lines.items()]
    if len(causes) < len(refusals):
        n = len(refusals) - len(causes)
        found.append(f"{n} other line{'s' if n > 1 else ''} could not be read, probably because of the above.")
    return found
