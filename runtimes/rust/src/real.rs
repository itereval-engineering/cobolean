//! EXP, LOG and the functions of an angle, as GnuCOBOL gives them (lean/Cobol/Real.lean): the true value, cut to six 64-bit words as a
//! square root is, then rounded to 96 digits. A number is a whole number of 2 ** -1280, and each step is cut to it.
use crate::dec::{big10 as ten, Dec};
use crate::numbers::in_argument;
use crate::value::{bad, Res, Val};
use num_bigint::{BigInt, BigUint, Sign};
use num_traits::{Signed, ToPrimitive, Zero};

const WORD: u64 = 64;
const WORDS: u64 = 6;
const BITS: u64 = 20 * WORD;
const DIGITS: usize = 96;
/// EXP and EXP10: the largest power of e that was compared.
const LARGEST: u32 = 200;
/// Units of the last word; 5 were seen.
const DOUBT: u32 = 16;

fn whole(n: u32) -> BigInt {
    BigInt::from(n) << BITS
}

/// `y` with the sign of `x`.
fn signed(x: &BigInt, y: BigInt) -> BigInt {
    if x.is_negative() {
        -y
    } else {
        y
    }
}

/// Cut toward zero, `y` not below 0.
fn product(x: &BigInt, y: &BigInt) -> BigInt {
    signed(x, (x.abs() * y) >> BITS)
}

/// Cut toward zero.
fn ratio(x: &BigInt, y: &BigInt) -> BigInt {
    (x << BITS) / y
}

/// `x - x ** 3 / 3 + x ** 5 / 5 ...`, or with + only.
fn atan_series(x: &BigInt, alternate: bool) -> BigInt {
    let square = product(x, x);
    let (mut total, mut term, mut n, mut minus) = (x.clone(), x.clone(), 1u32, false);
    while !term.is_zero() {
        term = product(&term, &square);
        n += 2;
        minus = alternate && !minus;
        if minus {
            total -= &term / n;
        } else {
            total += &term / n;
        }
    }
    total
}

fn pi() -> BigInt {
    atan_series(&(whole(1) / 5), true) * 16 - atan_series(&(whole(1) / 239), true) * 4
}

/// The logarithm of `x > 0`: `x` is `2 ** k (1 - z) / (1 + z)`.
fn log(x: &BigInt) -> BigInt {
    let (size, one) = (x.bits(), whole(1));
    let m = (x >> size.saturating_sub(BITS)) << BITS.saturating_sub(size);
    let z = ratio(&(&one - &m), &(&one + &m));
    let k = BigInt::from(size) - BigInt::from(BITS);
    atan_series(&(one / 3), false) * 2 * k - atan_series(&z, false) * 2
}

/// The power of e: of `x / 2 ** 16`, squared 16 times.
fn exp(x: &BigInt) -> BigInt {
    let y: BigInt = x.abs() >> 16;
    let (mut total, mut term, mut k) = (whole(1), whole(1), 0u32);
    while !term.is_zero() {
        k += 1;
        term = product(&term, &y) / k;
        total += &term;
    }
    for _ in 0..16 {
        total = product(&total, &total);
    }
    if x.is_negative() {
        ratio(&whole(1), &total)
    } else {
        total
    }
}

fn sin_cos(x: &BigInt) -> (BigInt, BigInt) {
    let half: BigInt = pi() / 2;
    let r = x.abs() % &half;
    // the terms of the power of e, by the rest of their rank by 4
    let mut sums = [BigInt::zero(), BigInt::zero(), BigInt::zero(), BigInt::zero()];
    let (mut term, mut k) = (whole(1), 0u32);
    while !term.is_zero() {
        sums[k as usize % 4] += &term;
        k += 1;
        term = product(&term, &r) / k;
    }
    let [a, b, c, d] = sums;
    let (c, s) = (a - c, b - d);
    let (s, c) = match (x.abs() / half % 4u32).to_u32() {
        Some(0) => (s, c),
        Some(1) => (c, -s),
        Some(2) => (-s, -c),
        _ => (-c, s),
    };
    (signed(x, s), c)
}

/// The arc tangent of `x >= 0`, whose half has the tangent `x / (1 + sqrt(1 + x ** 2))`.
fn atan(x: &BigInt) -> BigInt {
    let one = whole(1);
    if x > &one {
        return pi() / 2 - atan(&ratio(&one, x));
    }
    let halved = |x: BigInt| ratio(&x, &(&one + ((&one << BITS) + &x * &x).sqrt()));
    atan_series(&halved(halved(x.clone())), true) * 4
}

/// The arc sine of `x`, from -1 to 1.
fn arc(x: &BigInt) -> BigInt {
    let other = ((whole(1) << BITS) - x * x).sqrt();
    signed(x, if other.is_zero() { pi() / 2 } else { atan(&ratio(&x.abs(), &other)) })
}

/// The number, to 96 digits, cut to six words before. Below `2 ** -60` and above `2 ** 127`, GnuCOBOL can be a few units of the last
/// word away. This shows when the first word is nearly empty: the program then stops.
fn digits(x: &BigInt) -> Res<Dec> {
    let size = x.bits();
    if size == 0 {
        return Ok(Dec::new(0, 0));
    }
    let Some(drop) = size.div_ceil(WORD).checked_sub(WORDS) else {
        return bad("result of a function too close to zero");
    };
    let places = BITS - drop * WORD;
    let num: BigUint = x.magnitude() >> (drop * WORD);
    let power = |k: usize| ten(k as u32).magnitude().clone();
    let mut k = DIGITS - (&num >> places).to_string().len(); // decimals to keep, one too few below 0.1
    let full = power(DIGITS) << places;
    while &num * power(k + 1) < full {
        k += 1;
    }
    let near = |num: BigUint| ((num * power(k) << 1u32) + (BigUint::from(1u32) << places)) >> (places + 1);
    if !(BITS - 59..=BITS + 127).contains(&size) && near(&num - DOUBT) != near(&num + DOUBT) {
        return bad("last digit of a function");
    }
    let sign = if x.is_negative() { Sign::Minus } else { Sign::Plus };
    Ok(in_argument(Dec::from_big(BigInt::from_biguint(sign, near(num)), k as u32)))
}

fn power(x: &BigInt) -> Res<Dec> {
    if x.abs() > whole(LARGEST) {
        return bad("power of e above 200");
    }
    digits(&exp(x))
}

/// EXP, EXP10, LOG, LOG10, SIN, COS, TAN, ASIN, ACOS and ATAN, by their name. 0 where the function has no value.
pub fn real_function<'a>(a: impl Into<Dec>, name: impl Into<Val<'a>>) -> Res<Dec> {
    let (a, name) = (a.into(), name.into().text()?);
    if a.raw().is_some() {
        return bad("number without digits");
    }
    let x: BigInt = (a.big() << BITS) / ten(a.scale());
    let inside = x.abs() <= whole(1);
    let log_10 = || log(&whole(10));
    match &name[..] {
        b"EXP" => power(&x),
        b"EXP10" => power(&product(&x, &log_10())),
        b"LOG" | b"LOG10" if !x.is_positive() => Ok(Dec::new(0, 0)),
        b"LOG" => digits(&log(&x)),
        b"LOG10" => digits(&ratio(&log(&x), &log_10())),
        b"SIN" => digits(&sin_cos(&x).0),
        b"COS" => digits(&sin_cos(&x).1),
        b"TAN" => {
            let (s, c) = sin_cos(&x);
            digits(&ratio(&s, &c))
        }
        b"ATAN" => digits(&signed(&x, atan(&x.abs()))),
        b"ASIN" | b"ACOS" if !inside => Ok(Dec::new(0, 0)),
        b"ASIN" => digits(&arc(&x)),
        b"ACOS" => digits(&(pi() / 2 - arc(&x))),
        _ => bad("unknown function"),
    }
}
