//! The storage of a program, and the reads and writes of its fields.
use crate::console::Console;
use crate::data::{Data, Info, Kind, Layout, Lit, Num, Usage};
use crate::dec::Dec;
use crate::files::Disk;
use crate::numbers::{self, Rand};
use crate::raw::{raw, unsigned_packed, Raw};
use crate::value::*;
use crate::{edit, floats, num};
use std::cell::OnceCell;
use std::ops::Range;
use std::sync::atomic::Ordering::Relaxed;

/// A paragraph of the program.
pub type Paragraph = fn(&mut Ws) -> Flow;

/// The state of a running program: WORKING-STORAGE (one block of bytes), files, screen.
pub struct Ws {
    pub(crate) layout: Layout,
    pub(crate) mem: Vec<u8>,
    pub(crate) comma: bool,
    pub(crate) ibm: bool,
    pub(crate) disks: Vec<Disk>,
    pub(crate) console: Console,
    pub(crate) paras: Vec<Paragraph>,
    pub(crate) depth: usize,
    /// The stack goes down to this address, with a margin. 0: not known.
    pub(crate) floor: usize,
    pub(crate) now: OnceCell<chrono::DateTime<chrono::Local>>,
    pub(crate) args: Vec<Vec<u8>>,
    pub(crate) arg: usize,
    pub(crate) rand: Option<Rand>,
    pub(crate) outside: Option<Box<dyn crate::outside::Outside>>,
    pub(crate) terminal: crate::terminal::Terminal,
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Mode {
    Move,
    Rounded,
    Checked,
    CheckedRounded,
}

impl Ws {
    /// The storage with its initial values. `args`: the arguments of the command.
    pub(crate) fn new(data: &Data, paras: &[Paragraph], console: Console, args: Vec<Vec<u8>>) -> Res<Ws> {
        let layout = Layout::new(data)?;
        crate::texts::IBM.store(data.ibm, Relaxed);
        let mut ws = Ws {
            mem: vec![0; layout.size],
            comma: data.comma,
            ibm: data.ibm,
            disks: vec![],
            console,
            paras: paras.to_vec(),
            depth: 0,
            floor: 0,
            now: OnceCell::new(),
            args,
            arg: 0,
            rand: None,
            outside: None,
            terminal: crate::terminal::Terminal::new(),
            layout,
        };
        for f in data.files {
            let disk = Disk::new(&ws, f)?;
            ws.disks.push(disk);
        }
        for i in 0..ws.layout.tops.len() {
            let t = &ws.layout.tops[i];
            // file records are not initialised; at level 01, only the first occurrence is
            if !t.linkage && !t.redefines && !ws.disks.iter().any(|d| d.record == t.first) {
                let (first, off) = (t.first, ws.layout.infos[t.first].off);
                ws.initial(first, off)?;
            }
        }
        Ok(ws)
    }

    pub(crate) fn info(&self, field: usize) -> Res<&Info> {
        self.layout.infos.get(field).map_or_else(|| bad("unknown field"), Ok)
    }

    /// A paragraph that performs itself without end would break the stack: the program stops before.
    #[inline]
    pub(crate) fn room(&self) -> Flow {
        let here = 0u8;
        if (std::ptr::addr_of!(here) as usize) < self.floor {
            return bad("too many nested PERFORMs");
        }
        Ok(())
    }

    /// The address of the field, with its subscripts.
    fn addr(&self, f: Field, ix: &[Dec]) -> Res<(&Info, usize)> {
        self.room()?;
        let i = self.info(f.0)?;
        let mut at = [0i128; 8];
        if ix.len() > at.len() {
            return bad("number of subscripts");
        }
        for (a, x) in at.iter_mut().zip(ix) {
            *a = integer(x.clone())?;
        }
        let Some((base, _)) = self.layout.tops[i.top].at else {
            return bad("LINKAGE item without address");
        };
        if ix.len() != i.dims.len() {
            return bad("number of subscripts");
        }
        let mut off = base + i.off;
        for (a, (n, stride)) in at.iter().zip(&i.dims) {
            if *a < 1 || *a > *n as i128 {
                return bad("subscript out of range");
            }
            off += (*a as usize - 1) * stride;
        }
        Ok((i, off))
    }

    fn range(&self, off: usize, size: usize) -> Res<Range<usize>> {
        if off + size > self.mem.len() {
            return bad("field outside the storage");
        }
        Ok(off..off + size)
    }

    pub(crate) fn bytes(&self, off: usize, size: usize) -> Res<&[u8]> {
        Ok(&self.mem[self.range(off, size)?])
    }

    pub(crate) fn bytes_mut(&mut self, off: usize, size: usize) -> Res<&mut [u8]> {
        let r = self.range(off, size)?;
        Ok(&mut self.mem[r])
    }

    // -- reads
    pub fn get(&self, f: Field) -> Result<Dec, Stop> {
        self.get_at(f, &[])
    }
    pub fn get_at(&self, f: Field, ix: &[Dec]) -> Result<Dec, Stop> {
        let (i, off) = self.addr(f, ix)?;
        match i.kind {
            Kind::Num(k) => {
                let b = self.bytes(off, i.size)?;
                match num::get(&k, b) {
                    Ok(v) => Ok(Dec::new(v, k.scale)),
                    Err(e) => self.raw(&k, b).map(Dec::from_raw).ok_or(e),
                }
            }
            Kind::Float { .. } => floats::read(self.bytes(off, i.size)?),
            _ => bad("number expected"),
        }
    }

    /// The bytes with which GnuCOBOL goes on though they are not digits.
    fn raw(&self, k: &Num, b: &[u8]) -> Option<Raw> {
        if self.ibm {
            None
        } else {
            raw(k, b).or_else(|| unsigned_packed(k, b))
        }
    }

    /// The number, where each byte that is not a digit counts as 0: the operand of ADD A TO B.
    pub fn filled(&self, f: Field) -> Result<Dec, Stop> {
        self.filled_at(f, &[])
    }
    pub fn filled_at(&self, f: Field, ix: &[Dec]) -> Result<Dec, Stop> {
        self.get_at(f, ix).map(|v| v.raw().map_or(v, |r| r.filled()))
    }

    /// The number that a calculation reads: the lone operand of COMPUTE.
    pub fn calculated(&self, f: Field) -> Result<Dec, Stop> {
        self.calculated_at(f, &[])
    }
    pub fn calculated_at(&self, f: Field, ix: &[Dec]) -> Result<Dec, Stop> {
        self.get_at(f, ix).map(|v| v.raw().map_or(v, |r| r.calculated()))
    }

    /// The characters of a field or group.
    pub fn text(&self, f: Field) -> Result<Vec<u8>, Stop> {
        self.text_at(f, &[])
    }
    pub fn text_at(&self, f: Field, ix: &[Dec]) -> Result<Vec<u8>, Stop> {
        let (i, off) = self.addr(f, ix)?;
        Ok(self.bytes(off, i.size)?.to_vec())
    }

    /// A number as DISPLAY shows it.
    pub fn show(&self, f: Field) -> Result<Vec<u8>, Stop> {
        self.show_at(f, &[])
    }
    pub fn show_at(&self, f: Field, ix: &[Dec]) -> Result<Vec<u8>, Stop> {
        let (i, off) = self.addr(f, ix)?;
        let b = self.bytes(off, i.size)?;
        let k = match i.kind {
            Kind::Num(k) => k,
            Kind::Float { long } => return Ok(floats::shown(&floats::read(b)?, long)),
            _ => return bad("number expected"),
        };
        let mut t = if self.blank_digits(k.usage, b) {
            let mut b = b.to_vec();
            let point = b.len() - (k.scale as usize).min(b.len());
            b[point..].iter_mut().filter(|c| **c == b' ').for_each(|c| *c = b'0');
            numbers::dress(&k, b, false)
        } else if let Some(r) = self.raw(&k, b) {
            if self.comma && r.has_point_or_comma() {
                return bad("point or comma in a number");
            }
            match r.packed().then(|| r.calculated().small()).flatten() {
                Some(n) => numbers::show(&k, n)?,
                None => r.shown(),
            }
        } else {
            numbers::show(&k, num::get(&k, b)?)?
        };
        if self.comma {
            t.iter_mut().for_each(|c| *c = edit::swap_point(*c));
        }
        Ok(t)
    }

    /// GnuCOBOL copies the spaces that stand among the digits of a DISPLAY number, before the point.
    fn blank_digits(&self, u: Usage, b: &[u8]) -> bool {
        !self.ibm && u == Usage::Disp && b.contains(&b' ') && b.iter().all(|c| *c == b' ' || c.is_ascii_digit())
    }

    /// A number as IBM shows it: digits and sign zone.
    pub fn zoned(&self, f: Field) -> Result<Vec<u8>, Stop> {
        self.zoned_at(f, &[])
    }
    pub fn zoned_at(&self, f: Field, ix: &[Dec]) -> Result<Vec<u8>, Stop> {
        let (i, off) = self.addr(f, ix)?;
        let Kind::Num(k) = i.kind else { return bad("number expected") };
        let b = self.bytes(off, i.size)?;
        Ok(num::show_zoned(&k, num::get(&k, b)?, b))
    }

    /// The digits of a number seen as a text.
    pub fn digits(&self, f: Field) -> Result<Vec<u8>, Stop> {
        self.digits_at(f, &[])
    }
    pub fn digits_at(&self, f: Field, ix: &[Dec]) -> Result<Vec<u8>, Stop> {
        let (i, off) = self.addr(f, ix)?;
        let Kind::Num(k) = i.kind else { return bad("number expected") };
        let b = self.bytes(off, i.size)?;
        if self.raw(&k, b).is_some_and(|r| !r.packed()) || !k.signed && self.blank_digits(k.usage, b) {
            return Ok(b.to_vec());
        }
        let v = num::get(&k, b)?;
        if k.usage.native() && k.usage != Usage::Compx {
            return bad("COMP-5 as text");
        }
        if num::over_picture(&k, v) {
            return bad("binary field over its PICTURE");
        }
        Ok(num::digits(v.unsigned_abs(), k.digits as usize))
    }

    pub fn loc(&self, f: Field) -> Result<Loc, Stop> {
        self.loc_at(f, &[])
    }
    pub fn loc_at(&self, f: Field, ix: &[Dec]) -> Result<Loc, Stop> {
        Ok(Loc { field: f.0, off: self.addr(f, ix)?.1 })
    }

    // -- writes
    /// MOVE
    pub fn set<'a>(&mut self, f: Field, v: impl Into<Val<'a>>) -> Flow {
        self.store(f, &v.into(), &[], Mode::Move)
    }
    pub fn set_at<'a>(&mut self, f: Field, v: impl Into<Val<'a>>, ix: &[Dec]) -> Flow {
        self.store(f, &v.into(), ix, Mode::Move)
    }
    pub fn set_rounded<'a>(&mut self, f: Field, v: impl Into<Val<'a>>) -> Flow {
        self.store(f, &v.into(), &[], Mode::Rounded)
    }
    pub fn set_rounded_at<'a>(&mut self, f: Field, v: impl Into<Val<'a>>, ix: &[Dec]) -> Flow {
        self.store(f, &v.into(), ix, Mode::Rounded)
    }
    /// With ON SIZE ERROR
    pub fn set_checked<'a>(&mut self, f: Field, v: impl Into<Val<'a>>) -> Flow {
        self.store(f, &v.into(), &[], Mode::Checked)
    }
    pub fn set_checked_at<'a>(&mut self, f: Field, v: impl Into<Val<'a>>, ix: &[Dec]) -> Flow {
        self.store(f, &v.into(), ix, Mode::Checked)
    }
    pub fn set_checked_rounded<'a>(&mut self, f: Field, v: impl Into<Val<'a>>) -> Flow {
        self.store(f, &v.into(), &[], Mode::CheckedRounded)
    }
    pub fn set_checked_rounded_at<'a>(&mut self, f: Field, v: impl Into<Val<'a>>, ix: &[Dec]) -> Flow {
        self.store(f, &v.into(), ix, Mode::CheckedRounded)
    }
    /// Characters, whatever the format of the field.
    pub fn set_raw<'a>(&mut self, f: Field, v: impl Into<Val<'a>>) -> Flow {
        self.set_raw_at(f, v, &[])
    }
    pub fn set_raw_at<'a>(&mut self, f: Field, v: impl Into<Val<'a>>, ix: &[Dec]) -> Flow {
        let (i, off) = self.addr(f, ix)?;
        let size = i.size;
        fit(&v.into(), self.bytes_mut(off, size)?, false)
    }

    fn store(&mut self, f: Field, v: &Val, ix: &[Dec], mode: Mode) -> Flow {
        let (i, off) = self.addr(f, ix)?;
        let (kind, size) = (i.kind, i.size);
        self.put(kind, size, off, v, mode)
    }

    /// `putKind` of the model.
    fn put(&mut self, kind: Kind, size: usize, off: usize, v: &Val, mode: Mode) -> Flow {
        let rounded = matches!(mode, Mode::Rounded | Mode::CheckedRounded);
        let ibm = self.ibm;
        let to = self.bytes_mut(off, size)?;
        let settled;
        let v = match (kind, v) {
            (Kind::Num(k), Val::Num(n)) if n.raw().is_some_and(|r| r.same_packed(&k)) => return bad("packed data without a sign"),
            (_, Val::Num(n)) if n.raw().is_some() => {
                settled = Val::Num(n.clone().settled());
                &settled
            }
            _ => v,
        };
        match (kind, v) {
            (Kind::Text { right, .. }, v) => fit(v, to, right),
            (Kind::Num(k), Val::Num(v)) if v.raw().is_some() => match v.raw() {
                Some(r) if mode == Mode::Move => r.put(&k, to),
                _ => bad("invalid digits"),
            },
            (Kind::Edited { .. }, Val::Num(v)) if v.raw().is_some() && mode != Mode::Move => bad("invalid digits"),
            (Kind::Edited { pic, blank_when_zero, comma }, Val::Num(v)) => {
                to.copy_from_slice(&edit::edit(ibm, pic, blank_when_zero, comma, rounded, v)?);
                Ok(())
            }
            (Kind::Float { .. }, Val::Num(v)) if v.raw().is_some() => bad("invalid digits"),
            (Kind::Float { long }, Val::Num(v)) => match rounded {
                true => floats::write(&floats::rounded(v, long), to),
                false => floats::write(v, to),
            },
            (Kind::Num(k), Val::Num(v)) => {
                let w = if rounded { v.rounded(k.scale).to_scale(k.scale) } else { v.to_scale(k.scale) };
                if matches!(mode, Mode::Checked | Mode::CheckedRounded) && !num::fits(&k, &w) {
                    return Err(Stop::Size);
                }
                let checked = matches!(mode, Mode::Checked | Mode::CheckedRounded);
                if !checked && k.signed && !k.usage.binary() && v.sign() < 0 && w.low_digits(k.digits) == 0 {
                    // GnuCOBOL keeps the sign of a negative number whose digits are all lost
                    if mode == Mode::Move || !w.is_zero() {
                        return bad("negative zero");
                    }
                }
                if mode == Mode::Move
                    && matches!(k.usage, Usage::Comp | Usage::Compx)
                    && w.small().is_none_or(|c| c.unsigned_abs() >= 1 << 64)
                {
                    return bad("binary overflow");
                }
                num::put(&k, &w, to)
            }
            (Kind::Group, _) => bad("elementary field expected"),
            _ => bad("number expected"),
        }
    }

    pub(crate) fn put_move(&mut self, field: usize, off: usize, v: &Val) -> Flow {
        let i = self.info(field)?;
        let (kind, size) = (i.kind, i.size);
        self.put(kind, size, off, v, Mode::Move)
    }

    /// A counter or a position. GnuCOBOL and IBM do not say, or not alike, what is left of one that is too large.
    pub(crate) fn put_int(&mut self, l: Loc, n: i128) -> Flow {
        let n = Dec::new(n, 0);
        if let Kind::Num(k) = self.info(l.field)?.kind {
            if !num::fits(&k, &n.to_scale(k.scale)) {
                return bad("counter over its PICTURE");
            }
        }
        self.put_move(l.field, l.off, &Val::Num(n))
    }

    /// The place that STRING and UNSTRING reached, or the length of a piece. GnuCOBOL cuts it to the digits of the field.
    pub(crate) fn put_place(&mut self, l: Loc, n: i128) -> Flow {
        if self.ibm {
            self.put_int(l, n)
        } else {
            self.put_end(l, n)
        }
    }

    pub(crate) fn get_int(&self, l: Loc) -> Res<i128> {
        let i = self.info(l.field)?;
        let n = match i.kind {
            Kind::Num(k) if k.scale == 0 => num::get(&k, self.bytes(l.off, i.size)?)?,
            _ => return bad("integer expected"),
        };
        if n.unsigned_abs() >= 1 << 31 {
            return bad("counter over 2^31");
        }
        Ok(n)
    }

    /// MOVE of characters to any elementary field or group.
    pub(crate) fn put_text(&mut self, l: Loc, s: &[u8]) -> Flow {
        let i = self.info(l.field)?;
        let size = i.size;
        match i.kind {
            Kind::Float { .. } => bad("text into a floating-point field"),
            Kind::Edited { .. } if self.ibm => bad("text into an edited field"),
            Kind::Edited { .. } => {
                let v = crate::rules::number_to_edit(&self.pointed(s.into())?)?;
                self.put_move(l.field, l.off, &Val::Num(v))
            }
            Kind::Num(k) => {
                let whole = if k.usage.zoned() { k.digits } else { 38 }.saturating_sub(k.scale);
                let empty: &[u8] = if self.ibm && k.usage.zoned() { b"0" } else { b" " };
                let s = if s.is_empty() { empty } else { s };
                // a zero keeps the minus sign of the text, in a field that can hold it
                let typed = if self.ibm { None } else { crate::rules::minus_text(&self.pointed(s.into())?, whole, k.scale) };
                let v = match (typed, num::minus_zero(&k).filter(|_| k.signed)) {
                    (None, _) => self.number_of_text(s, whole, k.scale)?,
                    (Some(_), None) => 0.into(),
                    (Some(true), Some(zero)) => return self.bytes_mut(l.off, size).map(|b| b.copy_from_slice(&zero)),
                    (Some(false), Some(_)) => return bad("negative zero"),
                };
                self.put_move(l.field, l.off, &Val::Num(v))
            }
            Kind::Group => fit(&s.into(), self.bytes_mut(l.off, size)?, false),
            Kind::Text { .. } => self.put_move(l.field, l.off, &s.into()),
        }
    }

    // -- initial values
    /// VALUE clauses; fields without VALUE: zero or spaces, or bytes 0 on IBM.
    fn initial(&mut self, field: usize, off: usize) -> Flow {
        let i = &self.layout.infos[field];
        let (kind, size) = (i.kind, i.size);
        let v = match i.value {
            Lit::None => {
                match kind {
                    Kind::Group => return self.each_child(field, off, Ws::initial),
                    _ if self.ibm => (),
                    Kind::Text { .. } => self.bytes_mut(off, size)?.fill(b' '),
                    _ => return self.put(kind, size, off, &0.into(), Mode::Move),
                }
                return Ok(());
            }
            Lit::Num(c, s) => Val::Num(Dec::new(c, s)),
            Lit::Str(s) => s.into(),
            Lit::Fill(p) => Val::Fill(p),
        };
        match (kind, &v) {
            (Kind::Num(_) | Kind::Float { .. } | Kind::Text { .. }, _) | (Kind::Edited { .. }, Val::Num(_)) => self.put(kind, size, off, &v, Mode::Move),
            _ => fit(&v, self.bytes_mut(off, size)?, false),
        }
    }

    fn each_child(&mut self, field: usize, mut off: usize, f: fn(&mut Ws, usize, usize) -> Flow) -> Flow {
        for c in 0..self.layout.infos[field].children.len() {
            let (child, n) = self.layout.infos[field].children[c];
            for _ in 0..n {
                f(self, child, off)?;
                off += self.layout.infos[child].size;
            }
        }
        Ok(())
    }

    /// The initial values again (CANCEL, INITIAL, LOCAL-STORAGE), for level 01 fields.
    pub fn reset(&mut self, fields: &[&dyn Arg]) -> Result<bool, Stop> {
        for f in fields {
            let Val::Field(f) = f.val() else { return bad("arguments") };
            let i = self.info(f.0)?;
            let t = &self.layout.tops[i.top];
            if t.linkage || t.first != f.0 {
                return bad("reset of a field that is not at level 01");
            }
            self.initial(f.0, self.layout.infos[f.0].off)?;
        }
        Ok(true)
    }

    /// INITIALIZE (FILLER is left alone).
    pub fn initialize(&mut self, l: Loc) -> Result<bool, Stop> {
        self.initialized(l.field, l.off)?;
        Ok(true)
    }

    fn initialized(&mut self, field: usize, off: usize) -> Flow {
        let i = self.info(field)?;
        let (kind, size) = (i.kind, i.size);
        match kind {
            Kind::Group => self.each_child(field, off, Ws::initialized),
            _ if i.filler => Ok(()),
            Kind::Text { .. } => {
                self.bytes_mut(off, size)?.fill(b' ');
                Ok(())
            }
            _ => self.put(kind, size, off, &0.into(), Mode::Move),
        }
    }

    /// Gives a LINKAGE item the address of an argument.
    pub fn bind(&mut self, f: Field, l: Loc) -> Result<bool, Stop> {
        let Some((_, end)) = self.layout.tops[self.info(l.field)?.top].at else {
            return bad("LINKAGE item without address");
        };
        let top = self.info(f.0)?.top;
        let t = &mut self.layout.tops[top];
        if !t.linkage || t.first != f.0 {
            return bad("bind of a field that is not a LINKAGE item");
        }
        if l.off + t.size > end {
            return bad("LINKAGE item larger than the argument");
        }
        t.at = Some((l.off, end));
        Ok(true)
    }

    /// The CALL has no argument for this LINKAGE item.
    pub fn unbind(&mut self, f: Field) -> Result<bool, Stop> {
        let top = self.info(f.0)?.top;
        let t = &mut self.layout.tops[top];
        if !t.linkage || t.first != f.0 {
            return bad("unbind of a field that is not a LINKAGE item");
        }
        t.at = None;
        Ok(true)
    }

    /// ON SIZE ERROR: does the assignment succeed?
    pub fn fits(&mut self, f: impl FnOnce(&mut Ws) -> Flow) -> Result<bool, Stop> {
        match f(self) {
            Ok(()) => Ok(true),
            Err(Stop::Size) => Ok(false),
            Err(e) => Err(e),
        }
    }
}
