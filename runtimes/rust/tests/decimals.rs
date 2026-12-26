//! The numbers of the library against a plain calculation with integers of any size: same value and same number of decimals.
use cobol::{div, in_argument, remainder, Dec};
use num_bigint::{BigInt, Sign};
use num_traits::{Signed, Zero};

const CHAINS: u32 = 20_000;
const LENGTH: u32 = 6;
const LONGEST: usize = 150;

fn ten(k: u32) -> BigInt {
    BigInt::from(10).pow(k)
}

struct Random(u64);

impl Random {
    fn below(&mut self, n: u64) -> u64 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 7;
        self.0 ^= self.0 << 17;
        (self.0 >> 11) % n
    }

    /// Often a divisor that ends the decimals early, zero, a power of ten or the largest coefficient.
    fn number(&mut self) -> (i128, u32) {
        let coef = match self.below(8) {
            0 => self.below(3).into(),
            1 => 10i128.pow(self.below(39) as u32),
            2 => i128::MAX - i128::from(self.below(2)),
            3 | 4 => [2, 3, 5, 7, 8, 12, 125, 360, 365, 1000][self.below(10) as usize],
            _ => i128::from(self.below(1 << 53)) * 10i128.pow(self.below(22) as u32),
        };
        (if self.below(3) == 0 { -coef } else { coef }, self.below(13) as u32)
    }
}

/// `n / 10^s`
type Plain = (BigInt, u32);

fn at((n, s): &Plain, scale: u32) -> BigInt {
    if scale >= *s {
        n * ten(scale - s)
    } else {
        n / ten(s - scale)
    }
}

fn plain_div(a: &Plain, b: &Plain) -> Plain {
    if a.0.is_zero() {
        return (BigInt::zero(), 0);
    }
    let scale = 38 + a.1.saturating_sub(b.1);
    (&a.0 * ten(scale + b.1 - a.1) / &b.0, scale)
}

fn plain_sub(a: &Plain, b: &Plain) -> Plain {
    let scale = a.1.max(b.1);
    (at(a, scale) - at(b, scale), scale)
}

fn plain_rounded(a: &Plain, scale: u32) -> Plain {
    if a.1 <= scale {
        return a.clone();
    }
    let unit = ten(a.1 - scale);
    let q: BigInt = (a.0.abs() * 2 + &unit) / (&unit * 2);
    (if a.0.sign() == Sign::Minus { -q } else { q }, scale)
}

fn plain_tidy(a: &Plain) -> Plain {
    let (mut n, mut s) = a.clone();
    while s > 0 && (&n % 10u8).is_zero() {
        n /= 10u8;
        s -= 1;
    }
    (n, s)
}

fn step(op: u64, x: Dec, a: &Plain, (c, s): (i128, u32)) -> (Dec, Plain) {
    let (y, b) = (Dec::new(c, s), (BigInt::from(c), s));
    match op {
        0 => (x + y, plain_sub(a, &(-b.0, s))),
        1 => (x - y, plain_sub(a, &b)),
        2 => (x * y, (&a.0 * b.0, a.1 + s)),
        3 => (x.to_scale(s), (at(a, s), s)),
        4 => (x.rounded(s), plain_rounded(a, s)),
        5 => (in_argument(x), plain_tidy(a)),
        6 => (-x, (-&a.0, a.1)),
        _ if c == 0 => {
            assert!(div(x.clone(), y).is_err());
            (x, a.clone())
        }
        7 => {
            let q = plain_div(a, &b);
            let q = if q.1 > 2 { (at(&q, 2), 2) } else { q };
            let rest = plain_sub(a, &(&q.0 * b.0, q.1 + s));
            (remainder(x, y, 2).unwrap_or_else(|_| panic!("remainder")), rest)
        }
        _ => (div(x, y).unwrap_or_else(|_| panic!("division")), plain_div(a, &b)),
    }
}

#[test]
fn same_numbers_as_a_plain_calculation() {
    let mut random = Random(1959);
    for _ in 0..CHAINS {
        let (c, s) = random.number();
        let (mut x, mut a) = (Dec::new(c, s), (BigInt::from(c), s));
        for _ in 0..LENGTH {
            let (op, y) = (random.below(12), random.number());
            (x, a) = step(op, x, &a, y);
            assert_eq!((x.big(), x.scale()), a, "operation {op} with {y:?}");
            let small = i128::try_from(&a.0).ok().filter(|n| *n != i128::MIN); // the smallest i128 has no opposite
            assert_eq!(x.small(), small);
            assert_eq!(x.abs_digits(), a.0.abs().to_string().into_bytes());
            assert_eq!(x.cmp(&Dec::new(y.0, y.1)), plain_sub(&a, &(y.0.into(), y.1)).0.cmp(&BigInt::zero()));
            if x.abs_digits().len() > LONGEST {
                break;
            }
        }
    }
}
