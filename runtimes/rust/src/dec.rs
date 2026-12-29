//! An exact decimal number: coefficient * 10^-scale, in an `i128` while it fits, else in a `BigInt`.
//!
//! Twin of `V.num v s` in Cobol/Runtime.lean. A number of scale 0 is an integer (subscripts, lengths...).
//! The zeros that end a quotient of 38 decimals are counted, not written: the coefficient stays in an `i128`.
use crate::numbers;
use crate::raw::{stop, Raw};
use num_bigint::{BigInt, Sign};
use num_traits::{Signed, ToPrimitive};
use std::cmp::Ordering;
use std::ops::{Add, Mul, Neg, Sub};
use std::sync::LazyLock;

/// `Small` never holds `i128::MIN`, so that its opposite always exists.
#[derive(Clone, Debug)]
enum Coef {
    Small(i128),
    Big(BigInt),
    /// The bytes of a field that are not digits: the operators and the comparisons know them, the rest stops.
    Bytes(Box<Raw>),
}
use Coef::{Big, Bytes, Small};

const NO_DIGITS: &str = "number without digits";

/// The number is `coef * 10^-kept`; `scale - kept` more decimals are zeros. `kept <= scale`.
#[derive(Clone, Debug)]
pub struct Dec {
    coef: Coef,
    kept: u32,
    scale: u32,
}

/// A number as it is written in the source, if it has at most 38 digits.
#[doc(hidden)]
pub const fn parse_small(s: &str) -> Option<(i128, u32)> {
    let s = s.as_bytes();
    let (mut i, mut coef, mut scale) = (0, 0i128, 0);
    let (mut negative, mut point, mut digits) = (false, false, false);
    while i < s.len() {
        match s[i] {
            b' ' if !digits && !point => (),
            b'+' | b'-' if !digits && !point && !negative => negative = s[i] == b'-',
            b'.' if !point => point = true,
            c @ b'0'..=b'9' => {
                digits = true;
                scale += point as u32;
                match coef.checked_mul(10) {
                    Some(v) if v <= i128::MAX - 9 => coef = v + (c - b'0') as i128,
                    _ => return None,
                }
            }
            _ => return None,
        }
        i += 1;
    }
    if !digits {
        return None;
    }
    Some((if negative { -coef } else { coef }, scale))
}

/// A number of any size, as it is written: `dec!(3.25)`, `dec!(-5)`. Its scale is the number of digits after the point.
#[macro_export]
macro_rules! dec {
    ($($t:tt)+) => {{
        const SMALL: Option<(i128, u32)> = $crate::parse_small(stringify!($($t)+));
        match SMALL {
            Some((coef, scale)) => $crate::Dec::new(coef, scale),
            None => $crate::Dec::parse(stringify!($($t)+)),
        }
    }};
}

fn pow10(n: u32) -> Option<i128> {
    10i128.checked_pow(n)
}

static POWERS: LazyLock<Vec<BigInt>> = LazyLock::new(|| (0..128).map(|n| BigInt::from(10).pow(n)).collect());

pub(crate) fn big10(n: u32) -> BigInt {
    POWERS.get(n as usize).cloned().unwrap_or_else(|| BigInt::from(10).pow(n))
}

impl Dec {
    pub fn new(coef: i128, scale: u32) -> Dec {
        Dec { coef: if coef == i128::MIN { Big(coef.into()) } else { Small(coef) }, kept: scale, scale }
    }

    pub fn from_big(coef: BigInt, scale: u32) -> Dec {
        match coef.to_i128() {
            Some(c) => Dec::new(c, scale),
            None => Dec { coef: Big(coef), kept: scale, scale },
        }
    }

    pub(crate) fn from_raw(r: Raw) -> Dec {
        Dec { kept: r.scale.into(), scale: r.scale.into(), coef: Bytes(Box::new(r)) }
    }

    pub(crate) fn raw(&self) -> Option<Raw> {
        match &self.coef {
            Bytes(r) => Some(**r),
            _ => None,
        }
    }

    /// The sign, the decimals and the bytes of a field that holds no number.
    pub fn without_digits(&self) -> Option<(bool, u32, Vec<u8>)> {
        self.raw().map(|r| (r.signed, r.scale.into(), r.bytes().to_vec()))
    }

    /// The number to which `o` is added. ADD of 0 leaves the bytes as they are, COMPUTE does not.
    fn augend(self, o: &Dec) -> Dec {
        if matches!(self.coef, Bytes(_)) && o.raw().is_none() && o.is_zero() {
            stop("0 added to a number without digits");
        }
        self.amount()
    }

    /// A COMP-3 field without a sign as the number that it is for everything but ADD.
    pub(crate) fn settled(self) -> Dec {
        match self.coef {
            Bytes(ref r) if r.packed() => self.amount(),
            _ => self,
        }
    }

    /// The number that a calculation reads.
    fn amount(self) -> Dec {
        match self.coef {
            Bytes(r) => r.calculated(),
            _ => self,
        }
    }

    /// The same number with zeros after its decimals, up to `scale` of them.
    pub(crate) fn padded(self, scale: u32) -> Dec {
        Dec { scale: scale.max(self.kept), ..self }
    }

    /// For `dec!`: a literal too large for `parse_small`.
    #[doc(hidden)]
    pub fn parse(s: &str) -> Dec {
        let s = s.replace(' ', "");
        let scale = s.split_once('.').map_or(0, |(_, d)| d.len());
        match s.replace('.', "").parse() {
            Ok(coef) => Dec::from_big(coef, scale as u32),
            Err(_) => panic!("dec!({s}): not a number"),
        }
    }

    /// The number of decimals.
    pub fn scale(&self) -> u32 {
        self.scale
    }

    /// The coefficient, whatever its size.
    pub fn big(&self) -> BigInt {
        self.up_big(self.scale)
    }

    /// The coefficient if it is small.
    pub fn small(&self) -> Option<i128> {
        self.up_small(self.scale)
    }

    /// The coefficient without the zeros that are only counted, if it is small, and its number of decimals.
    pub(crate) fn short(&self) -> Option<(i128, u32)> {
        match self.coef {
            Small(c) => Some((c, self.kept)),
            Big(_) => None,
            Bytes(_) => stop(NO_DIGITS),
        }
    }

    /// Has the number at most `digits` digits before the point?
    pub(crate) fn below(&self, digits: u32) -> bool {
        match (&self.coef, 10u128.checked_pow(digits + self.kept)) {
            (Small(c), p) => p.is_none_or(|p| c.unsigned_abs() < p),
            (Big(b), _) => b.magnitude() < big10(digits + self.kept).magnitude(),
            (Bytes(_), _) => stop(NO_DIGITS),
        }
    }

    pub fn is_integer(&self) -> bool {
        self.scale() == 0
    }

    /// -1, 0 or 1.
    pub fn sign(&self) -> i32 {
        match &self.coef {
            Small(c) => c.signum() as i32,
            Big(b) => match b.sign() {
                Sign::Minus => -1,
                Sign::NoSign => 0,
                Sign::Plus => 1,
            },
            Bytes(_) => stop(NO_DIGITS),
        }
    }

    pub fn is_zero(&self) -> bool {
        self.sign() == 0
    }

    /// The coefficient at a scale that is not smaller than `kept`.
    fn up_small(&self, scale: u32) -> Option<i128> {
        match self.coef {
            Small(c) if scale == self.kept || c == 0 => Some(c),
            Small(c) => c.checked_mul(pow10(scale - self.kept)?).filter(|c| *c != i128::MIN),
            Big(_) => None,
            Bytes(_) => stop(NO_DIGITS),
        }
    }

    fn up_big(&self, scale: u32) -> BigInt {
        let coef = match &self.coef {
            Small(c) => (*c).into(),
            Big(b) => b.clone(),
            Bytes(_) => stop(NO_DIGITS),
        };
        if scale == self.kept {
            coef
        } else {
            coef * big10(scale - self.kept)
        }
    }

    /// `shift` of the model: the same number at another scale, extra decimals dropped.
    pub fn to_scale(&self, scale: u32) -> Dec {
        if scale >= self.kept {
            return match self.up_small(scale) {
                Some(c) => Dec::new(c, scale),
                None => Dec::from_big(self.up_big(scale), scale),
            };
        }
        let drop = self.kept - scale;
        match &self.coef {
            Small(c) => Dec::new(pow10(drop).map_or(0, |p| c / p), scale), // 10^drop > |c| when it overflows
            Big(b) => Dec::from_big(b / big10(drop), scale),
            Bytes(_) => stop(NO_DIGITS),
        }
    }

    /// ROUNDED: nearest, ties away from zero.
    pub fn rounded(&self, scale: u32) -> Dec {
        numbers::rounded(self, scale)
    }

    /// `|coefficient| mod 10^digits`, for at most 38 digits.
    pub fn low_digits(&self, digits: u32) -> u128 {
        match (self.small(), 10u128.checked_pow(digits)) {
            (Some(c), Some(p)) => c.unsigned_abs() % p,
            (Some(c), None) => c.unsigned_abs(),
            (None, _) => (self.big().abs() % big10(digits)).to_u128().unwrap_or_else(|| unreachable!("38 digits fit")),
        }
    }

    /// The absolute value of the coefficient in decimal.
    pub fn abs_digits(&self) -> Vec<u8> {
        match self.small() {
            Some(c) => c.unsigned_abs().to_string(),
            None => self.big().magnitude().to_string(),
        }
        .into_bytes()
    }

    fn combine(&self, o: &Dec, small: fn(i128, i128) -> Option<i128>, big: fn(BigInt, BigInt) -> BigInt) -> Dec {
        let (kept, scale) = (self.kept.max(o.kept), self.scale.max(o.scale));
        if let (Some(a), Some(b)) = (self.up_small(kept), o.up_small(kept)) {
            if let Some(c) = small(a, b) {
                return Dec::new(c, kept).padded(scale);
            }
        }
        Dec::from_big(big(self.up_big(kept), o.up_big(kept)), kept).padded(scale)
    }
}

impl From<i64> for Dec {
    fn from(v: i64) -> Dec {
        Dec::new(v.into(), 0)
    }
}

impl Add for Dec {
    type Output = Dec;
    fn add(self, o: Dec) -> Dec {
        let o = o.settled();
        if self.raw().is_some_and(|r| r.unsure_with(&o.clone().amount())) {
            stop("a whole number added to packed data without a sign");
        }
        self.augend(&o).combine(&o.amount(), i128::checked_add, |a, b| a + b)
    }
}
impl Sub for Dec {
    type Output = Dec;
    fn sub(self, o: Dec) -> Dec {
        let o = o.settled();
        self.augend(&o).combine(&o.amount(), i128::checked_sub, |a, b| a - b)
    }
}
impl Mul for Dec {
    type Output = Dec;
    fn mul(self, o: Dec) -> Dec {
        let (a, o) = (self.amount(), o.amount());
        let (kept, scale) = (a.kept + o.kept, a.scale + o.scale);
        if let (Small(x), Small(y)) = (&a.coef, &o.coef) {
            if let Some(c) = x.checked_mul(*y) {
                return Dec::new(c, kept).padded(scale);
            }
        }
        Dec::from_big(a.up_big(a.kept) * o.up_big(o.kept), kept).padded(scale)
    }
}
impl Neg for Dec {
    type Output = Dec;
    fn neg(self) -> Dec {
        let a = self.amount();
        let n = match a.coef {
            Small(c) => Dec::new(-c, a.kept),
            Big(b) => Dec::from_big(-b, a.kept),
            Bytes(_) => stop(NO_DIGITS),
        };
        n.padded(a.scale)
    }
}
impl Add<i64> for Dec {
    type Output = Dec;
    fn add(self, o: i64) -> Dec {
        self + Dec::from(o)
    }
}
impl Sub<i64> for Dec {
    type Output = Dec;
    fn sub(self, o: i64) -> Dec {
        self - Dec::from(o)
    }
}
impl Mul<i64> for Dec {
    type Output = Dec;
    fn mul(self, o: i64) -> Dec {
        self * Dec::from(o)
    }
}

impl Dec {
    /// The comparisons of the program. `equal`: only whether the numbers are equal.
    fn order(&self, o: &Dec, equal: bool) -> Ordering {
        match (&self.coef, &o.coef) {
            (Bytes(a), _) => a.order(o, equal),
            (_, Bytes(b)) => b.order(self, equal).reverse(),
            _ => self.cmp(o),
        }
    }
}

/// By value: 1.0 equals 1.
impl PartialEq for Dec {
    fn eq(&self, o: &Dec) -> bool {
        self.order(o, true) == Ordering::Equal
    }
}
impl Eq for Dec {}
/// The comparisons of the library: they stop on a number without digits.
impl Ord for Dec {
    fn cmp(&self, o: &Dec) -> Ordering {
        let kept = self.kept.max(o.kept);
        match (self.up_small(kept), o.up_small(kept)) {
            (Some(a), Some(b)) => a.cmp(&b),
            _ => self.up_big(kept).cmp(&o.up_big(kept)),
        }
    }
}
/// `<` is a comparison of the program, `cmp` one of the library.
#[allow(clippy::non_canonical_partial_ord_impl)]
impl PartialOrd for Dec {
    fn partial_cmp(&self, o: &Dec) -> Option<Ordering> {
        Some(self.order(o, false))
    }
}
impl PartialEq<i64> for Dec {
    fn eq(&self, o: &i64) -> bool {
        self.eq(&Dec::from(*o))
    }
}
impl PartialOrd<i64> for Dec {
    fn partial_cmp(&self, o: &i64) -> Option<Ordering> {
        self.partial_cmp(&Dec::from(*o))
    }
}
