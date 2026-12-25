//! A loop of one million COMPUTE ROUNDED, for the speed.
use cobol::*;

static ITEMS: &[Item] = &[num("i", 7, 0).usage(Usage::Comp), num("t", 13, 2).signed().usage(Usage::Comp3).number("0")];
static DATA: Data = data(ITEMS, &[], &[]);
const I: Field = Field(0);
const T: Field = Field(1);

fn main_p(ws: &mut Ws) -> Flow {
    ws.set(I, 1)?;
    while ws.get(I)? <= 1000000 {
        ws.set_rounded(T, ws.get(T)? + div(ws.get(I)?, 1000)?)?;
        ws.set_checked(I, ws.get(I)? + 1)?;
    }
    ws.display(&[&ws.show(T)?])?;
    return Err(StopRun);
}

fn main() {
    run(&DATA, &[main_p], main_p)
}
