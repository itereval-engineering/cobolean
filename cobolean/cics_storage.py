"""Storage that a CICS command gives to one program: SET(ADDRESS OF X). TRUSTED (part of the COBOL -> Lean translator)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from cobolean.source import Unsupported

if TYPE_CHECKING:
    from cobolean.embedded import Command


class GivenStorage:
    """The storage becomes a hidden field that the answer fills, and X takes its address, as an argument of a CALL does."""

    storage: tuple | None = None

    def given_storage(self, c: Command, tag: str, ln: int) -> str:
        """The answer fills new storage, and X has its address if the answer says so: a command that fails changes neither."""
        item, subs, part = self.ref()  # ty: ignore[missing-attribute]
        alone = item.section == "LINKAGE" and item.cob not in self.p.using or item.cob == "DFHCOMMAREA"  # ty: ignore[missing-attribute]
        if subs or part or not alone or item.parent or item.redefines or self.prefix:  # ty: ignore[missing-attribute]
            raise Unsupported(tag, ln)
        if item.section != "LINKAGE":  # DFHCOMMAREA is a field of the program, filled when the task starts
            return c.fill(("load", "ref", item.name, ()))
        storage = self.hidden("storage", ("text", item.size))  # ty: ignore[missing-attribute]
        given = self.hidden("storage-given", ("num", 4, 0, False, "disp"), ("num", 0, 0))  # ty: ignore[missing-attribute]
        self.storage = item, storage, given
        return c.fill(("load", "ref", storage.name, ()))

    def storage_of(self, c: Command, words: list[str]) -> tuple[list, list]:
        """The statements before and after the command that gives storage."""
        if self.storage is None:
            return [], []
        item, storage, given = self.storage
        words.append(f"GIVEN={c.fill(('load', 'ref', given.name, ()))}")
        bind = ("eff", "bind", (("str", item.name), ("load", "ref", storage.name, ())))
        test = ("cmp", "ne", ("load", "value", given.name, ()), ("num", 0, 0))
        return [("assign", "move", given.name, (), ("num", 0, 0))], [("if", test, [bind], [])]
