//! Runs the cases written by tests/numbers_gnucobol.py, one answer per line: `numbers CASES ANSWERS`.
//! `size`: ON SIZE ERROR; `model`: the library gives no answer.
use cobol::*;
use std::fmt::Write;

fn leak<T>(v: T) -> &'static T {
    Box::leak(Box::new(v))
}

fn cases() -> Vec<Vec<String>> {
    let s = std::fs::read_to_string(std::env::args().nth(1).unwrap()).unwrap();
    s.lines().map(|l| l.split(' ').map(String::from).collect()).collect()
}

fn value(s: &str) -> Dec {
    let (c, scale) = s.split_once('e').unwrap();
    let (sign, d) = c.strip_prefix('-').map_or(("", c), |d| ("-", d));
    let n: usize = scale.parse().unwrap();
    let d = format!("{d:0>w$}", w = n + 1);
    Dec::parse(&format!("{sign}{}.{}", &d[..d.len() - n], &d[d.len() - n..]))
}

/// The value without useless zeros, and whether it is an integer of COBOL.
fn shown(d: &Dec) -> String {
    let t = in_argument(d.clone());
    format!("{}e{}{}", t.big(), t.scale(), if d.is_integer() { "i" } else { "" })
}

/// The field of a case.
fn field(f: &[String], name: &'static str) -> Item {
    let n = |i: usize| f[i].parse::<u32>().unwrap();
    match &*f[0] {
        "S" | "L" | "G" => {
            let k = num(name, n(2), n(3)).usage(match &*f[5] {
                "disp" => Usage::Disp,
                "lead" => Usage::Lead,
                "sepT" => Usage::SepT,
                "sepL" => Usage::SepL,
                "comp3" => Usage::Comp3,
                "comp" => Usage::Comp,
                "comp5" => Usage::Comp5,
                "compx" => Usage::Compx,
                u => panic!("{u}"),
            });
            if f[4] == "1" {
                k.signed()
            } else {
                k
            }
        }
        "E" => {
            let e = edited(name, leak(f[4].clone()));
            if f[2] == "1" {
                e.blank_when_zero()
            } else {
                e
            }
        }
        _ => num(name, 10, 0), // the place of FUNCTION RANDOM
    }
}

fn function(ws: &mut Ws, name: &str, a: &[Dec]) -> Result<Dec, Stop> {
    let n = |i: usize| a[i].clone();
    let list: Vec<&dyn Arg> = a.iter().map(|x| x as &dyn Arg).collect();
    match name {
        "id" => Ok(n(0)),
        "add" => Ok(n(0) + n(1)),
        "sub" => Ok(n(0) - n(1)),
        "mul" => Ok(n(0) * n(1)),
        "neg" => Ok(-n(0)),
        "div" => div(n(0), n(1)),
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
        "chain" => Ok(div(n(0) + n(1), n(2))? * n(3) - div(n(1), n(0))?),
        "random" => {
            let last = Field(cases().len());
            let at = ws.loc(last)?;
            ws.draw(at, n(0))?;
            drawn(ws.get(last)?)
        }
        _ => panic!("{name}"),
    }
}

fn hex(b: &[u8]) -> String {
    b.iter().fold(String::new(), |mut s, c| {
        write!(s, "{c:02x}").unwrap();
        s
    })
}

fn tried(r: Result<String, Stop>) -> String {
    match r {
        Ok(s) => s,
        Err(Stop::Size) => "size".into(),
        Err(Stop::Model(_)) => "model".into(),
        Err(e) => panic!("{e:?}"),
    }
}

fn answer(ws: &mut Ws, x: Field, f: &[String]) -> Result<String, Stop> {
    let latin = |b: Vec<u8>| b.iter().map(|c| *c as char).collect::<String>();
    match &*f[0] {
        "G" => {
            let a: Vec<Dec> = f[7..].iter().map(|x| value(x)).collect();
            let v = function(ws, &f[6], &a)?;
            match &*f[1] {
                "value" => ws.set(x, v)?,
                "rounded" => ws.set_rounded(x, v)?,
                "checked" => ws.set_checked(x, v)?,
                _ => ws.set_checked_rounded(x, v)?,
            }
            Ok(hex(&ws.text(x)?))
        }
        "E" => {
            let v = value(&f[5]);
            if f.len() > 6 {
                // COMPUTE to a picture with + - or $, as the translator writes it
                let (digits, decimals) = (f[7].parse::<i64>().unwrap(), f[8].parse::<i64>().unwrap());
                let kept = if f[1] == "1" { as_picture_rounded(v, digits, decimals) } else { as_picture(v, digits, decimals) };
                ws.set(x, kept?)?
            } else if f[1] == "1" {
                ws.set_rounded(x, v)?
            } else {
                ws.set(x, v)?
            };
            Ok(hex(&ws.text(x)?))
        }
        "L" => {
            let b: Vec<u8> = (0..f[6].len() / 2).map(|i| u8::from_str_radix(&f[6][2 * i..2 * i + 2], 16).unwrap()).collect();
            ws.set_raw(x, b)?;
            let at = ws.loc(x)?;
            let all = [
                ws.get(x).map(|v| shown(&v)),
                ws.show(x).map(latin),
                ws.digits(x).map(latin),
                ws.is_numeric_field(at).map(|b| b.to_string()),
            ];
            Ok(all.map(tried).join("|"))
        }
        "cmp" => {
            let (a, b) = (value(&f[1]), value(&f[2]));
            Ok(format!("{}{}{}{}{}{}", a == b, a != b, a < b, a <= b, a > b, a >= b))
        }
        k => panic!("{k}"),
    }
}

fn program(ws: &mut Ws) -> Flow {
    let mut out = vec![];
    for (i, f) in cases().iter().enumerate() {
        let a = answer(ws, Field(i), f);
        out.extend(tried(a).chars().map(|c| c as u8).chain(*b"\n"));
    }
    std::fs::write(std::env::args().nth(2).unwrap(), out).unwrap();
    Ok(())
}

fn main() {
    let mut items: Vec<Item> = cases().iter().enumerate().map(|(i, f)| field(f, leak(format!("x{i}")))).collect();
    items.push(num("last", 10, 0));
    run(leak(data(leak(items), &[], &[])), &[], program)
}
