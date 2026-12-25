"""The nightly batch of the bank, in the order of CardDemo's JCL.

The SORT and REPRO steps are not COBOL programs. They are done here, on the files each engine has just written.
"""

import shutil
from collections.abc import Mapping
from pathlib import Path

import records
from engines import Engine, Files, Result

ACCOUNTS, CARDS_TO_ACCOUNTS, CUSTOMERS, CARDS = ("ACCT", "ACCT"), ("XREF", "XREF"), ("CUST", "CUST"), ("CARD", "CARD")
BALANCES, POSTED = ("TCAT", "TCAT"), ("TRAN", "TRAN")
FIRST_DAY, LAST_DAY = "2022-01-01", "2022-07-31"
GOOD_CODES = (0, 4)  # 4: some transactions were rejected


class Night:
    """One run of the batch by one engine. `text` turns our constants into the character set of the files."""

    def __init__(self, engine: Engine, state: Path, data: Mapping[str, bytes], encoding: str = "ascii", repeat: int = 1) -> None:
        self.engine, self.state, self.encoding, self.repeat = engine, state, encoding, repeat
        self.results: dict[str, Result] = {}
        shutil.rmtree(state, ignore_errors=True)
        state.mkdir(parents=True)
        for name, content in data.items():
            (state / name).write_bytes(content)

    def _job(self, job: str, program: str, reads: Files, writes: Files, stdin: bytes = b"") -> bool:
        result = self.engine.run(program, self.state, reads, writes, stdin, self.repeat)
        self.results[job] = result
        return result.code in GOOD_CODES

    def _records(self, name: str) -> list[bytes]:
        return records.split((self.state / name).read_bytes(), records.LAYOUT["TRAN"][0])

    def _save(self, name: str, content: list[bytes]) -> None:
        (self.state / name).write_bytes(b"".join(content))

    def listings(self) -> None:
        """The jobs that only read, and the one that waits by calling an assembler program nobody has here."""
        accounts = {"OUTFILE": ("ACCT.FLAT", None), "ARRYFILE": ("ACCT.ARRAY", None), "VBRCFILE": ("ACCT.VAR", None)}
        self._job("READACCT", "CBACT01C", {"ACCTFILE": ACCOUNTS}, accounts)
        self._job("READCARD", "CBACT02C", {"CARDFILE": CARDS}, {})
        self._job("READXREF", "CBACT03C", {"XREFFILE": CARDS_TO_ACCOUNTS}, {})
        self._job("READCUST", "CBCUS01C", {"CUSTFILE": CUSTOMERS}, {})
        self._save("NONE", [])
        masters: Files = {"CUSTFILE": CUSTOMERS, "XREFFILE": CARDS_TO_ACCOUNTS, "CARDFILE": CARDS, "ACCTFILE": ACCOUNTS, "TRANFILE": ("NONE", "TRAN")}
        self._job("CHECKTRN", "CBTRN01C", {"DALYTRAN": ("DALY", None), **masters}, {})
        self._job("WAITSTEP", "COBSWAIT", {}, {}, b"00003600\n")

    def post_and_charge(self) -> bool:
        """POSTTRAN posts the transactions of the day, INTCALC charges the interest, COMBTRAN sorts both together."""
        changed: Files = {"ACCTFILE": ACCOUNTS, "TCATBALF": BALANCES}
        reads: Files = {"DALYTRAN": ("DALY", None), "XREFFILE": CARDS_TO_ACCOUNTS, **changed}
        if not self._job("POSTTRAN", "CBTRN02C", reads, {"TRANFILE": POSTED, "DALYREJS": ("REJS", None), **changed}):
            return False
        reads = {"XREFFILE": CARDS_TO_ACCOUNTS, "DISCGRP": ("DISC", "DISC"), **changed}
        if not self._job("INTCALC", "INTDRV", reads, {"TRANSACT": ("INTEREST", None), "ACCTFILE": ACCOUNTS}, b"2022071800\n"):
            return False
        self._save("TRAN", sorted(self._records("TRAN") + self._records("INTEREST"), key=lambda r: r[:16]))
        return True

    def report(self) -> None:
        """TRANREPT: SORT FIELDS=(TRAN-CARD-NUM,A), INCLUDE on the processing date, then the report."""
        first, last = FIRST_DAY.encode(self.encoding), LAST_DAY.encode(self.encoding)
        self._save("TRAN.DAILY", sorted((r for r in self._records("TRAN") if first <= r[304:314] <= last), key=lambda r: r[262:278]))
        self._save("DATEPARM", [f"{FIRST_DAY} {LAST_DAY}".ljust(80).encode(self.encoding)])
        lookups: Files = {"CARDXREF": CARDS_TO_ACCOUNTS, "TRANTYPE": ("TTYP", "TTYP"), "TRANCATG": ("TCTG", "TCTG")}
        reads: Files = {"TRANFILE": ("TRAN.DAILY", None), "DATEPARM": ("DATEPARM", None), **lookups}
        self._job("TRANREPT", "CBTRN03C", reads, {"TRANREPT": ("REPORT", None)})

    def statements(self) -> None:
        """CREASTMT: SORT FIELDS=(263,16,CH,A,1,16,CH,A), OUTREC FIELDS=(1:263,16,17:1,262,279:279,50), then the statements."""
        padding = " ".encode(self.encoding) * 22
        ordered = sorted(self._records("TRAN"), key=lambda r: (r[262:278], r[:16]))
        self._save("TRXF", [r[262:278] + r[:262] + r[278:328] + padding for r in ordered])
        reads: Files = {"TRNXFILE": ("TRXF", "TRXF"), "XREFFILE": CARDS_TO_ACCOUNTS, "ACCTFILE": ACCOUNTS, "CUSTFILE": CUSTOMERS}
        self._job("CREASTMT", "CBSTM03A", reads, {"STMTFILE": ("STATEMENT.TXT", None), "HTMLFILE": ("STATEMENT.HTML", None)})


def play(night: Night, listings: bool = True, statements: bool = True) -> dict[str, Result]:
    """Run the batch. A job that fails stops what depends on it, as COND= does in JCL."""
    if listings:
        night.listings()
    if night.post_and_charge():
        night.report()
        if statements:
            night.statements()
    return night.results
