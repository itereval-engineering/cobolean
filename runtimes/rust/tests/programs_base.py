"""A random program, written both in COBOL and as a script of library calls."""


def q(b):
    return "'" + b.decode("latin-1").replace("'", "''") + "'"


def x(b):
    return "t:" + (b if isinstance(b, bytes) else b.encode()).hex()


class Prog:
    def __init__(self, r):
        self.r, self.n = r, 0
        self.select, self.fd, self.data, self.code = [], [], [], []  # COBOL
        self.items, self.files, self.calls = [], [], []  # library
        self.numbers, self.compared, self.initial, self.kept = set(), [], {}, []  # compared: (rank of the call, how, statement)

    def field(self, name, pic, spec, value=None, words=""):
        """A field of level 01: its COBOL name is `name`, its position is returned."""
        i = len(self.items)
        self.items.append(f"item 0 {name} {spec}")
        self.data.append(f"01 {name.upper()} PIC {pic}{f' VALUE {value}' if value else ''}.")
        self.n += 1
        return f"l:{i}:"

    def text(self, name, size, value=b" "):
        at = self.field(name, f"X({size})", f"text/{size} chars={value.hex()}", q(value))
        return at

    def int(self, name, value=1, digits=4, usage="disp"):
        words = {"disp": "", "comp3": " COMP-3", "comp": " COMP", "comp5": " COMP-5"}[usage]
        at = self.field(name, f"9({digits}){words}", f"num/{digits}/0 usage={usage} number={value}", value)
        self.numbers.add(at)
        return at

    def do(self, cobol, *call, show=(), flag=None):
        """A statement; `show`: (COBOL name, place) of the fields to compare; `flag`: how COBOL says whether it succeeded."""
        self.calls.append("do " + " ".join(call))
        if flag:
            alone = self.r.random() < 0.5  # GnuCOBOL does not take NOT ON OVERFLOW after any exception
            cobol = (
                f"MOVE '0' TO FLAG {cobol} NOT ON OVERFLOW MOVE '1' TO FLAG {flag}"
                if alone
                else f"MOVE '1' TO FLAG {cobol} ON OVERFLOW MOVE '0' TO FLAG {flag}"
            )
        self.code.append(cobol)
        if flag:
            self.see("FLAG", cobol, "flag")
        for name, at in show:
            self.calls.append(f"do {'show' if at in self.numbers else 'text'} {at}")
            self.see(name, cobol)

    def see(self, shown, statement, how="text"):
        """GnuCOBOL displays `shown`, to be compared with what the last call gives."""
        self.compared.append((len(self.calls) - 1, how, f"{statement}   -> {shown}"))
        self.code.append(f"DISPLAY {shown} '~' WITH NO ADVANCING")

    def cobol(self):
        # the statements are indented: cobc drops a line whose column 7 is `$`
        head = ["IDENTIFICATION DIVISION.", "PROGRAM-ID. T."]
        if self.select:
            head += ["ENVIRONMENT DIVISION.", "INPUT-OUTPUT SECTION.", "FILE-CONTROL.", *self.select]
        head += ["DATA DIVISION."] + (["FILE SECTION.", *self.fd] if self.fd else [])
        return (
            "\n".join(
                head
                + ["WORKING-STORAGE SECTION.", "01 FLAG PIC X.", *self.data, "PROCEDURE DIVISION.", "MAIN-P.", *(" " * 8 + c for c in self.code), "STOP RUN."]
            )
            + "\n"
        )

    def script(self):
        return "\n".join(self.items + self.files + self.calls) + "\n"


def chars(r, n, among=b"AAB ,ab01"):
    return bytes(r.choice(among) for _ in range(n))
