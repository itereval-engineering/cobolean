//! Runs the cases written by checks/numbers_vs_model.py, one answer per line: `model CASES ANSWERS [ibm] [comma]`.
//! `size`: ON SIZE ERROR; `model`: the library gives no answer.
use cobol::*;
use std::fmt::Write;
use std::panic::{catch_unwind, AssertUnwindSafe};

fn leak<T>(v: T) -> &'static T {
    Box::leak(Box::new(v))
}

fn argument(n: usize) -> Option<String> {
    std::env::args().nth(n)
}

fn cases() -> Vec<Vec<String>> {
    let s = std::fs::read_to_string(argument(1).unwrap()).unwrap();
    s.lines().map(|l| l.split(' ').map(String::from).collect()).collect()
}

/// The PICTURE of a number without digits, `r2:20204142`, or `R2:20204142` with a sign.
fn picture(s: &str) -> Option<(bool, u32, Vec<u8>)> {
    let (scale, b) = s.strip_prefix(['r', 'R'])?.split_once(':')?;
    Some((s.starts_with('R'), scale.parse().unwrap(), unhex(b)))
}

/// The fields that give their bytes to these numbers, before those of the cases.
fn pictures() -> Vec<(bool, u32, u32)> {
    [false, true].into_iter().flat_map(|g| (1..=18).flat_map(move |d| (0..=d).map(move |s| (g, d, s)))).collect()
}

fn value(ws: &mut Ws, s: &str) -> Dec {
    if let Some((signed, scale, b)) = picture(s) {
        let k = pictures().iter().position(|p| *p == (signed, b.len() as u32, scale)).unwrap();
        let x = Field(k);
        ws.set_raw(x, b).unwrap();
        return ws.get(x).unwrap();
    }
    let (c, scale) = s.split_once('e').unwrap();
    let (sign, d) = c.strip_prefix('-').map_or(("", c), |d| ("-", d));
    let n: usize = scale.parse().unwrap();
    let d = format!("{d:0>w$}", w = n + 1);
    Dec::parse(&format!("{sign}{}.{}", &d[..d.len() - n], &d[d.len() - n..]))
}

/// The value without useless zeros, and the decimals that a calculation keeps: the next division depends on them.
fn shown(d: &Dec) -> String {
    if let Some((signed, scale, b)) = d.without_digits() {
        return format!("{}{scale}:{}", if signed { 'R' } else { 'r' }, hex(&b));
    }
    let t = in_argument(d.clone());
    format!("{}e{}/{}", t.big(), t.scale(), d.scale())
}

/// `digits scale signed usage`
fn number(f: &[String], name: &'static str) -> Item {
    let k = num(name, f[0].parse().unwrap(), f[1].parse().unwrap()).usage(match &*f[3] {
        "disp" => Usage::Disp,
        "lead" => Usage::Lead,
        "sepT" => Usage::SepT,
        "sepL" => Usage::SepL,
        "comp3" => Usage::Comp3,
        "comp" => Usage::Comp,
        "comp5" => Usage::Comp5,
        "compx" => Usage::Compx,
        "index" => Usage::Index,
        "zdisp" => Usage::Zdisp,
        "zlead" => Usage::Zlead,
        "zcomp3" => Usage::Zcomp3,
        "zcomp" => Usage::Zcomp,
        "zcomp5" => Usage::Zcomp5,
        u => panic!("{u}"),
    });
    if f[2] == "1" {
        k.signed()
    } else {
        k
    }
}

/// The field of a case.
fn field(f: &[String], name: &'static str) -> Item {
    match &*f[0] {
        "S" | "L" | "W" => number(&f[2..], name),
        "B" => number(&f[1..], name),
        _ => num(name, 1, 0),
    }
}

/// An expression, operators first.
fn tree(ws: &mut Ws, f: &mut std::slice::Iter<String>) -> Result<Dec, Stop> {
    let t = &**f.next().unwrap();
    if !["+", "-", "*", "/", "~", "q"].contains(&t) {
        return Ok(value(ws, t));
    }
    let a = tree(ws, f)?;
    match t {
        "~" => return Ok(-a),
        "q" => return sqrt(a),
        _ => (),
    }
    let b = tree(ws, f)?;
    Ok(match t {
        "+" => a + b,
        "-" => a - b,
        "*" => a * b,
        _ => return div(a, b),
    })
}

fn function(name: &str, a: &[Dec]) -> Result<Dec, Stop> {
    let n = |i: usize| a[i].clone();
    let list: Vec<&dyn Arg> = a.iter().map(|x| x as &dyn Arg).collect();
    match name {
        "add" => Ok(n(0) + n(1)),
        "sub" => Ok(n(0) - n(1)),
        "mul" => Ok(n(0) * n(1)),
        "neg" => Ok(-n(0)),
        "div" => div(n(0), n(1)),
        "argument_quotient" => argument_quotient(n(0), n(1), n(2)),
        "quotient" => quotient(n(0), n(1), n(2)),
        "cut" => cut(n(0), n(1), n(2)),
        "whole_within" => whole_within(n(0), n(1), n(2)),
        "power" => power(n(0), n(1)),
        "remainder" => remainder(n(0), n(1), n(2)),
        "fmax" => fmax(&list),
        "fmin" => fmin(&list),
        "floor" => floor(n(0)),
        "intpart" => intpart(n(0)),
        "fabs" => fabs(n(0)),
        "fmod" => fmod(n(0), n(1)),
        "frem" => frem(n(0), n(1)),
        "sqrt" => sqrt(n(0)),
        "EXP" | "EXP10" | "LOG" | "LOG10" | "SIN" | "COS" | "TAN" | "ASIN" | "ACOS" | "ATAN" => real_function(n(0), name.as_bytes()),
        "drawn" => drawn(n(0)),
        "chain" => Ok(div(n(0) + n(1), n(2))? * n(3) - div(n(1), n(0))?),
        _ => panic!("{name}"),
    }
}

fn sign(a: &Dec, b: &Dec) -> i32 {
    i32::from(a > b) - i32::from(a < b)
}

fn hex(b: &[u8]) -> String {
    b.iter().fold(String::new(), |mut s, c| {
        write!(s, "{c:02x}").unwrap();
        s
    })
}

fn unhex(s: &str) -> Vec<u8> {
    (0..s.len() / 2).map(|i| u8::from_str_radix(&s[2 * i..2 * i + 2], 16).unwrap()).collect()
}

fn tried(r: Result<String, Stop>) -> String {
    match r {
        Ok(s) => s,
        Err(Stop::Size) => "size".into(),
        Err(Stop::Model(_)) => "model".into(),
        Err(e) => panic!("{e:?}"),
    }
}

fn stored(ws: &mut Ws, x: Field, mode: &str, v: Dec) -> Result<String, Stop> {
    match mode {
        "value" => ws.set(x, v)?,
        "rounded" => ws.set_rounded(x, v)?,
        "checked" => ws.set_checked(x, v)?,
        "checked_rounded" => ws.set_checked_rounded(x, v)?,
        _ => panic!("{mode}"),
    }
    Ok(hex(&ws.text(x)?))
}

/// Every number from lo to hi (W), or every content of the field (B).
fn all(ws: &mut Ws, x: Field, f: &[String]) -> Result<String, Stop> {
    let bound = |i: usize| f[f.len() - i].parse::<i64>().unwrap();
    let size = ws.text(x)?.len();
    let mut out = vec![];
    for i in bound(2)..=bound(1) {
        out.push(if f[0] == "W" {
            tried(stored(ws, x, &f[1], Dec::new(i.into(), f[6].parse().unwrap())))
        } else {
            ws.set_raw(x, i.to_be_bytes()[8 - size..].to_vec())?;
            let at = ws.loc(x)?;
            let numeric = matches!(ws.is_numeric_field(at), Ok(true));
            tried(ws.get(x).map(|v| shown(&v))) + if numeric { "+" } else { "-" }
        });
    }
    Ok(out.join(" "))
}

fn answer(ws: &mut Ws, x: Field, f: &[String]) -> Result<String, Stop> {
    let whole = |i: usize| f[i].parse::<i64>().unwrap();
    match &*f[0] {
        "S" => {
            let v = value(ws, &f[6]);
            stored(ws, x, &f[1], v)
        }
        "W" | "B" => all(ws, x, f),
        "L" => {
            ws.set_raw(x, unhex(&f[6]))?;
            let at = ws.loc(x)?;
            let all = [
                ws.get(x).map(|v| shown(&v)),
                ws.show(x).map(|b| hex(&b)),
                ws.digits(x).map(|b| hex(&b)),
                ws.is_numeric_field(at).map(|b| b.to_string()),
            ];
            let own = if f[5].starts_with('z') {
                vec![ws.zoned(x).map(|b| hex(&b))]
            } else {
                vec![ws.filled(x).map(|v| shown(&v)), ws.calculated(x).map(|v| shown(&v))]
            };
            Ok(all.into_iter().chain(own).map(tried).collect::<Vec<_>>().join("|"))
        }
        "cmp" => {
            let (a, b) = (value(ws, &f[1]), value(ws, &f[2]));
            let sign = sign(&a, &b);
            Ok(format!("{sign}{}{}{}{}{}{}", a == b, a != b, a < b, a <= b, a > b, a >= b))
        }
        "tree" => tree(ws, &mut f[1..].iter()).map(|v| shown(&v)),
        "cmptree" => {
            let mut rest = f[1..].iter();
            let (a, b) = (tree(ws, &mut rest)?, tree(ws, &mut rest)?);
            Ok(sign(&a, &b).to_string())
        }
        "round_to" => round_to(tree(ws, &mut f[3..].iter())?, whole(1), f[2].as_bytes()).map(|v| shown(&v)),
        "within" => within(tree(ws, &mut f[3..].iter())?, whole(1)).map(|v| shown(&v)),
        "as_picture" => as_picture(tree(ws, &mut f[3..].iter())?, whole(1), whole(2)).map(|v| shown(&v)),
        "as_picture_rounded" => as_picture_rounded(tree(ws, &mut f[3..].iter())?, whole(1), whole(2)).map(|v| shown(&v)),
        name => {
            let a: Vec<Dec> = f[1..].iter().map(|x| value(ws, x)).collect();
            function(name, &a).map(|v| shown(&v))
        }
    }
}

fn program(ws: &mut Ws) -> Flow {
    let mut out = vec![];
    for (i, f) in cases().iter().enumerate() {
        let a = catch_unwind(AssertUnwindSafe(|| answer(ws, Field(pictures().len() + i), f)))
            .unwrap_or_else(|why| Err(*why.downcast::<Stop>().unwrap()));
        out.extend(tried(a).chars().map(|c| c as u8).chain(*b"\n"));
    }
    std::fs::write(argument(2).unwrap(), out).unwrap();
    Ok(())
}

fn main() {
    let items = pictures().into_iter().map(|(signed, d, s)| {
        let k = num(leak(format!("r{signed}{d}-{s}")), d, s);
        if signed {
            k.signed()
        } else {
            k
        }
    });
    let items: Vec<Item> = items.chain(cases().iter().enumerate().map(|(i, f)| field(f, leak(format!("x{i}"))))).collect();
    let mut d = data(leak(items), &[], &[]);
    for option in std::env::args().skip(3) {
        d = if option == "ibm" { d.ibm() } else { d.decimal_comma() };
    }
    run(leak(d), &[], program)
}
