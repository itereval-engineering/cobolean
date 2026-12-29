//! The data division as the generator writes it (twin of `Data` in the model), and its layout in memory.
use crate::dec::parse_small;
use crate::value::{bad, Res};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Usage {
    /// DISPLAY, sign on the last digit
    Disp,
    /// SIGN LEADING
    Lead,
    /// SIGN TRAILING SEPARATE
    SepT,
    /// SIGN LEADING SEPARATE
    SepL,
    Comp3,
    Comp,
    Comp5,
    /// COMP-X: as COMP-5, the bytes in the order of COMP.
    Compx,
    Index,
    /// The same formats of IBM Enterprise COBOL: EBCDIC sign zones, big-endian binary of 2, 4 or 8 bytes.
    Zdisp,
    Zlead,
    Zcomp3,
    Zcomp,
    Zcomp5,
}

impl Usage {
    pub(crate) fn zoned(self) -> bool {
        use Usage::*;
        matches!(self, Disp | Lead | SepT | SepL | Zdisp | Zlead)
    }

    pub(crate) fn binary(self) -> bool {
        use Usage::*;
        matches!(self, Comp | Comp5 | Compx | Index | Zcomp | Zcomp5)
    }

    /// Binary fields that hold more than their PICTURE says.
    pub(crate) fn native(self) -> bool {
        use Usage::*;
        matches!(self, Comp5 | Compx | Index | Zcomp5)
    }
}

/// The format of a numeric field.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Num {
    pub digits: u32,
    pub scale: u32,
    pub signed: bool,
    pub usage: Usage,
}

impl Num {
    pub fn size(&self) -> usize {
        use Usage::*;
        let d = self.digits as usize;
        match self.usage {
            Disp | Lead | Zdisp | Zlead => d,
            SepT | SepL => d + 1,
            Comp3 | Zcomp3 => d / 2 + 1,
            Comp | Comp5 | Compx | Index if d <= 2 => 1,
            _ if d <= 4 => 2,
            _ if d <= 9 => 4,
            _ => 8,
        }
    }
}

#[derive(Clone, Copy, Debug)]
pub enum Kind {
    Group,
    Num(Num),
    /// COMP-2 (`long`) or COMP-1 of GnuCOBOL
    Float {
        long: bool,
    },
    /// `right`: JUSTIFIED RIGHT
    Text {
        size: usize,
        right: bool,
    },
    /// `pic`: the expanded picture; `comma`: DECIMAL-POINT IS COMMA.
    Edited {
        pic: &'static str,
        blank_when_zero: bool,
        comma: bool,
    },
}

/// A VALUE clause.
#[derive(Clone, Copy, Debug)]
pub enum Lit {
    None,
    Num(i128, u32),
    Str(&'static [u8]),
    Fill(&'static [u8]),
}

#[derive(Clone, Copy, Debug)]
pub struct Item {
    name: &'static str,
    kind: Kind,
    /// OCCURS, or 0
    occurs: usize,
    redefines: Option<&'static str>,
    value: Lit,
    children: &'static [Item],
}

const fn item(name: &'static str, kind: Kind, children: &'static [Item]) -> Item {
    Item { name, kind, occurs: 0, redefines: None, value: Lit::None, children }
}

pub const fn group(name: &'static str, children: &'static [Item]) -> Item {
    item(name, Kind::Group, children)
}

/// An unsigned DISPLAY number, unless an option says otherwise.
pub const fn num(name: &'static str, digits: u32, scale: u32) -> Item {
    item(name, Kind::Num(Num { digits, scale, signed: false, usage: Usage::Disp }), &[])
}

/// COMP-1 of GnuCOBOL
pub const fn float(name: &'static str) -> Item {
    item(name, Kind::Float { long: false }, &[])
}

/// COMP-2 of GnuCOBOL
pub const fn double(name: &'static str) -> Item {
    item(name, Kind::Float { long: true }, &[])
}

pub const fn text(name: &'static str, size: usize) -> Item {
    item(name, Kind::Text { size, right: false }, &[])
}

/// JUSTIFIED RIGHT
pub const fn text_right(name: &'static str, size: usize) -> Item {
    item(name, Kind::Text { size, right: true }, &[])
}

pub const fn edited(name: &'static str, pic: &'static str) -> Item {
    item(name, Kind::Edited { pic, blank_when_zero: false, comma: false }, &[])
}

impl Item {
    pub const fn signed(mut self) -> Item {
        match &mut self.kind {
            Kind::Num(n) => n.signed = true,
            _ => panic!("signed: not a number"),
        }
        self
    }
    pub const fn usage(mut self, usage: Usage) -> Item {
        match &mut self.kind {
            Kind::Num(n) => n.usage = usage,
            _ => panic!("usage: not a number"),
        }
        self
    }
    pub const fn blank_when_zero(mut self) -> Item {
        match &mut self.kind {
            Kind::Edited { blank_when_zero, .. } => *blank_when_zero = true,
            _ => panic!("blank_when_zero: not an edited field"),
        }
        self
    }
    /// DECIMAL-POINT IS COMMA, for an edited field
    pub const fn comma(mut self) -> Item {
        match &mut self.kind {
            Kind::Edited { comma, .. } => *comma = true,
            _ => panic!("comma: not an edited field"),
        }
        self
    }
    pub const fn occurs(mut self, n: usize) -> Item {
        self.occurs = n;
        self
    }
    pub const fn redefines(mut self, name: &'static str) -> Item {
        self.redefines = Some(name);
        self
    }
    /// VALUE of a number, as it is written: `"-3.25"`
    pub const fn number(mut self, value: &str) -> Item {
        self.value = match parse_small(value) {
            Some((coef, scale)) => Lit::Num(coef, scale),
            None => panic!("number: not a number of 38 digits or less"),
        };
        self
    }
    pub const fn chars(mut self, value: &'static [u8]) -> Item {
        self.value = Lit::Str(value);
        self
    }
    pub const fn all(mut self, pattern: &'static [u8]) -> Item {
        self.value = Lit::Fill(pattern);
        self
    }

    /// Bytes of one occurrence.
    fn unit(&self) -> usize {
        match &self.kind {
            Kind::Group => self.children.iter().filter(|c| c.redefines.is_none()).map(Item::total).sum(),
            Kind::Num(n) => n.size(),
            Kind::Float { long } => 4 << *long as usize,
            Kind::Text { size, .. } => *size,
            Kind::Edited { pic, .. } => pic.bytes().filter(|c| *c != b'V').count(),
        }
    }

    fn total(&self) -> usize {
        self.unit() * self.occurs.max(1)
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum Org {
    Line,
    Sequential,
    Indexed,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum Access {
    Sequential,
    Random,
    Dynamic,
}

/// Most alternate keys of a file (GnuCOBOL and VSAM allow more, no program does).
const ALTS: usize = 32;

/// FILE-CONTROL and FD of a file.
#[derive(Clone, Copy, Debug)]
pub struct File {
    #[allow(dead_code)] // for the reader, and for `{:?}`
    pub(crate) name: &'static str,
    /// The file name, `<stdin>` or `<stdout>`.
    pub(crate) assign: &'static str,
    pub(crate) record: &'static str,
    pub(crate) org: Org,
    pub(crate) access: Access,
    /// RECORD KEY
    pub(crate) key: Option<&'static str>,
    /// ALTERNATE RECORD KEYs, and whether duplicates are allowed.
    pub(crate) alt: [Option<(&'static str, bool)>; ALTS],
    /// Smallest size of the records if it varies, else 0.
    pub(crate) varying: usize,
    pub(crate) depending: Option<&'static str>,
    pub(crate) status: Option<&'static str>,
    /// The field that holds the file name.
    pub(crate) assign_to: Option<&'static str>,
    pub(crate) optional: bool,
    /// A USE procedure handles the errors of the file: they never stop the program by themselves.
    pub(crate) declared: bool,
}

/// A sequential file, unless an option says otherwise.
pub const fn file(name: &'static str, assign: &'static str, record: &'static str) -> File {
    File {
        name,
        assign,
        record,
        org: Org::Sequential,
        access: Access::Sequential,
        key: None,
        alt: [None; ALTS],
        varying: 0,
        depending: None,
        status: None,
        assign_to: None,
        optional: false,
        declared: false,
    }
}

macro_rules! options {
    ($($(#[$m:meta])* $f:ident($($a:ident: $t:ty)?) $field:ident = $v:expr;)*) => {
        impl File { $($(#[$m])* pub const fn $f(mut self $(, $a: $t)?) -> File { self.$field = $v; self })* }
    };
}
options! {
    /// LINE SEQUENTIAL
    line() org = Org::Line;
    indexed() org = Org::Indexed;
    random() access = Access::Random;
    dynamic() access = Access::Dynamic;
    key(field: &'static str) key = Some(field);
    /// Records of variable size, and the smallest one
    varying(smallest: usize) varying = smallest;
    depending(field: &'static str) depending = Some(field);
    status(field: &'static str) status = Some(field);
    assign_to(field: &'static str) assign_to = Some(field);
    optional() optional = true;
    declared() declared = true;
}

impl File {
    const fn alt(mut self, field: &'static str, duplicates: bool) -> File {
        let mut i = 0;
        while self.alt[i].is_some() {
            i += 1;
        }
        self.alt[i] = Some((field, duplicates));
        self
    }
    pub const fn alternate_key(self, field: &'static str) -> File {
        self.alt(field, false)
    }
    /// ALTERNATE RECORD KEY ... WITH DUPLICATES
    pub const fn alternate_key_duplicates(self, field: &'static str) -> File {
        self.alt(field, true)
    }
}

#[derive(Clone, Copy, Debug)]
pub struct Data {
    pub(crate) items: &'static [Item],
    /// LINKAGE items: no storage of their own, `bind` gives them an address.
    pub(crate) linkage: &'static [Item],
    pub(crate) files: &'static [File],
    pub(crate) comma: bool,
    pub(crate) ibm: bool,
}

pub const fn data(items: &'static [Item], linkage: &'static [Item], files: &'static [File]) -> Data {
    Data { items, linkage, files, comma: false, ibm: false }
}

impl Data {
    /// DECIMAL-POINT IS COMMA
    pub const fn decimal_comma(mut self) -> Data {
        self.comma = true;
        self
    }
    /// IBM Enterprise COBOL: EBCDIC order and files, no initial value without VALUE.
    pub const fn ibm(mut self) -> Data {
        self.ibm = true;
        self
    }
}

/// An item once laid out.
#[derive(Debug)]
pub(crate) struct Info {
    pub name: &'static str,
    pub off: usize,
    pub size: usize,
    pub kind: Kind,
    /// (occurrences, stride), the outermost first
    pub dims: Vec<(usize, usize)>,
    pub filler: bool,
    pub value: Lit,
    /// (position, occurrences) of the children that own storage
    pub children: Vec<(usize, usize)>,
    /// The level 01 item it belongs to.
    pub top: usize,
}

/// A level 01 item: where it starts and ends. A LINKAGE item has no address before `bind`.
#[derive(Debug)]
pub(crate) struct Top {
    pub at: Option<(usize, usize)>,
    pub size: usize,
    pub linkage: bool,
    pub redefines: bool,
    pub first: usize,
}

/// Every item in the order of the source (parents before children, LINKAGE last).
#[derive(Debug, Default)]
pub(crate) struct Layout {
    pub infos: Vec<Info>,
    pub tops: Vec<Top>,
    pub size: usize,
}

fn origin(it: &Item, next: usize, seen: &[(&'static str, usize)]) -> Res<usize> {
    match it.redefines {
        None => Ok(next),
        Some(r) => match seen.iter().rev().find(|(n, _)| *n == r) {
            Some((_, at)) => Ok(*at),
            None => bad("REDEFINES of an unknown field"),
        },
    }
}

impl Layout {
    pub fn new(data: &Data) -> Res<Layout> {
        let mut l = Layout::default();
        let mut seen = vec![];
        for it in data.items {
            let at = origin(it, l.size, &seen)?;
            seen.push((it.name, at));
            let first = l.infos.len();
            l.tops.push(Top { at: Some((0, at + it.total())), size: it.total(), linkage: false, redefines: it.redefines.is_some(), first });
            l.lay(it, at, &[])?;
            if it.redefines.is_none() {
                l.size += it.total();
            }
        }
        for it in data.linkage {
            let first = l.infos.len();
            l.tops.push(Top { at: None, size: it.total(), linkage: true, redefines: false, first });
            l.lay(it, 0, &[])?;
        }
        Ok(l)
    }

    fn lay(&mut self, it: &Item, off: usize, dims: &[(usize, usize)]) -> Res<()> {
        let size = it.unit();
        let mut dims = dims.to_vec();
        if it.occurs > 0 {
            dims.push((it.occurs, size));
        }
        let me = self.infos.len();
        self.infos.push(Info {
            name: it.name,
            off,
            size,
            kind: it.kind,
            dims: dims.clone(),
            filler: it.name.starts_with("filler_"),
            value: it.value,
            children: vec![],
            top: self.tops.len() - 1,
        });
        let (mut next, mut seen) = (off, vec![]);
        for c in it.children {
            let at = origin(c, next, &seen)?;
            seen.push((c.name, at));
            if c.redefines.is_none() {
                let child = self.infos.len();
                self.infos[me].children.push((child, c.occurs.max(1)));
                next += c.total();
            }
            self.lay(c, at, &dims)?;
        }
        Ok(())
    }

    pub fn find(&self, name: &str) -> Res<usize> {
        self.infos.iter().position(|i| i.name == name).map_or_else(|| bad("unknown field"), Ok)
    }
}
