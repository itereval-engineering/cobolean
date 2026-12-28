//! PERFORM, CALL, and the run of a whole program.
use crate::console::Console;
use crate::data::Data;
use crate::dec::Dec;
use crate::outside::Outside;
use crate::value::*;
use crate::ws::{Paragraph, Ws};
use std::io::{BufReader, BufWriter, Write};
use std::panic::{catch_unwind, set_hook, AssertUnwindSafe};

type Bool = Result<bool, Stop>;

/// Nested PERFORMs, and the stack that they may need.
const DEPTH: usize = 20_000;
const STACK: usize = 50_000 * DEPTH;
/// What stays free, for the library itself and for the end of the program.
const MARGIN: usize = 4_000_000;

/// PERFORM n TIMES
pub fn times(n: impl Into<Dec>) -> Result<std::ops::Range<i128>, Stop> {
    Ok(0..integer(n)?)
}

impl Ws {
    /// Paragraphs from `first` to the end of `last`, following GO TO.
    pub fn perform(&mut self, first: Para, last: Para) -> Flow {
        if self.depth == DEPTH {
            return bad("too many nested PERFORMs");
        }
        self.depth += 1;
        let r = self.walk(first.0, last.0);
        self.depth -= 1;
        r
    }

    fn walk(&mut self, mut i: usize, last: usize) -> Flow {
        loop {
            let Some(p) = self.paras.get(i) else { return Err(Stop::StopRun) };
            match p(self) {
                Err(Stop::GoTo(target)) => i = target.0,
                Ok(()) if i != last => i += 1,
                r => return r,
            }
        }
    }

    /// CALL of a COBOL program: its paragraphs, until the end or GOBACK.
    pub fn call(&mut self, first: Para, last: Para) -> Flow {
        match self.perform(first, last) {
            Err(Stop::GoBack) => Ok(()),
            r => r,
        }
    }

    /// CALL of a program that was not translated: GnuCOBOL stops when it does not find it.
    pub fn call_external<'a>(&mut self, name: impl Into<Val<'a>>) -> Bool {
        Err(Stop::Fatal(format!("program '{}' not found", String::from_utf8_lossy(&name.into().text()?))))
    }

    /// CALL of a name that is not among the literals of the source.
    pub fn call_unknown(&mut self) -> Bool {
        bad("CALL of a program whose name is not in the source")
    }

    /// IBM: a main program that runs past its last statement is terminated (IGZ0037S).
    pub fn past_end(&mut self) -> Bool {
        Err(Stop::Fatal("the program ran past its last statement".into()))
    }

    /// Runs the program to its end: RETURN-CODE.
    fn whole(&mut self, program: Paragraph) -> Res<i128> {
        match program(self) {
            Ok(()) | Err(Stop::StopRun | Stop::GoBack) => (),
            Err(Stop::GoTo(_)) => return bad("jump out of the program"),
            Err(e) => return Err(e),
        }
        if self.ibm && self.disks.iter().any(|d| d.sort.is_some()) {
            return bad("end of the run inside a SORT");
        }
        self.finish_all()?;
        let code = match self.layout.find("return_code") {
            Ok(f) => integer(self.get(Field(f))?)?,
            Err(_) => 0,
        };
        self.terminal.finish(&mut self.console)?;
        Ok(code)
    }
}

fn console() -> Console {
    Console::new(
        Box::new(BufReader::new(std::io::stdin())),
        Box::new(BufWriter::with_capacity(1 << 16, std::io::stdout())),
        Box::new(std::io::stderr()),
    )
}

/// Runs a program: the exit code. 1: an error that stops the COBOL program too; 77: outside the model.
pub(crate) fn execute(data: &Data, paras: &[Paragraph], program: Paragraph, outside: Option<Box<dyn Outside>>, console: Console) -> i32 {
    let args = std::env::args_os().skip(1).map(|a| a.into_encoded_bytes()).collect();
    let mut ws = match Ws::new(data, paras, console, args) {
        Ok(ws) => ws,
        Err(e) => {
            eprintln!("OUT OF MODEL: {e:?}");
            return 77;
        }
    };
    ws.outside = outside;
    let top = 0u8;
    ws.floor = (std::ptr::addr_of!(top) as usize).saturating_sub(STACK - MARGIN);
    let r = catch_unwind(AssertUnwindSafe(|| ws.whole(program))).unwrap_or_else(|why| match why.downcast() {
        Ok(stop) => Err(*stop),
        Err(_) => bad("defect of the library"),
    });
    let mut ending = String::new();
    let (mut code, message) = match r {
        Ok(whole) => {
            ending = format!("code {whole}");
            (whole.rem_euclid(256) as i32, None)
        }
        Err(Stop::Fatal(why)) => match ws.terminal.finish(&mut ws.console).and_then(|()| ws.finish_all()) {
            Ok(()) => {
                ending = "abend".into();
                (1, Some(format!("runtime error: {why}")))
            }
            Err(e) => (77, Some(format!("OUT OF MODEL: {e:?}"))),
        },
        Err(Stop::Model(why)) => (77, Some(format!("OUT OF MODEL: {why}"))),
        Err(_) => (77, Some("OUT OF MODEL: SizeError".into())),
    };
    let closed = ws.terminal.close(&mut ws.console);
    let flushed = ws.console.flush();
    if let Some(m) = message {
        let _ = writeln!(ws.console.err, "{m}");
    }
    // what is written stays, but an indexed file is not saved: dropping `ws` flushes the others
    if closed.is_err() || flushed.is_err() || !say_ending(&ending) {
        code = 77;
    }
    code
}

/// For the script of a job, which needs the whole RETURN-CODE and not the 8 bits that a process returns.
fn say_ending(ending: &str) -> bool {
    match std::env::var_os("COBOLEAN_ENDING") {
        Some(place) if !place.is_empty() && !ending.is_empty() => std::fs::write(place, ending).is_ok(),
        _ => true,
    }
}

/// The `main` of a translated program. `paras`: every paragraph, in order; `program`: the main program.
pub fn run(data: &'static Data, paras: &[Paragraph], program: Paragraph) -> ! {
    run_with(data, paras, program, || None)
}

/// `run`, with something that answers EXEC SQL and EXEC CICS.
pub fn run_with(data: &'static Data, paras: &[Paragraph], program: Paragraph, outside: fn() -> Option<Box<dyn Outside>>) -> ! {
    set_hook(Box::new(|p| eprintln!("{p}")));
    let paras = paras.to_vec();
    let body = move || execute(data, &paras, program, outside(), console());
    // deep PERFORMs need a large stack, that the main thread does not have
    let code = match std::thread::Builder::new().stack_size(STACK).spawn(body) {
        Ok(t) => t.join().unwrap_or(77),
        Err(e) => {
            eprintln!("OUT OF MODEL: no memory for the stack: {e}");
            77
        }
    };
    std::process::exit(code)
}
