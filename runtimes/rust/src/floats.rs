//! COMP-1 and COMP-2 of GnuCOBOL: binary32 and binary64, low byte first. Twin of Cobol/Floats.lean.
//! Measured: a calculation is exact. A field gives the decimal number that it holds, and the result is cut only when it is
//! stored.
use crate::dec::{big10, Dec};
use crate::numbers::tidy;
use crate::value::{bad, Flow, Res};
use num_bigint::{BigInt, BigUint};
use num_traits::{Signed, ToPrimitive, Zero};
use std::cmp::Ordering;

/// Significant digits that GnuCOBOL keeps of the number that a field holds.
const HELD_DIGITS: u32 = 96;

fn length(n: &BigInt) -> u32 {
    n.magnitude().to_string().len() as u32
}

/// The number that the bytes hold, at its smallest scale.
pub(crate) fn read(b: &[u8]) -> Res<Dec> {
    let x = match *b {
        [a, b, c, d] => f32::from_le_bytes([a, b, c, d]).into(),
        [a, b, c, d, e, f, g, h] => f64::from_le_bytes([a, b, c, d, e, f, g, h]),
        _ => return bad("size of a floating-point field"),
    };
    if !x.is_finite() {
        return bad("infinity in a floating-point field");
    }
    if x == 0.0 {
        return if x.is_sign_negative() { bad("negative zero") } else { Ok(Dec::new(0, 0)) };
    }
    let bits = x.abs().to_bits();
    let (e, f) = ((bits >> 52) as i32, bits & ((1 << 52) - 1));
    let m = if e == 0 { f } else { f | 1 << 52 };
    let free = m.trailing_zeros();
    let (m, power) = (BigInt::from(m >> free), e.max(1) - 1075 + free as i32);
    let mut s = (-power).max(0) as u32;
    let mut n = if power >= 0 { m << power } else { m * BigInt::from(5).pow(s) };
    let over = length(&n).saturating_sub(HELD_DIGITS);
    if over == 1 && s > 0 {
        return bad("floating-point number halfway between two decimal numbers");
    }
    if over > 0 {
        let unit = big10(over);
        n = (n * 2 + &unit) / (unit * 2);
        if over > s {
            n *= big10(over - s);
        }
        (n, s) = tidy(n, s.saturating_sub(over));
    }
    Ok(Dec::from_big(if x < 0.0 { -n } else { n }, s))
}

/// n / d cut to 53 bits; 0 or infinity out of the range of the normal numbers of binary64.
fn cut(n: &BigUint, d: &BigUint) -> f64 {
    let mut e = n.bits() as i64 - d.bits() as i64 - 53;
    let mut q = if e > 0 { n / (d << e) } else { (n << -e) / d };
    if q.bits() > 53 {
        q >>= 1;
        e += 1;
    }
    let exponent = e + 1075;
    match exponent {
        ..=0 => 0.0,
        2047.. => f64::INFINITY,
        _ => f64::from_bits(q.to_u64().unwrap_or(0) & ((1 << 52) - 1) | (exponent as u64) << 52),
    }
}

/// Cut to binary64, then the nearest binary32 for COMP-1.
pub(crate) fn write(v: &Dec, to: &mut [u8]) -> Flow {
    let long = to.len() == 8;
    let n = v.big();
    if n.is_zero() {
        to.fill(0);
        return Ok(());
    }
    let x = cut(n.magnitude(), big10(v.scale()).magnitude());
    let (x, short) = if n.is_negative() { (-x, -x as f32) } else { (x, x as f32) };
    if !(if long { x.is_normal() } else { short.is_normal() }) {
        return bad("result too large or too small for a floating-point field");
    }
    if long {
        to.copy_from_slice(&x.to_le_bytes());
    } else {
        to.copy_from_slice(&short.to_le_bytes());
    }
    Ok(())
}

/// ROUNDED: 5 is added just after the decimal 17, or 8 for COMP-1, and the rest is cut.
pub(crate) fn rounded(v: &Dec, long: bool) -> Dec {
    let kept = if long { 18 } else { 9 };
    if v.scale() < kept || v.is_zero() {
        return v.clone();
    }
    let n = v.big();
    let q: BigInt = n.abs() / big10(v.scale() - kept) + 5;
    Dec::from_big(if n.is_negative() { -q } else { q }, kept)
}

/// What DISPLAY prints: 16 significant digits, or 8 for COMP-1, without the zeros that end the decimals.
pub(crate) fn shown(v: &Dec, long: bool) -> Vec<u8> {
    let n = v.big();
    if n.is_zero() {
        return b"0".to_vec();
    }
    let most = if long { 16 } else { 8 };
    let mut d = n.magnitude().to_string();
    let mut e = d.len() as i64 - 1 - i64::from(v.scale());
    if d.len() > most {
        let unit = big10((d.len() - most) as u32);
        let (q, r) = (n.abs() / &unit, n.abs() % &unit);
        let up = match (r * 2u8).cmp(&unit) {
            Ordering::Less => false,
            Ordering::Equal => q.bit(0),
            Ordering::Greater => true,
        };
        d = (q + u8::from(up)).to_string();
        e += i64::from(d.len() > most);
        d.truncate(most);
    }
    d.push_str(&"0".repeat(most - d.len()));
    let (whole, decimals, power) = if e < -4 || e >= most as i64 {
        (d[..1].to_string(), d[1..].to_string(), format!("E{e:+}"))
    } else if e < 0 {
        ("0".into(), "0".repeat((-e - 1) as usize) + &d, String::new())
    } else {
        let point = e as usize + 1;
        (d[..point].to_string(), d[point..].to_string(), String::new())
    };
    let decimals = decimals.trim_end_matches('0');
    let point = if decimals.is_empty() { "" } else { "." };
    let sign = if n.is_negative() { "-" } else { "" };
    format!("{sign}{whole}{point}{decimals}{power}").into_bytes()
}

/// How a comparison orders two numbers when one is in a floating-point field: equal within a ten-millionth of the larger
/// one. GnuCOBOL calculates this in floating point: too close to the limit, the program stops.
pub fn float_order(a: impl Into<Dec>, b: impl Into<Dec>) -> Res<Dec> {
    let (a, b) = (a.into(), b.into());
    let s = a.scale().max(b.scale());
    let (x, y) = (a.to_scale(s).big(), b.to_scale(s).big());
    if x == y {
        return Ok(Dec::new(0, 0));
    }
    let most = x.abs().max(y.abs());
    let apart: BigInt = (&x - &y).abs() * 10_000_000;
    let from_limit: BigInt = (&apart - &most).abs() * 100_000_000;
    if from_limit <= most {
        return bad("floating-point numbers at the limit of equality");
    }
    let order = if apart < most { 0 } else if x < y { -1 } else { 1 };
    Ok(Dec::new(order, 0))
}

/// FUNCTION MAX of two numbers when one is in a floating-point field: the first one if they are equal for `float_order`.
pub fn float_max(a: impl Into<Dec>, b: impl Into<Dec>) -> Res<Dec> {
    let (a, b) = (a.into(), b.into());
    Ok(if float_order(b.clone(), a.clone())? > 0 { b } else { a })
}

pub fn float_min(a: impl Into<Dec>, b: impl Into<Dec>) -> Res<Dec> {
    let (a, b) = (a.into(), b.into());
    Ok(if float_order(b.clone(), a.clone())? < 0 { b } else { a })
}
