"""Full-screen DISPLAY and ACCEPT of the programs translated from COBOL, on a terminal of curses.

The program sends commands (cobolean/parser/terminal.py writes them), such as

    SCREEN DISPLAY <0 LINE 5 COL 3 HIGHLIGHT; <1 LINE 6 COL <2
    SCREEN ACCEPT >0 LINE 7 COL 3 PROMPT=_; STATUS >1

where `<k` is the k-th value sent and `>k` the k-th area to fill. This file is outside the proof, like the terminal itself:
the theorem holds whatever is typed. Its behaviour was measured on GnuCOBOL 3.1.2 in a simulated terminal."""

import atexit
import curses
import os
import re
import sys
from typing import Any

from cobolrt import CobolError, Edited, Num, _edited, _Screen

#: keys that end an ACCEPT, with their CRT STATUS
STATUS = {"KEY_BTAB": 2008, **{f"KEY_F({n})": 1000 + n for n in range(1, 65)}}
ENTER = ("\n", "\r", "KEY_ENTER")
JUMPS = ("KEY_UP", "KEY_DOWN", "KEY_HOME", "KEY_END")
BACKSPACE = ("\x7f", "\b", "KEY_BACKSPACE")
LOOKS = {"HIGHLIGHT": "A_BOLD", "LOWLIGHT": "A_DIM", "REVERSE": "A_REVERSE", "UNDERLINE": "A_UNDERLINE", "BLINK": "A_BLINK"}
#: the colours of COBOL, in its order
COLOURS = (curses.COLOR_BLACK, curses.COLOR_BLUE, curses.COLOR_GREEN, curses.COLOR_CYAN, curses.COLOR_RED, curses.COLOR_MAGENTA, curses.COLOR_YELLOW, 7)


class Field:
    """One field of a command."""

    def __init__(self, words, given):
        if any(not _digits(x) for x in given):
            raise CobolError("a number that holds no digits on a screen")
        self.text: Any = None  # the bytes sent
        self.area: Any = None  # the number of the area to fill
        self.line = self.col = 0  # 0: not given
        self.top = False  # a line 0 is written
        self.zero = False  # a column 0 is written
        self.here = True  # no position: after the field before
        self.looks, self.fg, self.bg = [], 7, 0
        self.options, self.prompt, self.erase = set(), None, None
        self.update = None
        it = iter(words)
        for w in it:
            if m := re.fullmatch(r"(?:>(\d+))?=?(?:<(\d+))?", w):
                self.area = int(m[1]) if m[1] else self.area
                self.text = given[int(m[2])].data.decode("latin-1") if m[2] else self.text
            elif w in ("LINE", "COL"):
                setattr(self, w.lower(), _number(next(it), given))
                self.zero = self.zero or w == "COL"
                self.top = self.top or w == "LINE" and not self.line
                self.here = False
            elif w in ("AT4", "AT6"):
                self.line, self.col = divmod(_number(next(it), given), 100 if w == "AT4" else 1000)
                self.zero = True
                self.top = not self.line and self.col > 0
                self.here = False
            elif w in LOOKS:
                self.looks.append(w)
            elif w[:3] in ("FG=", "BG="):
                colour = _number(w[3:], given)
                setattr(self, w[:2].lower(), colour if colour < 8 else 7 if w[0] == "F" else 0)  # GnuCOBOL has none above 7
            elif w[:7] == "PROMPT=":
                self.prompt = w[7:].replace("SPACE", " ")
            elif w[:7] == "UPDATE=":
                self.update = given[int(w[8:])].data.decode("latin-1")
            elif w[:5] in ("ERASE", "BLANK"):
                self.erase = w
            else:
                self.options.add(w)


def _digits(x):
    """False: the characters of a number are not digits. GnuCOBOL then shows something else."""
    k = x.info and x.info.kind
    if not isinstance(k, Num) or k.usage != "disp":
        return True
    return (x.data[:-1] if k.signed else x.data).isdigit() or k.signed and len(x.data) == 1


def _number(word, given):
    k, _, more = word[1:].partition("+")
    return int(given[int(k)].data) + int(more or 0) if word[0] == "<" else int(word)


def over(a, b):
    """Two fields of a screen that share a place."""
    return bool(a.text and b.text) and a.line == b.line and a.col < b.col + len(b.text) and b.col < a.col + len(a.text)


class Entry:
    """A field that a person types: its characters, with "\0" where nothing was typed yet."""

    insert = False  # the key Insert was pressed; it lasts as long as the program

    def __init__(self, field, text, number, blank):
        self.field, self.text, self.number, self.blank = field, list(text), number, blank
        self.at = 0

    def shown(self):
        if "NOECHO" in self.field.options:
            return " " * len(self.text)
        text = "".join(self.text)
        if self.number and "EDITED" not in self.field.options:
            seen = len(text) - len(text.rstrip("0")) if "SECURE" in self.field.options else 0  # GnuCOBOL shows these zeros
            if seen:
                return "*" * (len(text) - seen) + "0" * seen
            text = text.replace("\0", "0")
        else:
            text = text.replace("\0", " ").rstrip(" ")
        shown = "*" * len(text) if "SECURE" in self.field.options else text
        return shown.ljust(len(self.text), self.blank)

    def delete(self, i):
        if self.number and self.field.options & {"SECURE", "NOECHO"}:
            raise CobolError("a digit deleted in a hidden number")
        self.text = [c if c != "\0" or j < i else " " for j, c in enumerate(self.text) if j != i]
        self.text.append("0" if self.number and "EDITED" not in self.field.options else " ")

    def type(self, c):
        """A character typed. True if it was the last one of the field."""
        c = c.upper() if "UPPER" in self.field.options else c.lower() if "LOWER" in self.field.options else c
        if self.number and c not in "0123456789":
            return False
        if self.insert and (c == " " or self.number and " " in self.text):
            raise CobolError("a space inserted in a field, or a digit where others were deleted")
        if self.insert and len(self.text) > 1 and not self.number and self.text[-1] not in " \0":
            return False  # nothing falls off the end
        if self.insert:
            self.text = [*self.text[: self.at], c, *self.text[self.at : -1]]
        else:
            self.text[self.at] = c
        last = self.at == len(self.text) - 1
        self.at += not last
        return last

    def home(self):
        """To the first character that is not a space, then to the start of the field."""
        text = "".join(self.text).replace("\0", " ")
        first = len(text) - len(text.lstrip(" "))
        self.at = first if first < len(text) and first != self.at else 0

    def end(self):
        """After the last character that is not a space, then to the end of the field."""
        typed = len("".join(self.text).rstrip(" \0"))
        if "\0" in self.text[:typed]:
            raise CobolError("the key End in a field typed from its middle")
        self.at = typed if typed and self.at != typed < len(self.text) else len(self.text) - 1

    def value(self):
        """The bytes to store: characters, or a number aligned on the right."""
        text = "".join(self.text).replace("\0", " ")
        return (text.replace(" ", "").rjust(len(text), "0") if self.number else text).encode("latin-1")


class FormEntry(Entry):
    """A field of the SCREEN SECTION. Its cells keep what the screen shows: a space that was typed is not a space to fill."""

    def __init__(self, field, number, blank):
        super().__init__(field, field.text, number, blank)
        self.redraw()

    def redraw(self):
        self.cells = [self.blank if c == " " and not self.number else c for c in self.text]

    def shown(self):
        if "NOECHO" in self.field.options:
            return " " * len(self.text)
        return "*" * len(self.text) if "SECURE" in self.field.options else "".join(self.cells)

    def delete(self, i):
        super().delete(i)
        before = self.cells[:i]  # not drawn again
        self.redraw()
        self.cells[:i] = before

    def type(self, c):
        """A number takes a sign, until the field is left."""
        if self.insert:
            raise CobolError("a character inserted in a field of the SCREEN SECTION")
        if self.number and c not in "0123456789+-":
            return False
        at, number, self.number = self.at, self.number, False
        last = super().type(c)
        self.number = number
        self.cells[at] = self.text[at]
        return last

    def signed(self):
        return self.number and not "".join(self.text).isdigit()

    def unsigned(self):
        """What GnuCOBOL makes of a sign, for the keys that leave the field in another way than Tab, is not known."""
        if self.signed():
            raise CobolError("a number left with a sign")

    def leave(self):
        """A number is put back in its form: its digits, on the right."""
        if self.signed():
            digits = "".join(c for c in self.text if c not in "+-")
            if not digits.strip("0") or len(digits) < len("".join(self.text)) - 1:
                raise CobolError("a number left with two signs, or with a sign and no digit but 0")
            self.text = list(digits.rjust(len(self.text), "0"))
            self.redraw()

    def enter(self, last=False, start=False):
        """Where the field starts: at its end for a number, when characters are inserted."""
        self.at = len(self.text) - 1 if last or self.insert and self.number and not start else 0


class ScaledEntry(FormEntry):
    """A number with decimals: GnuCOBOL takes its digits for a whole number each time the field is put back in its form."""

    def __init__(self, field, kind, blank):
        super().__init__(field, True, blank)
        self.unit = 10**kind.scale

    def leave(self):
        if self.signed():
            raise CobolError("a number with decimals left with a sign")
        self.text = list(str(int("".join(self.text)) * self.unit)[-len(self.text) :].rjust(len(self.text), "0"))
        self.redraw()


class EditedEntry(FormEntry):
    """A field whose PICTURE holds Z, 9, commas and a point."""

    def __init__(self, field, kind, blank):
        super().__init__(field, False, blank)
        self.picture = _edited(kind.pic, False, kind.comma, False)
        self.point, self.comma = ",." if kind.comma else ".,"
        self.before = kind.pic.find(self.point)  # -1: no decimals
        self.right = True

    def type(self, c):
        if c == self.point and self.before >= 0:  # what is typed so far is edited, then come the decimals
            self.leave()
            self.at = self.before + 1
        if c in "+-" and self.at != self.before:
            raise CobolError("a sign typed in an edited field")
        return c.isdigit() and self.at != self.before and super().type(c)

    def leave(self):
        """What is typed is edited again, unless a space is left between two digits or a comma comes first: then Enter does
        not leave the field."""
        text = "".join(self.text).strip(" ")
        self.right = " " not in text and text[:1] != self.comma
        if self.right:
            whole, _, decimals = ["".join(c for c in part if c.isdigit()) for part in text.partition(self.point)]
            self.text = list(self.picture(int(whole + decimals or 0), len(decimals)))
            self.redraw()


def form_entry(field, kind, blank):
    """The way a field is typed depends on its PICTURE."""
    if isinstance(kind, Edited):
        return EditedEntry(field, kind, blank)
    if isinstance(kind, Num) and kind.scale:
        return ScaledEntry(field, kind, blank)
    return FormEntry(field, isinstance(kind, Num), blank)


class Terminal:
    """The screen of the program, once a first command has opened it."""

    def __init__(self):
        self.window: Any = None
        self.key = 0  # how the last ACCEPT ended, as CRT STATUS says it
        self.shown_last = False  # the last command was a DISPLAY: the end of the program waits for a key
        self.pairs = {}
        self.after = (0, 0)  # where the last DISPLAY stopped
        self.wrapped = False  # it went to the next line
        self.typed: Any = 0  # the column where the last ACCEPT stopped, None if it is not known

    # commands -----------------------------------------------------------------------------------
    def ask(self, command, given, areas):
        """-> (True or False, the bytes of each area)"""
        verb, _, rest = command.removeprefix("SCREEN ").partition(" ")
        verb = verb.rstrip(";")
        if verb == "ACTIVE":
            return self.window is not None, []
        if verb == "KEY":
            return False, [b"%04d" % self.key]
        if verb == "UNKNOWN":
            raise CobolError("a screen shows a field that holds no characters")
        self.open()
        fields = [Field(x.split(" "), given) for x in rest.split("; ")] if rest else []
        out = [None] * len(areas)
        status = next((f for f in fields if "STATUS" in f.options), None)
        fields = [f for f in fields if f is not status]
        if verb == "PLAIN":
            advancing, *words = rest.split()
            for w in words:  # each one over the one before
                self.after = (0, 0)
                self.show(Field([w], given))
            if advancing == "NEXT-LINE":
                self.window.move(1, 0)
        elif verb == "DISPLAY":
            for f in fields:
                self.show(f)
        elif verb == "PAUSE":
            self.pause(fields[0] if fields else None)
        elif verb == "ACCEPT":
            self.accept(fields[0], areas, out)
        else:
            self.fill(fields, areas, out)
        self.shown_last = verb in ("PLAIN", "DISPLAY")
        if status:
            out[status.area] = b"%04d" % self.key
        self.window.refresh()
        return verb not in ("PLAIN", "DISPLAY") and self.key != 0, out

    def open(self):
        if self.window is not None:
            return
        _Screen.flush()
        try:
            curses.setupterm()
        except curses.error:
            sys.stderr.write(f"Error opening terminal: {os.environ.get('TERM') or 'unknown'}.\n")
            raise SystemExit(1) from None  # Python then writes the end of the open files, as GnuCOBOL does
        self.window = curses.initscr()
        atexit.register(self.close)
        curses.noecho()
        curses.cbreak()
        curses.nonl()
        self.window.keypad(True)
        if curses.has_colors():
            curses.start_color()

    def close(self):
        """Give the terminal back, after an error too."""
        if self.window is not None:
            curses.endwin()
            self.window = None

    def leave(self):
        """Before a shell command."""
        if self.window is not None:
            curses.def_prog_mode()
            curses.endwin()

    def back(self):
        if self.window is not None:
            curses.reset_prog_mode()
            self.window.clearok(True)
            self.window.refresh()

    def finish(self):
        """The end of the program: what it showed last stays until a key is pressed."""
        if self.window is None:
            return
        if self.shown_last:
            self.window.clrtoeol()
            line = self.window.getyx()[0] + 1
            if line < self.window.getmaxyx()[0]:
                # our own words, as wide as the message of GnuCOBOL: the cursor ends at the same place
                self.window.addstr(line, 0, f"{'Program finished. Press any key to close.':43}", self.look(Field([], [])))
            self.wait()
        self.close()

    # showing ------------------------------------------------------------------------------------
    def look(self, f):
        a = self.colour(f)
        for w in f.looks:
            a |= getattr(curses, LOOKS[w])
        return a

    def colour(self, f):
        if not curses.has_colors():
            return 0
        pair = (COLOURS[f.fg], COLOURS[f.bg])
        if pair not in self.pairs:
            self.pairs[pair] = len(self.pairs) + 1
            curses.init_pair(self.pairs[pair], *pair)
        return curses.color_pair(self.pairs[pair])

    def go(self, f, typed=False):
        """Move to the position of a field: a line alone starts at column 1, a column alone is on line 1."""
        if f.here or not f.line and not f.col:
            self.window.move(*(0, 0) if typed else self.after)
            return
        if f.top:
            raise CobolError("line 0 of the screen")
        line, col = f.line or 1, f.col or 1
        if f.col == 0 and f.zero:
            if not typed and self.wrapped:
                raise CobolError("a DISPLAY without a column after one on two lines")
            if typed and self.typed is None:
                raise CobolError("an ACCEPT without a column after the ACCEPT of a screen")
            col = (self.typed if typed else self.after[1]) + 1
        lines, cols = self.window.getmaxyx()
        if line > lines or col > cols:
            raise CobolError("position outside the screen")
        self.window.move(line - 1, col - 1)

    def clear(self, f):
        """ERASE and BLANK, before the field is shown."""
        y, x = self.window.getyx()
        self.window.bkgdset(" ", self.colour(f))
        if f.erase == "BLANK-SCREEN":
            self.window.clear()
        elif f.erase == "ERASE-SCREEN":
            self.window.clrtobot()
        else:
            if f.erase == "BLANK-LINE":
                self.window.move(y, 0)
            self.window.clrtoeol()
        self.window.bkgdset(" ", 0)
        self.window.move(y, x)

    def show(self, f):
        self.go(f)
        attribute = self.look(f)
        if f.erase:
            self.clear(f)
        if f.erase == "BLANK-SCREEN" and "NOTHING" in f.options:
            self.window.move(0, 0)
            self.after = (0, 0)
        if f.text is not None and "NOTHING" not in f.options:
            line = self.window.getyx()[0]
            self.write("*" * len(f.text) if "SECURE" in f.options else f.text, attribute)
            self.wrapped = self.window.getyx()[0] != line
            self.after = self.window.getyx()

    def write(self, text, attribute):
        if any(not " " <= c <= "~" for c in text):
            raise CobolError("a character that the screen shows in its own way")
        (y, x), (lines, cols) = self.window.getyx(), self.window.getmaxyx()
        room = lines * cols - y * cols - x
        if len(text) > room:
            raise CobolError("text past the end of the screen")
        if len(text) == room:  # curses puts the last character, then complains
            try:
                self.window.addstr(text, attribute)
            except curses.error:
                self.window.move(lines - 1, cols - 1)
        else:
            self.window.addstr(text, attribute)

    # typing -------------------------------------------------------------------------------------
    def read_key(self):
        """A character, or the name of a key ("KEY_LEFT")."""
        self.window.refresh()
        k = self.window.getch()
        return curses.keyname(k).decode() if k > 255 else chr(k) if k >= 0 else ""

    def pause(self, f):
        """ACCEPT OMITTED"""
        if f and not f.here:
            self.go(f)
        else:
            self.window.move(0, 0)
        self.wait()

    def wait(self):
        """Until a key that ends an ACCEPT."""
        place = self.window.getyx()
        ends = {
            "\t": 2007,
            "KEY_LEFT": 2009,
            "KEY_RIGHT": 2010,
            "KEY_IC": 2011,
            "KEY_DC": 2012,
            "KEY_HOME": 2014,
            "KEY_END": 2015,
            **dict.fromkeys(BACKSPACE, 2013),
            **dict.fromkeys(ENTER, 0),
            **STATUS,
        }
        while (k := self.read_key()) not in ends:
            self.window.move(*place)
        self.key = ends[k]

    def draw(self, e, place):
        self.window.move(*place)
        self.write(e.shown(), self.look(e.field))
        self.window.move(place[0], place[1] + e.at)

    def edit(self, e, k):
        """A key that changes the field, or moves inside it."""
        if k == "KEY_LEFT":
            e.at = max(e.at - 1, 0)
        elif k == "KEY_RIGHT":
            e.at = min(e.at + 1, len(e.text) - 1)
        elif k == "KEY_IC":
            Entry.insert = not Entry.insert
        elif k == "KEY_DC":
            if isinstance(e, EditedEntry):
                raise CobolError("the key Delete in an edited field")
            e.delete(e.at)
        elif k in BACKSPACE and e.at and not (isinstance(e, EditedEntry) and e.text[e.at - 1] == e.point):
            e.at -= 1
            e.delete(e.at)
        elif len(k) == 1 and " " <= k <= "~":
            return e.type(k)
        elif len(k) == 1 and k not in BACKSPACE:
            raise CobolError("a key whose effect is not known")
        return False

    def accept(self, f, areas, out):
        """ACCEPT of one field."""
        size, number = areas[f.area].size, isinstance(areas[f.area].kind, Num)
        self.go(f, True)
        place = self.window.getyx()
        if place[1] + size > self.window.getmaxyx()[1]:
            raise CobolError("a field typed on two lines")
        e = Entry(f, f.update if f.update is not None else "\0" * size, number, "0" if number and "EDITED" not in f.options else f.prompt or " ")
        ends = {"\t": 2007, **dict.fromkeys(ENTER, 0), **STATUS}
        while True:
            self.draw(e, place)
            k = self.read_key()
            if k in ends:
                break
            if "AUTO" in f.options and (k == "KEY_LEFT" and not e.at or k == "KEY_RIGHT" and e.at == size - 1):
                ends = {k: 2009 if k == "KEY_LEFT" else 2010}
                break
            if k == "KEY_HOME":
                e.home()
            elif k == "KEY_END":
                e.end()
            elif self.edit(e, k) and "AUTO" in f.options:
                ends = {k: 0}
                break
        if len(k) == 1 and k >= " " and k not in BACKSPACE:  # GnuCOBOL writes the last character alone
            self.window.move(place[0], place[1] + size - 1)
            self.write(" " if "NOECHO" in f.options else "*" if "SECURE" in f.options else e.text[-1], self.look(f))
        else:
            self.draw(e, place)
        self.typed = place[1] + size
        self.key, out[f.area] = ends[k], e.value()

    def fill(self, fields, areas, out):
        """ACCEPT of a screen: the fields are typed from top to bottom."""
        after = self.after
        for f in fields:
            self.show(f)
        self.after = after
        entries = []
        for f in fields:
            if f.area is not None:
                kind = areas[f.area].kind
                number = isinstance(kind, Num)
                if number and not f.text.isdigit():
                    raise CobolError("a screen field that is not a number")
                if f.col - 1 + len(f.text) > self.window.getmaxyx()[1]:
                    raise CobolError("a field typed on two lines")
                entries.append(form_entry(f, kind, f.prompt or "_"))
        if any(over(e.field, f) for e in entries for f in fields[fields.index(e.field) + 1 :]):  # one before is only hidden
            raise CobolError("fields of a screen one over the other")
        entries.sort(key=lambda e: (e.field.line, e.field.col))
        self.key = self.fill_entries(entries) if entries else 0
        self.typed = None
        for e in entries:
            out[e.field.area] = "".join(e.text).encode("latin-1")

    def placed(self, e):
        self.draw(e, (e.field.line - 1, e.field.col - 1))

    def fill_entries(self, entries):
        for e in entries:
            self.placed(e)
        i = 0
        entries[0].enter()
        while True:
            e = entries[i]
            self.placed(e)
            k, step = self.read_key(), 0
            if k in JUMPS or k in STATUS and k != "KEY_BTAB":
                e.unsigned()
            if k in ENTER:
                if type(e) is FormEntry:
                    self.left(e)
                if all(self.left(x) for x in entries):  # up to the first one that is refused
                    return 0
            elif k in STATUS and k != "KEY_BTAB":
                return STATUS[k]
            elif k == "KEY_LEFT" and not e.at:
                step = -1
            elif k in ("KEY_BTAB", "\t"):
                step = 1 if k == "\t" else -1
            elif k in JUMPS:
                self.left(e)
                i = self.jump(entries, i, k)
                entries[i].enter(start=k in ("KEY_HOME", "KEY_END"))
            elif k == "KEY_RIGHT" and e.at == len(e.text) - 1 or self.edit(e, k) and "AUTO" in e.field.options:
                self.placed(e)
                step = 1
                if k != "KEY_RIGHT":
                    e.unsigned()
                    if i == len(entries) - 1:
                        return 0
            if step:
                self.left(e)
                i = (i + step) % len(entries)
                entries[i].enter(k == "KEY_LEFT")

    def left(self, e):
        """Puts the field back in its form; False if Enter cannot leave it."""
        e.leave()
        self.placed(e)
        return self.complete(e)

    @staticmethod
    def complete(e):
        """REQUIRED: something is typed. FULL: nothing, or the whole field."""
        if isinstance(e, EditedEntry) and not e.right:
            return False
        text = "".join(e.text)
        empty = not text.strip(" 0" if e.number else " ")
        return not ("REQUIRED" in e.field.options and empty or "FULL" in e.field.options and not empty and text[-1] == " ")

    @staticmethod
    def jump(entries, i, k):
        """Home and End: the first field and the last. The arrows: the first field of the next line that has one, or of the line before."""
        if k in ("KEY_HOME", "KEY_END"):
            return 0 if k == "KEY_HOME" else len(entries) - 1
        lines = sorted({e.field.line for e in entries})
        step = 1 if k == "KEY_DOWN" else -1
        line = lines[(lines.index(entries[i].field.line) + step) % len(lines)]
        return next(j for j, e in enumerate(entries) if e.field.line == line)
