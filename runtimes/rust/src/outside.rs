//! What answers EXEC SQL, EXEC CICS and the full-screen statements (terminal.rs). Not part of `cobol::*`: a program does not name it.
pub use crate::data::{Kind, Num, Usage};
use crate::dec::Dec;
use crate::value::*;
use crate::ws::Ws;

/// A field as the outside sees it.
#[derive(Clone, Copy, Debug)]
pub struct Area {
    pub name: &'static str,
    pub kind: Kind,
    pub size: usize,
}

/// An argument of a command: its bytes, and the field they come from (`None` for a literal or an expression).
#[derive(Clone, Debug)]
pub struct Passed {
    pub data: Vec<u8>,
    pub area: Option<Area>,
}

pub struct Answer {
    /// The program ends here (RETURN, XCTL, abnormal end).
    pub ends: bool,
    /// The bytes of each receiving area, or `None` to leave it unchanged.
    pub areas: Vec<Option<Vec<u8>>>,
}

/// A database, a CICS region...
pub trait Outside {
    /// `Err`: no answer; the program stops with exit code 77.
    fn ask(&mut self, command: &[u8], given: &[Passed], areas: &[Area]) -> Result<Answer, &'static str>;
}

impl Ws {
    fn seen(&self, l: Loc) -> Res<Area> {
        let i = self.info(l.field)?;
        Ok(Area { name: i.name, kind: i.kind, size: i.size })
    }

    /// Sends a command with its `n` first arguments, and fills the others with the answer. True if the program ends there.
    pub fn exchange<'a>(&mut self, command: impl Into<Val<'a>>, n: impl Into<Dec>, args: &[&dyn Arg]) -> Result<bool, Stop> {
        let command = command.into().text()?;
        let Some((sent, receiving)) = usize::try_from(integer(n)?).ok().and_then(|n| args.split_at_checked(n)) else {
            return bad("arguments");
        };
        let mut given = vec![];
        for a in sent {
            given.push(match a.val() {
                Val::Loc(l) => {
                    let area = self.seen(l)?;
                    Passed { data: self.bytes(l.off, area.size)?.to_vec(), area: Some(area) }
                }
                Val::Text(t) => Passed { data: t.into_owned(), area: None },
                Val::Num(v) if v.is_integer() => Passed { data: v.big().to_string().into_bytes(), area: None },
                _ => return bad("argument of a command"),
            });
        }
        let (mut places, mut areas) = (vec![], vec![]);
        for a in receiving {
            let Val::Loc(l) = a.val() else { return bad("answer to a command") };
            places.push(l);
            areas.push(self.seen(l)?);
        }
        let answer = if command.starts_with(b"SCREEN ") {
            self.terminal.ask(&mut self.console, &command, &given, &areas)?
        } else if &command[..] == b"FILE DETAILS" {
            self.file_details(&given[0].data)?
        } else {
            let Some(outside) = &mut self.outside else { return bad("no answer to a command") };
            outside.ask(&command, &given, &areas).map_err(Stop::Model)?
        };
        if answer.areas.len() != areas.len() {
            return bad("answer to a command");
        }
        for ((b, l), area) in answer.areas.iter().zip(places).zip(areas) {
            if let Some(b) = b {
                if b.len() > area.size {
                    return bad("answer longer than the field");
                }
                self.bytes_mut(l.off, b.len())?.copy_from_slice(b);
            }
        }
        Ok(answer.ends)
    }
}
