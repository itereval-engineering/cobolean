//! Functions on numbers and dates (arithmetic of COMPUTE, FUNCTION ...).
use crate::dec::{big10, Dec};
use crate::numbers;
use crate::rules;
use crate::value::*;
use crate::ws::Ws;
use num_bigint::BigInt;

type Out = Result<Dec, Stop>;

fn int(n: i128) -> Out {
    Ok(Dec::new(n, 0))
}

/// A count of digits given by the generator.
fn small(n: impl Into<Dec>) -> Res<u32> {
    match u32::try_from(integer(n)?) {
        Ok(n) if n <= 1000 => Ok(n),
        _ => bad("number of digits"),
    }
}

/// IBM: an intermediate quotient keeps a number of decimals known at compile time.
pub fn quotient(a: impl Into<Dec>, b: impl Into<Dec>, decimals: impl Into<Dec>) -> Out {
    let (a, b, d) = (a.into(), b.into(), small(decimals)?);
    if b.is_zero() {
        return Err(Stop::Size);
    }
    if let (Some(x), Some(y)) = (a.small(), b.small()) {
        let up = |n: i128, s: u32| 10i128.checked_pow(s).and_then(|p| n.checked_mul(p));
        if let (Some(x), Some(y)) = (up(x, d + b.scale()), up(y, a.scale())) {
            return Ok(Dec::new(x / y, d));
        }
    }
    Ok(Dec::from_big(a.big() * big10(d + b.scale()) / (b.big() * big10(a.scale())), d))
}

/// IBM: an intermediate result cut to a number of digits known at compile time.
pub fn cut(a: impl Into<Dec>, whole: impl Into<Dec>, decimals: impl Into<Dec>) -> Out {
    let (i, d) = (small(whole)?, small(decimals)?);
    let v = a.into().to_scale(d);
    if !v.below(i) {
        return bad("intermediate result too large");
    }
    Ok(v)
}

/// IBM: how far the floating-point number that stands for `a` can be from it. None for a small whole number, which it holds exactly.
pub fn float_error(a: impl Into<Dec>, digits: impl Into<Dec>) -> Out {
    let (a, digits) = (a.into(), small(digits)?);
    if (a.is_integer() || a.to_scale(0) == a) && a.below(digits + 2) {
        return int(0);
    }
    let positive = if a.sign() < 0 { -a } else { a };
    Ok(Dec::from_big(positive.big(), positive.scale() + digits))
}

/// IBM: the floating-point result `a`, known within `error`, rounded to `scale` decimals as it is stored.
pub fn settled(a: impl Into<Dec>, error: impl Into<Dec>, scale: impl Into<Dec>) -> Out {
    let (a, error, scale) = (a.into(), error.into(), small(scale)?);
    let low = (a.clone() - error.clone()).rounded(scale);
    if error.sign() < 0 || low != (a + error).rounded(scale) {
        return bad("floating-point result too close to the middle of two values of the field");
    }
    Ok(low)
}

/// IBM: the floating-point result `a`, known within `error`, whose sign must be sure.
pub fn certain(a: impl Into<Dec>, error: impl Into<Dec>) -> Out {
    let (a, error) = (a.into(), error.into());
    if !error.is_zero() && fabs(a.clone())? <= error {
        return bad("floating-point result too close to zero");
    }
    Ok(a)
}

/// IBM: FUNCTION SQRT, whose argument cannot be negative.
pub fn positive_root(a: impl Into<Dec>) -> Out {
    let a = a.into();
    if a.sign() < 0 {
        return bad("square root of a negative number");
    }
    numbers::sqrt(a)
}

/// What GnuCOBOL keeps of a computed value before it edits it: the digits that the compiler counts in the PICTURE.
pub fn as_picture(a: impl Into<Dec>, digits: impl Into<Dec>, decimals: impl Into<Dec>) -> Out {
    let (i, d) = (small(digits)?, small(decimals)?);
    Ok(rules::as_picture(&a.into(), i, d, false))
}

pub fn as_picture_rounded(a: impl Into<Dec>, digits: impl Into<Dec>, decimals: impl Into<Dec>) -> Out {
    let (i, d) = (small(digits)?, small(decimals)?);
    Ok(rules::as_picture(&a.into(), i, d, true))
}

/// `a`, which must have at most `digits` digits before the point.
pub fn within(a: impl Into<Dec>, digits: impl Into<Dec>) -> Out {
    let (a, digits) = (a.into(), small(digits)?);
    if !a.below(digits) {
        return bad(
            "number over its PICTURE, or not translated: a key of 0 in a RELATIVE file, a text not made of digits for a PICTURE with P",
        );
    }
    Ok(a)
}

/// `a`, which must be a whole number of at most `digits` digits, and not below zero unless `negative` is 1.
pub fn whole_within(a: impl Into<Dec>, digits: impl Into<Dec>, negative: impl Into<Dec>) -> Out {
    let (a, digits, negative) = (a.into(), small(digits)?, small(negative)?);
    let one = big10(a.scale());
    let whole = a.big() / &one;
    if &whole * &one != a.big() || whole.magnitude() >= big10(digits).magnitude() || negative == 0 && whole < BigInt::ZERO {
        return bad("number that the calculation of IBM could round");
    }
    Ok(Dec::from_big(whole, 0))
}

/// ROUNDED MODE: `a` with at most `scale` decimals; `mode`: `b"even"`, `b"near-zero"`, `b"away"`, `b"up"` or `b"down"`.
pub fn round_to<'a>(a: impl Into<Dec>, scale: impl Into<Dec>, mode: impl Into<Val<'a>>) -> Out {
    let (a, d, mode) = (a.into(), small(scale)?, mode.into().text()?);
    if a.raw().is_some() {
        return bad("number without digits");
    }
    if a.scale() <= d {
        return Ok(a);
    }
    let t = a.to_scale(d);
    let unit = Dec::new(1, d);
    let left = fabs(a.clone() - t.clone())?;
    let half = (left.clone() * 2).cmp(&unit);
    let odd = t.low_digits(1) % 2 == 1;
    let more = match &*mode {
        b"even" => half.is_gt() || half.is_eq() && odd,
        b"near-zero" => half.is_gt(),
        b"away" => !left.is_zero(),
        b"up" => !left.is_zero() && a.sign() > 0,
        b"down" => !left.is_zero() && a.sign() < 0,
        _ => return bad("rounding mode"),
    };
    Ok(match (more, a.sign() < 0) {
        (false, _) => t,
        (_, true) => t - unit,
        _ => t + unit,
    })
}

/// DIVIDE ... REMAINDER: a - q * b, with q truncated to the decimals of the quotient field.
pub fn remainder(a: impl Into<Dec>, b: impl Into<Dec>, scale: impl Into<Dec>) -> Out {
    numbers::remainder(a, b, small(scale)?)
}

fn pick(v: &[&dyn Arg], better: fn(&Dec, &Dec) -> bool) -> Out {
    let mut best: Option<Dec> = None;
    for x in v {
        let x = x.val().number()?;
        if x.raw().is_some() {
            return bad("number without digits");
        }
        if best.as_ref().is_none_or(|b| better(&x, b)) {
            best = Some(x);
        }
    }
    best.map_or_else(|| bad("arguments"), Ok)
}

pub fn fmax(v: &[&dyn Arg]) -> Out {
    pick(v, |x, best| x.cmp(best).is_gt())
}

pub fn fmin(v: &[&dyn Arg]) -> Out {
    pick(v, |x, best| x.cmp(best).is_lt())
}

/// The integer part, towards zero.
pub fn intpart(a: impl Into<Dec>) -> Out {
    Ok(a.into().to_scale(0))
}

pub fn floor(a: impl Into<Dec>) -> Out {
    let a = a.into();
    let t = a.to_scale(0);
    Ok(if a < t { t - 1 } else { t })
}

pub fn fabs(a: impl Into<Dec>) -> Out {
    let a = a.into();
    Ok(if a.sign() < 0 { -a } else { a })
}

fn whole_division(a: Dec, b: Dec, scaled: &'static str, zero: &'static str) -> Res<(BigInt, BigInt)> {
    if !a.is_integer() || !b.is_integer() {
        return bad(scaled);
    }
    if b.is_zero() {
        return bad(zero);
    }
    Ok((a.big(), b.big()))
}

pub fn fmod(a: impl Into<Dec>, b: impl Into<Dec>) -> Out {
    let (x, y) = whole_division(a.into(), b.into(), "MOD of decimals", "MOD by zero")?;
    let r = Dec::from_big(&x % &y, 0);
    let y = Dec::from_big(y, 0);
    Ok(if r.sign() * y.sign() < 0 { r + y } else { r })
}

pub fn frem(a: impl Into<Dec>, b: impl Into<Dec>) -> Out {
    let (x, y) = whole_division(a.into(), b.into(), "REM of decimals", "REM by zero")?;
    Ok(Dec::from_big(x % y, 0))
}

// -- dates: days from 1601-01-01, which is day 1
fn leap(y: i128) -> bool {
    y % 4 == 0 && y % 100 != 0 || y % 400 == 0
}

fn days_before(y: i128) -> i128 {
    let p = y - 1601;
    365 * p + p / 4 - p / 100 + p / 400
}

fn month_days(y: i128) -> [i128; 12] {
    [31, if leap(y) { 29 } else { 28 }, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
}

fn wrong_date(n: i128) -> i128 {
    let (y, m, d) = (n / 10000, n / 100 % 100, n % 100);
    if !(1601..=9999).contains(&y) {
        1
    } else if !(1..=12).contains(&m) {
        2
    } else if d < 1 || d > month_days(y)[m as usize - 1] {
        3
    } else {
        0
    }
}

/// FUNCTION TEST-DATE-YYYYMMDD: 0, or 1, 2, 3 for a wrong year, month, day.
pub fn test_date(n: impl Into<Dec>) -> Out {
    int(wrong_date(integer(n)?))
}

pub fn integer_of_date(n: impl Into<Dec>) -> Out {
    let n = integer(n)?;
    if wrong_date(n) != 0 {
        return int(0);
    }
    let (y, m, d) = (n / 10000, n / 100 % 100, n % 100);
    int(days_before(y) + month_days(y)[..m as usize - 1].iter().sum::<i128>() + d)
}

/// The number of the day of a date YYYYDDD, 0 if there is no such day.
pub fn integer_of_day(n: impl Into<Dec>) -> Out {
    let n = integer(n)?;
    let (y, d) = (n.div_euclid(1000), n.rem_euclid(1000));
    int(if !(1601..=9999).contains(&y) || d < 1 || d > 365 + i128::from(leap(y)) { 0 } else { days_before(y) + d })
}

pub fn date_of_integer(n: impl Into<Dec>) -> Out {
    let n = integer(n)?;
    if n < 1 || n > days_before(10000) {
        return int(0);
    }
    let mut y = 1601 + (n - 1) / 366;
    while days_before(y + 1) < n {
        y += 1;
    }
    let (mut m, mut d) = (1, n - days_before(y));
    for l in month_days(y) {
        if d <= l {
            break;
        }
        (m, d) = (m + 1, d - l);
    }
    int(y * 10000 + m * 100 + d)
}

impl Ws {
    /// FUNCTION RANDOM: the next integer; `seed` starts another series.
    pub fn draw<'a>(&mut self, l: Loc, seed: impl Into<Val<'a>>) -> Result<bool, Stop> {
        let seed = match seed.into() {
            Val::None => None,
            v => Some(v.number()?),
        };
        let n = numbers::next_random(&mut self.rand, seed)?;
        self.put_int(l, n)?;
        Ok(true)
    }
}
