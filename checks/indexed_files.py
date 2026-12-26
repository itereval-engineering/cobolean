"""Compare the indexed files of GnuCOBOL, kept in Berkeley DB, with those of our runtimes: the records, and the order of equal alternate keys.

It needs a C compiler and Berkeley DB (package libdb-dev), to build read_bdb.c."""

import collections
import itertools
import struct
import subprocess
import tempfile
from pathlib import Path

from sandbox import Files

BERKELEY_DB = (b"\x62\x31\x05\x00", b"\x00\x05\x31\x62")
MARK = b"COBOLEAN"  # ends our files with alternate keys, after the ranks and the number of these keys
Entry = tuple[bytes, bytes]  # a key, and the record or, in the file of an alternate key, what leads to it


def build_reader(reader: Path) -> None:
    """Compile the program that reads Berkeley DB."""
    subprocess.run(["cc", str(Path(__file__).with_name("read_bdb.c")), "-o", str(reader), "-ldb"], check=True)


def indexed_names(files: Files) -> set[str]:
    """Name the Berkeley DB files, those of the alternate keys included."""
    return {name for name, content in files.items() if content[12:16] in BERKELEY_DB}


def alternate_files(name: str, indexed: set[str]) -> list[str]:
    """List the files F.1, F.2... that GnuCOBOL keeps beside F, one for each alternate key."""
    return list(itertools.takewhile(indexed.__contains__, (f"{name}.{n}" for n in itertools.count(1))))


def entries(reader: Path, content: bytes) -> list[Entry]:
    """Read a Berkeley DB file in the order of its keys."""
    with tempfile.NamedTemporaryFile() as f:
        f.write(content)
        f.flush()
        data = subprocess.run([str(reader), f.name], capture_output=True, check=True).stdout
    parts, at = [], 0
    while at < len(data):
        size = int.from_bytes(data[at : at + 4], "big")
        parts.append(data[at + 4 : at + 4 + size])
        at += 4 + size
    return list(zip(parts[::2], parts[1::2], strict=True))


def split(ours: bytes, count: int) -> tuple[bytes, list[tuple[int, ...]]]:
    """Separate the records of one of our files from the ranks of arrival, one for each record and alternate key."""
    if not ours.endswith(MARK):
        return ours, []
    keys = int.from_bytes(ours[-12:-8], "big")
    start = len(ours) - 12 - 4 * keys * count
    return ours[:start], list(struct.iter_unpack(f">{keys}I", ours[start:-12])) if keys else []


def same_order(alternate: list[Entry], keys: list[bytes], ranks: list[int]) -> bool:
    """Check that the records with the same alternate key come in the same order on both sides."""
    rank_of = dict(zip(keys, ranks, strict=True))
    size = len(keys[0]) if keys else 0
    groups: dict[bytes, list[int]] = collections.defaultdict(list)
    for key, target in alternate:
        groups[key].append(rank_of.get(target[:size], -1))
    return all(group == sorted(group) and group[0] >= 0 for group in groups.values())


def same_indexed(reader: Path, reference: bytes, alternates: list[bytes], ours: bytes) -> bool:
    """Compare one file: the same records, in the order of the key, then each alternate key."""
    found = entries(reader, reference)
    records, ranks = split(ours, len(found))
    if records != b"".join(record for _, record in found):
        return False
    if not ranks:
        return True
    keys = [key for key, _ in found]
    return all(same_order(entries(reader, content), keys, [r[n] for r in ranks]) for n, content in enumerate(alternates[: len(ranks[0])]))
