//! STRING, UNSTRING, INSPECT.
use crate::data::{Kind, Usage};
use crate::dec::Dec;
use crate::inspect;
use crate::texts::part_range;
use crate::value::*;
use crate::ws::Ws;
use std::ops::Range;

type Bool = Result<bool, Stop>;

fn find(s: &[u8], pat: &[u8]) -> Option<usize> {
    match pat {
        [] => Some(0),
        [c] => s.iter().position(|x| x == c),
        _ => s.windows(pat.len()).position(|w| w == pat),
    }
}

/// An argument that may be missing.
fn optional<T>(v: Val, f: impl FnOnce(Val) -> Res<T>) -> Res<Option<T>> {
    match v {
        Val::None => Ok(None),
        v => f(v).map(Some),
    }
}

fn place(v: Val) -> Res<Loc> {
    match v {
        Val::Loc(l) => Ok(l),
        _ => bad("arguments"),
    }
}

fn owned(v: Val) -> Res<Vec<u8>> {
    Ok(v.text()?.into_owned())
}

/// BEFORE / AFTER INITIAL: the range inspected.
fn bounds(s: &[u8], before: Val, after: Val) -> Res<Range<usize>> {
    let (before, after) = (optional(before, owned)?, optional(after, owned)?);
    let end = before.and_then(|p| find(s, &p)).unwrap_or(s.len());
    Ok(match after {
        None => 0..end,
        Some(p) => find(&s[..end], &p).map_or(end, |i| i + p.len())..end,
    })
}

/// Positions where `pat` is found and not yet marked (marks them).
fn matches(s: &[u8], mark: &mut [bool], mode: &[u8], pat: &[u8], range: Range<usize>, ibm: bool) -> Res<Vec<usize>> {
    let (a, b, n) = (range.start, range.end, pat.len());
    let mut out = vec![];
    if mode == b"characters" {
        for i in range {
            if !std::mem::replace(&mut mark[i], true) {
                out.push(i);
            }
        }
        return Ok(out);
    }
    if n == 0 {
        return bad("INSPECT of an empty text");
    }
    if n > b - a {
        return Ok(out);
    }
    if mode == b"trailing" {
        // not in the Language Reference of Enterprise COBOL
        return if ibm { bad("INSPECT TRAILING on IBM") } else { inspect::trailing(s, mark, pat, range) };
    }
    let mut take = |i: usize| {
        let free = !mark[i..i + n].contains(&true);
        if free {
            mark[i..i + n].fill(true);
            out.push(i);
        }
        free
    };
    match mode {
        b"all" | b"leading" | b"first" => {
            let mut i = a;
            while i + n <= b {
                if s[i..i + n] == *pat {
                    if take(i) {
                        if mode == b"first" {
                            break;
                        }
                        i += n;
                        continue;
                    }
                } else if mode == b"leading" {
                    break;
                }
                i += 1;
            }
        }
        _ => return bad("arguments"),
    }
    Ok(out)
}

/// INSPECT REPLACING: groups of 5 arguments (mode, text, by, before, after).
fn replaced(s: &[u8], args: &[&dyn Arg], ibm: bool) -> Res<Vec<u8>> {
    let (mut mark, mut out) = (vec![false; s.len()], s.to_vec());
    if !args.len().is_multiple_of(5) {
        return bad("arguments");
    }
    for a in args.chunks_exact(5) {
        let mode = a[0].val().text()?;
        let range = bounds(s, a[3].val(), a[4].val())?;
        let pat = optional(a[1].val(), owned)?.unwrap_or_default();
        let hits = matches(s, &mut mark, &mode, &pat, range, ibm)?;
        let by = match a[2].val() {
            by @ Val::Fill(_) => fitted(&by, pat.len().max(1))?,
            by => owned(by)?,
        };
        let characters = &*mode == b"characters";
        let size = if characters { 1 } else { pat.len() };
        if by.len() < size || by.len() > size && !characters {
            return bad("INSPECT REPLACING sizes");
        }
        for i in hits {
            out[i..i + size].copy_from_slice(&by[..size]);
        }
    }
    Ok(out)
}

fn converted(s: &[u8], from: Val, to: Val, before: Val, after: Val) -> Res<Vec<u8>> {
    let from = from.text()?;
    let to = match to {
        to @ Val::Fill(_) => fitted(&to, from.len())?,
        to => owned(to)?,
    };
    if from.len() != to.len() {
        return bad("INSPECT CONVERTING sizes");
    }
    let mut table: [u8; 256] = std::array::from_fn(|i| i as u8);
    // the first occurrence of a character wins
    for (x, y) in from.iter().zip(&to).rev() {
        table[*x as usize] = *y;
    }
    let range = bounds(s, before, after)?;
    let mut out = s.to_vec();
    out[range].iter_mut().for_each(|c| *c = table[*c as usize]);
    Ok(out)
}

impl Ws {
    fn area(&self, l: Loc) -> Res<Range<usize>> {
        let size = self.info(l.field)?.size;
        self.bytes(l.off, size)?;
        Ok(l.off..l.off + size)
    }

    /// field(start:length)
    fn sub_area(&self, l: Loc, start: Dec, length: Dec) -> Res<Range<usize>> {
        let area = self.area(l)?;
        let r = part_range(area.len(), start, length)?;
        Ok(area.start + r.start..area.start + r.end)
    }

    /// STRING ... INTO field; `parts`: text, delimiter or NONE, ... False on overflow.
    pub fn string_into<'a>(&mut self, to: Loc, pointer: impl Into<Val<'a>>, parts: &[&dyn Arg]) -> Bool {
        self.string(self.area(to)?, pointer.into(), parts)
    }

    /// STRING ... INTO field(start:length)
    pub fn string_into_part<'a>(
        &mut self,
        to: Loc,
        start: impl Into<Dec>,
        length: impl Into<Dec>,
        pointer: impl Into<Val<'a>>,
        parts: &[&dyn Arg],
    ) -> Bool {
        let area = self.sub_area(to, start.into(), length.into())?;
        if area.is_empty() {
            return bad("STRING into no character");
        }
        self.string(area, pointer.into(), parts)
    }

    fn string(&mut self, area: Range<usize>, pointer: Val, parts: &[&dyn Arg]) -> Bool {
        let pointer = optional(pointer, place)?;
        let at = pointer.map_or(Ok(1), |p| self.get_int(p))?;
        if at < 1 || at > area.len() as i128 {
            return Ok(false);
        }
        if !parts.len().is_multiple_of(2) {
            return bad("arguments");
        }
        let mut buf = self.mem[area.clone()].to_vec();
        let (mut off, mut fine) = (at as usize - 1, true);
        for p in parts.chunks_exact(2) {
            let s = p[0].val().text()?;
            let n = optional(p[1].val(), |d| Ok(find(&s, &d.text()?)))?.flatten().unwrap_or(s.len());
            let t = n.min(buf.len() - off);
            buf[off..off + t].copy_from_slice(&s[..t]);
            off += t;
            if t < n {
                fine = false;
                break;
            }
        }
        self.mem[area].copy_from_slice(&buf);
        if let Some(p) = pointer {
            self.put_place(p, off as i128 + 1)?;
        }
        Ok(fine)
    }

    /// UNSTRING. `rest`: `delimiters` times (ALL?, delimiter), then (field, delimiter field or NONE, count field or NONE)
    /// for each receiving field. True on overflow, as the model says.
    pub fn unstring<'a, 'b, 'c>(
        &mut self,
        source: impl Into<Val<'a>>,
        pointer: impl Into<Val<'b>>,
        tally: impl Into<Val<'c>>,
        delimiters: impl Into<Dec>,
        rest: &[&dyn Arg],
    ) -> Bool {
        let src = source.into().text()?;
        let (pointer, tally) = (optional(pointer.into(), place)?, optional(tally.into(), place)?);
        let at = pointer.map_or(Ok(1), |p| self.get_int(p))?;
        if at < 1 || at > src.len() as i128 {
            return Ok(false);
        }
        let n = integer(delimiters)?.max(0) as usize;
        if rest.len() < 2 * n || !(rest.len() - 2 * n).is_multiple_of(3) {
            return bad("arguments");
        }
        let (delims, into) = rest.split_at(2 * n);
        let mut ds = vec![];
        for d in delims.chunks_exact(2) {
            let all = !d[0].val().number()?.is_zero();
            let d = owned(d[1].val())?;
            if d.is_empty() {
                return bad("UNSTRING with an empty delimiter");
            }
            ds.push((all, d));
        }
        let (mut off, mut filled) = (at as usize - 1, 0);
        for f in into.chunks_exact(3) {
            if off >= src.len() {
                break;
            }
            let to = place(f[0].val())?;
            let here = &src[off..];
            let (mut piece, mut found, mut used) = (here, None, here.len());
            if ds.is_empty() {
                let i = self.info(to.field)?;
                let size = match i.kind {
                    Kind::Num(k) if matches!(k.usage, Usage::SepT | Usage::SepL) => k.digits as usize,
                    _ => i.size,
                };
                used = size.min(here.len());
                piece = &here[..used];
            } else {
                let first = (0..here.len()).find_map(|p| Some((p, ds.iter().find(|(_, d)| here[p..].starts_with(d))?)));
                if let Some((p, (all, d))) = first {
                    piece = &here[..p];
                    found = Some(d);
                    used = p + d.len();
                    while *all && here[used..].starts_with(d) {
                        used += d.len();
                    }
                }
            }
            self.put_text(to, piece)?;
            off += used;
            filled += 1;
            if let Some(l) = optional(f[1].val(), place)? {
                let i = self.info(l.field)?;
                match (found, i.kind) {
                    (Some(d), _) => self.put_text(l, d)?,
                    (None, Kind::Num(_)) => self.put_int(l, 0)?,
                    (None, _) => {
                        let r = self.area(l)?;
                        self.mem[r].fill(b' ');
                    }
                }
            }
            if let Some(l) = optional(f[2].val(), place)? {
                self.put_place(l, piece.len() as i128)?;
            }
        }
        if let Some(l) = tally {
            self.put_int(l, self.get_int(l)? + filled)?;
        }
        if let Some(l) = pointer {
            self.put_place(l, off as i128 + 1)?;
        }
        Ok(off >= src.len())
    }

    /// INSPECT TALLYING of a field or a text; groups of 5 arguments (counter, mode, text, before, after).
    pub fn inspect_tally<'a>(&mut self, what: impl Into<Val<'a>>, args: &[&dyn Arg]) -> Bool {
        let s = match what.into() {
            Val::Loc(l) => self.mem[self.area(l)?].to_vec(),
            v => owned(v)?,
        };
        if !args.len().is_multiple_of(5) {
            return bad("arguments");
        }
        let mut mark = vec![false; s.len()];
        for a in args.chunks_exact(5) {
            let counter = place(a[0].val())?;
            let range = bounds(&s, a[3].val(), a[4].val())?;
            let pat = optional(a[2].val(), owned)?.unwrap_or_default();
            let hits = matches(&s, &mut mark, &a[1].val().text()?, &pat, range, self.ibm)?;
            if !hits.is_empty() {
                self.put_int(counter, self.get_int(counter)? + hits.len() as i128)?;
            }
        }
        Ok(true)
    }

    fn change(&mut self, area: Range<usize>, f: impl FnOnce(&[u8]) -> Res<Vec<u8>>) -> Bool {
        let b = f(&self.mem[area.clone()])?;
        self.mem[area].copy_from_slice(&b);
        Ok(true)
    }

    /// INSPECT REPLACING; groups of 5 arguments (mode, text, by, before, after).
    pub fn inspect_replace(&mut self, l: Loc, args: &[&dyn Arg]) -> Bool {
        let ibm = self.ibm;
        self.change(self.area(l)?, |s| replaced(s, args, ibm))
    }

    /// INSPECT field(start:length) REPLACING
    pub fn inspect_replace_part(&mut self, l: Loc, start: impl Into<Dec>, length: impl Into<Dec>, args: &[&dyn Arg]) -> Bool {
        let ibm = self.ibm;
        self.change(self.sub_area(l, start.into(), length.into())?, |s| replaced(s, args, ibm))
    }

    /// INSPECT CONVERTING
    pub fn inspect_convert<'a, 'b, 'c, 'd>(
        &mut self,
        l: Loc,
        from: impl Into<Val<'a>>,
        to: impl Into<Val<'b>>,
        before: impl Into<Val<'c>>,
        after: impl Into<Val<'d>>,
    ) -> Bool {
        self.change(self.area(l)?, |s| converted(s, from.into(), to.into(), before.into(), after.into()))
    }

    /// INSPECT field(start:length) CONVERTING
    #[allow(clippy::too_many_arguments)] // those of the model
    pub fn inspect_convert_part<'a, 'b, 'c, 'd>(
        &mut self,
        l: Loc,
        start: impl Into<Dec>,
        length: impl Into<Dec>,
        from: impl Into<Val<'a>>,
        to: impl Into<Val<'b>>,
        before: impl Into<Val<'c>>,
        after: impl Into<Val<'d>>,
    ) -> Bool {
        let area = self.sub_area(l, start.into(), length.into())?;
        self.change(area, |s| converted(s, from.into(), to.into(), before.into(), after.into()))
    }
}
