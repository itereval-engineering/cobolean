//! Numeric edited fields.
use crate::dec::Dec;
use crate::rules;
use crate::value::{bad, Res};

pub(crate) fn swap_point(c: u8) -> u8 {
    match c {
        b'.' => b',',
        b',' => b'.',
        c => c,
    }
}

fn swapped(s: &[u8]) -> Vec<u8> {
    s.iter().map(|c| swap_point(*c)).collect()
}

/// The edited text of a number; with DECIMAL-POINT IS COMMA (`comma`), `.` and `,` swap roles.
pub(crate) fn edit(ibm: bool, pic: &str, blank_when_zero: bool, comma: bool, rounded: bool, v: &Dec) -> Res<Vec<u8>> {
    let swapped_pic = if comma { swapped(pic.as_bytes()) } else { pic.as_bytes().to_vec() };
    let Ok(p) = std::str::from_utf8(&swapped_pic) else { return bad("PICTURE") };
    if let Some(r) = v.raw() {
        if comma && r.has_point_or_comma() {
            return bad("point or comma in a number");
        }
        let t = rules::edit_bytes(p, blank_when_zero, &r)?;
        return Ok(if comma { swapped(&t) } else { t });
    }
    let kept = if ibm { decimals(p.as_bytes()) } else { rules::edit_scale(p) };
    let v = if rounded {
        let r = v.rounded(kept);
        if ibm && r.is_zero() && v.sign() < 0 && has_sign(p.as_bytes()) {
            return bad("negative number edited as zero");
        }
        r
    } else {
        v.clone()
    };
    let t = if ibm { edit_ibm(p.as_bytes(), blank_when_zero, &v)? } else { rules::edit_gnu(p, blank_when_zero, &v.big(), v.scale())? };
    Ok(if comma { swapped(&t) } else { t })
}

fn count(pic: &[u8], c: u8) -> usize {
    pic.iter().filter(|x| **x == c).count()
}

fn has_sign(pic: &[u8]) -> bool {
    pic.iter().any(|c| b"-+CD".contains(c))
}

fn is_point(c: &u8) -> bool {
    matches!(c, b'.' | b'V')
}

/// Decimals that the picture shows on IBM.
pub(crate) fn decimals(pic: &[u8]) -> u32 {
    let after = pic.iter().skip_while(|c| !is_point(c)).skip(1);
    after.filter(|c| b"9Z*".contains(c) || b"+-$".contains(c) && count(pic, **c) > 1).count() as u32
}

/// The editing rules of the Language Reference of Enterprise COBOL (PICTURE clause editing).
fn edit_ibm(pic: &[u8], blank_when_zero: bool, v: &Dec) -> Res<Vec<u8>> {
    let floating = b"+-$".iter().copied().find(|c| count(pic, *c) > 1);
    let point = pic.iter().position(is_point).unwrap_or(pic.len());
    let places = |part: &[u8]| part.iter().filter(|c| b"9Z*".contains(c) || Some(**c) == floating).count();
    let Some(whole) = places(&pic[..point]).checked_sub(usize::from(floating.is_some())) else {
        return bad("unknown picture");
    };
    let decimals = places(&pic[point..]);
    let mut digits = v.to_scale(decimals as u32).abs_digits();
    let width = whole + decimals;
    if digits.len() > width {
        digits.drain(..digits.len() - width);
    } else {
        digits.splice(0..0, std::iter::repeat_n(b'0', width - digits.len()));
    }
    let negative = v.sign() < 0;
    let zero = digits.iter().all(|c| *c == b'0');
    let has = |set: &[u8]| pic.iter().any(|c| set.contains(c));
    if negative && zero && has_sign(pic) {
        return bad("negative number edited as zero");
    }
    let fill = if has(b"*") { b'*' } else { b' ' };
    if zero && (blank_when_zero || !has(b"9") && (floating.is_some() || has(b"Z*"))) {
        let shown = pic.iter().filter(|c| **c != b'V');
        return Ok(shown
            .map(|c| {
                if blank_when_zero || fill == b' ' {
                    b' '
                } else if *c == b'.' {
                    b'.'
                } else {
                    b'*'
                }
            })
            .collect());
    }
    let sign = |c: u8| match c {
        b'$' => b'$',
        _ if negative => b'-',
        b'+' => b'+',
        _ => b' ',
    };
    let mut digits = digits.into_iter();
    let mut out = Vec::with_capacity(pic.len());
    let (mut zone, mut started) = (false, false); // zone: leading zeros are being suppressed
    let significant = |out: &mut Vec<u8>, zone: &mut bool| {
        if let (true, Some(f), Some(last)) = (*zone, floating, out.last_mut()) {
            *last = sign(f);
        }
        *zone = false;
    };
    for (i, &c) in pic.iter().enumerate() {
        let float = Some(c) == floating;
        if !started && (float || c == b'Z' || c == b'*') {
            (zone, started) = (true, true);
            if float {
                out.push(b' ');
                continue;
            }
        }
        match c {
            _ if float || b"9Z*".contains(&c) => {
                let d = digits.next().unwrap_or(b'0');
                if c == b'9' || d != b'0' {
                    significant(&mut out, &mut zone);
                }
                out.push(if zone { fill } else { d });
            }
            b'.' => {
                significant(&mut out, &mut zone);
                out.push(c);
            }
            b'V' => significant(&mut out, &mut zone),
            b',' | b'0' | b'/' | b'B' if c != b'B' || i == 0 || pic[i - 1] != b'D' => {
                out.push(if zone {
                    fill
                } else if c == b'B' {
                    b' '
                } else {
                    c
                });
            }
            b'+' | b'-' | b'$' => out.push(sign(c)),
            b'C' | b'R' | b'D' | b'B' => out.push(if negative { c } else { b' ' }),
            _ => return bad("unknown picture"),
        }
    }
    Ok(out)
}
