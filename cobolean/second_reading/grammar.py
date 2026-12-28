"""Which phrases each statement may have, from the formats of the statements in the COBOL standard and in the IBM Language Reference."""

from __future__ import annotations

SIZE, OVERFLOW, EXCEPTION, AT_END, INVALID, PAGE = "SIZE ERROR", "OVERFLOW", "EXCEPTION", "AT END", "INVALID KEY", "END-OF-PAGE"

#: statement -> the conditions of its phrases [NOT] ON/AT condition
CONDITIONS = {
    **dict.fromkeys(("ADD", "SUBTRACT", "MULTIPLY", "DIVIDE", "COMPUTE"), {SIZE}),
    **dict.fromkeys(("STRING", "UNSTRING"), {OVERFLOW}),
    **dict.fromkeys(("DISPLAY", "ACCEPT", "XML", "JSON"), {EXCEPTION}),
    **dict.fromkeys(("DELETE", "REWRITE", "START"), {INVALID}),
    "CALL": {EXCEPTION, OVERFLOW},
    "READ": {AT_END, INVALID},
    "RETURN": {AT_END},
    "SEARCH": {AT_END},
    "WRITE": {INVALID, PAGE},
}
#: the words that start each condition, after NOT, ON or AT
SPELLINGS = {
    ("SIZE", "ERROR"): SIZE,
    ("OVERFLOW",): OVERFLOW,
    ("EXCEPTION",): EXCEPTION,
    ("ESCAPE",): EXCEPTION,
    ("END",): AT_END,
    ("INVALID",): INVALID,
    ("END-OF-PAGE",): PAGE,
    ("EOP",): PAGE,
}
#: conditions that exclude each other in one statement
ONE_KIND = {"READ"}
#: statements that END-x closes
CLOSED = {f"END-{x}": x for x in (*CONDITIONS, "IF", "EVALUATE", "PERFORM")}
#: words that start a statement
VERBS = {
    *CONDITIONS,
    *"""ALLOCATE ALTER CANCEL CLOSE COMMIT CONTINUE ENTRY EVALUATE EXEC EXIT FREE GENERATE GO GOBACK IF INITIALISE INITIALIZE INITIATE
    INSPECT MERGE MOVE NEXT OPEN PERFORM RAISE READY RELEASE RESET ROLLBACK SET SORT STOP SUPPRESS TERMINATE TRANSFORM UNLOCK USE""".split(),
}
#: statements that may leave nothing in the tree: they do nothing, or nothing here
SILENT = {"CONTINUE", "EXIT", "READY", "RESET", "ENTRY", "NEXT", "USE", "COMMIT"}
#: words after PERFORM that say that its statements follow, up to END-PERFORM
INLINE = {"UNTIL", "VARYING", "WITH", "TEST", "FOREVER"}
#: what may follow EXIT
EXITS = {"PROGRAM", "PERFORM", "PARAGRAPH", "SECTION", "FUNCTION", "METHOD"}
