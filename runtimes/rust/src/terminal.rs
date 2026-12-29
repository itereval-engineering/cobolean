//! Full-screen DISPLAY and ACCEPT. The program sends commands (cobolean/parser/terminal.py writes them), such as
//!
//!     SCREEN DISPLAY <0 LINE 5 COL 3 HIGHLIGHT; <1 LINE 6 COL <2
//!     SCREEN ACCEPT >0 LINE 7 COL 3 PROMPT=_; STATUS >1
//!
//! where `<k` is the k-th value sent and `>k` the k-th area to fill. Outside the proof, like the terminal itself: the theorem
//! holds whatever is typed. Same behaviour as runtimes/python/terminal.py, measured on GnuCOBOL 3.1.2 in a simulated terminal.
use crate::console::Console;
use crate::data::{Kind, Usage};
use crate::dec::Dec;
use crate::edit::edit;
use crate::glass::{Glass, Key, Look};
use crate::outside::{Answer, Area, Passed};
use crate::value::*;

/// The attributes, in the order of their numbers in a sequence `ESC [ ... m`.
const LOOKS: [(&str, &str); 5] = [("HIGHLIGHT", ";1"), ("LOWLIGHT", ";2"), ("UNDERLINE", ";4"), ("BLINK", ";5"), ("REVERSE", ";7")];
/// The colours of COBOL, in its order, as the terminal numbers them.
const COLOURS: [u8; 8] = [0, 4, 2, 6, 1, 5, 3, 7];

/// One field of a command.
#[derive(Clone, Debug, Default)]
struct Shown {
    text: Option<Vec<u8>>,
    area: Option<usize>,
    /// 0 if not given.
    line: usize,
    col: usize,
    /// A line 0 is written; a column 0.
    top: bool,
    zero: bool,
    /// It has a position: without one, it comes after the field before.
    placed: bool,
    colours: Option<(usize, usize)>,
    prompt: Option<u8>,
    erase: String,
    update: Option<Vec<u8>>,
    options: Vec<String>,
}

fn sent<'a>(word: &str, given: &'a [Passed]) -> Res<&'a [u8]> {
    match word.parse().ok().and_then(|k: usize| given.get(k)) {
        Some(p) => Ok(&p.data),
        None => bad("argument of a command"),
    }
}

fn digits(b: &[u8]) -> bool {
    !b.is_empty() && b.iter().all(u8::is_ascii_digit)
}

/// GnuCOBOL has no colour above 7.
fn chosen(word: &str, given: &[Passed], usual: usize) -> Res<usize> {
    Ok(Some(number(word, given)?).filter(|n| *n < 8).unwrap_or(usual))
}

fn number(word: &str, given: &[Passed]) -> Res<usize> {
    let parsed = match word.strip_prefix('<') {
        None => word.parse().ok(),
        Some(w) => {
            let (k, more) = w.split_once('+').unwrap_or((w, "0"));
            let b = sent(k, given)?;
            let n = std::str::from_utf8(b).ok().filter(|_| digits(b) && b.len() < 10);
            n.and_then(|n| n.parse::<usize>().ok()).zip(more.parse::<usize>().ok()).map(|(n, more)| n + more)
        }
    };
    parsed.map_or_else(|| bad("a position that is not a number"), Ok)
}

impl Shown {
    fn new<'a>(words: impl Iterator<Item = &'a str>, given: &[Passed]) -> Res<Shown> {
        let mut f = Shown::default();
        let mut words = words.filter(|w| !w.is_empty());
        while let Some(w) = words.next() {
            let mut next = || number(words.next().unwrap_or_default(), given);
            if w.starts_with(['<', '>', '=']) {
                let (area, text) = w.split_once('<').map_or((w, None), |(a, t)| (a, Some(t)));
                f.area = area.trim_matches(['>', '=']).parse().ok();
                f.text = text.map(|t| sent(t, given).map(<[u8]>::to_vec)).transpose()?;
            } else if w == "LINE" {
                (f.line, f.placed) = (next()?, true);
                f.top |= f.line == 0;
            } else if w == "COL" {
                (f.col, f.zero, f.placed) = (next()?, true, true);
            } else if w == "AT4" || w == "AT6" {
                let (n, part) = (next()?, if w == "AT4" { 100 } else { 1000 });
                (f.line, f.col, f.zero, f.placed) = (n / part, n % part, true, true);
                f.top = f.line == 0 && f.col > 0;
            } else if let Some(n) = w.strip_prefix("FG=") {
                f.colours = Some((chosen(n, given, 7)?, f.colours.unwrap_or((7, 0)).1));
            } else if let Some(n) = w.strip_prefix("BG=") {
                f.colours = Some((f.colours.unwrap_or((7, 0)).0, chosen(n, given, 0)?));
            } else if let Some(p) = w.strip_prefix("PROMPT=") {
                f.prompt = if p == "SPACE" { Some(b' ') } else { p.bytes().next() };
            } else if let Some(k) = w.strip_prefix("UPDATE=<") {
                f.update = Some(sent(k, given)?.to_vec());
            } else if w.starts_with("ERASE") || w.starts_with("BLANK") {
                f.erase = w.into();
            } else {
                f.options.push(w.into());
            }
        }
        Ok(f)
    }

    fn has(&self, option: &str) -> bool {
        self.options.iter().any(|o| o == option)
    }

    /// Two fields of a screen that share a place.
    fn over(&self, b: &Shown) -> bool {
        let size = |f: &Shown| f.text.as_ref().map_or(0, Vec::len);
        size(self) > 0 && size(b) > 0 && self.line == b.line && self.col < b.col + size(b) && b.col < self.col + size(self)
    }
}

/// How a field of the SCREEN SECTION is put back in its form.
#[derive(Clone, Copy)]
enum Form {
    Plain,
    /// A number with this many decimals.
    Scaled(usize),
    /// A PICTURE of Z, 9, commas and a point; DECIMAL-POINT IS COMMA; where the point is.
    Edited(&'static str, bool, Option<usize>),
}

impl Form {
    fn of(kind: &Kind) -> Form {
        match kind {
            Kind::Num(k) if k.scale > 0 => Form::Scaled(k.scale as usize),
            Kind::Edited { pic, comma, .. } => Form::Edited(pic, *comma, pic.bytes().position(|c| c == point(*comma))),
            _ => Form::Plain,
        }
    }
}

fn point(comma: bool) -> u8 {
    if comma {
        b','
    } else {
        b'.'
    }
}

/// A field that a person types: its characters, with a zero byte where nothing was typed yet.
struct Entry {
    field: Shown,
    text: Vec<u8>,
    number: bool,
    blank: u8,
    at: usize,
    /// For a field of the SCREEN SECTION, what the screen shows: a space that was typed is not a space to fill.
    cells: Option<Vec<u8>>,
    form: Form,
    /// What an edited field holds is a number.
    right: bool,
}

fn typed_length(text: &[u8]) -> usize {
    text.iter().rposition(|c| !b" \0".contains(c)).map_or(0, |i| i + 1)
}

impl Entry {
    fn new(field: &Shown, text: Vec<u8>, number: bool, blank: u8) -> Entry {
        Entry { field: field.clone(), text, number, blank, at: 0, cells: None, form: Form::Plain, right: true }
    }

    /// A field of the SCREEN SECTION.
    fn of_form(field: &Shown, kind: &Kind) -> Entry {
        let number = matches!(kind, Kind::Num(_));
        let mut e = Entry::new(field, field.text.clone().unwrap_or_default(), number, field.prompt.unwrap_or(b'_'));
        e.form = Form::of(kind);
        e.redraw();
        e
    }

    fn redraw(&mut self) {
        let blank = if self.number { b' ' } else { self.blank };
        self.cells = Some(self.text.iter().map(|c| if *c == b' ' { blank } else { *c }).collect());
    }

    fn plain_number(&self) -> bool {
        self.number && !self.field.has("EDITED")
    }

    fn shown(&self) -> Vec<u8> {
        let (size, secure) = (self.text.len(), self.field.has("SECURE"));
        if self.field.has("NOECHO") {
            return vec![b' '; size];
        }
        if let Some(cells) = &self.cells {
            return if secure { vec![b'*'; size] } else { cells.clone() };
        }
        if self.plain_number() {
            let stars = self.text.iter().rposition(|c| *c != b'0').map_or(0, |i| i + 1);
            // GnuCOBOL shows the zeros at the end
            let hidden = if secure && stars < size {
                stars
            } else if secure {
                size
            } else {
                0
            };
            return self
                .text
                .iter()
                .enumerate()
                .map(|(i, c)| {
                    if i < hidden {
                        b'*'
                    } else if *c == 0 {
                        b'0'
                    } else {
                        *c
                    }
                })
                .collect();
        }
        let typed = typed_length(&self.text);
        let show = |c: &u8| {
            if secure {
                b'*'
            } else if *c == 0 {
                b' '
            } else {
                *c
            }
        };
        let mut t: Vec<u8> = self.text[..typed].iter().map(show).collect();
        t.resize(size, self.blank);
        t
    }

    fn delete(&mut self, i: usize) -> Flow {
        if self.number && (self.field.has("SECURE") || self.field.has("NOECHO")) {
            return bad("a digit deleted in a hidden number");
        }
        for c in &mut self.text[i..] {
            if *c == 0 {
                *c = b' ';
            }
        }
        self.text.remove(i);
        self.text.push(if self.plain_number() { b'0' } else { b' ' });
        if let Some(before) = self.cells.take() {
            self.redraw();
            if let Some(cells) = &mut self.cells {
                cells[..i].copy_from_slice(&before[..i]); // not drawn again
            }
        }
        Ok(())
    }

    /// A character typed. True if it was the last one of the field.
    fn typed(&mut self, c: u8, inserting: bool) -> Res<bool> {
        let form = self.cells.is_some();
        if form && inserting {
            return bad("a character inserted in a field of the SCREEN SECTION");
        }
        if let Form::Edited(_, comma, before) = self.form {
            if let (true, Some(i)) = (c == point(comma), before) {
                self.leave()?; // what is typed so far is edited, then come the decimals
                self.at = i + 1;
            }
            if Some(self.at) == before || !b"0123456789+-".contains(&c) {
                return Ok(false);
            }
            if !c.is_ascii_digit() {
                return bad("a sign typed in an edited field");
            }
        }
        // in a form, a number takes a sign, until the field is left
        if self.number && !c.is_ascii_digit() && !(form && b"+-".contains(&c)) {
            return Ok(false);
        }
        let c = if self.field.has("UPPER") {
            c.to_ascii_uppercase()
        } else if self.field.has("LOWER") {
            c.to_ascii_lowercase()
        } else {
            c
        };
        if inserting && (c == b' ' || self.number && self.text.contains(&b' ')) {
            return bad("a space inserted in a field, or a digit where others were deleted");
        }
        let last = self.text.len() - 1;
        if inserting && last > 0 && !self.number && !b" \0".contains(&self.text[last]) {
            return Ok(false); // nothing falls off the end
        }
        if inserting {
            self.text.pop();
            self.text.insert(self.at, c);
        } else {
            self.text[self.at] = c;
        }
        if let Some(cells) = &mut self.cells {
            cells[self.at] = c;
        }
        let ended = self.at == last;
        self.at += usize::from(!ended);
        Ok(ended)
    }

    /// To the first character that is not a space, then to the start of the field.
    fn home(&mut self) {
        let first = self.text.iter().position(|c| !b" \0".contains(c)).unwrap_or(0);
        self.at = if first == self.at { 0 } else { first };
    }

    /// After the last character that is not a space, then to the end of the field.
    fn end(&mut self) -> Flow {
        let (typed, size) = (typed_length(&self.text), self.text.len());
        if self.text[..typed].contains(&0) {
            return bad("the key End in a field typed from its middle");
        }
        self.at = if typed > 0 && self.at != typed && typed < size { typed } else { size - 1 };
        Ok(())
    }

    /// The characters to store: as typed, or a number aligned on the right.
    fn value(&self) -> Vec<u8> {
        if !self.number {
            return self.text.iter().map(|c| if *c == 0 { b' ' } else { *c }).collect();
        }
        let d: Vec<u8> = self.text.iter().copied().filter(|c| !b" \0".contains(c)).collect();
        [vec![b'0'; self.text.len() - d.len()], d].concat()
    }

    fn signed(&self) -> bool {
        self.number && !digits(&self.text)
    }

    /// What GnuCOBOL makes of a sign, for the keys that leave the field in another way than Tab, is not known.
    fn unsigned(&self) -> Flow {
        if self.signed() {
            return bad("a number left with a sign");
        }
        Ok(())
    }

    /// A number is put back in its form: its digits, on the right.
    fn leave(&mut self) -> Flow {
        match self.form {
            Form::Plain => (),
            Form::Scaled(scale) => return self.leave_scaled(scale),
            Form::Edited(pic, comma, _) => return self.leave_edited(pic, comma),
        }
        if !self.signed() {
            return Ok(());
        }
        let d: Vec<u8> = self.text.iter().copied().filter(|c| !b"+-".contains(c)).collect();
        if d.iter().all(|c| *c == b'0') || d.len() + 1 < self.text.len() {
            return bad("a number left with two signs, or with a sign and no digit but 0");
        }
        self.text = [vec![b'0'; self.text.len() - d.len()], d].concat();
        self.redraw();
        Ok(())
    }

    /// GnuCOBOL takes the digits for a whole number each time the field is put back in its form.
    fn leave_scaled(&mut self, scale: usize) -> Flow {
        if self.signed() {
            return bad("a number with decimals left with a sign");
        }
        self.text.extend(vec![b'0'; scale]);
        self.text.drain(..scale);
        self.redraw();
        Ok(())
    }

    /// What is typed is edited again, unless a space is left between two digits or a comma comes first: then Enter does not leave
    /// the field.
    fn leave_edited(&mut self, pic: &str, comma: bool) -> Flow {
        let text = self.text.trim_ascii();
        self.right = !text.contains(&b' ') && text.first() != Some(&point(!comma));
        if !self.right {
            return Ok(());
        }
        let cut = text.iter().position(|c| *c == point(comma)).unwrap_or(text.len());
        let decimals = text[cut..].iter().filter(|c| c.is_ascii_digit()).count();
        let n = text.iter().filter(|c| c.is_ascii_digit()).fold(0, |n: i128, c| n.wrapping_mul(10).wrapping_add(i128::from(c - b'0')));
        self.text = edit(false, pic, false, comma, false, &Dec::new(n, decimals as u32))?;
        self.redraw();
        Ok(())
    }

    /// The key Backspace has no effect.
    fn stays(&self) -> bool {
        self.at == 0 || matches!(self.form, Form::Edited(_, comma, _) if self.text[self.at - 1] == point(comma))
    }

    /// REQUIRED: something is typed. FULL: nothing, or the whole field.
    fn complete(&self) -> bool {
        let empty = self.text.iter().all(|c| *c == b' ' || self.number && *c == b'0');
        self.right && !(self.field.has("REQUIRED") && empty || self.field.has("FULL") && !empty && self.text.last() == Some(&b' '))
    }
}

/// CRT STATUS of a key that ends an ACCEPT.
fn status(k: Key) -> Option<u32> {
    match k {
        Key::BackTab => Some(2008),
        Key::F(n) => Some(1000 + n),
        _ => None,
    }
}

/// The same for ACCEPT OMITTED, and for the end of the program.
fn pause_status(k: Key) -> Option<u32> {
    match k {
        Key::Char(b'\t') => Some(2007),
        Key::Left => Some(2009),
        Key::Right => Some(2010),
        Key::Insert => Some(2011),
        Key::Delete => Some(2012),
        Key::Char(8 | 127) => Some(2013),
        Key::Home => Some(2014),
        Key::End => Some(2015),
        Key::Enter => Some(0),
        _ => status(k),
    }
}

/// The screen of the program, once a first command has opened it.
#[derive(Default)]
pub(crate) struct Terminal {
    glass: Option<Glass>,
    /// How the last ACCEPT ended, as CRT STATUS says it.
    key: u32,
    /// The last command was a DISPLAY: the end of the program waits for a key.
    shown_last: bool,
    /// Where the last DISPLAY stopped, and whether it went to the next line.
    after: (usize, usize),
    wrapped: bool,
    /// The column where the last ACCEPT stopped; `None` if it is not known.
    typed: Option<usize>,
    /// The key Insert was pressed; it lasts as long as the program.
    inserting: bool,
}

impl Terminal {
    pub fn new() -> Self {
        Terminal { typed: Some(0), ..Terminal::default() }
    }

    pub fn ask(&mut self, console: &mut Console, command: &[u8], given: &[Passed], areas: &[Area]) -> Res<Answer> {
        let Ok(command) = std::str::from_utf8(command) else { return bad("command") };
        let command = command.strip_prefix("SCREEN ").unwrap_or(command);
        let (verb, rest) = command.split_once(' ').unwrap_or((command, ""));
        let verb = verb.trim_end_matches(';');
        let mut out = vec![None; areas.len()];
        match verb {
            "ACTIVE" => return Ok(Answer { ends: self.glass.is_some(), areas: out }),
            "KEY" => return Ok(Answer { ends: false, areas: vec![Some(self.key_status())] }),
            "UNKNOWN" => return bad("a screen shows a field that holds no characters"),
            _ => (),
        }
        let mut glass = match self.glass.take() {
            Some(g) => g,
            None => {
                console.flush().or_else(|_| bad("cannot write on the screen"))?;
                Glass::open(console)?
            }
        };
        console.covered = true;
        let ended = self.act(&mut glass, console, (verb, rest), given, areas, &mut out);
        self.glass = Some(glass); // before any error: the end of the run gives the terminal back
        Ok(Answer { ends: ended?, areas: out })
    }

    fn key_status(&self) -> Vec<u8> {
        format!("{:04}", self.key).into_bytes()
    }

    fn act(
        &mut self,
        g: &mut Glass,
        c: &mut Console,
        (verb, rest): (&str, &str),
        given: &[Passed],
        areas: &[Area],
        out: &mut [Option<Vec<u8>>],
    ) -> Res<bool> {
        if !given.iter().all(holds_digits) {
            return bad("a number that holds no digits on a screen");
        }
        let shows = verb == "PLAIN" || verb == "DISPLAY";
        let mut fields = vec![];
        let mut status = None;
        for part in rest.split("; ").filter(|p| !p.is_empty() && verb != "PLAIN") {
            let f = Shown::new(part.split(' '), given)?;
            if f.has("STATUS") {
                status = f.area;
            } else {
                fields.push(f);
            }
        }
        match (verb, fields.first()) {
            ("PLAIN", _) => {
                let mut words = rest.split(' ');
                let advancing = words.next();
                for w in words {
                    self.after = (0, 0); // each one over the one before
                    self.show(g, &Shown::new([w].into_iter(), given)?)?;
                }
                if advancing == Some("NEXT-LINE") {
                    g.go(1, 0);
                }
            }
            ("DISPLAY", _) => fields.iter().try_for_each(|f| self.show(g, f))?,
            ("PAUSE", f) => {
                match f.filter(|f| f.placed) {
                    Some(f) => self.go(g, f, false)?,
                    None => g.go(0, 0),
                }
                self.pause(g, c)?;
            }
            ("ACCEPT", Some(f)) => self.accept(g, c, f, areas, out)?,
            _ => self.fill(g, c, &fields, areas, out)?,
        }
        self.shown_last = shows;
        if let Some(a) = status {
            out[a] = Some(self.key_status());
        }
        g.refresh(c)?;
        Ok(!shows && self.key != 0)
    }

    /// Gives the terminal back, after an error too.
    pub fn close(&mut self, console: &mut Console) -> Flow {
        console.covered = false;
        self.glass.take().map_or(Ok(()), |g| g.restore(console))
    }

    /// Runs a shell command, that has the terminal for itself.
    pub fn lend<T>(&mut self, console: &mut Console, command: impl FnOnce() -> Res<T>) -> Res<T> {
        let Some(g) = &mut self.glass else { return command() };
        g.restore(console)?;
        let r = command();
        g.start(console)?;
        g.refresh(console)?;
        r
    }

    /// The end of the program: what it showed last stays until a key is pressed.
    pub fn finish(&mut self, console: &mut Console) -> Flow {
        if let Some(mut g) = self.glass.take_if(|_| self.shown_last) {
            g.clear(g.y, g.x, &Look::default());
            if g.y + 1 < g.lines {
                // our own words, as wide as the message of GnuCOBOL: the cursor ends at the same place
                g.go(g.y + 1, 0);
                let look = look(&g, &Shown::default());
                g.put(format!("{:43}", "Program finished. Press any key to close.").as_bytes(), &look);
            }
            let r = self.pause(&mut g, console);
            self.glass = Some(g);
            r?;
        }
        self.close(console)
    }

    // -- showing

    /// Moves to the position of a field: a line alone starts at column 1, a column alone is on line 1.
    fn go(&self, g: &mut Glass, f: &Shown, typing: bool) -> Flow {
        if !f.placed || f.line == 0 && f.col == 0 {
            let (y, x) = if typing { (0, 0) } else { self.after };
            g.go(y, x);
            return Ok(());
        }
        if f.top {
            return bad("line 0 of the screen");
        }
        let (line, mut col) = (f.line.max(1), f.col.max(1));
        if f.col == 0 && f.zero {
            if !typing && self.wrapped {
                return bad("a DISPLAY without a column after one on two lines");
            }
            let Some(typed) = self.typed.or((!typing).then_some(0)) else {
                return bad("an ACCEPT without a column after the ACCEPT of a screen");
            };
            col = if typing { typed } else { self.after.1 } + 1;
        }
        if line > g.lines || col > g.cols {
            return bad("position outside the screen");
        }
        g.go(line - 1, col - 1);
        Ok(())
    }

    fn show(&mut self, g: &mut Glass, f: &Shown) -> Flow {
        self.go(g, f, false)?;
        clear(g, f);
        if f.has("NOTHING") {
            if f.erase == "BLANK-SCREEN" {
                g.go(0, 0);
                self.after = (0, 0);
            }
            return Ok(());
        }
        let Some(text) = &f.text else { return Ok(()) };
        let line = g.y;
        let hidden = vec![b'*'; text.len()];
        write(g, if f.has("SECURE") { &hidden } else { text }, f)?;
        self.wrapped = g.y != line;
        self.after = (g.y, g.x);
        Ok(())
    }

    // -- typing

    /// Until a key that ends an ACCEPT.
    fn pause(&mut self, g: &mut Glass, c: &mut Console) -> Flow {
        loop {
            if let Some(n) = pause_status(g.key(c)?) {
                self.key = n;
                return Ok(());
            }
        }
    }

    /// A key that changes the field, or moves inside it. True after the last character of the field.
    fn edit(&mut self, e: &mut Entry, k: Key) -> Res<bool> {
        match k {
            Key::Char(8 | 127) if !e.stays() => {
                e.at -= 1;
                e.delete(e.at)?;
            }
            Key::Char(8 | 127) => (),
            Key::Char(c @ b' '..=b'~') => return e.typed(c, self.inserting),
            Key::Char(_) | Key::Escape => return bad("a key whose effect is not known"),
            Key::Left => e.at = e.at.saturating_sub(1),
            Key::Right => e.at = (e.at + 1).min(e.text.len() - 1),
            Key::Insert => self.inserting = !self.inserting,
            Key::Delete if matches!(e.form, Form::Edited(..)) => return bad("the key Delete in an edited field"),
            Key::Delete => e.delete(e.at)?,
            _ => (),
        }
        Ok(false)
    }

    /// ACCEPT of one field.
    fn accept(&mut self, g: &mut Glass, c: &mut Console, f: &Shown, areas: &[Area], out: &mut [Option<Vec<u8>>]) -> Flow {
        let Some((a, area)) = f.area.and_then(|a| Some((a, areas.get(a)?))) else { return bad("answer to a command") };
        let (size, number, auto) = (area.size, matches!(area.kind, Kind::Num(_)), f.has("AUTO"));
        self.go(g, f, true)?;
        let place = (g.y, g.x);
        if place.1 + size > g.cols {
            return bad("a field typed on two lines");
        }
        let blank = if number && !f.has("EDITED") { b'0' } else { f.prompt.unwrap_or(b' ') };
        let mut e = Entry::new(f, f.update.clone().unwrap_or_else(|| vec![0; size]), number, blank);
        let k = loop {
            draw(g, &e, place)?;
            let k = g.key(c)?;
            let end = match k {
                Key::Char(b'\t') => Some(2007),
                Key::Enter => Some(0),
                Key::Left if auto && e.at == 0 => Some(2009),
                Key::Right if auto && e.at == size - 1 => Some(2010),
                _ => status(k),
            };
            if let Some(n) = end {
                self.key = n;
                break k;
            }
            match k {
                Key::Home => e.home(),
                Key::End => e.end()?,
                _ if self.edit(&mut e, k)? && auto => {
                    self.key = 0;
                    break k;
                }
                _ => (),
            }
        };
        if matches!(k, Key::Char(b' '..=b'~')) {
            // GnuCOBOL writes the last character alone
            g.go(place.0, place.1 + size - 1);
            let last = if f.has("NOECHO") {
                b' '
            } else if f.has("SECURE") {
                b'*'
            } else {
                e.text[size - 1]
            };
            write(g, &[last], f)?;
        } else {
            draw(g, &e, place)?;
        }
        self.typed = Some(place.1 + size);
        out[a] = Some(e.value());
        Ok(())
    }

    /// ACCEPT of a screen: the fields are typed from top to bottom.
    fn fill(&mut self, g: &mut Glass, c: &mut Console, fields: &[Shown], areas: &[Area], out: &mut [Option<Vec<u8>>]) -> Flow {
        let after = self.after;
        fields.iter().try_for_each(|f| self.show(g, f))?;
        self.after = after;
        let mut entries = vec![];
        for (i, f) in fields.iter().enumerate() {
            let Some(area) = f.area.and_then(|a| areas.get(a)) else { continue };
            let (text, number) = (f.text.as_deref().unwrap_or_default(), matches!(area.kind, Kind::Num(_)));
            if number && !digits(text) {
                return bad("a screen field that is not a number");
            }
            if f.col + text.len() > g.cols + 1 {
                return bad("a field typed on two lines");
            }
            if fields[i + 1..].iter().any(|b| f.over(b)) {
                return bad("fields of a screen one over the other"); // one before is only hidden
            }
            entries.push(Entry::of_form(f, &area.kind));
        }
        entries.sort_by_key(|e| (e.field.line, e.field.col));
        self.key = if entries.is_empty() { 0 } else { self.fill_entries(g, c, &mut entries)? };
        self.typed = None;
        for e in entries {
            if let Some(a) = e.field.area {
                out[a] = Some(e.text);
            }
        }
        Ok(())
    }

    /// Where a field starts: at its end for a number, when characters are inserted.
    fn enter(&self, e: &mut Entry, last: bool, start: bool) {
        e.at = if last || self.inserting && e.number && !start { e.text.len() - 1 } else { 0 };
    }

    fn fill_entries(&mut self, g: &mut Glass, c: &mut Console, entries: &mut [Entry]) -> Res<u32> {
        fn drawn(g: &mut Glass, e: &Entry) -> Flow {
            draw(g, e, (e.field.line - 1, e.field.col - 1))
        }
        let count = entries.len();
        entries.iter().try_for_each(|e| drawn(g, e))?;
        self.enter(&mut entries[0], false, false);
        let mut i = 0;
        loop {
            drawn(g, &entries[i])?;
            let k = g.key(c)?;
            let e = &mut entries[i];
            let mut step = 0;
            match k {
                Key::Enter => {
                    if matches!(e.form, Form::Plain) {
                        e.leave()?;
                        drawn(g, e)?;
                    }
                    let mut all = true;
                    for e in entries.iter_mut() {
                        e.leave()?;
                        drawn(g, e)?;
                        all = e.complete();
                        if !all {
                            break;
                        }
                    }
                    if all {
                        return Ok(0);
                    }
                }
                Key::F(n) => {
                    e.unsigned()?;
                    return Ok(1000 + n);
                }
                Key::BackTab => step = count - 1,
                Key::Left if e.at == 0 => step = count - 1,
                Key::Char(b'\t') => step = 1,
                Key::Up | Key::Down | Key::Home | Key::End => {
                    e.unsigned()?;
                    e.leave()?;
                    drawn(g, e)?;
                    i = jump(entries, i, k);
                    self.enter(&mut entries[i], false, matches!(k, Key::Home | Key::End));
                }
                Key::Right if e.at + 1 == e.text.len() => step = 1,
                _ if self.edit(e, k)? && e.field.has("AUTO") => {
                    drawn(g, e)?;
                    e.unsigned()?;
                    if i + 1 == count {
                        return Ok(0);
                    }
                    step = 1;
                }
                _ => (),
            }
            if step > 0 {
                entries[i].leave()?;
                drawn(g, &entries[i])?;
                i = (i + step) % count;
                self.enter(&mut entries[i], k == Key::Left, false);
            }
        }
    }
}

/// Home and End: the first field and the last. The arrows: the first field of the next line that has one, or of the line before.
fn jump(entries: &[Entry], i: usize, k: Key) -> usize {
    let mut lines: Vec<usize> = entries.iter().map(|e| e.field.line).collect(); // they are sorted
    lines.dedup();
    let here = lines.iter().position(|l| *l == entries[i].field.line).unwrap_or(0);
    let line = match k {
        Key::Home => return 0,
        Key::End => return entries.len() - 1,
        Key::Down => lines[(here + 1) % lines.len()],
        _ => lines[(here + lines.len() - 1) % lines.len()],
    };
    entries.iter().position(|e| e.field.line == line).unwrap_or(i)
}

/// GnuCOBOL shows something else for a number whose characters are not digits.
fn holds_digits(p: &Passed) -> bool {
    match p.area.map(|a| a.kind) {
        Some(Kind::Num(k)) if k.usage == Usage::Disp && k.signed => p.data.len() == 1 || digits(&p.data[..p.data.len() - 1]),
        Some(Kind::Num(k)) if k.usage == Usage::Disp => digits(&p.data),
        _ => true,
    }
}

fn colour(g: &Glass, f: &Shown) -> String {
    let (fg, bg) = f.colours.unwrap_or((7, 0));
    let n = |c: usize| COLOURS.get(c).copied().unwrap_or(7);
    if g.colours {
        format!(";3{};4{}", n(fg), n(bg))
    } else {
        String::new()
    }
}

fn look(g: &Glass, f: &Shown) -> Look {
    Look(LOOKS.iter().filter(|(name, _)| f.has(name)).fold(colour(g, f), |s, (_, n)| s + n))
}

/// ERASE and BLANK, before the field is shown.
fn clear(g: &mut Glass, f: &Shown) {
    let (look, y, x) = (Look(colour(g, f)), g.y, g.x);
    match &*f.erase {
        "" => (),
        "BLANK-SCREEN" => (0..g.lines).for_each(|i| g.clear(i, 0, &look)),
        "ERASE-SCREEN" => (y..g.lines).for_each(|i| g.clear(i, if i == y { x } else { 0 }, &look)),
        "BLANK-LINE" => g.clear(y, 0, &look),
        _ => g.clear(y, x, &look),
    }
}

fn write(g: &mut Glass, text: &[u8], f: &Shown) -> Flow {
    if !text.iter().all(|c| (b' '..=b'~').contains(c)) {
        return bad("a character that the screen shows in its own way");
    }
    if text.len() + g.x > (g.lines - g.y) * g.cols {
        return bad("text past the end of the screen");
    }
    let look = look(g, f);
    g.put(text, &look);
    Ok(())
}

fn draw(g: &mut Glass, e: &Entry, (line, col): (usize, usize)) -> Flow {
    g.go(line, col);
    write(g, &e.shown(), &e.field)?;
    g.go(line, col + e.at);
    Ok(())
}
