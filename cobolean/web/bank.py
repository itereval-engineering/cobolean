"""The bank that the interface offers at the start: CardDemo, published by AWS, unchanged.

Its programs come from a mainframe and its data is in EBCDIC, so it opens in IBM mode and runs on the files as they are."""

from pathlib import Path

from cobolean.paths import BANK

FIRST = "cbl/CBTRN02C.cbl"
OPTIONS = {"dialect": "ibm-compat"}
#: name of the file in the programs, as JCL would give it -> name of the data set
DATA_SETS = {
    "ACCTFILE": "ACCTDATA",
    "CARDFILE": "CARDDATA",
    "CUSTFILE": "CUSTDATA",
    "DALYTRAN": "DALYTRAN",
    "DISCGRP": "DISCGRP",
    "TCATBALF": "TCATBALF",
    "TRANCATG": "TRANCATG",
    "TRANTYPE": "TRANTYPE",
    "XREFFILE": "CARDXREF",
}


def data_file(name: str) -> Path:
    """The file to give to a program under this name. It may not exist."""
    return BANK / "data" / f"AWS.M2.CARDDEMO.{DATA_SETS.get(name, name)}.PS"
