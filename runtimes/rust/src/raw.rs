//! Unsigned DISPLAY numbers whose bytes are not all digits, such as spaces.
//!
//! GnuCOBOL goes on, and the number that it reads depends on the statement (lean/Cobol/Raw.lean). A `Dec` that holds such bytes gives a
//! calculation the number that it reads. The comparisons and MOVE have rules of their own, and whatever else reads the number stops.
use crate::data::{Num, Usage};
use crate::dec::Dec;
use crate::num;
use crate::value::{bad, Res, Stop};
use std::cmp::Ordering;

pub(crate) const LONGEST: usize = 18;

#[derive(Clone, Copy, Debug)]
pub(crate) struct Raw {
    bytes: [u8; LONGEST],
    size: u8,
    pub(crate) scale: u8,
}

/// Stops the program where a function cannot return the error: `execute` finds it.
pub(crate) fn stop(why: &'static str) -> ! {
    std::panic::resume_unwind(Box::new(Stop::Model(why)))
}

/// The bytes of this field, if GnuCOBOL goes on with them though they are not digits.
pub(crate) fn raw(k: &Num, b: &[u8]) -> Option<Raw> {
    if k.signed || k.usage != Usage::Disp || k.scale > k.digits || b.len() > LONGEST || b.iter().all(u8::is_ascii_digit) {
        return None;
    }
    let mut bytes = [b'0'; LONGEST];
    bytes[..b.len()].copy_from_slice(b);
    Some(Raw { bytes, size: b.len() as u8, scale: k.scale as u8 })
}

/// `v * 10 + c - 48` for each byte, in 64 bits.
fn fold(b: &[u8]) -> u64 {
    b.iter().fold(0u64, |v, c| v.wrapping_mul(10).wrapping_add((*c).into()).wrapping_sub(48))
}

fn digit(c: u8) -> u8 {
    if c.is_ascii_digit() {
        c
    } else {
        b'0'
    }
}

impl Raw {
    pub(crate) fn bytes(&self) -> &[u8] {
        &self.bytes[..self.size.into()]
    }

    fn scale(&self) -> u32 {
        self.scale.into()
    }

    /// The first number above the capacity of the PICTURE.
    fn top(&self) -> i128 {
        10i128.pow(self.size.into())
    }

    /// What a calculation reads. A first byte 00 or FF stands for a number too small or too large.
    pub(crate) fn calculated(&self) -> Dec {
        let b = self.bytes();
        let v = match b[0] {
            0 => -self.top(),
            255 => self.top(),
            _ => fold(&b[b.iter().position(|c| c % 16 != 0).unwrap_or(b.len() - 1)..]).into(),
        };
        Dec::new(v, self.scale())
    }

    /// What `ADD A TO B` reads: a byte that is not a digit counts as 0.
    pub(crate) fn filled(&self) -> Dec {
        Dec::new(self.bytes().iter().fold(0, |v, c| v * 10 + i128::from(digit(*c) - b'0')), self.scale())
    }

    /// What the comparison with a whole number reads: a signed number of 64 bits.
    fn sum(&self) -> Dec {
        Dec::new((fold(self.bytes()) as i64).into(), 0)
    }

    /// DISPLAY: before the point the bytes, without the 00 and with a space for `B`; after it 0 for what is neither a digit nor one of `B+-,/`.
    pub(crate) fn shown(&self) -> Vec<u8> {
        let (whole, decimals) = self.bytes().split_at(self.bytes().len() - usize::from(self.scale));
        let mut t: Vec<u8> = whole.iter().copied().filter(|c| *c != 0).collect();
        if self.scale > 0 {
            t.push(b'.');
            t.extend(decimals.iter().map(|c| if b"B+-,/".contains(c) { *c } else { digit(*c) }));
        }
        t.iter_mut().filter(|c| **c == b'B').for_each(|c| *c = b' ');
        t
    }

    pub(crate) fn has_point_or_comma(&self) -> bool {
        self.bytes().iter().any(|c| b".,".contains(c))
    }

    // -- comparisons

    /// The orders that GnuCOBOL can find: with a constant, with a field of the same PICTURE, whose bytes are compared, or with another.
    fn orders(&self, o: &Dec) -> Vec<Ordering> {
        let top = Dec::new(self.top(), self.scale());
        let mut found = vec![];
        if self.scale == 0 {
            found.push(self.sum().cmp(o));
        }
        if self.scale > 0 || o.scale() > 0 {
            found.push(self.calculated().cmp(o));
        }
        if o.sign() < 0 {
            found.push(Ordering::Greater);
        } else if *o >= top {
            found.push(Ordering::Less);
        } else if o.scale() == self.scale() {
            found.push(self.bytes().cmp(&num::digits(o.low_digits(self.size.into()), self.size.into())));
        }
        found
    }

    fn orders_raw(&self, o: &Raw) -> Vec<Ordering> {
        if (self.scale, self.size) == (o.scale, o.size) {
            vec![self.bytes().cmp(o.bytes())]
        } else if self.scale == 0 && o.scale == 0 {
            let (x, y) = (self.sum(), o.sum());
            // two sums below 0: GnuCOBOL finds the one on the left greater
            vec![if x.sign() < 0 && y.sign() < 0 { Ordering::Greater } else { x.cmp(&y) }]
        } else if self.scale > 0 && o.scale > 0 {
            vec![self.calculated().cmp(&o.calculated())]
        } else {
            vec![]
        }
    }

    /// The order of the two numbers, if all the ways to compare them agree. `equal`: only whether they are equal.
    pub(crate) fn order(&self, o: &Dec, equal: bool) -> Ordering {
        let found = o.raw().map_or_else(|| self.orders(o), |r| self.orders_raw(&r));
        match found.first() {
            Some(f) if found.iter().all(|x| x == f || equal && x.is_ne() && f.is_ne()) => *f,
            _ => stop("comparison of a number without digits"),
        }
    }

    // -- MOVE

    /// The bytes as the digits of a PICTURE with `whole` places before the point and `decimals` after it.
    pub(crate) fn aligned(&self, whole: usize, decimals: usize) -> Vec<u8> {
        let (w, d) = self.bytes().split_at(self.bytes().len() - usize::from(self.scale));
        let mut t = vec![b'0'; whole.saturating_sub(w.len())];
        t.extend(&w[w.len().saturating_sub(whole)..]);
        t.extend(d.iter().take(decimals));
        t.resize(whole + decimals, b'0');
        t
    }

    pub(crate) fn has_other_than_spaces(&self) -> bool {
        self.bytes().iter().any(|c| *c != b' ' && !c.is_ascii_digit())
    }

    /// MOVE to a number.
    pub(crate) fn put(&self, k: &Num, to: &mut [u8]) -> Res<()> {
        let copied = k.usage == Usage::Disp && !k.signed;
        if copied && k.digits == self.size.into() && k.scale == self.scale() {
            to.copy_from_slice(self.bytes());
            return Ok(());
        }
        if k.usage.binary() || k.digits < k.scale {
            return bad("number without digits in a binary field");
        }
        let mut t = self.aligned((k.digits - k.scale) as usize, k.scale as usize);
        t.iter_mut().filter(|c| **c == b' ' || **c == 0 && k.usage != Usage::Comp3).for_each(|c| *c = b'0');
        if t.iter().all(u8::is_ascii_digit) {
            return num::put(k, &Dec::from_big(num_bigint::BigInt::parse_bytes(&t, 10).unwrap_or_default(), k.scale), to);
        }
        if !copied {
            return bad("invalid digits");
        }
        to.copy_from_slice(&t);
        Ok(())
    }
}
