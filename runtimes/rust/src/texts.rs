//! Functions on characters: comparison, reference modification, conversion of texts to numbers.
use crate::dec::Dec;
use crate::ebcdic::{of_ebcdic, to_ebcdic};
use crate::edit::swap_point;
use crate::num::{self, differs};
use crate::raw::{raw, unsigned_packed};
use crate::rules;
use crate::value::*;
use crate::ws::Ws;
use std::borrow::Cow;
use std::cmp::Ordering;
use std::sync::atomic::{AtomicBool, Ordering::Relaxed};

type Text = Result<Vec<u8>, Stop>;
type Number = Result<Dec, Stop>;
type Bool = Result<bool, Stop>;

fn count(n: usize) -> Number {
    Ok(Dec::new(n as i128, 0))
}

/// Characters, the shorter side padded with spaces: -1, 0, 1.
fn compare_in(a: Val, b: Val, order: fn(u8) -> u8) -> Number {
    let (a, b): (Cow<[u8]>, Cow<[u8]>) = match (a, b) {
        (Val::Fill(_), Val::Fill(_)) => return bad("two figurative constants"),
        (Val::Text(a), b @ Val::Fill(_)) => {
            let b = fitted(&b, a.len())?;
            (a, b.into())
        }
        (a @ Val::Fill(_), Val::Text(b)) => (fitted(&a, b.len())?.into(), b),
        (Val::Text(a), Val::Text(b)) => (a, b),
        _ => return bad("text expected"),
    };
    let n = a.len().min(b.len());
    let mut r = Ordering::Equal;
    if let Some(i) = (0..n).find(|i| a[*i] != b[*i]) {
        r = order(a[i]).cmp(&order(b[i]));
    } else {
        for (x, y) in a[n..].iter().map(|x| (*x, b' ')).chain(b[n..].iter().map(|y| (b' ', *y))) {
            if x != y {
                r = order(x).cmp(&order(y));
                break;
            }
        }
    }
    Ok(Dec::from(r as i64))
}

pub fn compare<'a, 'b>(a: impl Into<Val<'a>>, b: impl Into<Val<'b>>) -> Number {
    compare_in(a.into(), b.into(), |c| c)
}

/// `compare` in the EBCDIC order.
pub fn compare_ebcdic<'a, 'b>(a: impl Into<Val<'a>>, b: impl Into<Val<'b>>) -> Number {
    compare_in(a.into(), b.into(), to_ebcdic)
}

/// Does the program follow IBM Enterprise COBOL? It has one mode.
pub(crate) static IBM: AtomicBool = AtomicBool::new(false);

/// The range of the characters start..start+length-1, counted from 1, among `size`. GnuCOBOL touches no character if the length is 0.
pub(crate) fn part_range(size: usize, start: Dec, length: Dec) -> Res<std::ops::Range<usize>> {
    let (a, n) = (integer(start)?, integer(length)?);
    let size = size as i128;
    if a < 1 || n < i128::from(IBM.load(Relaxed)) || a > size + 1 || n > size || a - 1 + n > size {
        return bad("reference modification out of range");
    }
    Ok(a as usize - 1..(a - 1 + n) as usize)
}

/// Reference modification s(start:length).
pub fn part<'a>(s: impl Into<Val<'a>>, start: impl Into<Dec>, length: impl Into<Dec>) -> Text {
    let s = s.into().text()?;
    Ok(s[part_range(s.len(), start.into(), length.into())?].to_vec())
}

/// `s` once `v` is moved to s(start:length).
pub fn overlay<'a, 'b>(s: impl Into<Val<'a>>, start: impl Into<Dec>, length: impl Into<Dec>, v: impl Into<Val<'b>>) -> Text {
    let mut s = s.into().text()?.into_owned();
    let r = part_range(s.len(), start.into(), length.into())?;
    fit(&v.into(), &mut s[r], false)?;
    Ok(s)
}

/// The argument of a function whose result is a text. With a figurative constant, GnuCOBOL gives another figurative constant.
fn plain<'a>(s: impl Into<Val<'a>>) -> Res<Cow<'a, [u8]>> {
    let s = s.into();
    let figurative = matches!(s, Val::Fill(_));
    let t = s.pattern()?;
    if figurative && *t != *b" " {
        return differs!("text function of a figurative constant");
    }
    Ok(t)
}

/// SPECIAL-NAMES CLASS: all the characters are among `chars`.
pub fn is_class<'a, 'b>(s: impl Into<Val<'a>>, chars: impl Into<Val<'b>>) -> Bool {
    let (s, chars) = (s.into().pattern()?, chars.into().text()?);
    Ok(s.iter().all(|c| chars.contains(c)))
}

/// MOVE to an alphanumeric-edited field: `mask` is its picture, where B, 0 and / are inserted.
pub fn edit_text<'a, 'b>(v: impl Into<Val<'a>>, mask: impl Into<Val<'b>>) -> Text {
    let mask = mask.into().text()?;
    let mut s = fitted(&v.into(), mask.iter().filter(|c| !b"B0/".contains(c)).count())?.into_iter();
    Ok(mask
        .iter()
        .map(|c| {
            if *c == b'B' {
                b' '
            } else if b"0/".contains(c) {
                *c
            } else {
                s.next().unwrap_or(b' ')
            }
        })
        .collect())
}

/// ASCII letters only.
pub fn upper<'a>(s: impl Into<Val<'a>>) -> Text {
    Ok(plain(s)?.to_ascii_uppercase())
}

pub fn lower<'a>(s: impl Into<Val<'a>>) -> Text {
    Ok(plain(s)?.to_ascii_lowercase())
}

pub fn reverse<'a>(s: impl Into<Val<'a>>) -> Text {
    Ok(plain(s)?.iter().rev().copied().collect())
}

pub(crate) fn without_end(s: &[u8]) -> &[u8] {
    &s[..s.iter().rposition(|c| *c != b' ').map_or(0, |i| i + 1)]
}

fn without_start(s: &[u8]) -> &[u8] {
    &s[s.iter().position(|c| *c != b' ').unwrap_or(s.len())..]
}

pub fn trim<'a>(s: impl Into<Val<'a>>) -> Text {
    Ok(without_start(without_end(&plain(s)?)).to_vec())
}

pub fn trim_left<'a>(s: impl Into<Val<'a>>) -> Text {
    Ok(without_start(&plain(s)?).to_vec())
}

pub fn trim_right<'a>(s: impl Into<Val<'a>>) -> Text {
    Ok(without_end(&plain(s)?).to_vec())
}

pub(crate) fn joined(v: &[&dyn Arg]) -> Text {
    let mut t = vec![];
    for x in v {
        t.extend_from_slice(&x.val().text()?);
    }
    Ok(t)
}

pub fn concatenate(v: &[&dyn Arg]) -> Text {
    joined(v)
}

pub fn length<'a>(s: impl Into<Val<'a>>) -> Number {
    count(s.into().pattern()?.len())
}

fn first(s: Val) -> Res<u8> {
    Ok(s.pattern()?.first().copied().unwrap_or(b' '))
}

pub fn ord_<'a>(s: impl Into<Val<'a>>) -> Number {
    match s.into().pattern()?.first() {
        Some(c) => count(usize::from(*c) + 1),
        None => bad("ORD of no character"), // GnuCOBOL reads the character that stands there
    }
}

pub fn ord_ebcdic<'a>(s: impl Into<Val<'a>>) -> Number {
    count(to_ebcdic(first(s.into())?) as usize + 1)
}

fn code(n: Dec) -> Res<u8> {
    Ok(match integer(n)? {
        n @ 1..=256 => (n - 1) as u8,
        _ => 0,
    })
}

/// FUNCTION CHAR
pub fn char(n: impl Into<Dec>) -> Text {
    Ok(vec![code(n.into())?])
}

pub fn char_ebcdic(n: impl Into<Dec>) -> Text {
    Ok(vec![of_ebcdic(code(n.into())?)])
}

fn all<'a>(s: impl Into<Val<'a>>, f: fn(&u8) -> bool) -> Bool {
    Ok(s.into().pattern()?.iter().all(|c| *c == b' ' || f(c)))
}

pub fn is_alpha<'a>(s: impl Into<Val<'a>>) -> Bool {
    all(s, u8::is_ascii_alphabetic)
}

pub fn is_upper<'a>(s: impl Into<Val<'a>>) -> Bool {
    all(s, u8::is_ascii_uppercase)
}

pub fn is_lower<'a>(s: impl Into<Val<'a>>) -> Bool {
    all(s, u8::is_ascii_lowercase)
}

impl Ws {
    /// The text as the numeric conversions see it: with DECIMAL-POINT IS COMMA, `.` and `,` swap roles.
    pub(crate) fn pointed<'a>(&self, s: Val<'a>) -> Res<Cow<'a, [u8]>> {
        let s = s.pattern()?;
        Ok(if self.comma { s.iter().map(|c| swap_point(*c)).collect::<Vec<_>>().into() } else { s })
    }

    /// `text_to_num`. `whole + scale == 38` announces a binary or packed field.
    pub(crate) fn number_of_text(&self, s: &[u8], whole: u32, scale: u32) -> Number {
        rules::number_of_text(&self.pointed(s.into())?, whole, scale, self.ibm)
    }

    pub fn text_to_num<'a>(&self, s: impl Into<Val<'a>>, whole: impl Into<Dec>, scale: impl Into<Dec>) -> Number {
        let s = s.into().pattern()?;
        match (integer(whole)?, integer(scale)?) {
            (i @ 0..=1000, d @ 0..=1000) => self.number_of_text(&s, i as u32, d as u32),
            _ => bad("number of digits"),
        }
    }

    pub fn unedit<'a>(&self, s: impl Into<Val<'a>>) -> Number {
        let s = self.pointed(s.into())?;
        if self.ibm && !s.iter().any(u8::is_ascii_digit) {
            return bad("edited field without digits");
        }
        let v = rules::unedit(&s)?;
        if self.ibm && s.contains(&b'D') {
            return if v.is_zero() { bad("negative zero") } else { Ok(-v) }; // DB is a negative sign too
        }
        Ok(v)
    }

    /// The number of an edited field whose picture is `pic`. IBM describes no result for a text that this picture cannot give.
    pub fn unedit_as<'a, 'b>(&self, s: impl Into<Val<'a>>, pic: impl Into<Val<'b>>, blank_when_zero: impl Into<Dec>) -> Number {
        let (s, pic) = (s.into().pattern()?.into_owned(), pic.into().text()?);
        let Ok(pic) = std::str::from_utf8(&pic) else { return bad("PICTURE") };
        let mut v = self.unedit(&s[..])?;
        if pic.contains('V') {
            v = Dec::from_big(v.big(), v.scale() + crate::edit::decimals(pic.as_bytes()));
        }
        if self.ibm && crate::edit::edit(true, pic, !blank_when_zero.into().is_zero(), self.comma, false, &v)? != s {
            return bad("text that is not of the PICTURE of its edited field");
        }
        Ok(v)
    }

    pub fn numval<'a>(&self, s: impl Into<Val<'a>>) -> Number {
        rules::numval(&self.pointed(s.into())?, self.ibm)
    }

    pub fn numval_c<'a>(&self, s: impl Into<Val<'a>>) -> Number {
        rules::numval_c(&self.pointed(s.into())?, self.ibm)
    }

    /// FUNCTION TEST-NUMVAL-C, only compared with zero: 0 for a number, 1 otherwise.
    pub fn numval_c_error<'a>(&self, s: impl Into<Val<'a>>) -> Number {
        rules::numval_c_error(&self.pointed(s.into())?, self.ibm)
    }

    pub fn test_numval<'a>(&self, s: impl Into<Val<'a>>) -> Number {
        rules::test_numval(&self.pointed(s.into())?, self.ibm)
    }

    pub fn is_numeric<'a>(&self, s: impl Into<Val<'a>>) -> Bool {
        let s = s.into().pattern()?;
        Ok((!self.ibm || !s.is_empty()) && s.iter().all(u8::is_ascii_digit))
    }

    pub fn is_numeric_field(&self, l: Loc) -> Bool {
        let i = self.info(l.field)?;
        let b = self.bytes(l.off, i.size)?;
        match i.kind {
            crate::data::Kind::Num(k) => Ok(num::is_numeric(&k, b)),
            _ => Ok(false),
        }
    }

    /// The bytes of `target` after a MOVE from `source`: two numbers with a sign, DISPLAY or COMP-3.
    /// GnuCOBOL copies the sign apart from the digits, so that a zero can keep a minus.
    /// Between two COMP-3 of other sizes it looks at the number instead, once its decimals are cut.
    pub fn moved(&self, source: Loc, target: Loc) -> Text {
        let (t, s) = (self.info(target.field)?, self.info(source.field)?);
        let (crate::data::Kind::Num(k), crate::data::Kind::Num(from)) = (t.kind, s.kind) else {
            return bad("numbers with a sign expected");
        };
        if !k.signed || !from.signed {
            return bad("numbers with a sign expected");
        }
        let b = self.bytes(source.off, s.size)?;
        if let Some(r) = raw(&from, b).filter(|_| !self.ibm) {
            let mut to = vec![0; t.size];
            r.put(&k, &mut to)?;
            return Ok(to);
        }
        let packed = k.usage == crate::data::Usage::Comp3 && from.usage == crate::data::Usage::Comp3;
        let v = match unsigned_packed(&from, b).filter(|_| !self.ibm) {
            Some(_) if packed && (k.digits, k.scale) == (from.digits, from.scale) => return Ok(b.to_vec()),
            Some(r) => r.calculated(),
            None => Dec::new(num::get(&from, b)?, from.scale),
        };
        let w = v.to_scale(k.scale);
        let minus = if packed && (k.digits, k.scale) != (from.digits, from.scale) {
            w.sign() < 0
        } else {
            v.sign() < 0 || num::minus_zero(&from).as_deref() == Some(b)
        };
        if minus && w.low_digits(k.digits) == 0 {
            if let Some(zero) = num::minus_zero(&k) {
                return Ok(zero);
            }
        }
        let mut to = vec![0; t.size];
        num::put(&k, &w, &mut to)?;
        Ok(to)
    }
}
