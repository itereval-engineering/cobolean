//! An indexed file, held in memory while it is open: the records by record key, and one sorted set per key.
//!
//! On disk: the records in the order of their key. If there are alternate keys, the ranks of arrival, which order equal
//! keys, come after the last record: 4 bytes per record and key, then the number of alternate keys and `MARK`. A file
//! without them, loaded from elsewhere, is ranked in the order of its record key. On IBM the records are in EBCDIC.
use crate::ebcdic::{of_ebcdic, to_ebcdic};
use crate::value::{bad, Res};
use std::collections::{BTreeMap, BTreeSet};
use std::ops::Bound::{Excluded, Unbounded};

const MARK: &[u8] = b"COBOLEAN";

/// Key, rank, record key
type Entry = (Vec<u8>, u32, Vec<u8>);
type Record = (Vec<u8>, Vec<u32>);

pub(crate) struct Indexed {
    /// (offset in the record, size, duplicates allowed)
    keys: Vec<(usize, usize, bool)>,
    ebcdic: bool,
    size: usize,
    /// The records, with their rank for each key (0 for the record key and the keys without duplicates)
    recs: BTreeMap<Vec<u8>, Record>,
    order: Vec<BTreeSet<Entry>>,
    /// Ranks given
    count: u32,
    /// Current key, last entry read, last key written
    current: usize,
    last: Entry,
    /// The last record read is gone, and a new one has its key.
    overtaken: bool,
    last_key: Option<Vec<u8>>,
    /// Since the file was opened
    pub changed: bool,
}

fn number(b: &[u8]) -> u32 {
    b.iter().fold(0, |n, c| n << 8 | u32::from(*c))
}

impl Indexed {
    /// `reading`: the file is only read, so it may have alternate keys that are not declared.
    pub fn new(keys: Vec<(usize, usize, bool)>, ebcdic: bool, size: usize, mut data: &[u8], reading: bool) -> Res<Indexed> {
        let alts = keys.len() - 1;
        let mut x = Indexed {
            order: vec![BTreeSet::new(); keys.len()],
            keys,
            ebcdic,
            size,
            recs: BTreeMap::new(),
            count: 0,
            current: 0,
            last: Entry::default(),
            overtaken: false,
            last_key: None,
            changed: false,
        };
        let (mut ranked, mut n) = (false, 0);
        if let Some(d) = data.strip_suffix(MARK) {
            if let Some((d, k)) = d.split_last_chunk::<4>().filter(|(_, k)| **k != [0; 4]) {
                (data, ranked, n) = (d, true, number(k) as usize);
            }
        }
        let Some(one) = n.checked_mul(4).and_then(|n| n.checked_add(size)).filter(|n| *n > 0) else {
            return bad("not an indexed file of cobolrt");
        };
        if !data.len().is_multiple_of(one) {
            return bad("not an indexed file of cobolrt");
        }
        if ranked && n != alts && (alts > 0 || !reading) {
            return bad("indexed file with other alternate keys");
        }
        let (records, ranks) = data.split_at(data.len() / one * size);
        for (i, rec) in records.chunks_exact(size).enumerate() {
            let rec = if ebcdic { rec.iter().map(|c| of_ebcdic(*c)).collect() } else { rec.to_vec() };
            let rank = |j: usize| if ranked { number(&ranks[4 * (n * i + j)..][..4]) } else { i as u32 + 1 };
            let stamps = std::iter::once(0).chain((0..alts).map(rank)).collect();
            if x.recs.last_key_value().is_some_and(|(k, _)| *k >= x.key(&rec, 0)) {
                return bad("indexed file whose records are not in the order of their key");
            }
            x.add(rec, stamps);
        }
        if let Some(e) = x.order[0].first() {
            x.last = e.clone();
        }
        x.changed = false;
        Ok(x)
    }

    pub fn encode(&self) -> Vec<u8> {
        let mut out: Vec<u8> = self.recs.values().flat_map(|(rec, _)| rec).map(|c| if self.ebcdic { to_ebcdic(*c) } else { *c }).collect();
        if !self.recs.is_empty() && self.keys.len() > 1 {
            for (_, stamps) in self.recs.values() {
                stamps[1..].iter().for_each(|s| out.extend_from_slice(&s.to_be_bytes()));
            }
            out.extend_from_slice(&(self.keys.len() as u32 - 1).to_be_bytes());
            out.extend_from_slice(MARK);
        }
        out
    }

    /// A key as it is sorted.
    fn key(&self, rec: &[u8], k: usize) -> Vec<u8> {
        let (at, n, _) = self.keys[k];
        let b = &rec[at..at + n];
        if self.ebcdic {
            b.iter().map(|c| to_ebcdic(*c)).collect()
        } else {
            b.to_vec()
        }
    }

    fn add(&mut self, rec: Vec<u8>, stamps: Vec<u32>) {
        let p = self.key(&rec, 0);
        self.changed = true;
        for (k, s) in stamps.iter().enumerate() {
            let e = (self.key(&rec, k), *s, p.clone());
            self.order[k].insert(e);
            self.count = self.count.max(*s);
        }
        self.recs.insert(p, (rec, stamps));
    }

    fn drop_record(&mut self, p: &[u8]) -> Option<Record> {
        let (rec, stamps) = self.recs.remove(p)?;
        self.changed = true;
        for (k, s) in stamps.iter().enumerate() {
            let e = (self.key(&rec, k), *s, p.to_vec());
            self.order[k].remove(&e);
        }
        Some((rec, stamps))
    }

    fn at(&mut self, e: Entry) -> Option<Vec<u8>> {
        let rec = self.recs.get(&e.2)?.0.clone();
        self.last = e;
        self.overtaken = false;
        Some(rec)
    }

    /// READ NEXT, or PREVIOUS (`back`). `first`: 2 after OPEN, 1 after START, 0 after a READ.
    pub fn next(&mut self, back: bool, first: u8, eof: bool, bof: bool) -> Res<Option<Vec<u8>>> {
        if first == 2 && self.changed && (back || bof) {
            return bad("READ PREVIOUS and an update just after OPEN");
        }
        if self.overtaken {
            return bad("READ NEXT after another record took the key");
        }
        let (k, x) = (self.current, &self.order[self.current]);
        let exact = x.contains(&self.last);
        if k > 0 && !self.keys[k].2 && !exact && self.from(k, &self.last.0).next().is_some_and(|e| e.0 == self.last.0) {
            return bad("READ NEXT after another record took the key");
        }
        let e = if back {
            match first {
                2 => None,
                _ if eof => x.last(),
                1 if exact => Some(&self.last),
                _ => x.range(..&self.last).next_back(),
            }
        } else if bof {
            x.first()
        } else if exact && first == 0 {
            x.range((Excluded(&self.last), Unbounded)).next()
        } else {
            x.range(&self.last..).next()
        };
        Ok(e.cloned().and_then(|e| self.at(e)))
    }

    /// The entries whose key is not smaller than `v`.
    fn from(&self, k: usize, v: &[u8]) -> impl Iterator<Item = &Entry> {
        self.order[k].range((v.to_vec(), 0, vec![])..)
    }

    pub fn key_count(&self) -> usize {
        self.keys.len()
    }

    /// START and READ KEY: the key in the record area, on its first `size` bytes.
    pub fn find(&mut self, op: &[u8], k: usize, size: usize, area: &[u8]) -> Res<Option<Vec<u8>>> {
        if k >= self.keys.len() {
            return bad("unknown key");
        }
        self.current = k;
        let mut v = self.key(area, k);
        v.truncate(size);
        let same = |e: &&Entry| e.0.starts_with(&v);
        let before = || self.order[k].range(..(v.clone(), 0, vec![])).next_back();
        let first = self.from(k, &v).next();
        let e = match op {
            b"eq" => first.filter(same),
            b"lt" => before(),
            b"le" => match first.filter(same) {
                Some(e) => self.from(k, &e.0).take_while(|x| x.0 == e.0).last(),
                None => before(),
            },
            b"gt" => self.from(k, &v).find(|e| !same(e)),
            b"ge" => first,
            _ => return bad("arguments"),
        };
        Ok(e.cloned().and_then(|e| self.at(e)))
    }

    /// Does another record have the same key?
    fn others(&self, rec: &[u8], k: usize, p: Option<&[u8]>) -> bool {
        let v = self.key(rec, k);
        self.from(k, &v).take_while(|e| e.0 == v).any(|e| Some(&e.2[..]) != p)
    }

    /// Another record has the same value for a key without duplicates.
    fn taken(&self, rec: &[u8], p: Option<&[u8]>) -> bool {
        (1..self.keys.len()).any(|k| !self.keys[k].2 && self.others(rec, k, p))
    }

    /// Adds a record; `old`: the one it replaces, already removed.
    fn put(&mut self, rec: &[u8], old: Option<&Record>) -> Res<&'static [u8; 2]> {
        let (mut stamps, mut duplicate) = (vec![], false);
        for k in 0..self.keys.len() {
            stamps.push(match old {
                Some((o, ranks)) if self.key(o, k) == self.key(rec, k) => ranks[k],
                _ if k == 0 || !self.keys[k].2 => 0,
                _ => {
                    duplicate |= self.others(rec, k, None);
                    self.count = match self.count.checked_add(1) {
                        Some(n) => n,
                        None => return bad("indexed file with too many ranks"),
                    };
                    self.count
                }
            });
        }
        self.add(rec.to_vec(), stamps);
        let k = self.current;
        if k > 0 && self.key(rec, k) == self.last.0 && !self.order[k].contains(&self.last) {
            self.overtaken = true;
        }
        Ok(if duplicate { b"02" } else { b"00" })
    }

    fn check_size(&self, rec: &[u8]) -> Res<()> {
        if rec.len() != self.size {
            return bad("indexed file with records of several sizes");
        }
        Ok(())
    }

    pub fn write(&mut self, rec: &[u8], sequential: bool, output: bool) -> Res<&'static [u8; 2]> {
        self.check_size(rec)?;
        let p = self.key(rec, 0);
        if sequential && self.last_key.as_ref().is_some_and(|l| *l > p) {
            return Ok(b"21");
        }
        let exists = self.recs.contains_key(&p);
        self.last_key = Some(p);
        if exists || self.taken(rec, None) {
            return Ok(if sequential && output { b"21" } else { b"22" });
        }
        self.put(rec, None)
    }

    pub fn rewrite(&mut self, rec: &[u8], sequential: bool) -> Res<&'static [u8; 2]> {
        self.check_size(rec)?;
        let p = self.key(rec, 0);
        if sequential && p != self.last.2 {
            return bad("REWRITE with another key");
        }
        if sequential && !self.ebcdic && self.keys[1..].iter().any(|k| !k.2) {
            return bad("sequential REWRITE with an alternate key without duplicates");
            // GnuCOBOL 3.1.2 always fails
        }
        if self.taken(rec, Some(&p)) {
            return Ok(b"22");
        }
        match self.drop_record(&p) {
            None => Ok(b"23"),
            Some(old) => self.put(rec, Some(&old)),
        }
    }

    pub fn delete(&mut self, area: &[u8], sequential: bool) -> &'static [u8; 2] {
        let p = if sequential { self.last.2.clone() } else { self.key(area, 0) };
        match self.drop_record(&p) {
            None => b"23",
            Some(_) => b"00",
        }
    }
}
