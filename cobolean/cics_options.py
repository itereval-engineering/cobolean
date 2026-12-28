"""The commands of CICS: their names, the way of their options, and the numbers of their answers. TRUSTED (part of the translator)."""

from __future__ import annotations

from cobolean.cics_documented import documented

SENT, FILLED, BOTH = "sent", "filled", "both"

_KINDS = {
    "BIF": ("DEEDIT",),
    "DEFINE": ("COUNTER", "DCOUNTER"),
    "DELETE": ("CONTAINER", "COUNTER", "DCOUNTER"),
    "EXTRACT": ("WEB",),
    "FREE": ("CHILD",),
    "GET": ("CONTAINER", "COUNTER", "DCOUNTER"),
    "MOVE": ("CONTAINER",),
    "PUT": ("CONTAINER",),
    "QUERY": ("SECURITY", "COUNTER", "DCOUNTER"),
    "RECEIVE": ("MAP",),
    "REWIND": ("COUNTER", "DCOUNTER"),
    "SET": ("FILE", "DATASET", "TERMINAL"),
    "UPDATE": ("COUNTER", "DCOUNTER"),
    "WEB": ("CLOSE", "CONVERSE", "OPEN", "PARSE", "RECEIVE", "SEND", "READ", "WRITE"),
    "WRITE": ("OPERATOR",),
}
#: verbs with a kind that is not in the table are refused: nothing says what they are
_NEEDS_KIND = {"BIF", "DEFINE", "EXTRACT", "FREE", "GET", "MOVE", "PUT", "QUERY", "REWIND", "SET", "UPDATE", "WEB"}
#: commands without any option that names a field, or with labels only
_PLAIN = {"IGNORE", "ISSUE", "POP", "PURGE", "PUSH", "SIGNOFF", "SUSPEND", "SYNCPOINT"}

#: INQUIRE: the resources that can be asked about; the first option of the command names one
_RESOURCES = set(
    """ASSOCIATION BUNDLE CONNECTION DB2CONN DB2ENTRY DB2TRAN DOCTEMPLATE ENQMODEL FILE JOURNALNAME LIBRARY PIPELINE PROCESSTYPE PROGRAM
TASK TCLASS TCPIPSERVICE TDQUEUE TERMINAL TRANCLASS TRANSACTION TSMODEL TSQNAME TSQUEUE URIMAP WEBSERVICE""".split()
)

#: commands whose SET option gives storage that no other task and no other program sees; the CWA, the TWA and shared tables are not
PRIVATE = {"GETMAIN", "READ", "READNEXT", "READPREV", "READQ", "RECEIVE", "RETRIEVE"}

#: DFHRESP(...): the numbers of the conditions, from the description of EIBRESP in
#: https://www.ibm.com/support/knowledgecenter/SSGMCP_5.5.0/reference/commands-api/dfhp4_eibfields.html
RESP = {
    n: i
    for i, n in enumerate(
        """NORMAL ERROR RDATT WRBRK EOF EODS EOC INBFMH ENDINPT NONVAL NOSTART TERMIDERR FILENOTFOUND NOTFND DUPREC DUPKEY
INVREQ IOERR NOSPACE NOTOPEN ENDFILE ILLOGIC LENGERR QZERO SIGNAL QBUSY ITEMERR PGMIDERR TRANSIDERR ENDDATA INVTSREQ EXPIRED RETPAGE RTEFAIL
RTESOME TSIOERR MAPFAIL INVERRTERM INVMPSZ IGREQID OVERFLOW INVLDC NOSTG JIDERR QIDERR NOJBUFSP DSSTAT SELNERR FUNCERR UNEXPIN NOPASSBKRD
NOPASSBKWR SEGIDERR SYSIDERR ISCINVREQ ENQBUSY ENVDEFERR IGREQCD SESSIONERR SYSBUSY SESSBUSY NOTALLOC CBIDERR INVEXITREQ INVPARTNSET INVPARTN
PARTNFAIL - - USERIDERR NOTAUTH VOLIDERR SUPPRESSED - - RESIDERR - - - - NOSPOOL TERMERR ROLLEDBACK END DISABLED ALLOCERR STRELERR OPENERR
SPOLBUSY SPOLERR NODEIDERR TASKIDERR TCIDERR DSNNOTFOUND LOADING MODELIDERR OUTDESCRERR PARTNERIDERR PROFILEIDERR NETNAMEIDERR LOCKED
RECORDBUSY UOWNOTFOUND UOWLNOTFOUND LINKABEND CHANGED PROCESSBUSY ACTIVITYBUSY PROCESSERR ACTIVITYERR CONTAINERERR EVENTERR TOKENERR
NOTFINISHED POOLERR TIMERERR SYMBOLERR TEMPLATERR NOTSUPERUSER CSDERR DUPRES RESUNAVAIL CHANNELERR CCSIDERR TIMEDOUT CODEPAGEERR
INCOMPLETE APPNOTFOUND BUSY""".split()
    )
    if n != "-"
} | {"DSIDERR": 12}


DIRECTIONS = documented(SENT, FILLED, BOTH)


def command_of(verb: str, names: list[str]) -> str | None:
    """The command that a verb and the names of its options make, or None if it is not known."""
    if verb == "WEB" and names[:1] == ["EXTRACT"]:  # the other way to write EXTRACT WEB
        return "EXTRACT WEB"
    kind = next((n for n in names if n in _KINDS.get(verb, ())), None)
    if kind is None and verb in _NEEDS_KIND:
        return None
    command = f"{verb} {kind.replace('DCOUNTER', 'COUNTER').replace('DATASET', 'FILE')}" if kind else verb
    return command if command in DIRECTIONS or verb in _PLAIN | {"ADDRESS", "INQUIRE"} else None


def inquired(names: list[str]) -> str | None:
    """The resource that INQUIRE asks about, "" for the whole system, or None if it is not known."""
    if names[:1] == ["SYSTEM"]:
        return ""
    first = next((n for n in names if n not in ("RESP", "RESP2")), "")
    return first if first in _RESOURCES else None


def direction(command: str, option: str, names: list[str]) -> str | None:
    """SENT, FILLED or BOTH, for one option of a command whose options are `names`; None if we cannot say: the program is refused."""
    if option in ("RESP", "RESP2"):
        return FILLED
    if command == "INQUIRE":
        resource = inquired(names)
        if option == resource:
            return FILLED if "NEXT" in names else SENT  # NEXT gives the name of the resource
        command = f"INQUIRE {resource}"
    return DIRECTIONS.get(command, {}).get(option)
