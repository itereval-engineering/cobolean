//! Text functions of the COBOL runtime: edited fields, text to number, NUMVAL.
//!
//! Ported from CoboleanText.lean and cobolean_text.py of the same folder, and from nothing
//! else. See SOURCES.md. "measured" marks what the manuals do not say and the compiled
//! programs show.

use crate::dec::Dec;
use crate::raw::Raw;
use crate::value::{bad, Res, Stop};
use num_bigint::{BigInt, BigUint, Sign};
use num_traits::{ToPrimitive, Zero};

// --- Edited fields ---------------------------------------------------------------------------

fn ten(e: u32) -> BigUint {
    BigUint::from(10u32).pow(e)
}

fn is_digit_cell(c: u8) -> bool {
    b"9Z*+-$".contains(&c)
}

fn is_sign(c: u8) -> bool {
    c == b'+' || c == b'-'
}

fn is_fixable(c: u8) -> bool {
    is_sign(c) || c == b'$'
}

fn count(cells: &[u8], c: u8) -> usize {
    cells.iter().filter(|x| **x == c).count()
}

/// A fixed sign or currency symbol in the last position.
fn closes(cells: &[u8]) -> bool {
    matches!(cells.last(), Some(&c) if cells.len() > 1 && is_fixable(c) && count(cells, c) == 1)
}

fn point_at(pic: &[u8]) -> Option<usize> {
    pic.iter().position(|c| b".V".contains(c))
}

/// Decimals that ROUNDED keeps. Measured: a floating currency symbol counts for none.
pub fn edit_scale(pic: &str) -> u32 {
    let p = pic.as_bytes();
    let body = if closes(p) { &p[..p.len() - 1] } else { p };
    let point = point_at(body).unwrap_or(body.len());
    body[point..].iter().filter(|c| is_digit_cell(**c) && **c != b'$').count() as u32
}

/// What the PICTURE and the value give before anything is printed.
struct Edited {
    cells: Vec<u8>,
    /// the floating symbol
    float: Option<u8>,
    /// measured: a sign that closes a purely floating currency string holds a digit
    odd: bool,
    /// first position after the integer part
    point: usize,
    /// the digit under each position
    under: Vec<u8>,
    /// the bytes printed as they are, for a number whose bytes are not all digits: they count as digits
    copied: Vec<(usize, u8)>,
    zero: bool,
    negative: bool,
    /// first position that prints
    firm: usize,
}

impl Edited {
    fn of_number(pic: &str, n: &BigInt, s: u32) -> Res<Edited> {
        let mut e = Edited::new(pic)?;
        let decimals = e.decimals();
        let mut rest = n.magnitude() * ten(decimals as u32) / ten(s);
        for i in e.places().into_iter().rev() {
            e.under[i] = (&rest % 10u32).to_u8().unwrap_or(0);
            rest /= 10u32;
        }
        e.zero = e.under.iter().all(|d| *d == 0);
        e.negative = n.sign() == Sign::Minus && !e.zero;
        Ok(e.printed_from())
    }

    /// Before the point a byte that is no digit is printed as it is, and it stops the suppression of the zeros; after the point it is a 0,
    /// but for `B+-,/`. `B` is a space.
    fn of_bytes(pic: &str, r: &Raw) -> Res<Edited> {
        let mut e = Edited::new(pic)?;
        if e.float.is_some() && r.has_other_than_spaces() {
            return bad("invalid digits");
        }
        let places = e.places();
        let whole = places.len() - e.decimals();
        let digits = r.aligned(whole, e.decimals());
        for (k, (i, c)) in places.into_iter().zip(&digits).enumerate() {
            if c.is_ascii_digit() {
                e.under[i] = c - b'0';
            } else if k < whole || b"B+-,/".contains(c) {
                e.under[i] = 1;
                e.copied.push((i, if *c == b'B' { b' ' } else { *c }));
            }
        }
        if e.cells.contains(&b'*') && digits.iter().find(|c| **c != b'0') == Some(&b'B') {
            return bad("letter B under an asterisk");
        }
        e.zero = digits.iter().all(|c| *c == b'0');
        Ok(e.printed_from())
    }

    fn new(pic: &str) -> Res<Edited> {
        let p = pic.as_bytes();
        let cells: Vec<u8> = p.iter().copied().filter(|c| *c != b'V').collect();
        let float = [b'$', b'+', b'-'].into_iter().find(|c| count(&cells, *c) > 1);
        let closing = closes(&cells);
        let odd = closing && float == Some(b'$') && !cells.iter().any(|c| b"9Z*".contains(c));
        let end = if closing && !odd { cells.len() - 1 } else { cells.len() };
        let point = point_at(p).unwrap_or(end).min(cells.len());
        let under = vec![0; cells.len()];
        let e = Edited { cells, float, odd, point, under, copied: vec![], zero: true, negative: false, firm: 0 };
        e.check(p)?;
        Ok(e)
    }

    fn printed_from(mut self) -> Edited {
        let firm = self.cells.iter().zip(&self.under).position(|(c, d)| *c == b'9' || *d != 0);
        self.firm = firm.unwrap_or(self.cells.len()).min(self.point);
        self
    }

    /// The positions of the digits.
    fn places(&self) -> Vec<usize> {
        (0..self.cells.len()).filter(|i| is_digit_cell(self.cells[*i])).collect()
    }

    fn decimals(&self) -> usize {
        self.cells[self.point..].iter().filter(|c| is_digit_cell(**c)).count()
    }

    fn check(&self, pic: &[u8]) -> Res<()> {
        let closing = self.cells.iter().rev().take_while(|c| b"+-CRDB".contains(c)).count();
        let body = &self.cells[..self.cells.len() - closing];
        if closing > 0
            && body.len() > 1
            && body.ends_with(b"$")
            && count(&self.cells, b'$') == 1
            && body[..body.len() - 1].iter().any(|c| !is_sign(*c))
        {
            return Err(Stop::Model("PICTURE with a currency symbol before a closing sign"));
        }
        match (self.float, point_at(pic)) {
            (Some(f), Some(p)) if self.start(f) >= p => Err(Stop::Model("PICTURE floating after the decimal point only")),
            _ => Ok(()),
        }
    }

    fn start(&self, c: u8) -> usize {
        self.cells.iter().position(|x| *x == c).unwrap_or(self.cells.len())
    }

    /// What an editing symbol prints.
    fn printed(&self, c: u8) -> u8 {
        match (c, self.negative) {
            (b'$', _) => b'$',
            (b'+', false) => b'+',
            (b'+', true) => b'-',
            (_, true) => c,
            (_, false) => b' ',
        }
    }

    /// An insertion character `B` or `,`.
    fn inserted(&self, i: usize, c: u8) -> u8 {
        if i < self.firm {
            let first = self.cells.iter().position(|x| b"Z*9".contains(x)).unwrap_or(i);
            return if self.cells.contains(&b'*') && i > first { b'*' } else { b' ' };
        }
        let late = i >= self.point && self.under[..i].iter().all(|d| *d == 0) && !self.cells[..i].contains(&b'9');
        match c {
            _ if late => b'0',
            b'B' => b' ',
            _ => b',',
        }
    }

    /// One position, before the floating symbol is dropped in.
    fn cell(&self, i: usize) -> u8 {
        let c = self.cells[i];
        let quiet = i < self.firm;
        let digit = b'0' + self.under[i];
        match c {
            b'C' | b'R' | b'D' => self.printed(c),
            b'B' if i > 0 && self.cells[i - 1] == b'D' => self.printed(c),
            b'0' | b'/' | b'.' => c,
            b'B' | b',' => self.inserted(i, c),
            b'9' | b'Z' | b'*' if !quiet => digit,
            b'*' => b'*',
            b'9' | b'Z' => b' ',
            _ if i == 0 => self.printed(c),
            _ if i + 1 == self.cells.len() && Some(c) != self.float && !self.odd => self.printed(c),
            _ if Some(c) == self.float || self.odd => {
                if quiet {
                    b' '
                } else {
                    digit
                }
            }
            _ if quiet => self.printed(c),
            _ => 0, // measured: a digit falls on the currency sign
        }
    }

    /// Drop the floating symbol `f` of a number with spaces before the point: on the last space.
    fn drop_on_space(&self, f: u8, out: &mut [u8]) -> Res<()> {
        if self.odd || self.cells[0] != f {
            return bad("spaces in a PICTURE with a floating symbol");
        }
        out[0] = b' ';
        let spot = out[..self.point].iter().rposition(|c| *c == b' ').unwrap_or(0);
        out[spot] = self.printed(f);
        Ok(())
    }

    /// Drop the floating symbol `f` next to the first printed position.
    fn drop_float(&self, f: u8, out: &mut [u8]) {
        let start = self.start(f);
        let head = self.cells[0];
        if start == 0 && self.firm > 1 {
            out[0] = b' ';
        }
        let mut spot = self.firm.saturating_sub(1);
        while spot > 0 && b"0/".contains(&self.cells[spot]) {
            spot -= 1;
        }
        if self.odd {
            // measured: the last symbol of the first group is printed too
            let last = start + self.cells[start..].iter().take_while(|c| **c == f).count() - 1;
            out[last] = b'$';
            if spot == last {
                spot = spot.saturating_sub(1);
            }
        }
        if spot >= start {
            out[spot] = self.printed(f);
        } else if spot > 0 && out[spot] == b' ' && is_fixable(head) {
            out[spot] = self.printed(head); // measured: the fixed symbol is repeated there
        }
        if f == b'$' && is_sign(head) && spot > 0 {
            out[0] = head; // measured: the sign is then printed as written
        }
    }
}

pub fn edit_gnu(pic: &str, blank_when_zero: bool, n: &BigInt, s: u32) -> Res<Vec<u8>> {
    edited(&Edited::of_number(pic, n, s)?, blank_when_zero)
}

/// MOVE of digits and spaces to an edited field.
pub fn edit_bytes(pic: &str, blank_when_zero: bool, r: &Raw) -> Res<Vec<u8>> {
    edited(&Edited::of_bytes(pic, r)?, blank_when_zero)
}

fn edited(e: &Edited, blank_when_zero: bool) -> Res<Vec<u8>> {
    if e.zero && (blank_when_zero || !e.cells.contains(&b'9')) {
        let star = e.cells.contains(&b'*');
        let blank = |c: &u8| {
            if !star {
                b' '
            } else if *c == b'.' {
                b'.'
            } else {
                b'*'
            }
        };
        return Ok(e.cells.iter().map(blank).collect());
    }
    let mut out: Vec<u8> = (0..e.cells.len())
        .map(|i| match e.copied.iter().find(|x| x.0 == i) {
            Some((_, c)) if b"9Z*".contains(&e.cells[i]) || Some(e.cells[i]) == e.float => *c,
            _ => e.cell(i),
        })
        .collect();
    if let Some(f) = e.float {
        if e.copied.is_empty() {
            e.drop_float(f, &mut out);
        } else {
            e.drop_on_space(f, &mut out)?;
        }
    } else if is_sign(e.cells[0]) && e.cells[..e.cells.len() - 1].contains(&b'$') {
        out[0] = e.cells[0];
    }
    Ok(out)
}

// --- Value given to an edited field by an arithmetic statement -------------------------------

fn signed(negative: bool, n: BigUint, s: u32) -> Dec {
    Dec::from_big(BigInt::from_biguint(if negative { Sign::Minus } else { Sign::Plus }, n), s)
}

pub fn as_picture(a: &Dec, digits: u32, decimals: u32, rounded: bool) -> Dec {
    let n = a.big().magnitude() * ten(decimals);
    let h = ten(a.scale());
    let q = if rounded { (n * 2u32 + &h) / (h * 2u32) } else { n / h };
    signed(a.big().sign() == Sign::Minus, q % ten(digits), decimals)
}

// --- MOVE from text to a numeric field -------------------------------------------------------

fn is_space(b: u8) -> bool {
    b == b' ' || (9..=13).contains(&b)
}

fn digits_in(s: &[u8]) -> usize {
    s.iter().filter(|b| b.is_ascii_digit()).count()
}

fn number(s: &[u8]) -> BigUint {
    let digits: Vec<u8> = s.iter().copied().filter(u8::is_ascii_digit).collect();
    BigUint::parse_bytes(&digits, 10).unwrap_or_default()
}

/// The digits of a field of `whole + scale` positions as one integer, those before the point
/// aligned on the units. Filling ends with the last position; measured: a foreign character met
/// on the way gives zero, one met before the first position or after the last is not seen.
fn fill(text: &[u8], whole: usize, scale: usize) -> BigUint {
    let before = digits_in(text.split(|b| *b == b'.').next().unwrap_or(&[]));
    let mut skip = before.saturating_sub(whole);
    let mut place = whole.saturating_sub(before);
    let mut field = vec![b'0'; whole + scale];
    let mut pointed = false;
    for &b in text {
        if place >= field.len() {
            break;
        }
        if b.is_ascii_digit() {
            if skip > 0 {
                skip -= 1;
            } else {
                field[place] = b;
                place += 1;
            }
        } else if b == b'.' && !pointed {
            pointed = true;
        } else if !is_space(b) && b != b',' && skip == 0 {
            return BigUint::zero();
        }
    }
    number(&field)
}

fn split_sign(s: &[u8]) -> (bool, &[u8]) {
    let start = s.iter().position(|b| !is_space(*b)).unwrap_or(s.len());
    match s[start..].split_first() {
        Some((b'-', rest)) => (true, rest),
        Some((b'+', rest)) => (false, rest),
        _ => (false, &s[start..]),
    }
}

/// Digits, spaces, commas and one point at most.
fn plain(text: &[u8]) -> bool {
    count(text, b'.') <= 1 && text.iter().all(|b| b.is_ascii_digit() || is_space(*b) || *b == b',' || *b == b'.')
}

/// Is `s` a minus sign with a value of zero, for a field of these positions? Then: is it made of digits otherwise?
pub(crate) fn minus_text(s: &[u8], whole: u32, scale: u32) -> Option<bool> {
    let (negative, text) = split_sign(s);
    (negative && fill(text, whole as usize, scale as usize).is_zero()).then(|| plain(text))
}

/// The number that a text gives to an edited field: 0 if anything but its sign is not made of digits.
pub(crate) fn number_to_edit(s: &[u8]) -> Res<Dec> {
    let (negative, text) = split_sign(s);
    let digits = |s: &[u8]| s.iter().filter(|b| b.is_ascii_digit()).count();
    if digits(text) > 38 {
        return Err(Stop::Model("more than 38 digits into an edited field"));
    }
    if !plain(text) {
        return Ok(0.into());
    }
    let point = text.iter().position(|b| *b == b'.').unwrap_or(text.len());
    Ok(signed(negative, number(text), digits(&text[point..]) as u32))
}

/// `whole + scale == 38` is how the caller announces a binary or packed field; any other sum is
/// a display field. In IBM mode the text must be made of digits.
pub fn number_of_text(s: &[u8], whole: u32, scale: u32, ibm: bool) -> Res<Dec> {
    if ibm && (s.is_empty() || !s.iter().all(u8::is_ascii_digit)) {
        return Err(Stop::Model("text that is not made of digits"));
    }
    let (negative, text) = split_sign(s);
    let value = fill(text, whole as usize, scale as usize);
    if negative && value.is_zero() {
        return Err(Stop::Model("negative zero"));
    }
    if whole + scale != 38 || ibm {
        return Ok(signed(negative, value, scale));
    }
    if plain(text) {
        let all = number(text.split(|b| *b == b'.').next().unwrap_or(&[])) * ten(scale);
        if all.bits() > 63 {
            return Err(Stop::Model("more digits than a binary field reads exactly"));
        }
    } else if !value.is_zero() {
        return Err(Stop::Model("text that a binary field may read as zero"));
    }
    Ok(signed(negative, value, scale))
}

// --- MOVE from an edited field to a numeric field --------------------------------------------

pub fn unedit(s: &[u8]) -> Res<Dec> {
    let value = number(s);
    let point = s.iter().position(|b| *b == b'.');
    let decimals = point.map_or(0, |p| digits_in(&s[p..]));
    let negative = s.contains(&b'-') || s.contains(&b'C'); // measured: DB does not count
    if !value.is_zero() && point.is_some() && decimals == 0 {
        return Err(Stop::Model("point without decimals: the PICTURE would be needed"));
    }
    if negative && value.is_zero() {
        return Err(Stop::Model("negative zero"));
    }
    Ok(signed(negative, value, decimals as u32))
}

// --- NUMVAL, NUMVAL-C and their tests --------------------------------------------------------

/// What was read of a NUMVAL argument.
#[derive(Default)]
struct Reader {
    money: bool,
    digits: Vec<u8>,
    decimals: u32,
    count: u32,
    started: bool,
    gap: bool,
    pointed: bool,
    signed: bool,
    negative: bool,
    closed: bool,
}

impl Reader {
    /// Read one character; false when it cannot stand there.
    fn take(&mut self, b: u8) -> bool {
        match b {
            b' ' => self.gap = self.started,
            b'0'..=b'9' if !self.gap && self.count < 38 => {
                self.count += 1;
                self.started = true;
                if !self.closed {
                    self.digits.push(b);
                    self.decimals += u32::from(self.pointed);
                }
            }
            b'.' if !self.gap && !self.pointed => {
                self.pointed = true;
                self.started = true;
            }
            b'+' | b'-' if !self.signed => {
                self.signed = true;
                self.negative = b == b'-';
            }
            b'$' => return self.money && !self.started,
            b',' => return self.money && self.count > 0 && !self.gap && !self.pointed,
            _ => return false,
        }
        true
    }

    /// Measured: the zeros that end the decimals are dropped.
    fn value(mut self) -> Dec {
        while self.decimals > 0 && self.digits.last() == Some(&b'0') {
            self.digits.pop();
            self.decimals -= 1;
        }
        signed(self.negative, number(&self.digits), self.decimals)
    }
}

/// What was read, or the position of the first fault.
fn read(s: &[u8], money: bool) -> Result<Reader, usize> {
    let mut r = Reader { money, ..Reader::default() };
    let mut i = 0;
    while i < s.len() {
        if (s[i] == b'C' || s[i] == b'D') && r.started && !r.signed {
            let mate = if s[i] == b'C' { b'R' } else { b'B' };
            if s.get(i + 1) != Some(&mate) {
                return Err(i + 2);
            }
            i += 1;
            // measured: at the very end of the text the number stays positive, and the digits
            // that follow are checked but not read
            r.negative = i + 1 < s.len();
            r.signed = true;
            r.closed = true;
        } else if !r.take(s[i]) {
            return Err(i + 1);
        }
        i += 1;
    }
    match r.count {
        0 if s.ends_with(b"$") => Err(s.len()),
        0 => Err(s.len() + 1),
        _ => Ok(r),
    }
}

fn small(n: usize) -> Dec {
    Dec::from_big(BigInt::from(n), 0)
}

/// IBM mode: the two formats of the manuals, `[sign] [$] number` and
/// `[$] number [sign, CR or DB]`, with spaces between the parts and commas between digits only.
#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
enum Phase {
    Start,
    Signed,
    Money,
    Whole,
    Comma,
    Decimals,
    Gap,
    Closed,
}

impl Phase {
    /// The phase after `c` (`C` stands for CR or DB), none when `c` cannot stand there.
    fn after(self, c: u8, r: &Reader) -> Option<Phase> {
        use Phase::*;
        let read = r.count > 0 && matches!(self, Whole | Decimals | Gap);
        match (c, self) {
            (b' ', Start | Signed | Money | Closed) => Some(self),
            (b' ', _) if read => Some(Gap),
            (b'0'..=b'9', Decimals) => Some(Decimals),
            (b'0'..=b'9', p) if p < Decimals => Some(Whole),
            (b'.', p) if p <= Whole => Some(Decimals),
            (b'+' | b'-', Start) => Some(Signed),
            (b'+' | b'-' | b'C', _) if read && !r.signed => Some(Closed),
            (b'$', Start | Signed) if r.money => Some(Money),
            (b',', Whole) if r.money => Some(Comma),
            _ => None,
        }
    }
}

fn only_lower(s: &[u8], mark: &[u8]) -> bool {
    let has = |t: &[u8]| t.windows(2).any(|w| w == mark);
    has(&s.to_ascii_uppercase()) && !has(s)
}

/// As `read`, by the IBM formats; the inner result tells the fault from what was read.
fn read_ibm(s: &[u8], money: bool) -> Res<Result<Reader, usize>> {
    let mut r = Reader { money, ..Reader::default() };
    let mut phase = Phase::Start;
    let mut i = 0;
    while i < s.len() {
        let credit = s[i..].starts_with(b"CR") || s[i..].starts_with(b"DB");
        let c = if credit {
            b'C'
        } else if s[i] == b'C' {
            b'?'
        } else {
            s[i]
        };
        let Some(next) = phase.after(c, &r) else {
            if only_lower(s, b"CR") || only_lower(s, b"DB") {
                return Err(Stop::Model("CR or DB in lower case: the IBM rule was not established"));
            }
            return Ok(Err(i + 1));
        };
        phase = next;
        match c {
            b'0'..=b'9' => {
                r.count += 1;
                r.digits.push(c);
                r.decimals += u32::from(phase == Phase::Decimals);
            }
            b'+' | b'-' | b'C' => {
                r.signed = true;
                r.negative = c != b'+';
            }
            _ => {}
        }
        i += if credit { 2 } else { 1 };
    }
    if r.count > 18 {
        return Err(Stop::Model("more digits than ARITH(COMPAT) allows"));
    }
    Ok(if r.count > 0 && phase != Phase::Comma { Ok(r) } else { Err(s.len() + 1) })
}

fn ibm_number(s: &[u8], money: bool) -> Res<Dec> {
    match read_ibm(s, money)? {
        Err(_) => Err(Stop::Model("NUMVAL of a text that is not a number")),
        Ok(r) if r.count > 15 => Err(Stop::Model("more digits than ARITH(COMPAT) converts exactly")),
        Ok(r) => Ok(r.value()),
    }
}

/// Outside IBM mode an invalid text gives zero; in IBM mode it stops.
pub fn numval(s: &[u8], ibm: bool) -> Res<Dec> {
    if ibm {
        return ibm_number(s, false);
    }
    Ok(read(s, false).map_or_else(|_| small(0), Reader::value))
}

/// Measured: outside IBM mode an amount left blank is zero.
pub fn numval_c(s: &[u8], ibm: bool) -> Res<Dec> {
    if ibm {
        return ibm_number(s, true);
    }
    if s.iter().all(|b| b" $".contains(b)) {
        return Ok(small(0));
    }
    read(s, true).map(Reader::value).map_err(|_| Stop::Model("NUMVAL-C of a text that is not an amount"))
}

pub fn test_numval(s: &[u8], ibm: bool) -> Res<Dec> {
    let r = if ibm { read_ibm(s, false)? } else { read(s, false) };
    Ok(small(match r {
        Ok(_) => 0,
        // IBM, APAR PH12484: a text without any digit is reported after its end
        Err(_) if ibm && digits_in(s) == 0 => s.len() + 1,
        Err(i) => i,
    }))
}

pub fn numval_c_error(s: &[u8], ibm: bool) -> Res<Dec> {
    let r = if ibm { read_ibm(s, true)? } else { read(s, true) };
    Ok(small(usize::from(r.is_err())))
}
