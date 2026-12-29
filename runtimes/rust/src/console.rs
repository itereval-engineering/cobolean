//! Screen, keyboard, clock and environment.
use crate::data::{Kind, Usage};
use crate::dec::Dec;
use crate::texts::{joined, without_end};
use crate::value::*;
use crate::ws::Ws;
use chrono::{Datelike, Local};
use std::io::{BufRead, IsTerminal, Write};

type Text = Result<Vec<u8>, Stop>;
type Bool = Result<bool, Stop>;

/// Standard input, output and error.
pub(crate) struct Console {
    pub input: Box<dyn BufRead>,
    pub out: Box<dyn Write>,
    pub err: Box<dyn Write>,
    /// The screen line in progress. As with GnuCOBOL, it only goes out at its end, or when a terminal waits for an answer:
    /// a shell command run in the meantime writes before it.
    line: Vec<u8>,
    /// The start of that line is no longer in `line`.
    cut: bool,
    /// The last line read had its end.
    ended: bool,
    /// A full screen is shown: a statement for lines would spoil it.
    pub covered: bool,
}

impl Console {
    pub fn new(input: Box<dyn BufRead>, out: Box<dyn Write>, err: Box<dyn Write>) -> Self {
        Console { input, out, err, line: vec![], cut: false, ended: false, covered: false }
    }

    /// The next line without its end; `None` at the end.
    pub fn line(&mut self) -> Res<Option<Vec<u8>>> {
        self.read_line(false)
    }

    /// The same for a file on the keyboard: carriage returns alone at the end of the input are no line.
    pub fn file_line(&mut self) -> Res<Option<Vec<u8>>> {
        self.read_line(true)
    }

    fn uncovered(&self) -> Flow {
        if self.covered {
            return bad("a statement for lines while a screen is shown");
        }
        Ok(())
    }

    fn read_line(&mut self, file: bool) -> Res<Option<Vec<u8>>> {
        self.uncovered()?;
        if std::io::stdout().is_terminal() {
            self.flush().or_else(|_| bad("cannot write on the screen"))?; // a person must see the question
        }
        let mut b = vec![];
        self.ended = false;
        match self.input.read_until(b'\n', &mut b) {
            Err(_) => return bad("cannot read the standard input"),
            Ok(0) => return Ok(None),
            Ok(_) => (),
        }
        if b.last() == Some(&b'\n') {
            b.pop();
            self.ended = true;
            if cfg!(windows) && b.last() == Some(&b'\r') {
                b.pop(); // the C library gives \n to a COBOL program
            }
        } else if file && b.iter().all(|c| *c == b'\r') {
            return Ok(None);
        }
        Ok(Some(b))
    }

    pub fn write(&mut self, b: &[u8]) -> Flow {
        self.uncovered()?;
        let end = b.iter().rposition(|&c| c == b'\n').map_or(0, |i| i + 1);
        let mut out = vec![];
        if end > 0 {
            out.append(&mut self.line);
            out.extend(&b[..end]);
            self.cut = false;
        }
        self.line.extend(&b[end..]);
        if self.line.len() > 1000 {
            out.append(&mut self.line); // the buffer of the C library would soon be full
            self.cut = true;
        }
        self.out.write_all(&out).or_else(|_| bad("cannot write on the screen"))
    }

    pub fn flush(&mut self) -> std::io::Result<()> {
        self.out.write_all(&std::mem::take(&mut self.line))?;
        self.out.flush()
    }
}

/// Characters from outside the program. Beyond ASCII, their encoding is not modelled.
fn outside(b: Vec<u8>) -> Text {
    if !b.is_ascii() {
        return bad("argument or environment variable that is not ASCII");
    }
    Ok(if b.is_empty() { b" ".to_vec() } else { b })
}

#[cfg(unix)]
fn shell(command: &[u8]) -> Res<i32> {
    use std::os::unix::{ffi::OsStrExt, process::ExitStatusExt};
    let status = std::process::Command::new("/bin/sh").arg("-c").arg(std::ffi::OsStr::from_bytes(command)).status();
    status.map(|s| s.into_raw()).or_else(|_| bad("shell command"))
}

#[cfg(not(unix))]
fn shell(_: &[u8]) -> Res<i32> {
    bad("shell command: only modelled on Unix")
}

/// Commands that touch no file, without a character that would let another command run.
fn touches_no_file(command: &[u8]) -> bool {
    let first = command.split(|&c| c == b' ').find(|w| !w.is_empty()).unwrap_or_default();
    ["clear", "cls", "color", "echo", "pause", "printf", "sleep", "stty", "tput"].iter().any(|n| n.as_bytes() == first)
        && !command.iter().any(|c| b"<>|&;`$()\n".contains(c))
}

impl Ws {
    pub fn display(&mut self, v: &[&dyn Arg]) -> Bool {
        let mut t = joined(v)?;
        t.push(b'\n');
        self.room()?;
        self.console.write(&t)?;
        Ok(true)
    }

    pub fn display_no_advancing(&mut self, v: &[&dyn Arg]) -> Bool {
        self.room()?;
        self.console.write(&joined(v)?)?;
        Ok(true)
    }

    /// DISPLAY ... UPON SYSERR
    pub fn display_error(&mut self, v: &[&dyn Arg]) -> Bool {
        let mut t = joined(v)?;
        t.push(b'\n');
        self.room()?;
        let c = &mut self.console;
        c.uncovered()?;
        c.out.flush().and_then(|()| c.err.write_all(&t)).or_else(|_| bad("cannot write on the screen"))?;
        Ok(true)
    }

    /// False if the input ends before the end of the line.
    pub fn accept(&mut self, l: Loc) -> Bool {
        let i = self.info(l.field)?;
        let most = if matches!(i.kind, Kind::Num(k) if k.usage.zoned()) { i.size } else { usize::MAX };
        let mut line = self.console.line()?.unwrap_or_else(|| b" ".to_vec());
        line.truncate(most);
        self.put_text(l, &line)?;
        Ok(self.console.ended)
    }

    /// IBM: the characters of an 80-byte record, not converted.
    pub fn accept_raw(&mut self, l: Loc) -> Bool {
        let size = self.info(l.field)?.size;
        if size > 80 {
            return bad("ACCEPT of more than 80 characters");
        }
        let line = self.console.line()?.unwrap_or_default();
        fit(&line.into(), self.bytes_mut(l.off, size)?, false)?;
        Ok(true)
    }

    /// ACCEPT OMITTED: waits for the end of a line.
    pub fn accept_omitted(&mut self) -> Bool {
        self.console.line()?;
        Ok(true)
    }

    /// The clock is read once: a run sees a single instant.
    fn now(&self) -> &chrono::DateTime<Local> {
        self.now.get_or_init(Local::now)
    }

    /// ACCEPT ... FROM DATE, TIME...
    pub fn clock<'a>(&self, what: impl Into<Val<'a>>) -> Text {
        let format = match &*what.into().text()? {
            b"DATE8" => "%Y%m%d",
            b"DATE6" => "%y%m%d",
            b"DAY7" => "%Y%j",
            b"DAY5" => "%y%j",
            b"TIME" => "%H%M%S00",
            b"DAY-OF-WEEK" => return Ok(self.now().weekday().number_from_monday().to_string().into_bytes()),
            _ => return bad("unknown clock"),
        };
        Ok(self.now().format(format).to_string().into_bytes())
    }

    /// FUNCTION CURRENT-DATE
    pub fn current_date(&self) -> Text {
        Ok(self.now().format("%Y%m%d%H%M%S00%z").to_string().into_bytes())
    }

    pub fn has_environment<'a>(&self, name: impl Into<Val<'a>>) -> Bool {
        let name = name.into().text()?;
        Ok(match std::str::from_utf8(without_end(&name)) {
            Ok(name) if name.is_empty() => false,
            Ok(name) if name.is_ascii() && !name.contains(['=', '\0']) => std::env::var_os(name).is_some(),
            _ => return bad("name of an environment variable"),
        })
    }

    /// SET ENVIRONMENT. The names that begin with COB set how GnuCOBOL runs, and TZ its clock.
    pub fn set_environment<'a, 'b>(&mut self, name: impl Into<Val<'a>>, value: impl Into<Val<'b>>) -> Bool {
        let (name, value) = (name.into().text()?, value.into().text()?);
        let (name, value) = (without_end(&name), without_end(&value));
        let shown = |b: &[u8]| b.iter().all(|c| (b' '..=b'~').contains(c));
        match (std::str::from_utf8(name), std::str::from_utf8(value)) {
            (Ok(n), Ok(v)) if !n.is_empty() && shown(name) && shown(value) && !n.contains('=') && !n.starts_with("COB") && n != "TZ" => std::env::set_var(n, v),
            _ => return bad("value of an environment variable"),
        }
        Ok(true)
    }

    pub fn environment<'a>(&self, name: impl Into<Val<'a>>) -> Text {
        let name = name.into().text()?;
        let Ok(name) = std::str::from_utf8(without_end(&name)) else { return bad("name of an environment variable") };
        if name.is_empty() {
            return Ok(b" ".to_vec());
        }
        if !name.is_ascii() || name.contains(['=', '\0']) {
            return bad("name of an environment variable");
        }
        outside(std::env::var_os(name).unwrap_or_default().into_encoded_bytes())
    }

    pub fn command_line(&self) -> Text {
        outside(self.args.join(&b' '))
    }

    pub fn argument_count(&self) -> Result<Dec, Stop> {
        Ok(Dec::from(self.args.len() as i64))
    }

    /// ACCEPT ... FROM ARGUMENT-VALUE: the next argument; without any, the field is unchanged.
    pub fn accept_argument(&mut self, l: Loc) -> Bool {
        self.arg += 1;
        if let Some(a) = self.args.get(self.arg - 1) {
            let a = outside(a.clone())?;
            self.put_text(l, &a)?;
        }
        Ok(self.arg <= self.args.len())
    }

    /// DISPLAY n UPON ARGUMENT-NUMBER: the argument that the next ACCEPT ... FROM ARGUMENT-VALUE gives.
    pub fn argument_position(&mut self, n: impl Into<Dec>) -> Bool {
        let n = integer(n)?;
        if n == 0 {
            return bad("argument number 0");
        }
        if n > 0 && n <= self.args.len() as i128 {
            self.arg = n as usize - 1;
        }
        Ok(true)
    }

    /// C$SLEEP, CBL_OC_NANOSLEEP
    pub fn sleep(&mut self, n: impl Into<Dec>, per_second: impl Into<Dec>) -> Bool {
        let n = crate::div(n, per_second)?.to_scale(9);
        let _ = self.console.out.flush();
        if n.sign() > 0 {
            match n.small().and_then(|n| u64::try_from(n).ok()) {
                Some(n) => std::thread::sleep(std::time::Duration::from_nanos(n)),
                None => return bad("sleep of several centuries"),
            }
        }
        Ok(true)
    }

    /// The end of a command, cut to the digits of the field as by MOVE.
    pub(crate) fn put_end(&mut self, l: Loc, n: i128) -> Flow {
        match self.info(l.field)?.kind {
            Kind::Num(k) if !matches!(k.usage, Usage::Comp5 | Usage::Index) => self.put_move(l.field, l.off, &Val::Num(Dec::new(n, 0))),
            _ => self.put_int(l, n),
        }
    }

    /// CALL "SYSTEM": runs a shell command, and stores in `l` how it ended, as `wait` says it (256 times the exit code).
    pub fn run_command<'a>(&mut self, l: Loc, command: impl Into<Val<'a>>) -> Bool {
        let command = command.into().text()?;
        let size = command.iter().rposition(|c| !b" \0".contains(c)).map_or(0, |i| i + 1);
        let c = &command[..size];
        if c.is_empty() {
            self.put_end(l, 1)?;
            return Ok(true);
        }
        if c.len() > 4096 || c.contains(&0) {
            return bad("shell command");
        }
        if !touches_no_file(c) && self.has_open_file() {
            return bad("shell command while a file is open");
        }
        if self.console.cut {
            return bad("shell command in the middle of a long screen line");
        }
        self.console.out.flush().or_else(|_| bad("cannot write on the screen"))?;
        let code = self.terminal.lend(&mut self.console, || shell(c))?;
        self.put_end(l, code.into())?;
        Ok(true)
    }
}
