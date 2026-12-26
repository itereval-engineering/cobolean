//! The terminal itself: a grid of characters, sent with the ANSI sequences, and the keys that are read. `stty` sets it.
use crate::console::Console;
use crate::value::*;
use std::io::{BufRead, Write};
use std::process::{Command, Stdio};

/// A key, once its sequence is read.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum Key {
    /// A character. 8 and 127 are both the key Backspace.
    Char(u8),
    Enter,
    Left,
    Right,
    Up,
    Down,
    Home,
    End,
    Insert,
    Delete,
    BackTab,
    Page,
    F(u32),
    /// Escape, or a sequence that we do not know.
    Escape,
}

/// How a place of the screen looks: the numbers of a sequence `ESC [ ... m`.
#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub(crate) struct Look(pub String);

type Cell = (u8, Look);

pub(crate) struct Glass {
    pub lines: usize,
    pub cols: usize,
    pub colours: bool,
    /// The cursor: line and column, from 0.
    pub y: usize,
    pub x: usize,
    /// The terminal has a second screen for such programs.
    another: bool,
    /// The settings of the terminal; `None` if it is not one.
    settings: Option<String>,
    /// What the program shows, and what the terminal has.
    cells: Vec<Vec<Cell>>,
    sent: Vec<Vec<Cell>>,
}

/// Runs stty on the terminal of the program. `None` if there is none.
fn stty(options: &[&str]) -> Res<Option<String>> {
    let Ok(out) = Command::new("stty").args(options).stdin(Stdio::inherit()).stderr(Stdio::null()).output() else {
        return bad("no terminal for a full screen: the command stty is missing");
    };
    Ok(out.status.success().then(|| String::from_utf8_lossy(&out.stdout).trim().to_string()))
}

/// The key of a sequence, without its `ESC [` or `ESC O`.
fn named(end: &[u8]) -> Key {
    match end {
        b"A" => Key::Up,
        b"B" => Key::Down,
        b"C" => Key::Right,
        b"D" => Key::Left,
        b"H" | b"1~" | b"7~" => Key::Home,
        b"F" | b"4~" | b"8~" => Key::End,
        b"2~" => Key::Insert,
        b"3~" => Key::Delete,
        b"5~" | b"6~" => Key::Page,
        b"Z" => Key::BackTab,
        b"M" => Key::Enter,
        [c @ b'P'..=b'S'] => Key::F(u32::from(c - b'O')),
        [a, b, b'~'] => {
            let codes = [b"11", b"12", b"13", b"14", b"15", b"17", b"18", b"19", b"20", b"21", b"23", b"24"];
            codes.iter().position(|c| *c == &[*a, *b]).map_or(Key::Escape, |i| Key::F(i as u32 + 1))
        }
        _ => Key::Escape,
    }
}

impl Glass {
    pub fn open(console: &mut Console) -> Res<Glass> {
        let term = std::env::var("TERM").unwrap_or_default();
        if ["", "unknown", "dumb"].contains(&&*term) {
            let term = if term.is_empty() { "unknown" } else { &term };
            return Err(Stop::Fatal(format!("Error opening terminal: {term}.")));
        }
        let old = term.starts_with("vt1") || term.starts_with("vt2");
        let size = stty(&["size"])?.unwrap_or_default();
        let mut size = size.split(' ').map(|n| n.parse().unwrap_or(0));
        let (lines, cols) = match (size.next(), size.next()) {
            (Some(l @ 1..), Some(c @ 1..)) => (l, c),
            _ => (24, 80),
        };
        let mut g = Glass {
            lines,
            cols,
            colours: !old && !term.ends_with("-m") && !term.ends_with("mono"),
            y: 0,
            x: 0,
            another: !old && !term.starts_with("linux"),
            settings: stty(&["-g"])?,
            cells: vec![vec![(b' ', Look::default()); cols]; lines],
            sent: vec![],
        };
        g.start(console)?;
        Ok(g)
    }

    /// Takes the terminal: at the start, and after a shell command. A key is waited for by tenths of a second, to tell Escape alone.
    /// Control-C reaches the program as a key, so that the terminal is given back.
    pub fn start(&mut self, console: &mut Console) -> Flow {
        if self.settings.is_some() {
            stty(&["-icanon", "-echo", "-icrnl", "intr", "undef", "min", "0", "time", "1"])?;
        }
        self.sent = vec![vec![(b' ', Look::default()); self.cols]; self.lines];
        send(console, &format!("{}\x1b[?1h\x1b=\x1b[0m\x1b[H\x1b[2J", if self.another { "\x1b[?1049h" } else { "" }))
    }

    /// Gives it back.
    pub fn restore(&self, console: &mut Console) -> Flow {
        let r = send(console, &format!("\x1b[0m\x1b[{};1H\x1b[?1l\x1b>{}", self.lines, if self.another { "\x1b[?1049l" } else { "" }));
        if let Some(s) = &self.settings {
            stty(&[s])?;
        }
        r
    }

    pub fn go(&mut self, line: usize, col: usize) {
        (self.y, self.x) = (line, col);
    }

    /// Writes from the cursor. After the last column it goes to the next line; it stays on the last place of the screen.
    pub fn put(&mut self, text: &[u8], look: &Look) {
        for c in text {
            self.cells[self.y][self.x] = (*c, look.clone());
            self.x += 1;
            if self.x == self.cols && self.y + 1 < self.lines {
                self.go(self.y + 1, 0);
            } else if self.x == self.cols {
                self.x -= 1;
            }
        }
    }

    /// Spaces from a column to the end of the line.
    pub fn clear(&mut self, line: usize, from: usize, look: &Look) {
        self.cells[line][from..].fill((b' ', look.clone()));
    }

    /// Sends what changed, and puts the cursor in its place.
    pub fn refresh(&mut self, console: &mut Console) -> Flow {
        let mut s = String::new();
        for (i, (cells, sent)) in self.cells.iter().zip(&mut self.sent).enumerate() {
            let mut look = None; // the cursor of the terminal is not here
            for (j, (cell, sent)) in cells.iter().zip(sent).enumerate() {
                if cell == sent {
                    look = None;
                    continue;
                }
                if look.is_none() {
                    s += &format!("\x1b[{};{}H", i + 1, j + 1);
                }
                if look != Some(&cell.1) {
                    s += &format!("\x1b[0{}m", cell.1 .0);
                    look = Some(&cell.1);
                }
                s.push(char::from(cell.0));
                *sent = cell.clone();
            }
        }
        send(console, &format!("{s}\x1b[0m\x1b[{};{}H", self.y + 1, self.x + 1))
    }

    /// The next byte; `None` if nothing comes for a tenth of a second.
    fn read(&self, console: &mut Console) -> Res<Option<u8>> {
        let c = match console.input.fill_buf() {
            Ok(b) => b.first().copied(),
            Err(e) if e.kind() == std::io::ErrorKind::Interrupted => return Ok(None),
            Err(_) => return bad("cannot read the keyboard"),
        };
        if c.is_none() && self.settings.is_none() {
            return bad("the keyboard is closed");
        }
        console.input.consume(c.is_some().into());
        Ok(c)
    }

    pub fn key(&mut self, console: &mut Console) -> Res<Key> {
        self.refresh(console)?;
        let c = loop {
            if let Some(c) = self.read(console)? {
                break c;
            }
        };
        match c {
            3 if self.settings.is_some() => {
                self.restore(console)?;
                std::process::exit(130) // as if the signal had stopped the program
            }
            b'\r' | b'\n' => return Ok(Key::Enter),
            27 => (),
            _ => return Ok(Key::Char(c)),
        }
        let mut start = None;
        for _ in 0..10 {
            start = self.read(console)?;
            if start.is_some() {
                break;
            }
        }
        if !matches!(start, Some(b'[' | b'O')) {
            return Ok(Key::Escape);
        }
        let mut end = vec![];
        while let Some(c) = self.read(console)? {
            end.push(c);
            if !(b'0'..=b';').contains(&c) {
                break;
            }
        }
        Ok(named(&end))
    }
}

fn send(console: &mut Console, s: &str) -> Flow {
    console.out.write_all(s.as_bytes()).and_then(|()| console.out.flush()).or_else(|_| bad("cannot write on the screen"))
}
