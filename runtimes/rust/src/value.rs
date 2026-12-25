//! Values handed to the library, and the ways a statement can stop.
use crate::dec::Dec;
use std::borrow::Cow;

/// Why the normal course of the program is interrupted; propagated by `?`.
/// Deliberately without `PartialEq`: comparing two `Result`s instead of two values must not compile.
#[derive(Debug, Clone)]
pub enum Stop {
    /// ON SIZE ERROR: division by zero, or a value that does not fit its PICTURE.
    Size,
    /// Behaviour outside the model (invalid digits, subscript out of range...): exit code 77, never a guess.
    Model(&'static str),
    /// An I/O error that nobody handles: the program is stopped with exit code 1.
    Fatal(String),
    /// STOP RUN
    StopRun,
    GoBack,
    GoTo(Para),
}

/// A paragraph: its position in the list given to `run`.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Para(pub usize);

/// A field: its position in the data division, parents before children, LINKAGE last.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Field(pub usize);

/// A file: its position in the list of files.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct FileId(pub usize);

/// The address of a field, for the statements that write into it.
#[derive(Clone, Copy, Debug)]
pub struct Loc {
    pub(crate) field: usize,
    pub(crate) off: usize,
}

/// An argument that is not there.
#[derive(Clone, Copy, Debug)]
pub struct NONE;

pub type Flow = Result<(), Stop>;
pub(crate) type Res<T> = Result<T, Stop>;

pub(crate) fn bad<T>(why: &'static str) -> Res<T> {
    Err(Stop::Model(why))
}

/// A figurative constant: a pattern repeated to the size of the receiving field.
#[derive(Clone, Copy, Debug)]
pub struct ALL<'a>(pub &'a [u8]);

pub const SPACES: ALL = ALL(b" ");
pub const ZEROS: ALL = ALL(b"0");
pub const HIGH_VALUES: ALL = ALL(b"\xff");
pub const LOW_VALUES: ALL = ALL(b"\0");
pub const QUOTES: ALL = ALL(b"\"");
/// The character of the EBCDIC byte FF.
pub const EBCDIC_HIGH_VALUES: ALL = ALL(b"\x9f");

/// Twin of `V`. Characters are bytes (Latin-1).
#[derive(Clone, Debug)]
pub enum Val<'a> {
    Num(Dec),
    Text(Cow<'a, [u8]>),
    Fill(&'a [u8]),
    None,
    Loc(Loc),
    Field(Field),
    File(FileId),
}

impl From<i64> for Val<'_> {
    fn from(v: i64) -> Self {
        Val::Num(v.into())
    }
}
impl From<NONE> for Val<'_> {
    fn from(_: NONE) -> Self {
        Val::None
    }
}
impl From<Loc> for Val<'_> {
    fn from(v: Loc) -> Self {
        Val::Loc(v)
    }
}
impl From<Dec> for Val<'_> {
    fn from(v: Dec) -> Self {
        Val::Num(v)
    }
}
impl From<Vec<u8>> for Val<'_> {
    fn from(v: Vec<u8>) -> Self {
        Val::Text(Cow::Owned(v))
    }
}
impl<'a> From<&'a Vec<u8>> for Val<'a> {
    fn from(v: &'a Vec<u8>) -> Self {
        Val::Text(Cow::Borrowed(v))
    }
}
impl<'a> From<&'a [u8]> for Val<'a> {
    fn from(v: &'a [u8]) -> Self {
        Val::Text(Cow::Borrowed(v))
    }
}
impl<'a, const N: usize> From<&'a [u8; N]> for Val<'a> {
    fn from(v: &'a [u8; N]) -> Self {
        Val::Text(Cow::Borrowed(v))
    }
}
impl<'a> From<ALL<'a>> for Val<'a> {
    fn from(v: ALL<'a>) -> Self {
        Val::Fill(v.0)
    }
}

impl<'a> Val<'a> {
    pub(crate) fn number(self) -> Res<Dec> {
        match self {
            Val::Num(d) => Ok(d),
            _ => bad("number expected"),
        }
    }

    /// Characters, but not a figurative constant.
    pub(crate) fn text(self) -> Res<Cow<'a, [u8]>> {
        match self {
            Val::Text(t) => Ok(t),
            _ => bad("text expected"),
        }
    }

    /// Characters; a figurative constant gives its pattern once (`text1` of the model).
    pub(crate) fn pattern(self) -> Res<Cow<'a, [u8]>> {
        match self {
            Val::Text(t) => Ok(t),
            Val::Fill(p) => Ok(Cow::Borrowed(p)),
            _ => bad("text expected"),
        }
    }
}

/// An element of a list of arguments.
pub trait Arg {
    #[doc(hidden)]
    fn val(&self) -> Val<'_>;
}

macro_rules! args {
    ($($t:ty: $s:ident => $v:expr;)*) => { $(impl Arg for $t { fn val(&self) -> Val<'_> { let $s = self; $v } })* };
}
args! {
    Dec: s => Val::Num(s.clone());
    i32: s => i64::from(*s).into();
    i64: s => (*s).into();
    Vec<u8>: s => s.into();
    &[u8]: s => (*s).into();
    ALL<'_>: s => Val::Fill(s.0);
    NONE: _s => Val::None;
    Loc: s => Val::Loc(*s);
    Field: s => Val::Field(*s);
    FileId: s => Val::File(*s);
}
impl<const N: usize> Arg for [u8; N] {
    fn val(&self) -> Val<'_> {
        self.into()
    }
}

/// An integer of the program as a machine integer.
pub(crate) fn integer(v: impl Into<Dec>) -> Res<i128> {
    let v = v.into();
    match v.small() {
        Some(n) if v.is_integer() => Ok(n),
        _ => bad("integer expected"),
    }
}

/// `fit` of the model: cuts or pads with spaces to the size of the receiving area.
pub(crate) fn fit(v: &Val, to: &mut [u8], right: bool) -> Res<()> {
    match v {
        Val::Fill([]) => return bad("empty pattern"),
        Val::Fill([c]) => to.fill(*c),
        Val::Fill(p) => to.iter_mut().zip(p.iter().cycle()).for_each(|(t, c)| *t = *c),
        Val::Text(s) => {
            let n = s.len().min(to.len());
            if right {
                let pad = to.len() - n;
                to[..pad].fill(b' ');
                to[pad..].copy_from_slice(&s[s.len() - n..]);
            } else {
                to[..n].copy_from_slice(&s[..n]);
                to[n..].fill(b' ');
            }
        }
        _ => return bad("text expected"),
    }
    Ok(())
}

pub(crate) fn fitted(v: &Val, size: usize) -> Res<Vec<u8>> {
    let mut t = vec![0; size];
    fit(v, &mut t, false)?;
    Ok(t)
}
