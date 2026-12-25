"""The records of the bank: read as shipped, converted for GnuCOBOL, and enlarged for the timing run."""

from pathlib import Path

#: file -> (record length, key (offset, size), signed zoned fields (offset, size))
LAYOUT = {
    "ACCT": (300, (0, 11), [(12, 12), (24, 12), (36, 12), (78, 12), (90, 12)]),
    "CARD": (150, (0, 16), []),
    "XREF": (50, (0, 16), []),
    "CUST": (500, (0, 9), []),
    "TCAT": (50, (0, 17), [(17, 11)]),
    "DISC": (50, (0, 16), [(16, 6)]),
    "TTYP": (60, (0, 2), []),
    "TCTG": (60, (0, 6), []),
    "TRAN": (350, (0, 16), [(132, 11)]),
    "TRXF": (350, (0, 32), [(148, 11)]),
    "DALY": (350, None, [(132, 11)]),
    "REJS": (430, None, [(132, 11)]),
}
SOURCE = {
    "ACCT": "ACCTDATA",
    "CARD": "CARDDATA",
    "XREF": "CARDXREF",
    "CUST": "CUSTDATA",
    "TCAT": "TCATBALF",
    "DISC": "DISCGRP",
    "TTYP": "TRANTYPE",
    "TCTG": "TRANCATG",
    "DALY": "DALYTRAN",
}
#: zoned digit with a sign: EBCDIC form, as text -> GnuCOBOL's ASCII form
SIGN = {**{c: str(i) for i, c in enumerate("{ABCDEFGHI")}, **{c: chr(0x70 + i) for i, c in enumerate("}JKLMNOPQR")}}


def split(data: bytes, n: int) -> list[bytes]:
    if len(data) % n:
        raise ValueError(f"{len(data)} bytes is not a whole number of {n}-byte records")
    return [data[i : i + n] for i in range(0, len(data), n)]


def to_ascii(name: str, data: bytes) -> bytes:
    """EBCDIC records -> the bytes GnuCOBOL expects for the same values."""
    size, _, signed = LAYOUT[name]
    out = []
    for r in split(data, size):
        t = list(r.decode("cp037"))
        for off, n in signed:
            last = off + n - 1
            t[last] = SIGN.get(t[last], t[last])
        out.append("".join(t).encode("latin-1"))
    return b"".join(out)


def without_ranks(name: str, data: bytes) -> bytes:
    """The translations write, after the records, the order of arrival of equal alternate keys."""
    if not data.endswith(b"COBOLEAN"):
        return data
    size = LAYOUT[name][0]
    body = data[:-12]
    return body[: len(body) // (size + 4) * size]


def from_ebcdic(name: str, data: bytes) -> bytes:
    """An output file of the nightly batch, whatever its layout."""
    name = "TRAN" if name == "INTEREST" else name
    return to_ascii(name, data) if name in LAYOUT else data.decode("cp037").encode("latin-1")


def load(folder: Path, ebcdic: bool = False) -> dict[str, bytes]:
    raw = {k: (folder / f"AWS.M2.CARDDEMO.{v}.PS").read_bytes() for k, v in SOURCE.items()}
    return raw if ebcdic else {k: to_ascii(k, v) for k, v in raw.items()}


def enlarge(base: dict[str, bytes], times: int) -> dict[str, bytes]:
    """`times` copies of the bank: new account, customer, card and transaction numbers, same amounts and dates."""

    def number(r, off, n, add):
        return r[:off] + str(int(r[off : off + n]) + add).zfill(n).encode() + r[off + n :]

    def prefix(r, off, k):
        return r if k == 0 else r[:off] + f"{k:06d}".encode() + r[off + 6 :]

    out = dict(base)
    recs = {k: split(v, LAYOUT[k][0]) for k, v in base.items()}
    accounts = len(recs["ACCT"])
    big = {k: [] for k in ("ACCT", "CARD", "XREF", "CUST", "TCAT", "DALY")}
    for k in range(times):
        a = k * accounts
        big["ACCT"] += [number(r, 0, 11, a) for r in recs["ACCT"]]
        big["CUST"] += [number(r, 0, 9, a) for r in recs["CUST"]]
        big["TCAT"] += [number(r, 0, 11, a) for r in recs["TCAT"]]
        big["CARD"] += [number(prefix(r, 0, k), 16, 11, a) for r in recs["CARD"]]
        big["XREF"] += [number(number(prefix(r, 0, k), 16, 9, a), 25, 11, a) for r in recs["XREF"]]
        big["DALY"] += [prefix(prefix(r, 0, k), 262, k) for r in recs["DALY"]]
    for name, rs in big.items():
        key = LAYOUT[name][1] or (0, 16)
        ids = [r[key[0] : key[0] + key[1]] for r in rs]
        if len(set(ids)) != len(ids):
            raise ValueError(f"{name}: duplicate keys after enlarging")
        out[name] = b"".join(rs if name == "DALY" else sorted(rs))
    return out


def cents(field: bytes) -> int:
    """A zoned amount in GnuCOBOL's form, where a negative number has its last digit moved to p..y."""
    last = field[-1]
    return -int(field[:-1] + bytes([last - 0x40])) if last >= 0x70 else int(field)
