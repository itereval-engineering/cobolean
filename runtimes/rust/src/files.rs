//! Files: OPEN, CLOSE, READ, WRITE, REWRITE, DELETE, START.
use crate::data::{Access, File, Org};
use crate::dec::Dec;
use crate::ebcdic::{of_ebcdic, to_ebcdic};
use crate::indexed::Indexed;
use crate::numbers::file_path;
use crate::texts::without_end;
use crate::value::*;
use crate::ws::Ws;
use std::fs;
use std::io::{BufRead, BufReader, BufWriter, ErrorKind, Read, Seek, SeekFrom, Write};
use std::path::{Path, PathBuf};

type Bool = Result<bool, Stop>;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum Mode {
    Closed,
    Input,
    Output,
    Extend,
    Io,
    /// After CLOSE ... LOCK
    Locked,
}

enum Handle {
    None,
    Screen,
    Keyboard,
    Reader(BufReader<fs::File>),
    Writer(BufWriter<fs::File>),
    /// OPEN I-O: a reader, and the position of the next record.
    Update(BufReader<fs::File>, u64),
    Indexed(Box<Indexed>),
}

/// The errors that a statement handles by itself: none, all, or a class (the first character of the status).
const NOTHING: u8 = b'0';
pub(crate) const EVERYTHING: u8 = b'*';

/// The state of a file. Fields are given by their position in the layout.
pub(crate) struct Disk {
    decl: File,
    pub record: usize,
    status: Option<usize>,
    depending: Option<usize>,
    assign_to: Option<usize>,
    /// (field, duplicates allowed); the first is RECORD KEY
    keys: Vec<(usize, bool)>,
    pub mode: Mode,
    /// Mode of the last OPEN, successful or not
    opened: Mode,
    path: PathBuf,
    /// Last status code
    pub code: [u8; 2],
    /// Optional file that does not exist
    absent: bool,
    eof: bool,
    bof: bool,
    /// START or READ KEY did not find its key.
    lost: bool,
    /// 2: just opened; 1: just positioned by START; 0: something was read
    first: u8,
    /// The last statement on the file was a successful READ.
    done: bool,
    length: usize,
    /// WRITE ADVANCING left an unfinished line.
    newline: bool,
    handle: Handle,
    pub sort: Option<crate::sorts::Sort>,
}

fn is_closed(m: Mode) -> bool {
    matches!(m, Mode::Closed | Mode::Locked)
}

fn io_error<T>(_: std::io::Error) -> Res<T> {
    bad("input/output error")
}

fn read_up_to(h: &mut impl Read, size: usize) -> Res<Vec<u8>> {
    let mut b = Vec::with_capacity(size);
    h.take(size as u64).read_to_end(&mut b).or_else(io_error)?;
    Ok(b)
}

impl Disk {
    pub fn new(ws: &Ws, decl: &File) -> Res<Disk> {
        let find = |n: Option<&str>| n.map(|n| ws.layout.find(n)).transpose();
        let mut keys = vec![];
        if let Some(k) = find(decl.key)? {
            keys.push((k, false));
        } else if decl.org == Org::Indexed {
            return bad("indexed file without key");
        }
        for (name, duplicates) in decl.alt.iter().flatten() {
            keys.push((ws.layout.find(name)?, *duplicates));
        }
        Ok(Disk {
            decl: *decl,
            record: ws.layout.find(decl.record)?,
            status: find(decl.status)?,
            depending: find(decl.depending)?,
            assign_to: find(decl.assign_to)?,
            keys,
            mode: Mode::Closed,
            opened: Mode::Closed,
            path: PathBuf::new(),
            code: *b"00",
            absent: false,
            eof: false,
            bof: false,
            lost: false,
            first: 2,
            done: false,
            length: 0,
            newline: false,
            handle: Handle::None,
            sort: None,
        })
    }

    /// WRITE ADVANCING left a line open in this file.
    pub fn unfinished(&self) -> bool {
        self.newline && self.mode != Mode::Closed
    }

    pub fn path(&self) -> &Path {
        &self.path
    }

    pub fn status(&self) -> Option<Field> {
        self.status.map(Field)
    }

    pub fn is(&self, org: Org) -> bool {
        self.decl.org == org
    }

    fn special(&self) -> bool {
        self.decl.assign.starts_with('<')
    }

    fn readable(&self) -> bool {
        matches!(self.mode, Mode::Input | Mode::Io)
    }

    fn writable(&self) -> bool {
        let other = if self.decl.access == Access::Sequential { Mode::Extend } else { Mode::Io };
        self.mode == Mode::Output || self.mode == other
    }

    fn index(&mut self) -> Res<&mut Indexed> {
        match &mut self.handle {
            Handle::Indexed(x) => Ok(x),
            _ => bad("statement for an indexed file"),
        }
    }
}

impl Ws {
    pub(crate) fn has_open_file(&self) -> bool {
        self.disks.iter().any(|d| !is_closed(d.mode))
    }

    pub(crate) fn has_open_file_at(&self, path: &Path) -> bool {
        self.disks.iter().any(|d| !is_closed(d.mode) && d.path == path)
    }

    pub(crate) fn disk(&self, f: FileId) -> Res<&Disk> {
        self.disks.get(f.0).map_or_else(|| bad("unknown file"), Ok)
    }

    pub(crate) fn disk_mut(&mut self, f: FileId) -> Res<&mut Disk> {
        self.disks.get_mut(f.0).map_or_else(|| bad("unknown file"), Ok)
    }

    /// Gives the file its status. The result says whether the statement succeeded.
    fn end(&mut self, f: FileId, code: &[u8; 2], handled: u8) -> Bool {
        let ibm = self.ibm;
        let d = self.disk_mut(f)?;
        d.code = *code;
        if let Some(s) = d.status {
            self.set_raw(Field(s), code)?;
        } else if code[0] != b'0' && code[0] != handled && handled != EVERYTHING && !d.decl.declared {
            if ibm && d.decl.org == Org::Indexed && (is_closed(d.mode) || code == b"41") {
                return bad("error on a closed VSAM file"); // IBM does not always stop there
            }
            return Err(fatal_status(code));
        }
        Ok(code[0] == b'0')
    }

    // -- what the last statement on a file gave
    pub fn at_end(&self, f: FileId) -> Bool {
        Ok(self.disk(f)?.code[0] == b'1')
    }
    pub fn invalid_key(&self, f: FileId) -> Bool {
        Ok(self.disk(f)?.code[0] == b'2')
    }
    pub fn failed(&self, f: FileId) -> Bool {
        Ok(self.disk(f)?.code[0] != b'0')
    }
    /// Mode of the last OPEN: `b"input"`, `b"output"`, `b"extend"` or `b"io"`.
    pub fn opened_as<'a>(&self, f: FileId, mode: impl Into<Val<'a>>) -> Bool {
        let name: &[u8] = match self.disk(f)?.opened {
            Mode::Input => b"input",
            Mode::Output => b"output",
            Mode::Extend => b"extend",
            Mode::Io => b"io",
            Mode::Closed | Mode::Locked => b"",
        };
        Ok(*mode.into().text()? == *name)
    }

    /// An error on the last file of OPEN or CLOSE a b c, with USE procedures: GnuCOBOL runs one procedure per file.
    pub fn several_files(&mut self) -> Bool {
        bad("error on a statement about several files")
    }

    /// No USE procedure for this error: it stops the program, unless the file has a FILE STATUS.
    pub fn file_error(&mut self, f: FileId) -> Bool {
        let d = self.disk(f)?;
        if d.status.is_none() && d.code[0] != b'0' {
            return Err(fatal_status(&d.code));
        }
        Ok(true)
    }

    // -- OPEN
    /// `check`: 0 if the errors are not checked here.
    pub fn open_input(&mut self, f: FileId, check: impl Into<Dec>) -> Bool {
        self.open(f, Mode::Input, handled_if(check.into().is_zero(), EVERYTHING))?;
        Ok(true)
    }
    pub fn open_output(&mut self, f: FileId, check: impl Into<Dec>) -> Bool {
        self.open(f, Mode::Output, handled_if(check.into().is_zero(), EVERYTHING))?;
        Ok(true)
    }
    pub fn open_extend(&mut self, f: FileId, check: impl Into<Dec>) -> Bool {
        self.open(f, Mode::Extend, handled_if(check.into().is_zero(), EVERYTHING))?;
        Ok(true)
    }
    pub fn open_io(&mut self, f: FileId, check: impl Into<Dec>) -> Bool {
        self.open(f, Mode::Io, handled_if(check.into().is_zero(), EVERYTHING))?;
        Ok(true)
    }

    pub(crate) fn open(&mut self, f: FileId, mode: Mode, handled: u8) -> Bool {
        let ibm = self.ibm;
        let d = self.disk_mut(f)?;
        match d.mode {
            Mode::Closed => (),
            Mode::Locked => return self.end(f, b"38", handled),
            _ => return self.end(f, b"41", handled),
        }
        (d.eof, d.bof, d.done, d.absent, d.newline, d.lost) = (false, false, false, false, false, false);
        (d.first, d.opened, d.length, d.handle) = (2, mode, 0, Handle::None);
        let decl = d.decl;
        if d.special() {
            d.handle = match (decl.assign, mode) {
                ("<stdin>", Mode::Input) => Handle::Keyboard,
                ("<stdout>", Mode::Output) => Handle::Screen,
                _ => return self.end(f, b"30", handled),
            };
            if decl.org != Org::Line {
                return bad("screen or keyboard as a file that is not LINE SEQUENTIAL");
            }
            d.mode = mode;
            return self.end(f, b"00", handled);
        }
        let name = match d.assign_to {
            Some(a) => {
                let mut t = self.text(Field(a))?;
                t.truncate(t.iter().rposition(|c| !b" \0".contains(c)).map_or(0, |i| i + 1));
                t
            }
            None => decl.assign.chars().map(|c| c as u8).collect(), // Latin-1, as in the model
        };
        if name.is_empty() {
            return self.end(f, b"31", handled);
        }
        let path = file_path(&name)?;
        if path.is_dir() {
            return bad("open a directory");
        }
        if mode != Mode::Output && path.ancestors().skip(1).any(|p| p.exists() && !p.is_dir()) {
            return bad("path through a file");
        }
        let exists = path.exists();
        if exists && !path.is_file() {
            return bad("open a special file");
        }
        if exists {
            self.check_alone(&path, mode)?;
        }
        let mut code = b"00";
        if !exists && mode != Mode::Output {
            if !decl.optional {
                return self.end(f, b"35", handled);
            }
            code = b"05";
            if mode == Mode::Input {
                let d = self.disk_mut(f)?;
                (d.mode, d.absent, d.path) = (mode, true, path);
                return self.end(f, code, handled);
            }
        } else if !exists && decl.optional && decl.org == Org::Line && !ibm {
            code = b"05";
        }
        if mode == Mode::Io && decl.org == Org::Line {
            return self.end(f, b"37", handled);
        }
        let folder = path.parent().filter(|p| !p.as_os_str().is_empty());
        if folder.is_some_and(|p| !p.is_dir()) {
            if mode == Mode::Io && (decl.org != Org::Indexed || ibm) {
                return bad("OPEN I-O of an optional file in a missing directory");
            }
            return self.end(f, b"30", handled);
        }
        let handle = match self.handle(f, &path, mode) {
            Ok(h) => h?,
            Err(e) if e.kind() == ErrorKind::PermissionDenied => {
                let code = if decl.org == Org::Indexed { b"30" } else { b"37" };
                return self.end(f, code, handled);
            }
            Err(_) => return bad("cannot open"),
        };
        let d = self.disk_mut(f)?;
        (d.handle, d.mode, d.path) = (handle, mode, path);
        self.end(f, code, handled)
    }

    /// Two files of the program on the same data at once: what one sees of the other is not modelled.
    fn check_alone(&self, path: &Path, mode: Mode) -> Flow {
        let real = |p: &Path| fs::canonicalize(p).ok();
        let me = real(path);
        let shared = |d: &Disk| !is_closed(d.mode) && !d.special() && !d.absent && (d.mode, mode) != (Mode::Input, Mode::Input);
        if self.disks.iter().any(|d| shared(d) && real(&d.path) == me) {
            return bad("file already open under another name");
        }
        Ok(())
    }

    fn handle(&self, f: FileId, path: &Path, mode: Mode) -> std::io::Result<Res<Handle>> {
        if self.disks[f.0].decl.org == Org::Indexed && mode == Mode::Output && path.exists() {
            // It stops rather than destroy a file of another kind.
            if let Err(e) = self.indexed(&self.disks[f.0], &fs::read(path)?, true) {
                return Ok(Err(e));
            }
        }
        let mut o = fs::OpenOptions::new();
        match mode {
            Mode::Input => o.read(true),
            Mode::Output => o.write(true).create(true).truncate(true),
            Mode::Extend => o.append(true).create(true),
            _ => o.read(true).write(true).create(true).truncate(false),
        };
        let file = o.open(path)?;
        let d = &self.disks[f.0];
        if d.decl.org == Org::Indexed {
            drop(file);
            let data = if mode == Mode::Output { vec![] } else { fs::read(path)? };
            return Ok(self.indexed(d, &data, mode == Mode::Input));
        }
        Ok(Ok(match mode {
            Mode::Input => Handle::Reader(BufReader::with_capacity(1 << 16, file)),
            Mode::Io => Handle::Update(BufReader::with_capacity(1 << 16, file), 0),
            _ => Handle::Writer(BufWriter::with_capacity(1 << 16, file)),
        }))
    }

    fn indexed(&self, d: &Disk, data: &[u8], reading: bool) -> Res<Handle> {
        let area = self.info(d.record)?;
        let mut keys = vec![];
        for (k, duplicates) in &d.keys {
            let i = self.info(*k)?;
            match i.off.checked_sub(area.off) {
                Some(at) if at + i.size <= area.size => keys.push((at, i.size, *duplicates)),
                _ => return bad("key outside its record"),
            }
        }
        Ok(Handle::Indexed(Box::new(Indexed::new(keys, self.ibm, area.size, data, reading)?)))
    }

    // -- CLOSE
    pub fn close(&mut self, f: FileId) -> Bool {
        self.close_checked(f, 1)
    }
    /// `check`: 0 if the errors are not checked here.
    pub fn close_checked(&mut self, f: FileId, check: impl Into<Dec>) -> Bool {
        self.closing(f, check, b"00", false, false)
    }
    /// CLOSE ... LOCK: the program cannot open the file again.
    pub fn close_lock(&mut self, f: FileId) -> Bool {
        self.close_lock_checked(f, 1)
    }
    pub fn close_lock_checked(&mut self, f: FileId, check: impl Into<Dec>) -> Bool {
        self.closing(f, check, b"00", true, false)
    }
    pub fn close_no_rewind(&mut self, f: FileId) -> Bool {
        self.close_no_rewind_checked(f, 1)
    }
    pub fn close_no_rewind_checked(&mut self, f: FileId, check: impl Into<Dec>) -> Bool {
        let indexed = self.disk(f)?.decl.org == Org::Indexed;
        if indexed && self.ibm {
            return bad("CLOSE WITH NO REWIND of an indexed file");
        }
        self.closing(f, check, if indexed { b"00" } else { b"07" }, false, false)
    }
    /// CLOSE ... UNIT: nothing to change on a disk, the file stays open.
    pub fn close_unit(&mut self, f: FileId) -> Bool {
        self.close_unit_checked(f, 1)
    }
    pub fn close_unit_checked(&mut self, f: FileId, check: impl Into<Dec>) -> Bool {
        self.closing(f, check, b"07", false, true)
    }

    fn closing(&mut self, f: FileId, check: impl Into<Dec>, code: &[u8; 2], lock: bool, stays: bool) -> Bool {
        let d = self.disk_mut(f)?;
        d.done = false;
        match d.mode {
            Mode::Locked => return bad("CLOSE of a locked file"),
            Mode::Closed => {
                self.end(f, b"42", handled_if(check.into().is_zero(), EVERYTHING))?;
                return Ok(true);
            }
            _ => (),
        }
        let plain = d.special() || d.absent;
        if !stays || plain {
            let lock = lock && !d.special();
            self.finish(f)?;
            if lock {
                self.disk_mut(f)?.mode = Mode::Locked;
            }
        }
        self.end(f, if plain { b"00" } else { code }, NOTHING)?;
        Ok(true)
    }

    /// Writes what remains and closes.
    fn finish(&mut self, f: FileId) -> Flow {
        let d = self.disk_mut(f)?;
        d.mode = Mode::Closed;
        match std::mem::replace(&mut d.handle, Handle::None) {
            Handle::Writer(mut w) => {
                if d.newline {
                    w.write_all(b"\n").or_else(io_error)?;
                }
                w.flush().or_else(io_error)
            }
            Handle::Indexed(x) if x.changed => fs::write(&d.path, x.encode()).or_else(io_error),
            _ => Ok(()), // the screen gets no end of line
        }
    }

    /// The end of the program: the files still open are closed.
    pub(crate) fn finish_all(&mut self) -> Flow {
        for i in 0..self.disks.len() {
            if !is_closed(self.disks[i].mode) {
                self.finish(FileId(i))?;
            }
        }
        Ok(())
    }

    // -- READ
    pub fn read(&mut self, f: FileId) -> Bool {
        self.next(f, false, NOTHING)
    }
    pub fn read_at_end(&mut self, f: FileId) -> Bool {
        self.next(f, false, b'1')
    }
    /// `handled`: 1 with AT END
    pub fn read_previous(&mut self, f: FileId, handled: impl Into<Dec>) -> Bool {
        self.next(f, true, handled_if(!handled.into().is_zero(), b'1'))
    }

    pub(crate) fn next(&mut self, f: FileId, back: bool, handled: u8) -> Bool {
        let d = self.disk_mut(f)?;
        d.done = false;
        if !d.readable() {
            return self.end(f, b"47", handled);
        }
        if d.absent {
            let first = std::mem::replace(&mut d.first, 0);
            return self.end(f, if first == 0 { b"46" } else { b"10" }, handled);
        }
        if if back { d.bof } else { d.eof } {
            return self.end(f, b"46", handled);
        }
        if d.lost {
            return bad("READ NEXT after a START or a READ that did not find its key");
        }
        let found = if d.decl.org == Org::Indexed {
            let (first, eof, bof) = (d.first, d.eof, d.bof);
            d.index()?.next(back, first, eof, bof)?.map(|b| (b.len(), b))
        } else {
            if back {
                return bad("READ PREVIOUS of a sequential file");
            }
            self.next_record(f)?
        };
        let Some((n, b)) = found else {
            let d = self.disk_mut(f)?;
            *if back { &mut d.bof } else { &mut d.eof } = true;
            return self.end(f, b"10", handled);
        };
        self.received(f, &b)?;
        let d = self.disk_mut(f)?;
        // the end of the file cuts the last record: the end of the record area keeps what it had
        let cut = b.len() < n;
        d.done = !cut;
        d.length = n;
        if let Some(x) = d.depending {
            self.set(Field(x), n as i64)?;
        }
        self.end(f, if cut { b"04" } else { b"00" }, handled)
    }

    /// A record was read: it goes to the record area.
    fn received(&mut self, f: FileId, b: &[u8]) -> Flow {
        let d = self.disk_mut(f)?;
        (d.first, d.done, d.eof, d.bof) = (0, true, false, false);
        let off = self.layout.infos[self.disks[f.0].record].off;
        self.bytes_mut(off, b.len())?.copy_from_slice(b);
        Ok(())
    }

    /// The next record of a sequential file, and its length.
    fn next_record(&mut self, f: FileId) -> Res<Option<(usize, Vec<u8>)>> {
        let (ibm, size) = (self.ibm, self.info(self.disk(f)?.record)?.size);
        let d = &mut self.disks[f.0];
        if d.decl.org == Org::Line {
            let line = match &mut d.handle {
                Handle::Keyboard => self.console.file_line()?,
                Handle::Reader(r) => {
                    let mut b = vec![];
                    r.read_until(b'\n', &mut b).or_else(io_error)?;
                    // carriage returns alone at the end of the file are no line
                    if b.iter().all(|c| *c == b'\r') {
                        None
                    } else {
                        b.pop_if(|c| *c == b'\n');
                        Some(b)
                    }
                }
                _ => return bad("READ"),
            };
            return Ok(line.map(|mut b| {
                b.retain(|c| *c != b'\r');
                b.truncate(size);
                let n = b.len();
                b.resize(size, b' ');
                (n, b)
            }));
        }
        let (r, pos): (&mut BufReader<fs::File>, &mut u64) = match &mut d.handle {
            Handle::Reader(r) => (r, &mut 0),
            Handle::Update(r, pos) => (r, pos),
            _ => return bad("READ"),
        };
        let mut n = size;
        if d.decl.varying > 0 {
            let h = read_up_to(r, 4)?;
            if h.is_empty() {
                return Ok(None);
            }
            let Some(l) = h.get(..2).map(|h| usize::from(h[0]) * 256 + usize::from(h[1])) else { return bad("short record") };
            if h.len() < 4 {
                return bad("short record");
            }
            // the length counts its own 4 bytes on IBM
            let Some(l) = l.checked_sub(if ibm { 4 } else { 0 }) else { return bad("record descriptor") };
            if l > size {
                return bad("record longer than its description");
            }
            *pos += 4;
            n = l;
        }
        let mut b = read_up_to(r, n)?;
        if b.is_empty() && d.decl.varying == 0 {
            return Ok(None);
        }
        if b.len() < n && (ibm || d.decl.varying > 0) {
            return bad("short record");
        }
        *pos += b.len() as u64;
        if ibm {
            b.iter_mut().for_each(|c| *c = of_ebcdic(*c));
        }
        Ok(Some((n, b)))
    }

    /// The characters of the record area.
    fn record_area(&self, f: FileId) -> Res<Vec<u8>> {
        self.text(Field(self.disk(f)?.record))
    }

    /// READ ... KEY IS the k-th key (0: RECORD KEY) of an indexed file.
    pub fn read_key(&mut self, f: FileId, k: impl Into<Dec>, handled: impl Into<Dec>) -> Bool {
        let handled = handled_if(!handled.into().is_zero(), b'2');
        let k = integer(k)? as usize;
        let d = self.disk_mut(f)?;
        d.done = false;
        if !d.readable() {
            return self.end(f, b"47", handled);
        }
        if d.absent {
            let first = std::mem::replace(&mut d.first, 0);
            return self.end(f, if first == 0 { b"23" } else { b"10" }, handled);
        }
        let area = self.record_area(f)?;
        let d = self.disk_mut(f)?;
        if k == d.index()?.key_count() {
            return self.end(f, b"23", handled); // KEY IS a field that is not a key
        }
        let found = d.index()?.find(b"eq", k, usize::MAX, &area)?;
        d.lost = found.is_none();
        match found {
            None => self.end(f, b"23", handled),
            Some(b) => {
                self.received(f, &b)?;
                self.end(f, b"00", handled)
            }
        }
    }

    /// START: `op` is `b"eq"`, `b"lt"`, `b"le"`, `b"gt"` or `b"ge"`; `size`: the bytes of the key that count.
    pub fn start<'a>(
        &mut self,
        f: FileId,
        op: impl Into<Val<'a>>,
        k: impl Into<Dec>,
        size: impl Into<Dec>,
        handled: impl Into<Dec>,
    ) -> Bool {
        let handled = handled_if(!handled.into().is_zero(), b'2');
        let (op, k, size) = (op.into().text()?, integer(k)? as usize, integer(size)?.max(0) as usize);
        let d = self.disk_mut(f)?;
        (d.done, d.first) = (false, 0);
        if !d.readable() || d.decl.access == Access::Random {
            return self.end(f, b"47", handled);
        }
        if d.absent {
            return self.end(f, b"23", handled);
        }
        let area = self.record_area(f)?;
        let ibm = self.ibm;
        let d = self.disk_mut(f)?;
        let found = d.index()?.find(&op, k, size, &area)?.is_some();
        (d.lost, d.bof, d.first) = (!found, false, 1);
        d.eof = !found && (d.eof || ibm);
        self.end(f, if found { b"00" } else { b"23" }, handled)
    }

    // -- WRITE
    pub fn write<'a>(&mut self, f: FileId, record: impl Into<Val<'a>>) -> Bool {
        let line = self.disk(f)?.decl.org == Org::Line;
        if line {
            self.unfinished(f, false)?;
        }
        self.put_record(f, &record.into().text()?, b"", if line { b"\n" } else { b"" }, NOTHING)
    }

    /// WRITE ... INVALID KEY
    pub fn write_or<'a>(&mut self, f: FileId, record: impl Into<Val<'a>>) -> Bool {
        self.put_record(f, &record.into().text()?, b"", b"", b'2')
    }

    /// WRITE ... AFTER ADVANCING n LINES, or `b"PAGE"`
    pub fn write_after<'a, 'b>(&mut self, f: FileId, record: impl Into<Val<'a>>, n: impl Into<Val<'b>>) -> Bool {
        let feed = feed(n.into())?;
        self.unfinished(f, true)?;
        self.put_record(f, &record.into().text()?, &feed, b"", NOTHING)
    }

    /// WRITE ... BEFORE ADVANCING n LINES, or `b"PAGE"`
    pub fn write_before<'a, 'b>(&mut self, f: FileId, record: impl Into<Val<'a>>, n: impl Into<Val<'b>>) -> Bool {
        let feed = feed(n.into())?;
        self.unfinished(f, false)?;
        self.put_record(f, &record.into().text()?, b"", &feed, NOTHING)
    }

    fn unfinished(&mut self, f: FileId, newline: bool) -> Flow {
        let d = self.disk_mut(f)?;
        if d.writable() {
            d.newline = newline;
        }
        Ok(())
    }

    /// The size that the DEPENDING ON field gives to the record.
    fn record_size(&self, d: &Disk) -> Res<Option<i128>> {
        d.depending.map(|x| integer(self.get(Field(x))?)).transpose()
    }

    pub(crate) fn put_record(&mut self, f: FileId, mut b: &[u8], before: &[u8], after: &[u8], handled: u8) -> Bool {
        let ibm = self.ibm;
        let d = self.disk_mut(f)?;
        d.done = false;
        if !d.writable() {
            return self.end(f, b"48", handled);
        }
        let d = &self.disks[f.0];
        let decl = d.decl;
        if let Some(n) = self.record_size(d)? {
            if n < 0 {
                return bad("negative record size");
            }
            if decl.org != Org::Line && n < decl.varying as i128 {
                return self.end(f, b"44", handled);
            }
            b = &b[..b.len().min(n as usize)];
        }
        if decl.org == Org::Indexed {
            let d = &mut self.disks[f.0];
            let (sequential, output) = (decl.access == Access::Sequential, d.mode == Mode::Output);
            let code = d.index()?.write(b, sequential, output)?;
            return self.end(f, code, handled);
        }
        let mut out = before.to_vec();
        if decl.org == Org::Line {
            out.extend_from_slice(without_end(b));
        } else {
            if decl.varying > 0 {
                let Ok(n) = u16::try_from(b.len() + if ibm { 4 } else { 0 }) else {
                    return bad("record of more than 65535 bytes");
                };
                out.extend_from_slice(&n.to_be_bytes());
                out.extend_from_slice(b"\0\0");
            }
            if ibm && before.is_empty() && after.is_empty() {
                out.extend(b.iter().map(|c| to_ebcdic(*c)));
            } else {
                out.extend_from_slice(b); // a printed line stays readable
            }
        }
        out.extend_from_slice(after);
        match &mut self.disks[f.0].handle {
            Handle::Screen => self.console.write(&out)?,
            Handle::Writer(w) => w.write_all(&out).or_else(io_error)?,
            _ => return bad("WRITE"),
        }
        self.end(f, b"00", handled)
    }

    // -- REWRITE, DELETE
    /// The checks of REWRITE and DELETE: the status of an error.
    fn updatable(&mut self, f: FileId) -> Res<Option<&'static [u8; 2]>> {
        let d = self.disk_mut(f)?;
        let done = std::mem::replace(&mut d.done, false);
        Ok(if d.mode != Mode::Io {
            Some(b"49")
        } else if d.decl.access == Access::Sequential && !done {
            Some(b"43")
        } else {
            None
        })
    }

    pub fn rewrite<'a>(&mut self, f: FileId, record: impl Into<Val<'a>>, handled: impl Into<Dec>) -> Bool {
        let handled = handled_if(!handled.into().is_zero(), b'2');
        let mut b = record.into().text()?.into_owned();
        if let Some(code) = self.updatable(f)? {
            return self.end(f, code, handled);
        }
        let ibm = self.ibm;
        let d = &self.disks[f.0];
        if d.decl.org != Org::Indexed {
            let n = self.record_size(d)?;
            if d.length != b.len() || n.is_some_and(|n| n != b.len() as i128) {
                return self.end(f, b"44", handled);
            }
        }
        let d = &mut self.disks[f.0];
        let sequential = d.decl.access == Access::Sequential;
        let code = match &mut d.handle {
            Handle::Indexed(x) => x.rewrite(&b, sequential)?,
            Handle::Update(r, pos) => {
                if ibm {
                    b.iter_mut().for_each(|c| *c = to_ebcdic(*c));
                }
                r.seek(SeekFrom::Start(*pos - b.len() as u64)).or_else(io_error)?;
                r.get_mut().write_all(&b).or_else(io_error)?;
                r.seek(SeekFrom::Start(*pos)).or_else(io_error)?;
                b"00"
            }
            _ => return bad("REWRITE"),
        };
        self.end(f, code, handled)
    }

    pub fn delete(&mut self, f: FileId, handled: impl Into<Dec>) -> Bool {
        let handled = handled_if(!handled.into().is_zero(), b'2');
        if let Some(code) = self.updatable(f)? {
            return self.end(f, code, handled);
        }
        let area = self.record_area(f)?;
        let d = self.disk_mut(f)?;
        let sequential = d.decl.access == Access::Sequential;
        let code = d.index()?.delete(&area, sequential);
        self.end(f, code, handled)
    }
}

fn handled_if(yes: bool, class: u8) -> u8 {
    if yes {
        class
    } else {
        NOTHING
    }
}

fn fatal_status(code: &[u8; 2]) -> Stop {
    Stop::Fatal(format!("file status {}", String::from_utf8_lossy(code)))
}

/// What ADVANCING prints.
fn feed(n: Val) -> Res<Vec<u8>> {
    match n {
        Val::Text(t) if *t == *b"PAGE" => Ok(b"\x0c".to_vec()),
        Val::Num(n) => match integer(n)? {
            0 => Ok(b"\r".to_vec()),
            n @ 1..=65_535 => Ok(vec![b'\n'; n as usize]),
            _ => bad("ADVANCING"),
        },
        _ => bad("ADVANCING"),
    }
}
