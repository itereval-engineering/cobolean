//! Number rules of the Cobolean run-time library.
//!
//! Ported from nombres.py, written from public manuals and from measurements made by running
//! cobc 3.1.2 as an external program. See SOURCES.md. A number is `n / 10^s`; the scale `s` is
//! part of the result.
use crate::data::{Num, Usage};
use crate::dec::{big10 as ten, Dec};
use crate::value::{bad, Res, Stop};
use num_bigint::{BigInt, BigUint, Sign};
use num_traits::{One, Signed, ToPrimitive, Zero};
use std::path::PathBuf;

const QUOTIENT_DECIMALS: u32 = 38;
const STEP: i128 = 1000; // `short_quotient` finds three decimals at a time
const STEP_DECIMALS: i64 = 3;
const SHORT_DECIMALS: i64 = 18;
const ROOT_DIGITS: usize = 96;
const ROOT_WORDS: u64 = 6;
const WORD: u64 = 64;
const MAX_EXPONENT: u32 = 9999;
const RAND_MAX: u64 = (1 << 31) - 1;
const INDEX_WIDTH: usize = 9;

/// The same number at its smallest scale.
pub(crate) fn tidy(mut n: BigInt, mut s: u32) -> (BigInt, u32) {
    if n.is_zero() {
        return (n, 0);
    }
    let base = BigInt::from(10u8);
    while s > 0 && (&n % &base).is_zero() {
        n /= &base;
        s -= 1;
    }
    (n, s)
}

/// `n / d` to the nearest whole number, ties up.
fn near(n: &BigUint, d: &BigUint) -> BigUint {
    (n * 2u8 + d) / (d * 2u8)
}

/// An intermediate result inside the argument of a FUNCTION loses its trailing zeros.
pub fn in_argument(v: impl Into<Dec>) -> Dec {
    let v = v.into();
    if let Some((mut n, mut s)) = v.short() {
        while s > 0 && n % 10 == 0 {
            (n, s) = (n / 10, s - 1);
        }
        return Dec::new(n, s);
    }
    let (n, s) = tidy(v.big(), v.scale());
    Dec::from_big(n, s)
}

// --- arithmetic ---

/// The quotient of two numbers that are not zero, if it is exact and short. This is only a faster way: `div` gives the
/// same number without it.
fn short_quotient(a: &Dec, b: &Dec) -> Option<Dec> {
    let ((n, s), (m, t)) = (a.short()?, b.short()?);
    let (mut q, mut rest) = (n / m, n % m);
    let mut scale = i64::from(s) - i64::from(t);
    while rest != 0 || scale < 0 {
        if scale >= SHORT_DECIMALS {
            return None;
        }
        // most numbers fit in 64 bits: their division is much faster
        let up = rest.checked_mul(STEP)?;
        let (d, r) = match (i64::try_from(up), i64::try_from(m)) {
            (Ok(up), Ok(m)) if m != -1 => ((up / m).into(), (up % m).into()),
            _ => (up / m, up % m),
        };
        q = q.checked_mul(STEP)?.checked_add(d)?;
        rest = r;
        scale += STEP_DECIMALS;
    }
    Some(Dec::new(q, u32::try_from(scale).ok()?))
}

/// Quotient cut at 38 decimals, plus one for each decimal the dividend has over the divisor.
pub fn div(a: impl Into<Dec>, b: impl Into<Dec>) -> Res<Dec> {
    let (a, b) = (a.into(), b.into());
    let nothing = a.is_zero();
    if b.is_zero() {
        return Err(Stop::Size);
    }
    if nothing {
        return Ok(Dec::new(0, 0));
    }
    let (s, t) = (a.scale(), b.scale());
    let scale = QUOTIENT_DECIMALS + s.saturating_sub(t);
    if let Some(q) = short_quotient(&a, &b) {
        return Ok(if q.scale() > scale { q.to_scale(scale) } else { q.padded(scale) });
    }
    let (n, m) = (a.big(), b.big());
    Ok(Dec::from_big(n * ten(scale + t - s) / m, scale)) // BigInt division cuts toward zero
}

/// A division in the argument of a FUNCTION: 0 by zero. `results`: 1 if `a` is itself the result of an operation, plus 2 if
/// `b` is; such an operand first loses the zeros that end its decimals.
pub fn argument_quotient(a: impl Into<Dec>, b: impl Into<Dec>, results: impl Into<Dec>) -> Res<Dec> {
    let (a, b, results) = (a.into(), b.into(), results.into().big());
    if b.is_zero() {
        return Ok(Dec::new(0, 0));
    }
    let of = |v: Dec, result: bool| if result { in_argument(v) } else { v };
    div(of(a, results.bit(0)), of(b, results.bit(1)))
}

/// REMAINDER of DIVIDE: `a - q * b`, with `q` cut to the decimals of the quotient field.
pub fn remainder(a: impl Into<Dec>, b: impl Into<Dec>, scale: u32) -> Res<Dec> {
    let (a, b) = (a.into(), b.into());
    let quotient = div(a.clone(), b.clone())?;
    let decimals = quotient.scale().min(scale);
    Ok(a - quotient.to_scale(decimals) * b)
}

/// `a ** b`, exact, for a whole exponent from 0 to 9999.
pub fn power(a: impl Into<Dec>, b: impl Into<Dec>) -> Res<Dec> {
    let (a, b) = (a.into(), b.into());
    if a.big().is_zero() && !b.big().is_zero() {
        return Ok(Dec::from_big(BigInt::zero(), 0)); // even for a negative or fractional exponent
    }
    let (e, t) = tidy(b.big(), b.scale());
    let e = match e.to_u32() {
        Some(e) if t == 0 && e <= MAX_EXPONENT => e,
        _ => return bad("exponent outside 0..9999 or not whole"),
    };
    let (n, s) = tidy(a.big(), a.scale());
    if e == 0 {
        return if n.is_zero() { bad("0 ** 0") } else { Ok(Dec::from_big(BigInt::one(), 0)) };
    }
    Ok(Dec::from_big(n.pow(e), s * e))
}

/// Square root rounded to 96 significant digits; 0 for a negative number.
///
/// Measured: the root is first cut to six 64-bit words, counted from the word that holds its
/// leading bit. That cut decides the last digit when it is close to a tie.
pub fn sqrt(v: impl Into<Dec>) -> Res<Dec> {
    let v = v.into();
    let (n, s) = (v.big(), v.scale());
    if !n.is_positive() {
        return Ok(Dec::from_big(BigInt::zero(), 0));
    }
    let (n, d) = (n.magnitude().clone(), ten(s).magnitude().clone());
    let mut up = 0; // words before the binary point
    while n >= &d << (2 * WORD * up) {
        up += 1;
    }
    let mut down = 0; // empty words after it
    while up == 0 && &n << (2 * WORD * (down + 1)) < d {
        down += 1;
    }
    let bits = WORD * (ROOT_WORDS + down).saturating_sub(up);
    let coarse = WORD * up.saturating_sub(ROOT_WORDS);
    let num = ((n << (2 * bits)) / (d << (2 * coarse))).sqrt() << coarse;
    let den = BigUint::one() << bits;
    let power = |k: usize| ten(k as u32).magnitude().clone();
    let whole = (&num / &den).to_string().len();
    if whole > ROOT_DIGITS {
        let unit = power(whole - ROOT_DIGITS);
        let root = near(&num, &(&den * &unit)) * unit;
        return Ok(Dec::from_big(root.into(), 0));
    }
    let mut k = ROOT_DIGITS - whole;
    let full = &den * power(ROOT_DIGITS);
    while &num * power(k + 1) < full {
        k += 1;
    }
    let (n, s) = tidy(near(&(num * power(k)), &den).into(), k as u32);
    Ok(Dec::from_big(n, s))
}

// --- rounding: the body of Dec::rounded ---

/// ROUNDED (nearest, ties away from zero) at `scale` decimals.
pub fn rounded(v: &Dec, scale: u32) -> Dec {
    if v.scale() <= scale {
        return v.clone();
    }
    if let Some((n, s)) = v.short() {
        if s <= scale {
            return v.to_scale(scale);
        }
        let Some(unit) = 10i128.checked_pow(s - scale) else {
            return Dec::new(0, scale); // the unit is over twice the largest `i128`
        };
        let (q, rest) = (n / unit, (n % unit).abs());
        return Dec::new(if rest >= unit - rest { q + n.signum() } else { q }, scale);
    }
    let n = v.big();
    let q = near(n.magnitude(), ten(v.scale() - scale).magnitude());
    let sign = if n.is_negative() { Sign::Minus } else { Sign::Plus };
    Dec::from_big(BigInt::from_biguint(sign, q), scale)
}

// --- DISPLAY ---

fn padded(mut d: Vec<u8>, width: usize) -> Vec<u8> {
    if d.len() < width {
        d.splice(0..0, std::iter::repeat(b'0').take(width - d.len()));
    }
    d
}

/// Digits `d` with the decimal point and the sign that DISPLAY shows for field `k`.
pub fn dress(k: &Num, d: Vec<u8>, negative: bool) -> Vec<u8> {
    let mut d = d;
    let scale = k.scale as usize;
    if scale > 0 {
        d = padded(d, scale);
        d.insert(d.len() - scale, b'.');
    }
    if k.signed {
        let at = if k.usage == Usage::SepT { d.len() } else { 0 };
        d.insert(at, if negative { b'-' } else { b'+' });
    }
    d
}

/// What DISPLAY prints for a numeric field holding the integer `v`.
pub fn show(k: &Num, v: i128) -> Res<Vec<u8>> {
    let digits = |n: u128, width| padded(n.to_string().into_bytes(), width);
    let n = v.unsigned_abs();
    match k.usage {
        Usage::Index => {
            let mut d = digits(n, INDEX_WIDTH);
            d.insert(0, if v < 0 { b'-' } else { b'+' });
            Ok(d)
        }
        Usage::Comp5 => {
            if k.scale > 0 {
                return bad("DISPLAY of a COMP-5 field with decimals");
            }
            let width = match k.size() {
                1 => 3,
                2 => 5,
                4 => 10,
                8 => 20,
                _ => return bad("COMP-5 field of unknown size"),
            };
            Ok(dress(k, digits(n, width), v < 0))
        }
        _ => {
            let kept = 10u128.checked_pow(k.digits).map_or(n, |m| n % m);
            // Measured on COMP fields: the minus sign goes when the digit above the kept ones is
            // zero too.
            let lost = 10u128.checked_pow(k.digits + 1).is_some_and(|m| n % m == 0);
            Ok(dress(k, digits(kept, k.digits as usize), v < 0 && !lost))
        }
    }
}

// --- FUNCTION RANDOM ---

/// Last 31 terms of the additive generator `x[i] = x[i-3] + x[i-31] mod 2^32`.
#[derive(Clone)]
pub struct Rand {
    x: [u32; 31],
    oldest: usize,
}

impl Rand {
    /// Generator after this seed, which must be below 2^31 - 1.
    fn seeded(seed: u64) -> Rand {
        let mut first = [0u32; 31];
        let mut v = seed.max(1);
        for x in first.iter_mut() {
            *x = v as u32;
            v = 16807 * v % RAND_MAX;
        }
        let mut g = Rand { x: first, oldest: 3 }; // terms 3..30, then 0, 1, 2 again
        for _ in 0..310 {
            g.step();
        }
        g
    }

    fn step(&mut self) -> u32 {
        let i = self.oldest;
        let v = self.x[(i + 28) % 31].wrapping_add(self.x[i]);
        self.x[i] = v;
        self.oldest = (i + 1) % 31;
        v
    }
}

/// Next integer of FUNCTION RANDOM, restarting the sequence when a seed is given.
/// `Ws::draw` calls it with its field `rand`, then stores the result with `put_int`.
pub fn next_random(state: &mut Option<Rand>, seed: Option<Dec>) -> Res<i128> {
    if let Some(seed) = seed {
        let whole = seed.big() / ten(seed.scale());
        let whole = if whole.is_negative() { Some(0) } else { whole.to_u64() };
        match whole {
            Some(n) if n < RAND_MAX => *state = Some(Rand::seeded(n)),
            _ => return bad("RANDOM seed too large"),
        }
    }
    let g = state.get_or_insert_with(|| Rand::seeded(1));
    Ok((g.step() >> 1) as i128)
}

/// `n / (2^31 - 1)` as the nearest binary64 number, written out exactly.
pub fn drawn(n: impl Into<Dec>) -> Res<Dec> {
    let n = n.into().big();
    if n.is_zero() {
        return Ok(Dec::from_big(n, 0));
    }
    let max = BigUint::from(RAND_MAX);
    let (mut m, mut e) = (n.magnitude().clone(), 0);
    while m < &max << 52u32 {
        m <<= 1u32;
        e += 1;
    }
    let (n, s) = tidy(BigInt::from(near(&m, &max) * BigUint::from(5u8).pow(e)), e);
    Ok(Dec::from_big(n, s))
}

// --- ASSIGN ---

/// File named by ASSIGN. It stops if GnuCOBOL would find the name of the file in an environment
/// variable. Two spellings of one path give the same text. A path that the model cannot place stops.
pub fn file_path(name: &[u8]) -> Res<PathBuf> {
    if name.iter().any(|c| !(b' '..=b'~').contains(c)) {
        return bad("file name with a character outside printable ASCII");
    }
    let text: String = name.iter().map(|&c| if c == b'\\' { '/' } else { c as char }).collect();
    let rooted = text.starts_with('/');
    if matches!(text.rsplit('/').next(), None | Some("" | "." | "..")) {
        return bad("path without a file name");
    }
    let first = text.split('/').next().filter(|p| !matches!(*p, "." | "..")).unwrap_or("").replace('.', "_");
    for v in [format!("DD_{first}"), format!("dd_{first}"), first.clone(), "COB_FILE_PATH".to_string()] {
        let asked = !rooted && (!first.is_empty() || v == "COB_FILE_PATH");
        if asked && std::env::var_os(&v).is_some_and(|x| !x.is_empty()) {
            return bad(format!("the environment variable {v} changes the name of the file {text}").leak());
        }
    }
    let parts: Vec<&str> = text.split('/').filter(|p| !matches!(*p, "" | ".")).collect();
    if parts.iter().any(|p| p.starts_with('$')) {
        return bad("path that an environment variable can change");
    }
    let climbs = parts.iter().take_while(|p| **p == "..").count();
    if parts[climbs..].contains(&"..") || (rooted && climbs > 0) {
        return bad("path with .. after its start");
    }
    if rooted && parts[0] == "dev" {
        return bad("device");
    }
    Ok(PathBuf::from(format!("{}{}", if rooted { "/" } else { "" }, parts.join("/"))))
}
