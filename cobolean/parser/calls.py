"""CALL."""

from __future__ import annotations

from cobolean.parser.model import ENDS, VERBS
from cobolean.parser.state import ParserState
from cobolean.parser.trees import C_SLEEP, ROUTINES, SLEEP
from cobolean.source import Unsupported


class CallParser(ParserState):
    """CALL."""

    def s_call(self, out: list, ln: int) -> None:
        self.opt("STATIC", "STDCALL")
        name, var = self.called_name(ln)
        if name.strip().upper() in SLEEP and self.up() == "USING":
            self.wait_routine(out, SLEEP[name.strip().upper()], ln)
            return
        if name in C_SLEEP and var is None and not self.ibm and [t.text for t in self.t[self.i : self.i + 3]] == ["USING", "BY", "VALUE"]:
            self.i += 2
            self.next_is_unsigned(ln)
            self.wait_routine(out, C_SLEEP[name], ln)
            return
        args, bad = self.arguments(ln) if self.opt("USING") else ([], None)
        ret = None
        if self.opt("RETURNING", "GIVING"):
            self.opt("INTO")
            ret = self.ref()
            if not self.is_num(ret):
                raise Unsupported("CALL RETURNING", ln)
        on, no = self.overflow("END-CALL", ("EXCEPTION", "OVERFLOW"))
        if name in ("SYSTEM", "system") and var is None and not self.ibm:
            out.append(self.shell_command(name, args, ret, no, ln))
            return
        if name == "CBL_CHECK_FILE_EXIST" and var is None and not self.ibm:
            self.file_details(out, args, ret, no, ln)
            return
        if name in ROUTINES and var is None and not self.ibm:
            out.append(self.system_routine(name, args, ret, no, ln))
            return
        binds = [] if bad else [self.passed(out, mode, v, ln) for mode, v in args]
        self.passed_on(binds)
        out.append(("callref", name, binds, ret, var, ln, on or [], no or [], on is not None, bad))

    def passed_on(self, binds: list[tuple]) -> None:
        """The program called may need that two arguments share no bytes: so does this one, for its own arguments."""
        if any(a and getattr(a[0], "external", False) for a in map(self.area, binds)):
            raise self.bad("CALL with an EXTERNAL record as argument")  # the program called may know it under its own name
        given = {a[0].cob for a in map(self.area, binds) if a and a[0].section == "LINKAGE"}
        self.p.distinct |= {frozenset((x, y)) for x in given for y in given if x < y}

    def called_name(self, ln: int) -> tuple[str, tuple | None]:
        """The name of the program ("" if only the run tells it), and the field that holds it."""
        if self.token().kind == "str":
            return self.next().text, None
        if self.up() in self.programs and self.up() not in self.p.by:
            return self.programs[self.next().text], None
        it, subs, part = self.ref()
        if part or it.kind[0] != "text":
            raise Unsupported("CALL variable", ln)
        constant = not subs and it.value and it.value[0] == "str" and it.section == "WORKING-STORAGE"
        return it.value[1].rstrip(" ") if constant else "", ("load", "text", it.name, tuple(subs))

    def arguments(self, ln: int) -> tuple[list[tuple], Unsupported | None]:
        """The arguments after USING, each with BY REFERENCE or BY CONTENT, and why this call cannot be made if it is run."""
        args, mode, bad = [], "REFERENCE", None
        while not self.arguments_end():
            self.opt("BY")
            if self.at("REFERENCE", "CONTENT", "VALUE") and self.up() not in self.p.by:
                mode = self.next().text
                continue
            if self.at("OMITTED", "ADDRESS", "NULL") or mode == "VALUE":
                bad = Unsupported("CALL BY VALUE" if mode == "VALUE" else "CALL OMITTED", ln)
                if self.at("ADDRESS"):
                    raise bad
                if self.opt("OMITTED", "NULL"):
                    continue
            args.append((mode, self.value()))
        return args, bad

    def arguments_end(self) -> bool:
        t = self.peek()
        if t is None or t.kind == "dot":
            return True
        return t.kind == "word" and t.text not in self.p.by and (t.text in VERBS or t.text in ENDS or t.text in ("RETURNING", "GIVING"))

    def passed(self, out: list, mode: str, v: tuple, ln: int) -> tuple:
        """What the called program receives: the field itself, or a copy made before the call."""
        if v[0] == "ref" and mode == "REFERENCE":
            return self.load(v[1], "text") if v[1][2] else self.loc(v[1])
        copied = v[0] == "ref" and v[1][2] is None
        if copied:
            size, content = v[1][0].size, ("load", "text", v[1][0].name, tuple(v[1][1]))
        elif v[0] == "str":
            size, content = len(v[1]), ("str", v[1])
        elif v[0] == "num" and v[2] == 0 and 0 <= v[1] < 10**9 and not self.ibm:
            return self.passed_number(out, v)
        elif v[0] in ("ref", "text"):  # only a field ANY LENGTH can receive it
            return ("content", self.as_text(v, ln))
        else:
            raise Unsupported("CALL argument", ln)
        copy = self.hidden("argument", ("text", size))
        out.append(("assign", "raw", copy.name, (), content))
        return ("load", "ref", copy.name, ())

    def passed_number(self, out: list, v: tuple) -> tuple:
        """What the called program receives for a number written in the call: GnuCOBOL passes a native integer of four bytes."""
        copy = self.hidden("argument", ("num", 9, 0, True, "comp5"))
        out.append(("assign", "move", copy.name, (), v))
        return ("load", "ref", copy.name, ())

    def next_is_unsigned(self, ln):
        """The argument BY VALUE of `sleep` or `usleep`: a number without a sign, that 32 bits hold."""
        t = self.peek(1)
        fields = self.p.by.get(t.text, []) if t.kind == "word" else []  # ty: ignore[missing-union-attribute]
        if not (
            t.kind == "num"  # ty: ignore[missing-union-attribute]
            and t.text.isdigit()  # ty: ignore[missing-union-attribute]
            and len(t.text) <= 9  # ty: ignore[missing-union-attribute]
            or len(fields) == 1
            and fields[0].kind[0] == "num"
            and fields[0].kind[1] <= 9
            and fields[0].kind[2:4] == (0, False)
        ):
            raise Unsupported("CALL BY VALUE", ln)

    def wait_routine(self, out, per_second, ln):
        """C$SLEEP and the like: GnuCOBOL never runs ON EXCEPTION."""
        self.next()
        self.opt("BY")
        self.opt("CONTENT", "REFERENCE")
        v = self.value()
        if not self.numeric_value(v):
            raise Unsupported("CALL argument", ln)
        no = self.overflow("END-CALL", ("EXCEPTION", "OVERFLOW"))[1]
        out += [("eff", "sleep", (self.as_num(v, ln), ("num", per_second, 0))), *(no or [])]

    def system_routine(self, name, args, ret, no, ln):
        """CBL_RENAME_FILE and the like. GnuCOBOL never runs ON EXCEPTION, and stores nothing in RETURN-CODE after RETURNING."""
        if len(args) != ROUTINES[name] or no or any(mode == "VALUE" or v[0] == "ref" and self.is_num(v[1]) for mode, v in args):
            raise Unsupported("CALL argument", ln)
        names = [self.as_text(v, ln) for _, v in args] + [("str", "")] * (2 - len(args))
        return ("eff", "system_routine", (self.loc(ret) if ret else ("load", "ref", self.rc().name, ()), ("str", name), *names))

    def file_details(self, out, args, ret, no, ln):
        """CBL_CHECK_FILE_EXIST: the answer is a command's, to a field of its own; nothing changes in the second argument without a file."""
        if len(args) != 2 or no or any(mode != "REFERENCE" for mode, _ in args) or args[1][1][0] != "ref":
            raise Unsupported("CALL argument", ln)
        (_, name), (_, (_, area)) = args
        if name[0] == "ref" and self.is_num(name[1]) or area[2] or area[0].size and area[0].size < 16 or area[0].kind[0] not in ("group", "text"):
            raise Unsupported("CALL argument", ln)
        end = self.hidden("answer", ("num", 9, 0, False, "disp"), ("num", 0, 0))
        out.append(("eff", "exchange", (("str", "FILE DETAILS"), ("num", 1, 0), self.as_text(name, ln), ("load", "ref", end.name, ()), self.loc(area))))
        out.append(self.move(("ref", (end, (), None)), ret or (self.rc(), (), None), ln))

    def shell_command(self, name, args, ret, no, ln):
        """CALL "SYSTEM": GnuCOBOL never runs ON EXCEPTION. In lower case, it is the function of the
        C library, that reads a field past its end."""
        if len(args) != 1 or args[0][0] == "VALUE":
            raise Unsupported("CALL argument", ln)
        if no:
            raise Unsupported("CALL SYSTEM with NOT ON EXCEPTION", ln)
        command = args[0][1]
        if command[0] == "text" and name == "SYSTEM" or command[0] == "ref" and name == "SYSTEM" and not self.is_num(command[1]):
            command = self.as_text(command, ln)
        elif command[0] != "str" or not command[1].strip(" \0"):
            raise Unsupported("CALL argument", ln)
        return ("eff", "run_command", (self.loc(ret) if ret else ("load", "ref", self.rc().name, ()), command))
