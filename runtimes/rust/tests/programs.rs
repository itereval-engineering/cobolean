//! Whole programs: PERFORM, GO TO, CALL, ON SIZE ERROR, the end of a run, the outside. The test starts itself once per case.
use cobol::outside::{Answer, Area, Outside, Passed};
use cobol::*;
use std::process::{Command, Stdio};

static ITEMS: &[Item] = &[
    num("n", 3, 0).number("0"),
    num("q", 5, 2).signed().number("0"),
    group("tb", &[num("case_t", 4, 0).occurs(5)]),
    text("t", 12),
    num("return_code", 9, 0).signed().usage(Usage::Comp5).number("0"),
];
static DATA: Data = data(ITEMS, &[], &[]);
const N: Field = Field(0);
const Q: Field = Field(1);
const CASE_T: Field = Field(3);
const T: Field = Field(4);
const RETURN_CODE: Field = Field(5);

mod para {
    use cobol::Para;
    pub const LOOP: Para = Para(1);
    pub const SKIP: Para = Para(2);
    pub const END_LOOP: Para = Para(3);
    pub const LEAVES: Para = Para(5);
    pub const DEEP: Para = Para(6);
    pub const LAST: Para = Para(7);
}

/// The program of INTERFACE.md.
fn start(ws: &mut Ws) -> Flow {
    ws.perform(para::LOOP, para::END_LOOP)?;
    for _ in times(3)? {
        computed(ws)?;
    }
    ws.set(N, 1)?;
    while ws.get(N)? <= 5 {
        ws.set_at(CASE_T, ws.get(N)? * ws.get(N)? * 7, &[ws.get(N)?])?;
        ws.display(&[b"CASE ", &ws.show(N)?, b" ", &ws.show_at(CASE_T, &[ws.get(N)?])?])?;
        ws.set(N, ws.get(N)? + 1)?;
    }
    return Err(GoTo(para::LAST));
}
fn turns(ws: &mut Ws) -> Flow {
    ws.set(N, ws.get(N)? + 1)?;
    if ws.get(N)? == 2 {
        return Err(GoTo(para::SKIP));
    }
    if ws.get(N)? > 3 {
        return Err(GoTo(para::END_LOOP));
    }
    ws.display(&[b"TURN ", &ws.show(N)?])?;
    Ok(())
}
fn skip(_: &mut Ws) -> Flow {
    Err(GoTo(para::LOOP))
}
fn end_loop(ws: &mut Ws) -> Flow {
    ws.set(N, ws.get(N)? - 4)?;
    Ok(())
}
fn computed(ws: &mut Ws) -> Flow {
    if ws.fits(|ws| ws.set_checked_rounded(Q, div(100, ws.get(N)?)?))? {
        ws.display(&[b"Q ", &ws.show(Q)?])?;
    } else {
        ws.display(&[b"SIZE ERROR"])?;
    }
    ws.set(N, ws.get(N)? + 7)?;
    Ok(())
}
fn leaves(ws: &mut Ws) -> Flow {
    ws.display(&[b"IN"])?;
    Err(GoBack)
}
fn deep(ws: &mut Ws) -> Flow {
    ws.perform(para::DEEP, para::DEEP)
}
fn last(ws: &mut Ws) -> Flow {
    ws.display(&[b"END"])?;
    Ok(())
}

struct Echo;
impl Outside for Echo {
    fn ask(&mut self, command: &[u8], given: &[Passed], areas: &[Area]) -> Result<Answer, &'static str> {
        if command == b"REFUSED" {
            return Err("unknown command");
        }
        let mut all = command.to_vec();
        given.iter().for_each(|p| all.extend(&p.data));
        Ok(Answer { ends: command == b"BYE", areas: areas.iter().map(|_| Some(all.clone())).collect() })
    }
}

type Case = (&'static str, fn(&mut Ws) -> Flow, i32, &'static str, &'static str);
/// name, program, exit code, screen, end of the error output
const CASES: &[Case] = &[
    ("interface", |ws| ws.perform(Para(0), para::LAST), 0,
     "TURN 001\nTURN 003\nSIZE ERROR\nQ +014.29\nQ +007.14\nCASE 001 0007\nCASE 002 0028\nCASE 003 0063\nCASE 004 0112\nCASE 005 0175\nEND\n", ""),
    ("fall off the last paragraph", |ws| { ws.perform(para::LAST, para::LOOP)?; ws.display(&[b"NEVER"])?; Ok(()) }, 0, "END\n", ""),
    ("call and GOBACK", |ws| { ws.call(para::LEAVES, para::LAST)?; ws.display(&[b"BACK"])?; Ok(()) }, 0, "IN\nBACK\n", ""),
    ("GOBACK under PERFORM", |ws| { ws.perform(para::LEAVES, para::LEAVES)?; ws.display(&[b"NEVER"])?; Ok(()) }, 0, "IN\n", ""),
    ("STOP RUN under CALL", |ws| { ws.call(para::LAST, para::LOOP)?; ws.display(&[b"NEVER"])?; Ok(()) }, 0, "END\n", ""),
    ("GO TO out of the program", |_| Err(GoTo(para::LAST)), 77, "", "OUT OF MODEL: jump out of the program\n"),
    ("too many PERFORMs", |ws| ws.perform(para::DEEP, para::DEEP), 77, "", "OUT OF MODEL: too many nested PERFORMs\n"),
    ("times", |ws| {
        for n in [dec!(-2), dec!(0), dec!(2)] {
            for _ in times(n)? { ws.display_no_advancing(&[b"."])?; }
        }
        for _ in times(dec!(1.5))? { ws.display(&[b"NEVER"])?; }
        Ok(())
    }, 77, "..", "OUT OF MODEL: integer expected\n"),
    ("return code", |ws| { ws.set(RETURN_CODE, 300)?; Err(StopRun) }, 44, "", ""),
    ("negative return code", |ws| { ws.set(RETURN_CODE, -1)?; Ok(()) }, 255, "", ""),
    ("size error without ON SIZE ERROR", |ws| ws.set(N, div(1, 0)?), 77, "", "OUT OF MODEL: SizeError\n"),
    ("size error in a subscript", |ws| {
        if !ws.fits(|ws| ws.set_checked_at(CASE_T, 1, &[div(1, 0)?]))? { ws.display(&[b"SIZE"])?; }
        Ok(())
    }, 0, "SIZE\n", ""),
    ("other errors cross ON SIZE ERROR", |ws| { ws.fits(|ws| ws.set_checked_at(CASE_T, 1, &[dec!(6)]))?; Ok(()) }, 77, "",
     "OUT OF MODEL: subscript out of range\n"),
    ("subscript that is not an integer", |ws| ws.set_at(CASE_T, 1, &[dec!(1.0)]), 77, "", "OUT OF MODEL: integer expected\n"),
    ("a failed write writes nothing", |ws| {
        ws.set(Q, dec!(1.25))?;
        ws.fits(|ws| ws.set_checked(Q, 100_000))?;
        ws.display(&[&ws.show(Q)?])?;
        Ok(())
    }, 0, "+001.25\n", ""),
    ("large literals", |ws| {
        ws.display(&[if dec!(-123456789012345678901234567890123456789012.50) * 2 < -1 { b"YES" } else { b"NO " }])?;
        Ok(())
    }, 0, "YES\n", ""),
    ("divisions one after the other", |ws| {
        // as in GnuCOBOL: the first quotient keeps its 38 decimals, so the second has more than 1 / 56
        ws.display(&[if div(div(1, 8)?, 7)? == div(1, 56)? { b"EQUAL" } else { b"OTHER" }])?;
        Ok(())
    }, 0, "OTHER\n", ""),
    ("unknown program", |ws| { ws.display(&[b"BEFORE"])?; ws.call_external(b"SUB")?; Ok(()) }, 1, "BEFORE\n",
     "runtime error: program 'SUB' not found\n"),
    ("defect in the program", |_| panic!("defect"), 77, "", "OUT OF MODEL: defect of the library\n"),
    ("arguments", |ws| {
        ws.display(&[&ws.command_line()?, b"|", &ws.show(N)?])?;
        ws.set(N, ws.argument_count()?)?;
        let at = ws.loc(T)?;
        for i in [2, 1, 9] {
            ws.argument_position(i)?;
            ws.accept_argument(at)?;
            ws.display(&[&ws.text(T)?, b"|", &ws.show(N)?])?;
        }
        ws.display(&[&ws.environment(b"COBOL_TEST  ")?, b"|", &ws.environment(b"COBOL_NONE")?, b"|"])?;
        Ok(())
    }, 0, "one two words|000\ntwo words   |002\none         |002\ntwo words   |002\nvalue| |\n", ""),
    ("one instant", |ws| {
        let (day, now) = (ws.clock(b"DATE8")?, ws.current_date()?);
        ws.sleep(dec!(1100), 1000)?;
        let same = now == ws.current_date()? && now.starts_with(&day) && now.len() == 21 && ws.clock(b"TIME")?[..6] == now[8..14];
        ws.display(&[if same { b"SAME" } else { b"DIFF" }])?;
        Ok(())
    }, 0, "SAME\n", ""),
    ("outside", |ws| {
        let (t, q) = (ws.loc(T)?, ws.loc(N)?);
        let ends = ws.exchange(b"SAY ", 2, &[&q, b"X", &t])?;
        ws.display(&[&ws.text(T)?, if ends { b"|END" } else { b"|   " }])?;
        if ws.exchange(b"BYE", 0, &[])? { return Err(StopRun); }
        Ok(())
    }, 0, "SAY 000X    |   \n", ""),
    ("outside that refuses", |ws| { ws.exchange(b"REFUSED", 0, &[])?; Ok(()) }, 77, "", "OUT OF MODEL: unknown command\n"),
];

fn main() {
    if let Some(i) = std::env::var("COBOL_CASE").ok().and_then(|i| i.parse::<usize>().ok()) {
        run_with(&DATA, &[start, turns, skip, end_loop, computed, leaves, deep, last], CASES[i].1, || Some(Box::new(Echo)));
    }
    let me = std::env::current_exe().unwrap();
    let started = CASES.iter().enumerate().map(|(i, _)| {
        let mut c = Command::new(&me);
        c.args(["one", "two words"]).env("COBOL_CASE", i.to_string()).env("COBOL_TEST", "value");
        c.stdin(Stdio::null()).stdout(Stdio::piped()).stderr(Stdio::piped()).spawn().unwrap()
    });
    let mut bad = 0;
    for (child, (name, _, code, screen, error)) in started.collect::<Vec<_>>().into_iter().zip(CASES) {
        let o = child.wait_with_output().unwrap();
        let (out, err) = (String::from_utf8_lossy(&o.stdout), String::from_utf8_lossy(&o.stderr));
        if o.status.code() != Some(*code) || out != *screen || !err.ends_with(error) || error.is_empty() && !err.is_empty() {
            bad += 1;
            println!("DIFFERENT {name}: exit code {:?} (expected {code})\n{out}--\n{err}", o.status.code());
        }
    }
    println!("{} programs, {bad} different", CASES.len());
    std::process::exit(i32::from(bad > 0));
}
