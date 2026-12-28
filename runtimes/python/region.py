"""Answers EXEC SQL and EXEC CICS for the translated programs, so that they run without a mainframe.

    python3 region.py config.json [steps.json]                                         # a CICS session
    COBOLEAN_OUTSIDE=region:from_file COBOLEAN_REGION=config.json python3 PROG.py      # a batch program

`Sql` sends the SQL statements to any DB-API connection with `?` parameters (sqlite3 here). `Region` is a small CICS: one
terminal driven by a list of steps, keyed files, queues, LINK, XCTL and RETURN. It is a simulator for tests and
demonstrations, written from the IBM documentation and never compared with a real CICS or Db2: the equivalence proved by
Lean does not depend on it, since it holds for any answer.

config.json: {"programs": "folder of the .py", "transactions": {"CC00": "COSGN00C"}, "start": "CC00", "database": "x.db",
  "files": {"USRSEC": {"path": "usrsec.dat", "length": 80, "key": [0, 8]}, "CXACAIX": {"base": "CCXREF", "key": [25, 11]}}}
steps.json:  [{"key": "ENTER", "fields": {"USERID": "ADMIN001", "PASSWD": "PASSWORD"}}, {"key": "PF3"}]
"""

import atexit
import bisect
import datetime
import json
import os
import re
import runpy
import sqlite3
import sys
from decimal import Decimal
from functools import partialmethod
from pathlib import Path

import cobolrt
from answers import CONDITIONS, Draws, dialect
from cobolrt import CobolError, Num, W

KEYS = {
    **dict(zip("ENTER CLEAR PA1 PA2 PA3 PF10 PF11 PF12 PF22 PF23 PF24".split(), bytes.fromhex("7D6D6C6E6B7A7B7C4A4B4C"), strict=True)),
    **{f"PF{i}": 0xF0 + i for i in range(1, 10)},
    **{f"PF{12 + i}": 0xC0 + i for i in range(1, 10)},
}


def number(info, data):
    """The value of a field, or of its bytes."""
    k = info.kind
    v = cobolrt._get_num(k, data)
    return Decimal(v).scaleb(-k.scale) if k.scale else v


def number_bytes(info, v):
    k = info.kind
    n = int((Decimal(v) * 10**k.scale).to_integral_value(rounding="ROUND_DOWN"))
    n = (abs(n) % 10**k.digits) * (-1 if n < 0 and k.signed else 1)
    return bytes(cobolrt._put_num(k, n))


def value(passed):
    """What a program sent: a number or a text."""
    if passed.info is not None and isinstance(passed.info.kind, Num):
        return number(passed.info, passed.data)
    if passed.info is None and passed.data.isdigit():
        return int(passed.data)
    return passed.data.decode("latin-1")


def children(info):
    """The fields right below a group, with their place in it."""
    items = W.ws._items
    return [(items[c.name], items[c.name].off - info.off) for c in info.children]


class Condition(Exception):
    """A command that ends with a condition other than NORMAL."""


class Sql:
    def __init__(self, connection):
        self.db, self.cursors = connection, {}

    def host(self, passed):
        """A host variable: a VARCHAR group gives its text; CHAR keeps its length, without the spaces at the end."""
        info = passed.info
        if info is not None and info.kind is None:
            (n, _), (t, at) = children(info)[:2]
            return passed.data[at : at + number(n, passed.data[: n.size])].decode("latin-1")
        v = value(passed)
        return v.rstrip(" ") if isinstance(v, str) else float(v) if isinstance(v, Decimal) else v

    @staticmethod
    def column(info, v):
        if isinstance(info.kind, Num):
            return number_bytes(info, format(v, ".15g") if isinstance(v, float) else str(v))  # sqlite adds decimals in binary
        b = str(v).encode("latin-1", "replace")
        if info.kind is None:
            (n, _), (t, at) = children(info)[:2]
            b = b[: t.size]
            return number_bytes(n, len(b)) + b.ljust(t.size)
        return b[: info.size].ljust(info.size)

    def ask(self, command, sent, areas):
        if command.startswith("SQL DECLARE "):
            return False, [number_bytes(areas[0], 0)]
        if self.db is None:
            raise CobolError("no database in the configuration")
        out = [None] * len(areas)
        code, rows, state = 0, 0, "00000"
        body, ca = command[4:].rsplit(" ", 1)
        if m := re.search(r" RETURN-CODE=>(\d+)$", body):  # in GnuCOBOL, the CALL written by the precompiler ends well
            body, out[int(m[1])] = body[: m.start()], number_bytes(areas[int(m[1])], 0)
        try:
            row, rows = self.run(body, sent)
            if row is None:
                code, state = 100, "02000"
            else:
                self.fill(body, row, areas, out)
        except Condition as e:
            code, state = e.args
        except sqlite3.IntegrityError:
            code, state = -803, "23505"
        except sqlite3.Error as e:
            print("SQL:", e, "in", body, file=sys.stderr)
            code, state = -204, "42704"
        n = int(ca.split(">")[1])
        out[n] = self.sqlca(areas[n], code, rows, state)
        return False, out

    def run(self, sql, sent):
        """-> (row or () , number of rows); (None, 0) when there is no row."""
        verb = sql.split()[0].upper()
        args = []

        def param(m):
            v = self.host(sent[int(m[1])])
            if m[2] and value(sent[int(m[2][2:])]) < 0:
                v = None
            args.append(v)
            return "?"

        if verb == "OPEN":
            name, query = sql[5:].split(" FOR ", 1)
            self.cursors[name.upper()] = iter(self.db.execute(dialect(re.sub(r"<(\d+)(:<\d+)?", param, query)), args).fetchall())
            return (), 0
        if verb == "FETCH":
            name = re.sub(r"\s+INTO\s.*", "", sql, flags=re.S | re.I).split()[-1].upper()
            if name not in self.cursors:
                raise Condition(-501, "24501")
            row = next(self.cursors[name], None)
            return row, int(row is not None)
        if verb == "CLOSE":
            if self.cursors.pop(sql.split()[1].upper(), None) is None:
                raise Condition(-501, "24501")
            return (), 0
        if verb in ("COMMIT", "ROLLBACK"):
            getattr(self.db, verb.lower())()
            self.cursors.clear()
            return (), 0
        if verb in ("CONNECT", "DISCONNECT", "RELEASE"):
            return (), 0
        if "CURRENT OF" in sql.upper() or verb in ("CALL", "PREPARE", "EXECUTE", "GET"):
            raise CobolError("SQL statement not simulated: " + verb)
        if verb == "SET":
            left, right = sql[4:].split("=", 1)
            sql = f"SELECT {right}"
        sql = re.sub(r"\bINTO\s+>\d+(:>\d+)?(\s*,\s*>\d+(:>\d+)?)*", "", sql)
        cur = self.db.execute(dialect(re.sub(r"<(\d+)(:<\d+)?", param, sql)), args)
        if verb in ("SELECT", "WITH", "VALUES", "SET"):
            found = cur.fetchmany(2)
            if len(found) > 1:
                raise Condition(-811, "21000")
            return (found[0], 1) if found else (None, 0)
        return ((), cur.rowcount) if cur.rowcount else (None, 0)

    def fill(self, sql, row, areas, out):
        places = re.findall(r">(\d+)(?::>(\d+))?", sql)
        for (a, null), v in zip(places, row, strict=False):
            if v is None and not null:
                raise Condition(-305, "22002")
            if null:
                out[int(null)] = number_bytes(areas[int(null)], -1 if v is None else 0)
            if v is not None:
                out[int(a)] = self.column(areas[int(a)], v)

    @staticmethod
    def sqlca(info, code, rows, state):
        if info.kind is not None:
            return number_bytes(info, code)
        b, items = bytearray(b" " * info.size), W.ws._items

        def put(name, v, k=0):
            if i := items.get(name):
                o = i.off - info.off + k * i.size
                b[o : o + i.size] = number_bytes(i, v) if isinstance(i.kind, Num) else v.encode().ljust(i.size)

        put("sqlcaid", "SQLCA")
        put("sqlcabc", 136)
        put("sqlcode", code)
        put("sqlerrml", 0)
        for k in range(6):
            put("sqlerrd", rows if k == 2 else 0, k)
        put("sqlstate", state)
        return bytes(b)


class Keyed:
    """A keyed file (VSAM KSDS), in EBCDIC on disk: fixed-length records in the order of their key. An alternate index
    shares the records of its base."""

    def __init__(self, spec, base=None):
        self.spec, self.base = spec, base
        self.at, self.size = spec["key"]
        if base is None:
            p, n = Path(spec["path"]), spec["length"]
            data = p.read_bytes().translate(cobolrt._OF_EBCDIC) if p.exists() else b""
            self.records = [data[i : i + n].ljust(n) for i in range(0, len(data), n)]

    def all(self):
        """[(key, record)] in EBCDIC order."""
        rs = (self.base or self).records
        return sorted(((r[self.at : self.at + self.size].decode("latin-1").encode("cp037"), r) for r in rs), key=lambda x: x[0])

    def save(self):
        if self.base is None:
            Path(self.spec["path"]).write_bytes(b"".join(r for _, r in self.all()).translate(cobolrt._TO_EBCDIC))


class Region:
    def __init__(self, config, steps=()):
        self.config, self.steps = config, list(steps)
        self.sql = Sql(sqlite3.connect(config["database"]) if config.get("database") else None)
        self.draws = Draws()
        self.files = {}
        for alias in (False, True):
            for n, s in config.get("files", {}).items():
                if ("base" in s) == alias:
                    self.files[n] = Keyed(s, self.files[s["base"]] if alias else None)
        self.queues, self.log, self.browse, self.levels, self.containers = {}, [], {}, [], {}
        self.key, self.fields = "ENTER", {}

    # running ----------------------------------------------------------------------------------
    def session(self):
        """Transactions one after the other, until a program ends without a next one or the steps run out."""
        transaction, area = self.config["start"], b""
        while transaction:
            program = self.config["transactions"].get(transaction)
            if program is None:
                self.log.append({"error": f"unknown transaction {transaction}"})
                break
            transaction, area = self.task(transaction, program, area)
            if not self.steps:
                break
            step = self.steps.pop(0)
            self.key, self.fields = step.get("key", "ENTER"), step.get("fields", {})
        self.close()
        return self.log

    def close(self):
        for f in self.files.values():
            f.save()
        if self.sql.db:
            self.sql.db.commit()

    def task(self, transaction, program, area):
        self.transaction, self.browse = transaction, {}
        while True:
            end = self.run(program, area)
            if end[0] != "XCTL":
                return end[1:] if end[0] == "RETURN" else (None, b"")
            program, area = end[1:]

    def file_of(self, program):
        """The translation of a program, in the folder of the programs or in the folder of its own name."""
        name, folder = re.sub(r"\W", "_", program.strip().lower()), Path(self.config["programs"])
        return next((f for f in (folder / f"{name}.py", folder / name / f"{name}.py") if f.exists()), None)

    def run(self, program, area):
        """Runs a program to its end: ("RETURN", next transaction, area), ("XCTL", program, area) or ("ABEND", code, b"")."""
        file = self.file_of(program)
        if file is None:
            raise Condition("PGMIDERR")
        saved = W.ws, W.paras
        self.levels.append({"program": program.strip(), "area": area, "end": ("RETURN", None, b""), "handlers": {}})
        W.outside = self
        try:
            runpy.run_path(str(file), run_name="__main__")
        except SystemExit as e:
            if e.code:
                self.levels[-1]["end"] = ("ABEND", f"exit {e.code}", b"")
                self.log.append({"abend": f"exit {e.code}", "program": program.strip()})
        finally:
            if (i := W.ws._items.get("dfhcommarea")) and not self.levels[-1].get("apart"):  # the program shares this area with the one that links to it
                own = bytes(W.ws._mem[i.off : i.off + i.size])[: len(area)]
                self.levels[-1]["area"] = own + area[len(own) :]
            W.ws, W.paras = saved
        self.back = self.levels[-1]["area"]
        return self.levels.pop()["end"]

    # commands ---------------------------------------------------------------------------------
    def ask(self, command, sent, areas):
        if command.startswith("ADDRESS OF "):
            return False, [self.address(command[11:].split("=")[0])]
        if command.startswith("SQL "):
            return self.sql.ask(command, sent, areas)
        if command.startswith("RANDOM "):
            try:
                return False, [number_bytes(areas[0], self.draws.answer(command, [value(x) for x in sent]))]
            except ArithmeticError:
                raise CobolError("division by zero in a formula with FUNCTION RANDOM") from None
        return self.cics(command, sent, areas)

    def cics(self, command, sent, areas):
        words = command.split()[1:]
        verb, options, flags = words[0], {}, set()
        for w in words[1:]:
            name, _, v = w.partition("=")
            if m := re.fullmatch(r"(?:<(\d+))?(?:>(\d+))?", v) if v else None:
                options[name] = (sent[int(m[1])] if m[1] else None, int(m[2]) if m[2] else None)
            elif v:
                options[name] = int(v)
            else:
                flags.add(name)
        self.options, self.flags, self.areas = options, flags, areas
        self.out, self.over = [None] * len(areas), False
        condition = "NORMAL"
        f = getattr(self, "do_" + verb.lower(), None)
        if f is None:
            raise CobolError("CICS command not simulated: " + verb)
        try:
            f()
        except Condition as e:
            condition = e.args[0]
        code = CONDITIONS[condition]
        for n in ("RESP", "RESP2"):
            if n in options:
                self.put(n, code if n == "RESP" else 0)
        level = self.levels[-1]
        if code and "RESP" not in options and "NOHANDLE" not in flags:
            h = level["handlers"]
            label = h.get(condition, h.get("ERROR"))
            if label:
                self.put("NEXT", label)
            elif label is None:
                self.abend("AEI" + "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"[code - 1] if code <= 36 else "AEY" + chr(code + 28))
        elif verb == "RECEIVE" and not code and level["handlers"].get("AID " + self.key) and "NEXT" in options:
            self.put("NEXT", level["handlers"]["AID " + self.key])
        if "EIB" in options:
            self.eib(code)
        return self.over, self.out

    def address(self, name):
        """The translated programs keep addresses without following them: any will do, if it stays the same. A COMMAREA that
        was not given has none."""
        given = name in W.ws._items and (name != "dfhcommarea" or self.levels[-1]["area"])
        return (0x10000000 + W.ws._items[name].off if given else 0).to_bytes(4, "big")

    def do_address(self):
        for n in self.options.keys() - {"RESP", "RESP2", "EIB", "NEXT"}:
            self.put(n, self.address({"COMMAREA": "dfhcommarea"}.get(n, "dfheiblk")))

    def get(self, name, default=None):
        o = self.options.get(name)
        return default if o is None else value(o[0])

    def text(self, name, default=""):
        return str(self.get(name, default)).rstrip(" \0")

    def data(self, name):
        """The bytes of an area, cut to LENGTH or FLENGTH."""
        b = self.options[name][0].data
        n = self.get("LENGTH", self.get("FLENGTH"))
        return b if n is None else b[: int(n)]

    def put(self, name, v):
        if name == "INTO" and "AREA" in self.options:
            self.put("GIVEN", 1)
            name = "AREA"
        o = self.options.get(name)
        if o is None or o[1] is None:
            return
        info, level = self.areas[o[1]], self.levels[-1]
        if info.name == "dfhcommarea" and "AREA" in self.options and not level.get("apart"):  # new storage: the caller keeps its own
            own = bytes(W.ws._mem[info.off : info.off + info.size])[: len(level["area"])]
            level["area"], level["apart"] = own + level["area"][len(own) :], True
        if isinstance(v, bytes):
            self.out[o[1]] = v[: info.size]
        elif isinstance(info.kind, Num):
            self.out[o[1]] = number_bytes(info, v)
        else:
            self.out[o[1]] = str(v).encode("latin-1", "replace")[: info.size].ljust(info.size)

    def eib(self, code):
        i = self.options["EIB"][1]
        info, items, level = self.areas[i], W.ws._items, self.levels[-1]
        b, now = bytearray(W.ws._mem[info.off : info.off + info.size]), datetime.datetime.now()
        values = {
            "eibresp": code,
            "eibresp2": 0,
            "eibcalen": len(level["area"]),
            "eibaid": bytes([KEYS[self.key]]).decode("cp037"),
            "eibtrnid": self.transaction,
            "eibtrmid": "T001",
            "eibtaskn": 1,
            "eibdate": (now.year - 1900) * 1000 + now.timetuple().tm_yday,
            "eibtime": now.hour * 10000 + now.minute * 100 + now.second,
            "eibcposn": 0,
            "dfheigdi": 0,
        }
        for n, v in values.items():
            if x := items.get(n):
                o = x.off - info.off
                b[o : o + x.size] = number_bytes(x, v) if isinstance(x.kind, Num) else str(v).encode("latin-1").ljust(x.size)
        self.out[i] = bytes(b)

    def abend(self, code):
        level = self.levels[-1]
        if (label := level["handlers"].get("ABEND")) and "NEXT" in self.options:
            level["handlers"]["ABEND"] = None
            return self.put("NEXT", label)
        self.log.append({"abend": code, "program": level["program"]})
        level["end"], self.over = ("ABEND", code, b""), True

    # program control
    def do_task(self):
        self.put("COMMAREA", self.levels[-1]["area"])
        [self.put(n, k) for k, n in enumerate(self.options) if n.startswith("DFHVALUE-")]  # not the numbers of IBM: only different ones

    def commarea(self):
        return self.data("COMMAREA") if "COMMAREA" in self.options else b""

    def do_return(self):
        self.levels[-1]["end"] = ("RETURN", self.text("TRANSID") or None, self.commarea())
        self.over = True

    def do_xctl(self):
        name = self.text("PROGRAM")
        if self.file_of(name) is None:
            raise Condition("PGMIDERR")
        self.levels[-1]["end"], self.over = ("XCTL", name, self.commarea()), True

    def do_link(self):
        state = self.options, self.flags, self.areas, self.out, self.over
        name, area = first, _ = self.text("PROGRAM"), self.commarea()
        while True:
            end = self.run(name, area)
            if end[0] != "XCTL":
                break
            name, area = end[1:]
        back = self.back if end[0] == "RETURN" and name == first else area
        self.options, self.flags, self.areas, self.out, self.over = state
        if end[0] == "ABEND":
            return self.abend(end[1])
        self.put("COMMAREA", back)

    def do_abend(self):
        if "CANCEL" in self.flags:
            self.levels[-1]["handlers"]["ABEND"] = None
        self.abend(self.text("ABCODE", "????"))

    def do_handle(self):
        h = self.levels[-1]["handlers"]
        if "ABEND" in self.flags:
            h["ABEND"] = self.options.get("LABEL")
        else:
            aid = "AID " if "AID" in self.flags else ""
            h.update({aid + n: k for n, k in self.options.items() if isinstance(k, int)})
            h.update({aid + n: None for n in self.flags - {"AID", "CONDITION"}})

    def do_ignore(self):
        self.levels[-1]["handlers"].update({n: 0 for n in self.flags - {"CONDITION"}})

    def do_syncpoint(self):
        if self.sql.db:
            (self.sql.db.rollback if "ROLLBACK" in self.flags else self.sql.db.commit)()

    do_enq = do_deq = do_delay = do_unlock = do_suspend = do_dump = do_set = lambda self: None

    def do_getmain(self):
        """CICS leaves what it wants in the storage without INITIMG: binary zeros here."""
        if "AREA" in self.options:
            self.put("INTO", (self.data("INITIMG")[:1] if "INITIMG" in self.options else b"\0") * self.areas[self.options["AREA"][1]].size)

    # terminal
    def do_send(self):
        if "MAP" in self.options:
            entry = {"send map": self.text("MAP"), "program": self.levels[-1]["program"]}
            if "FROM" in self.options:
                p = self.options["FROM"][0]
                shown = {n: p.data[at : at + i.size].decode("latin-1").rstrip(" \0") for n, (_, at, i) in self.places(p.info).items()}
                entry["fields"] = {n: t for n, t in shown.items() if t}
            self.log.append(entry)
        elif "FROM" in self.options:
            self.log.append({"send text": self.data("FROM").decode("latin-1").rstrip(" \0"), "program": self.levels[-1]["program"]})

    @staticmethod
    def places(info):
        """The fields of a symbolic map, from the names NAMEL and NAMEI, or NAMEO:
        {NAME: ((place, item) of the length or None, place of the data, its item)}."""
        items, found = W.ws._items, {}

        def walk(i):
            for c in i.children:
                x = items[c.name]
                if x.kind is not None:
                    found.setdefault(re.sub(r"_\d+$", "", x.name).upper(), (x.off - info.off, x))
                walk(x)

        walk(info)
        return {n[:-1]: (found.get(n[:-1] + "L"), *at) for n, at in found.items() if n[-1] == "O" or n[-1] == "I" and n[:-1] + "L" in found}

    def do_receive(self):
        if "MAP" not in self.options:
            data = self.fields.get("", "").encode("latin-1")
            self.put("INTO", data)
            return self.put("LENGTH", len(data))
        if self.key in ("CLEAR", "PA1", "PA2", "PA3") or not self.fields and self.key != "ENTER":
            raise Condition("MAPFAIL")
        info = self.areas[self.options["INTO"][1]]
        b, places = bytearray(info.size), self.places(info)
        for n, t in self.fields.items():
            if n not in places:
                raise CobolError(f"no field {n} in the map")
            length, at, i = places[n]
            b[at : at + i.size] = t.encode("latin-1")[: i.size].ljust(i.size)
            if length:
                b[length[0] : length[0] + 2] = number_bytes(length[1], min(len(t), i.size))
        self.put("INTO", bytes(b))

    # files
    def file(self):
        f = self.files.get(self.text("FILE") or self.text("DATASET"))
        if f is None:
            raise Condition("FILENOTFOUND")
        return f

    def ridfld(self, f):
        b = self.options["RIDFLD"][0].data[: f.size]
        n = int(self.get("KEYLENGTH", f.size)) if "GENERIC" in self.flags else f.size
        return b[:n].decode("latin-1").encode("cp037")

    def give(self, f, key, record):
        self.put("INTO", record)
        self.put("LENGTH", len(record))
        if self.verb_browses:
            self.put("RIDFLD", key.decode("cp037").encode("latin-1"))

    verb_browses = False

    def do_read(self):
        f, k = self.file(), self.ridfld(self.file())
        for key, r in f.all():
            if key[: len(k)] == k or "GTEQ" in self.flags and key >= k:
                self.levels[-1].setdefault("update", {})[id(f)] = r
                return self.give(f, key, r)
        raise Condition("NOTFND")

    def do_write(self):
        f = self.file()
        r = self.data("FROM").ljust(f.spec["length"])[: f.spec["length"]]
        k = r[f.at : f.at + f.size]
        if any(x[f.at : f.at + f.size] == k for x in f.records):
            raise Condition("DUPREC")
        f.records.append(r)

    def do_rewrite(self):
        f = self.file()
        old = self.levels[-1].get("update", {}).pop(id(f), None)
        base = f.base or f
        if old is None or old not in base.records:
            raise Condition("INVREQ")
        base.records[base.records.index(old)] = self.data("FROM").ljust(len(old))[: len(old)]

    def do_delete(self):
        f = self.file()
        if "RIDFLD" in self.options:
            k = self.ridfld(f)
            r = next((r for key, r in f.all() if key == k), None)
        else:
            r = self.levels[-1].get("update", {}).pop(id(f), None)
        if r is None:
            raise Condition("NOTFND")
        (f.base or f).records.remove(r)

    def browse_name(self):
        return self.text("FILE") or self.text("DATASET"), self.get("REQID", 0)

    def do_startbr(self):
        f, k = self.file(), self.ridfld(self.file())
        keys = [key for key, _ in f.all()]
        high = not k.strip(b"\xff")
        i = bisect.bisect_left(keys, k)
        if not high and (i == len(keys) or "EQUAL" in self.flags and keys[i][: len(k)] != k):
            raise Condition("NOTFND")
        self.browse[self.browse_name()] = [k, None]  # key where the browse stands, last direction

    do_resetbr = do_startbr

    def step(self, forward):
        f, b = self.file(), self.browse.get(self.browse_name())
        if b is None:
            raise Condition("INVREQ")
        recs, asked = f.all(), self.ridfld(f)
        first = b[1] is None or asked != b[0]
        turned = b[1] is not None and b[1] != forward
        same = first or turned  # after a change of direction, the same record comes again
        k = asked if first else b[0]
        found = [x for x in recs if x[0] > k or same and x[0] == k] if forward else [x for x in recs if x[0] < k or same and x[0] == k][::-1]
        if not found:
            raise Condition("ENDFILE")
        b[0], b[1] = found[0][0], forward
        self.verb_browses = True
        self.give(f, *found[0])
        self.verb_browses = False

    do_readnext = partialmethod(step, True)
    do_readprev = partialmethod(step, False)

    def do_endbr(self):
        if self.browse.pop(self.browse_name(), None) is None:
            raise Condition("INVREQ")

    # queues
    def queue(self):
        return ("TD" if "TD" in self.flags else "TS", self.text("QUEUE") or self.text("QNAME"))

    def do_writeq(self):
        q, i = self.queues.setdefault(self.queue(), []), self.get("ITEM")
        if "REWRITE" in self.flags:
            if not 1 <= i <= len(q):
                raise Condition("ITEMERR")
            q[i - 1] = self.data("FROM")
        else:
            q.append(self.data("FROM"))
            self.put("ITEM", len(q))
        self.put("NUMITEMS", len(q))

    def do_readq(self):
        q = self.queues.get(self.queue())
        if q is None:
            raise Condition("QIDERR" if "TD" not in self.flags else "QZERO")
        if "TD" in self.flags:
            if not q:
                raise Condition("QZERO")
            r = q.pop(0)
        else:
            reads = self.levels[-1].setdefault("reads", {})
            i = int(self.get("ITEM", reads.get(self.queue(), 0) + 1))
            if not 1 <= i <= len(q):
                raise Condition("ITEMERR")
            r, reads[self.queue()] = q[i - 1], i
        self.put("INTO", r)
        self.put("LENGTH", len(r))
        self.put("NUMITEMS", len(q))

    def do_deleteq(self):
        if self.queues.pop(self.queue(), None) is None:
            raise Condition("QIDERR")

    # containers
    def do_put(self):
        self.containers[self.text("CHANNEL"), self.text("CONTAINER")] = self.data("FROM")

    def do_get(self):
        b = self.containers.get((self.text("CHANNEL"), self.text("CONTAINER")))
        if b is None:
            raise Condition("CONTAINERERR")
        self.put("INTO", b)
        self.put("FLENGTH", len(b))

    # time and system
    EPOCH = datetime.datetime(1900, 1, 1)

    def do_asktime(self):
        self.put("ABSTIME", int((datetime.datetime.now() - self.EPOCH).total_seconds() * 1000))

    def do_formattime(self):
        t = self.EPOCH + datetime.timedelta(milliseconds=int(self.get("ABSTIME")))
        seps = {n: (self.text(n) or d) if n in self.options else d if n in self.flags else "" for n, d in (("DATESEP", "/"), ("TIMESEP", ":"))}
        d, h = seps["DATESEP"], seps["TIMESEP"]
        y, y4, m, j = f"{t:%y}", f"{t:%Y}", f"{t:%m}", f"{t:%d}"
        forms = {
            "YYYYMMDD": (y4, m, j),
            "YYMMDD": (y, m, j),
            "MMDDYYYY": (m, j, y4),
            "MMDDYY": (m, j, y),
            "DDMMYYYY": (j, m, y4),
            "DDMMYY": (j, m, y),
            "YYDDD": (y, f"{t:%j}"),
            "YYYYDDD": (y4, f"{t:%j}"),
            "DATE": (m, j, y),
        }
        for n in self.options:
            if n in forms:
                self.put(n, d.join(forms[n]))
        self.put("TIME", h.join((f"{t:%H}", f"{t:%M}", f"{t:%S}")))
        self.put("DAYOFWEEK", t.isoweekday() % 7)
        self.put("DAYOFMONTH", t.day)
        self.put("MONTHOFYEAR", t.month)
        self.put("YEAR", t.year)
        self.put("MILLISECONDS", t.microsecond // 1000)

    def do_inquire(self):
        if self.options.keys() - {"PROGRAM", "RESP", "RESP2", "EIB", "NEXT"}:
            raise CobolError("INQUIRE option not simulated")
        if self.file_of(self.text("PROGRAM")) is None:
            raise Condition("PGMIDERR")

    def do_assign(self):
        known = {"APPLID": "COBOLEAN", "SYSID": "CBL1", "USERID": "USER", "PROGRAM": self.levels[-1]["program"], "ABCODE": "", "NETNAME": "T001"}
        for n in self.options.keys() - {"RESP", "RESP2", "EIB", "NEXT"}:
            if n not in known:
                raise CobolError("ASSIGN option not simulated: " + n)
            self.put(n, known[n])

    def do_bif(self):
        t = re.sub(r"\D", "", self.options["FIELD"][0].data.decode("latin-1"))
        self.put("FIELD", t.rjust(len(self.options["FIELD"][0].data), "0"))


def from_file():
    """For COBOLEAN_OUTSIDE=region:from_file, a batch program run alone: the configuration is the file named in the
    environment variable COBOLEAN_REGION. What is not committed is committed at the end of the run."""
    region = Region(json.loads(Path(os.environ["COBOLEAN_REGION"]).read_text(encoding="utf-8")))
    region.levels.append({"program": "BATCH", "area": b"", "end": None, "handlers": {}})
    atexit.register(region.close)
    return region


def main():
    config = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    steps = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")) if len(sys.argv) > 2 else []
    for entry in Region(config, steps).session():
        print(json.dumps(entry, ensure_ascii=False))


if __name__ == "__main__":
    main()
