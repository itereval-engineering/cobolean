//! SORT, of files and of tables.
use crate::data::{Info, Kind, Org};
use crate::dec::Dec;
use crate::ebcdic::to_ebcdic;
use crate::files::{Mode, EVERYTHING};
use crate::num;
use crate::raw::raw;
use crate::value::*;
use crate::ws::Ws;
use std::cmp::Ordering;

type Bool = Result<bool, Stop>;

/// The records of a sort file (SD); `next`: the one that RETURN gives, once they are sorted.
#[derive(Default)]
pub(crate) struct Sort {
    records: Vec<Vec<u8>>,
    next: Option<usize>,
    eof: bool,
}

#[derive(PartialEq, Eq, PartialOrd, Ord)]
enum Key {
    Number(i128),
    Text(Vec<u8>),
}

impl Ws {
    fn key(&self, i: &Info, b: &[u8]) -> Res<Key> {
        Ok(match i.kind {
            Kind::Num(k) => Key::Number(match raw(&k, b).filter(|_| !self.ibm) {
                Some(r) => r.calculated().small().unwrap_or_default(),
                None => num::get(&k, b)?,
            }),
            _ if self.ibm => Key::Text(b.iter().map(|c| to_ebcdic(*c)).collect()),
            _ => Key::Text(b.to_vec()),
        })
    }

    /// Sorts records of which the first lies at `base`; `keys`: `b"asc"` or `b"desc"`, address, ... The sort is stable.
    fn sorted(&self, records: Vec<Vec<u8>>, base: usize, keys: &[&dyn Arg]) -> Res<Vec<Vec<u8>>> {
        let mut ks = vec![];
        for k in keys.chunks(2) {
            let [order, field] = k else { return bad("arguments") };
            let (desc, Val::Loc(l)) = (*order.val().text()? == *b"desc", field.val()) else { return bad("arguments") };
            let i = self.info(l.field)?;
            let Some(at) = l.off.checked_sub(base) else { return bad("sort key outside its record") };
            if records.iter().any(|r| at + i.size > r.len()) {
                return bad("sort key outside its record");
            }
            ks.push((desc, i, at));
        }
        let mut rows = vec![];
        for r in records {
            let key: Res<Vec<Key>> = ks.iter().map(|(_, i, at)| self.key(i, &r[*at..at + i.size])).collect();
            rows.push((key?, r));
        }
        rows.sort_by(|(a, _), (b, _)| {
            for ((x, y), (desc, ..)) in a.iter().zip(b).zip(&ks) {
                match x.cmp(y) {
                    Ordering::Equal => (),
                    o => return if *desc { o.reverse() } else { o },
                }
            }
            Ordering::Equal
        });
        Ok(rows.into_iter().map(|(_, r)| r).collect())
    }

    /// SORT of a table of `n` elements; `first`: its first element.
    pub fn sort_table(&mut self, first: Loc, n: impl Into<Dec>, keys: &[&dyn Arg]) -> Bool {
        let (size, n) = (self.info(first.field)?.size, integer(n)?.max(0) as usize);
        let Some(total) = size.checked_mul(n).filter(|t| *t <= self.mem.len()) else { return bad("SORT of a table") };
        let rows = self.bytes(first.off, total)?.chunks_exact(size).map(<[u8]>::to_vec).collect();
        let rows = self.sorted(rows, first.off, keys)?;
        self.bytes_mut(first.off, total)?.copy_from_slice(&rows.concat());
        Ok(true)
    }

    pub fn sort_begin(&mut self, f: FileId) -> Bool {
        self.disk_mut(f)?.sort = Some(Sort::default());
        Ok(true)
    }

    pub fn release<'a>(&mut self, f: FileId, record: impl Into<Val<'a>>) -> Bool {
        let size = self.info(self.disk(f)?.record)?.size;
        match &mut self.disk_mut(f)?.sort {
            Some(Sort { records, next: None, .. }) => records.push(fitted(&Val::Text(record.into().text()?), size)?),
            _ => return bad("RELEASE outside SORT"),
        }
        Ok(true)
    }

    pub fn sort_file(&mut self, f: FileId, keys: &[&dyn Arg]) -> Bool {
        let base = self.info(self.disk(f)?.record)?.off;
        let Some(s) = self.disk_mut(f)?.sort.take() else { return bad("SORT not begun") };
        let records = self.sorted(s.records, base, keys)?;
        self.disk_mut(f)?.sort = Some(Sort { records, next: Some(0), eof: false });
        Ok(true)
    }

    /// IBM: MERGE needs files whose records are already in order. The same as `sort_file`, which must change nothing.
    pub fn sort_ordered(&mut self, f: FileId, keys: &[&dyn Arg]) -> Bool {
        let before = self.disk(f)?.sort.as_ref().map(|s| s.records.clone());
        self.sort_file(f, keys)?;
        if before != self.disk(f)?.sort.as_ref().map(|s| s.records.clone()) {
            return bad("MERGE of a file whose records are not in order");
        }
        Ok(true)
    }

    /// RETURN. False at the end.
    pub fn return_(&mut self, f: FileId) -> Bool {
        let off = self.info(self.disk(f)?.record)?.off;
        let d = self.disk_mut(f)?;
        let Some(Sort { records, next: Some(next), eof: eof @ false }) = &mut d.sort else {
            return bad("RETURN outside SORT");
        };
        let Some(r) = records.get_mut(*next).map(std::mem::take) else {
            *eof = true;
            d.code = *b"10";
            return Ok(false);
        };
        *next += 1;
        d.code = *b"00";
        self.bytes_mut(off, r.len())?.copy_from_slice(&r);
        Ok(true)
    }

    fn sort_opened(&mut self, g: FileId, mode: Mode) -> Flow {
        self.open(g, mode, EVERYTHING)?;
        if self.ibm && self.disk(g)?.code[0] != b'0' {
            return bad("SORT with a file that cannot be opened");
        }
        Ok(())
    }

    /// GnuCOBOL leaves the FILE STATUS of the USING and GIVING files as it was: the field and its characters.
    fn status_before(&self, g: FileId) -> Res<Option<(Field, Vec<u8>)>> {
        match self.disk(g)?.status() {
            Some(s) if !self.ibm => Ok(Some((s, self.text(s)?))),
            _ => Ok(None),
        }
    }

    fn status_again(&mut self, before: Option<(Field, Vec<u8>)>) -> Flow {
        before.map_or(Ok(()), |(s, t)| self.set_raw(s, &t))
    }

    /// GnuCOBOL leaves the last record in the area of the files and of the sort.
    fn sort_area(&mut self, f: FileId, record: Option<&Vec<u8>>) -> Flow {
        match record {
            Some(r) if !self.ibm => self.set_raw(Field(self.disk(f)?.record), r),
            _ => Ok(()),
        }
    }

    /// The errors of the USING and GIVING files are ignored.
    pub fn sort_using(&mut self, f: FileId, files: &[&dyn Arg]) -> Bool {
        for g in files {
            let Val::File(g) = g.val() else { return bad("arguments") };
            let before = self.status_before(g)?;
            self.sort_opened(g, Mode::Input)?;
            while self.next(g, false, EVERYTHING)? {
                let record = self.text(Field(self.disk(g)?.record))?;
                self.release(f, &record)?;
                self.sort_area(f, Some(&record))?;
            }
            self.close_checked(g, 0)?;
            self.status_again(before)?;
        }
        Ok(true)
    }

    pub fn sort_giving(&mut self, f: FileId, files: &[&dyn Arg]) -> Bool {
        let Some(s) = self.disk_mut(f)?.sort.take() else { return bad("SORT not begun") };
        let mut paths = vec![];
        for g in files {
            let Val::File(g) = g.val() else { return bad("arguments") };
            if self.disk(g)?.unfinished() {
                return bad("SORT GIVING to an open file after WRITE ADVANCING");
            }
            let before = self.status_before(g)?;
            self.sort_opened(g, Mode::Output)?;
            if self.disk(g)?.mode != Mode::Closed {
                let path = self.disk(g)?.path().to_owned();
                if paths.contains(&path) {
                    return bad("SORT GIVING twice to the same path");
                }
                paths.push(path);
            }
            let size = self.info(self.disk(g)?.record)?.size;
            let after: &[u8] = if self.disk(g)?.is(Org::Line) { b"\n" } else { b"" };
            for r in &s.records {
                self.put_record(g, &fitted(&r.into(), size)?, b"", after, EVERYTHING)?;
            }
            self.close_checked(g, 0)?;
            self.status_again(before)?;
            self.sort_area(g, s.records.last())?;
        }
        self.sort_area(f, s.records.last())?;
        Ok(true)
    }

    pub fn sort_end(&mut self, f: FileId) -> Bool {
        self.disk_mut(f)?.sort = None;
        Ok(true)
    }
}
