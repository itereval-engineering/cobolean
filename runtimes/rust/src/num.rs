//! Numeric fields: from bytes to numbers and back.
use crate::data::{Num, Usage};
use crate::dec::Dec;
use crate::ebcdic::{of_ebcdic, to_ebcdic};
use crate::value::{bad, Res};
use num_bigint::BigInt;
use num_traits::ToPrimitive;

/// The answer of the model is not that of GnuCOBOL: none is given.
macro_rules! differs {
    ($why:literal) => {
        $crate::value::bad(concat!($why, ": the model differs from GnuCOBOL"))
    };
}
pub(crate) use differs;

/// The digits of `n`, with zeros in front.
pub(crate) fn digits(n: u128, width: usize) -> Vec<u8> {
    format!("{n:0width$}").into_bytes()
}

/// The value of ASCII digits (at most 38).
pub(crate) fn value_of(b: &[u8]) -> Res<i128> {
    let mut v = 0i128;
    for c in b {
        if !c.is_ascii_digit() {
            return bad("invalid digits");
        }
        v = match v.checked_mul(10).and_then(|v| v.checked_add((c - b'0').into())) {
            Some(v) => v,
            None => return bad("more than 38 digits"),
        };
    }
    Ok(v)
}

/// The digit with the sign of an EBCDIC zone: `{A..I` for +0..9, `}J..R` for -0..9.
fn zone(negative: bool, digit: u8) -> u8 {
    match (negative, digit) {
        (false, b'0') => b'{',
        (true, b'0') => b'}',
        (false, d) => d - b'1' + b'A',
        (true, d) => d - b'1' + b'J',
    }
}

/// Takes the sign out of a digit: (is it negative, digit).
fn unzone(k: &Num, c: u8) -> (bool, u8) {
    if !k.signed {
        return (false, c);
    }
    match (k.usage, c) {
        (Usage::Disp | Usage::Lead, b'p'..=b'y') => (true, c - 0x40),
        // NUMPROC(NOPFD): zones C, D or F
        (Usage::Zdisp | Usage::Zlead, b'{') => (false, b'0'),
        (Usage::Zdisp | Usage::Zlead, b'}') => (true, b'0'),
        (Usage::Zdisp | Usage::Zlead, b'A'..=b'I') => (false, c - b'A' + b'1'),
        (Usage::Zdisp | Usage::Zlead, b'J'..=b'R') => (true, c - b'J' + b'1'),
        _ => (false, c),
    }
}

fn signed(negative: bool, v: i128) -> i128 {
    if negative {
        -v
    } else {
        v
    }
}

fn from_binary(k: &Num, big_endian: impl Iterator<Item = u8>) -> i128 {
    let v = big_endian.fold(0i128, |v, c| v << 8 | i128::from(c));
    let bits = k.size() as u32 * 8;
    if k.signed && v >> (bits - 1) != 0 {
        v - (1 << bits)
    } else {
        v
    }
}

fn from_packed(k: &Num, b: impl ExactSizeIterator<Item = u8>) -> Res<i128> {
    let (mut v, last) = (0i128, b.len() - 1);
    for (i, c) in b.enumerate() {
        let (high, low) = (c >> 4, c & 15);
        if high > 9 || i == 0 && k.digits.is_multiple_of(2) && high != 0 {
            return bad("invalid packed data");
        }
        v = v * 10 + i128::from(high);
        match low {
            _ if i < last && low <= 9 => v = v * 10 + i128::from(low),
            12 | 15 if i == last => (),
            13 if i == last => v = -v,
            _ => return bad("invalid packed data"),
        }
    }
    Ok(v)
}

/// The coefficient held by the bytes `b` of a field of format `k`.
pub(crate) fn get(k: &Num, b: &[u8]) -> Res<i128> {
    use Usage::*;
    if b.is_empty() || k.digits > 38 {
        return bad("size of a number");
    }
    let last = b.len() - 1;
    match k.usage {
        Comp5 | Index => Ok(from_binary(k, b.iter().rev().copied())),
        Comp | Compx => Ok(from_binary(k, b.iter().copied())),
        Zcomp5 => Ok(from_binary(k, b.iter().map(|c| to_ebcdic(*c)))),
        Zcomp => {
            // TRUNC(STD) does not say what is read when the field exceeds its PICTURE
            let v = from_binary(k, b.iter().map(|c| to_ebcdic(*c)));
            if v.unsigned_abs() >= 10u128.pow(k.digits) {
                return bad("binary field over its PICTURE");
            }
            Ok(v)
        }
        // GnuCOBOL reads a negative number in a calculation, a positive one in a MOVE
        Comp3 if !k.signed && b[last] & 15 == 13 => bad("negative packed data without S"),
        Comp3 => from_packed(k, b.iter().copied()),
        Zcomp3 => {
            if !k.signed && to_ebcdic(b[last]) & 15 == 13 {
                return bad("negative packed data without S");
            }
            from_packed(k, b.iter().map(|c| to_ebcdic(*c)))
        }
        SepT | SepL => {
            let (sign, b) = if k.usage == SepT { (b[last], &b[..last]) } else { (b[0], &b[1..]) };
            match sign {
                b'+' => value_of(b),
                b'-' => Ok(-value_of(b)?),
                _ => bad("invalid sign"),
            }
        }
        Disp | Zdisp => {
            let (negative, digit) = unzone(k, b[last]);
            if !digit.is_ascii_digit() {
                return bad("invalid digits");
            }
            Ok(signed(negative, value_of(&b[..last])? * 10 + i128::from(digit - b'0')))
        }
        Lead | Zlead => {
            let (negative, digit) = unzone(k, b[0]);
            if !digit.is_ascii_digit() {
                return bad("invalid digits");
            }
            let mut b = b.to_vec();
            b[0] = digit;
            Ok(signed(negative, value_of(&b)?))
        }
    }
}

/// IS NUMERIC
pub(crate) fn is_numeric(k: &Num, b: &[u8]) -> bool {
    match (k.usage, b.split_last()) {
        (Usage::Comp3, Some((last, body))) => {
            // the half byte that is not used does not count
            let sign = last & 15;
            body.iter().all(|c| c >> 4 <= 9 && c & 15 <= 9)
                && last >> 4 <= 9
                && if k.signed { sign == 12 || sign == 13 } else { sign == 15 }
        }
        _ => get(k, b).is_ok(),
    }
}

/// Does the value of a COMP field exceed its PICTURE?
pub(crate) fn over_picture(k: &Num, v: i128) -> bool {
    matches!(k.usage, Usage::Comp | Usage::Compx) && v.unsigned_abs() >= 10u128.pow(k.digits)
}

/// `fits` of the model, for ON SIZE ERROR. `v` is at the scale of the field.
pub(crate) fn fits(k: &Num, v: &Dec) -> bool {
    match v.small() {
        None => false,
        Some(c) if k.usage.native() => c.unsigned_abs() < 1 << (k.size() * 8 - usize::from(k.signed)),
        Some(c) => c.unsigned_abs() < 10u128.pow(k.digits),
    }
}

/// Writes `v`, at the scale of the field. `|v|` keeps its low-order digits, as GnuCOBOL without ON SIZE ERROR and IBM
/// with TRUNC(STD).
pub(crate) fn put(k: &Num, v: &Dec, to: &mut [u8]) -> Res<()> {
    use Usage::*;
    if to.is_empty() || k.digits > 38 {
        return bad("size of a number");
    }
    let last = to.len() - 1;
    if k.usage.binary() {
        let bits = to.len() * 8;
        let mut n: i128 = if k.usage.native() {
            let n = v.small().unwrap_or_else(|| {
                // the low-order bytes of the magnitude are enough
                let m: BigInt = v.big() % (BigInt::from(1) << bits);
                m.to_i128().unwrap_or(0)
            });
            if k.signed {
                n
            } else {
                n.abs()
            }
        } else {
            let m = v.low_digits(k.digits);
            if m >> (bits - usize::from(k.signed)) != 0 {
                return bad("binary field too small for its PICTURE");
            }
            signed(k.signed && v.sign() < 0, m as i128)
        };
        for c in to.iter_mut().rev() {
            *c = n as u8;
            n >>= 8;
        }
        match k.usage {
            Comp5 | Index => to.reverse(),
            Comp | Compx => (),
            _ => to.iter_mut().for_each(|c| *c = of_ebcdic(*c)),
        }
        return Ok(());
    }
    let mut m = v.low_digits(k.digits);
    let negative = v.sign() < 0 && k.signed && m != 0;
    let mut digit = || {
        // most fields hold less than 19 digits: a 64-bit division is much faster
        let d;
        (m, d) = if let Ok(s) = u64::try_from(m) { ((s / 10).into(), (s % 10) as u8) } else { (m / 10, (m % 10) as u8) };
        d
    };
    match k.usage {
        Comp3 | Zcomp3 => {
            to[last] = digit() << 4
                | if negative {
                    13
                } else if k.signed {
                    12
                } else {
                    15
                };
            for c in to[..last].iter_mut().rev() {
                *c = digit() | digit() << 4;
            }
            if k.usage == Zcomp3 {
                to.iter_mut().for_each(|c| *c = of_ebcdic(*c));
            }
        }
        SepT | SepL => {
            let (at, body) = if k.usage == SepT { (last, 0..last) } else { (0, 1..last + 1) };
            to[body].iter_mut().rev().for_each(|c| *c = b'0' + digit());
            to[at] = if negative { b'-' } else { b'+' };
        }
        _ => {
            to.iter_mut().rev().for_each(|c| *c = b'0' + digit());
            let at = if matches!(k.usage, Lead | Zlead) { 0 } else { last };
            if matches!(k.usage, Zdisp | Zlead) {
                if k.signed {
                    to[at] = zone(negative, to[at]);
                }
            } else if negative {
                to[at] += 0x40;
            }
        }
    }
    Ok(())
}

/// Zero with a minus sign, which no calculation gives; none in a binary field.
pub(crate) fn minus_zero(k: &Num) -> Option<Vec<u8>> {
    let (fill, at_the_end, sign) = match k.usage {
        Usage::Disp => (b'0', true, b'p'),
        Usage::Lead => (b'0', false, b'p'),
        Usage::SepT => (b'0', true, b'-'),
        Usage::SepL => (b'0', false, b'-'),
        Usage::Comp3 => (0, true, 13),
        _ => return None,
    };
    let mut b = vec![fill; k.size()];
    let at = if at_the_end { b.len().checked_sub(1)? } else { 0 };
    *b.get_mut(at)? = sign;
    Some(b)
}

/// Digits that a binary field can hold.
fn binary_width(k: &Num) -> usize {
    match (k.size(), k.signed) {
        (1, _) => 3,
        (2, _) => 5,
        (4, _) => 10,
        (_, true) => 19,
        (_, false) => 20,
    }
}

/// DISPLAY on IBM, DISPSIGN(COMPAT): the digits without decimal point; the zone of the last digit shows a negative
/// sign, and both signs if the field is itself zoned.
pub(crate) fn show_zoned(k: &Num, v: i128, b: &[u8]) -> Vec<u8> {
    if k.usage.zoned() {
        return b.to_vec();
    }
    let mut d = digits(v.unsigned_abs(), if k.usage.native() { binary_width(k) } else { k.digits as usize });
    if v < 0 {
        if let Some(c) = d.last_mut() {
            *c = zone(true, *c);
        }
    }
    d
}
