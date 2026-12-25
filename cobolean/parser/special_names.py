"""ALPHABET, CURRENCY SIGN and CLASS of SPECIAL-NAMES."""

from __future__ import annotations

from cobolean.parser.model import FIG
from cobolean.parser.state import ParserState
from cobolean.source import Unsupported


class SpecialNamesParser(ParserState):
    """ALPHABET and CURRENCY SIGN in the forms without effect, and CLASS."""

    def harmless_alphabet(self) -> bool:
        """An alphabet that nothing uses, or IS NATIVE; without EBCDIC, STANDARD-1 and STANDARD-2 are the native order too."""
        if sum(t.text == self.up(1) for t in self.t) == 1:
            self.i += 2
            return True
        k = 3 if self.up(2) == "IS" else 2
        if self.up(k) != "NATIVE" and (self.ibm or self.up(k) not in ("STANDARD-1", "STANDARD-2")):
            return False
        self.usual_alphabets.add(self.up(1))
        self.i += k + 1
        return True

    def unused_currency(self) -> bool:
        """CURRENCY SIGN IS "EUR" WITH PICTURE SYMBOL "$": GnuCOBOL 3.1.2 edits with the symbol, not with the sign."""
        words = [self.token(k).text for k in (1, 2, 4, 5, 6)]
        if words != ["SIGN", "IS", "WITH", "PICTURE", "SYMBOL"] or self.peek(7).text != "$":  # ty: ignore[missing-union-attribute]
            return False
        self.i += 7
        return True

    def usual_code_set(self) -> bool:
        """CODE-SET IS alphabet: GnuCOBOL 3.1.2 does not convert the files."""
        if self.ibm or not self.at("CODE-SET") or self.up(1 + (self.up(1) == "IS")) not in self.usual_alphabets:
            return False
        self.i += 1 + (self.up(1) == "IS")
        return True

    def usual_collation(self, ln: int) -> None:
        """COLLATING SEQUENCE IS alphabet, in SORT."""
        if self.at("COLLATING", "SEQUENCE"):
            self.opt("COLLATING")
            self.opt("SEQUENCE")
            self.opt("IS")
            if self.next().text not in self.usual_alphabets:
                raise Unsupported("SORT COLLATING", ln)

    def characters(self) -> str | None:
        """A literal or a figurative constant of the class, None if there is none."""
        t = self.peek()
        if t is None or t.kind != "str" and t.text not in FIG:
            return None
        self.i += 1
        return t.text if t.kind == "str" else FIG[t.text]

    def char_class(self) -> bool:
        """CLASS name IS "A" THRU "Z" "0"...: the characters of the class."""
        save, chars = self.i, set()
        name = self.up(1)
        self.i += 2
        self.opt("IS", "ARE")
        n = 0
        while (a := self.characters()) is not None:
            n += 1
            if self.opt("THRU", "THROUGH"):
                b = self.characters()
                if b is None or len(a) != 1 or len(b) != 1 or a > b:
                    break
                chars |= {chr(k) for k in range(ord(a), ord(b) + 1)}
            else:
                chars |= set(a)
        else:
            t = self.peek()
            if n and t is not None and t.kind != "num" and t.text not in ("NULL", "NULLS") and max(chars) < "\x80" and name not in self.classes:
                self.classes[name] = "".join(sorted(chars))
                return True
        self.i = save
        return False
