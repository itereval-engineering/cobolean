//! Runs a script of library calls (written by tests/fuzz.py) and writes what each call gives, to compare it with
//! cobolrt.py. SCRIPT: the script; RESULT: the file to write.
//!
//! Arguments: `n:coefficient:scale`, `t:hex`, `f:hex` (figurative), `-` (none), `l:field:i,j` (address), `r:field`, `d:file`.
use cobol::outside::Kind;
use cobol::*;
use std::fmt::Write;

#[derive(Clone)]
enum A {
    N(Dec),
    T(Vec<u8>),
    F(&'static [u8]),
    None,
    L(usize, Vec<Dec>),
    R(Field),
    D(FileId),
}

fn leak<T>(v: T) -> &'static T {
    Box::leak(Box::new(v))
}

fn hex(s: &str) -> Vec<u8> {
    (0..s.len() / 2).map(|i| u8::from_str_radix(&s[2 * i..2 * i + 2], 16).unwrap()).collect()
}

fn unhex(b: &[u8]) -> String {
    b.iter().fold(String::new(), |mut s, c| {
        write!(s, "{c:02x}").unwrap();
        s
    })
}

fn number(c: &str, s: &str) -> Dec {
    // through `parse`, as dec! does for large literals
    let (sign, d) = c.strip_prefix('-').map_or(("", c), |d| ("-", d));
    let n: usize = s.parse().unwrap();
    let d = format!("{d:0>w$}", w = n + 1);
    Dec::parse(&format!("{sign}{}.{}", &d[..d.len() - n], &d[d.len() - n..]))
}

fn arg(s: &str) -> A {
    let p: Vec<&str> = s.split(':').collect();
    match p[0] {
        "n" => A::N(number(p[1], p[2])),
        "t" => A::T(hex(p[1])),
        "f" => A::F(leak(hex(p[1]))),
        "-" => A::None,
        "l" => A::L(p[1].parse().unwrap(), p[2].split(',').filter(|x| !x.is_empty()).map(|x| number(x, "0")).collect()),
        "r" => A::R(Field(p[1].parse().unwrap())),
        "d" => A::D(FileId(p[1].parse().unwrap())),
        _ => panic!("{s}"),
    }
}

struct Node {
    depth: usize,
    item: Item,
}

/// The items of one level, from a list in preorder.
fn tree(nodes: &mut std::iter::Peekable<std::vec::IntoIter<(Node, Vec<String>)>>, depth: usize) -> &'static [Item] {
    let mut out = vec![];
    while nodes.peek().is_some_and(|(n, _)| n.depth == depth) {
        let (n, w) = nodes.next().unwrap();
        let mut it = n.item;
        if w[2] == "group" {
            it = group(leak(w[1].clone()), tree(nodes, depth + 1));
        }
        for o in &w[3..] {
            let (k, v) = o.split_once('=').unwrap_or((o, ""));
            it = match k {
                "occurs" => it.occurs(v.parse().unwrap()),
                "redefines" => it.redefines(leak(v.to_string())),
                "signed" => it.signed(),
                "bwz" => it.blank_when_zero(),
                "comma" => it.comma(),
                "number" => it.number(v),
                "chars" => it.chars(leak(hex(v))),
                "all" => it.all(leak(hex(v))),
                "usage" => it.usage(match v {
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
                    _ => panic!("{v}"),
                }),
                _ => it,
            };
        }
        out.push(it);
    }
    leak(out)
}

fn node(w: &[String]) -> Node {
    let name = leak(w[1].clone());
    let (kind, par) = w[2].split_once('/').unwrap_or((&w[2], ""));
    let par: Vec<&str> = par.split('/').collect();
    let n = |i: usize| par[i].parse().unwrap();
    let item = match kind {
        "group" => group(name, &[]),
        "num" => num(name, n(0), n(1)),
        "text" => text(name, n(0) as usize),
        "textj" => text_right(name, n(0) as usize),
        "edited" => edited(name, leak(String::from_utf8(hex(par[0])).unwrap())),
        _ => panic!("{kind}"),
    };
    Node { depth: w[0].parse().unwrap(), item }
}

fn file_of(w: &[String]) -> File {
    let s = |x: &str| -> &'static str { leak(x.to_string()) };
    let mut f = file(s(&w[1]), leak(String::from_utf8(hex(&w[2])).unwrap()), s(&w[3]));
    for o in &w[4..] {
        let (k, v) = o.split_once('=').unwrap_or((o, ""));
        f = match k {
            "line" => f.line(),
            "indexed" => f.indexed(),
            "random" => f.random(),
            "dynamic" => f.dynamic(),
            "key" => f.key(s(v)),
            "alt" => f.alternate_key(s(v)),
            "altdup" => f.alternate_key_duplicates(s(v)),
            "varying" => f.varying(v.parse().unwrap()),
            "depending" => f.depending(s(v)),
            "status" => f.status(s(v)),
            "assign_to" => f.assign_to(s(v)),
            "optional" => f.optional(),
            "declared" => f.declared(),
            _ => panic!("{k}"),
        };
    }
    f
}

/// What a call gives.
enum Out {
    Num(Dec),
    Text(Vec<u8>),
    Bool(bool),
}
impl From<Dec> for Out {
    fn from(v: Dec) -> Out {
        Out::Num(v)
    }
}
impl From<Vec<u8>> for Out {
    fn from(v: Vec<u8>) -> Out {
        Out::Text(v)
    }
}
impl From<bool> for Out {
    fn from(v: bool) -> Out {
        Out::Bool(v)
    }
}
impl From<()> for Out {
    fn from(_: ()) -> Out {
        Out::Bool(true)
    }
}

impl A {
    fn n(&self) -> Dec {
        match self {
            A::N(n) => n.clone(),
            _ => panic!("number expected"),
        }
    }
    fn val(&self, ws: &Ws) -> Result<Val<'_>, Stop> {
        Ok(match self {
            A::N(n) => n.clone().into(),
            A::T(t) => t.into(),
            A::F(p) => ALL(p).into(),
            A::None => NONE.into(),
            A::L(..) => self.loc(ws)?.into(),
            A::R(_) | A::D(_) => panic!("value expected"),
        })
    }
    fn loc(&self, ws: &Ws) -> Result<Loc, Stop> {
        match self {
            A::L(f, ix) => ws.loc_at(Field(*f), ix),
            _ => panic!("address expected"),
        }
    }
    fn field(&self) -> Field {
        match self {
            A::R(f) => *f,
            _ => panic!("field expected"),
        }
    }
    fn file(&self) -> FileId {
        match self {
            A::D(f) => *f,
            _ => panic!("file expected"),
        }
    }
    fn dynamic(&self, ws: &Ws) -> Result<Box<dyn Arg>, Stop> {
        Ok(match self {
            A::N(n) => Box::new(n.clone()),
            A::T(t) => Box::new(t.clone()),
            A::F(p) => Box::new(ALL(p)),
            A::None => Box::new(NONE),
            A::L(..) => Box::new(self.loc(ws)?),
            A::R(f) => Box::new(*f),
            A::D(f) => Box::new(*f),
        })
    }
}

/// `free!(name: n v)`: a function of a number and a value.
macro_rules! pass {
    ($ws:ident $a:ident $i:ident n) => {{
        $i += 1;
        $a[$i - 1].n()
    }};
    ($ws:ident $a:ident $i:ident v) => {{
        $i += 1;
        $a[$i - 1].val($ws)?
    }};
    ($ws:ident $a:ident $i:ident l) => {{
        $i += 1;
        $a[$i - 1].loc($ws)?
    }};
    ($ws:ident $a:ident $i:ident r) => {{
        $i += 1;
        $a[$i - 1].field()
    }};
    ($ws:ident $a:ident $i:ident d) => {{
        $i += 1;
        $a[$i - 1].file()
    }};
    ($ws:ident $a:ident $i:ident s) => {{
        let v: Vec<Box<dyn Arg>> = $a[$i..].iter().map(|x| x.dynamic($ws)).collect::<Result<_, _>>()?;
        $i = $a.len();
        v
    }};
}
macro_rules! go {
    (@list s $x:ident) => { &$x.iter().map(|b| &**b).collect::<Vec<&dyn Arg>>() };
    (@list $k:ident $x:ident) => { $x };
    ($ws:ident $name:ident $a:ident; free $($f:ident($($x:ident $k:ident),*))* ; methods $($m:ident($($y:ident $l:ident),*))*) => {
        match $name {
            $(stringify!($f) => {
                let mut _i = 0;
                $(let $x = pass!($ws $a _i $k);)*
                Out::from($f($(go!(@list $k $x)),*)?)
            })*
            $(stringify!($m) => {
                let mut _i = 0;
                $(let $y = pass!($ws $a _i $l);)*
                Out::from($ws.$m($(go!(@list $l $y)),*)?)
            })*
            "get" | "text" | "show" | "zoned" | "digits" => {
                let A::L(f, ix) = &$a[0] else { panic!() };
                let f = Field(*f);
                match $name {
                    "get" => $ws.get_at(f, ix)?.into(),
                    "text" => $ws.text_at(f, ix)?.into(),
                    "show" => $ws.show_at(f, ix)?.into(),
                    "zoned" => $ws.zoned_at(f, ix)?.into(),
                    _ => $ws.digits_at(f, ix)?.into(),
                }
            }
            "set" | "raw" | "rounded" | "checked" | "checked_rounded" => {
                let A::L(f, ix) = &$a[0] else { panic!() };
                let (f, v) = (Field(*f), $a[1].val($ws)?);
                match $name {
                    "set" => $ws.set_at(f, v, ix)?,
                    "raw" => $ws.set_raw_at(f, v, ix)?,
                    "rounded" => $ws.set_rounded_at(f, v, ix)?,
                    "checked" => $ws.set_checked_at(f, v, ix)?,
                    _ => $ws.set_checked_rounded_at(f, v, ix)?,
                }
                Out::Bool(true)
            }
            "formula" => formula($a)?.into(),
            "add" => Out::Num($a[0].n() + $a[1].n()),
            "sub" => Out::Num($a[0].n() - $a[1].n()),
            "mul" => Out::Num($a[0].n() * $a[1].n()),
            "neg" => Out::Num(-$a[0].n()),
            "less" => Out::Bool($a[0].n() < $a[1].n()),
            "equal" => Out::Bool($a[0].n() == $a[1].n()),
            _ => panic!("{}", $name),
        }
    };
}

/// Several operations in postfix order: a digit is an operand.
fn formula(a: &[A]) -> Result<Dec, Stop> {
    let A::T(steps) = &a[0] else { panic!("steps expected") };
    let mut stack: Vec<Dec> = vec![];
    for c in steps {
        if c.is_ascii_digit() {
            stack.push(a[1 + usize::from(c - b'0')].n());
            continue;
        }
        let y = stack.pop().unwrap();
        let v = if b"nib".contains(c) {
            match c {
                b'n' => -y,
                b'i' => intpart(y)?,
                _ => fabs(y)?,
            }
        } else {
            let x = stack.pop().unwrap();
            match c {
                b'+' => x + y,
                b'-' => x - y,
                b'*' => x * y,
                b'/' => div(x, y)?,
                b'<' => fmin(&[&x, &y])?,
                _ => Dec::from(i64::from(x == y)),
            }
        };
        stack.push(v);
    }
    Ok(stack.pop().unwrap())
}

fn step(ws: &mut Ws, name: &str, a: &[A]) -> Result<Out, Stop> {
    Ok(go! { ws name a;
    free
        div(x n, y n) power(x n, y n) quotient(x n, y n, z n) cut(x n, y n, z n) remainder(x n, y n, z n)
        fmax(x s) fmin(x s) floor(x n) intpart(x n) fabs(x n) fmod(x n, y n) frem(x n, y n) sqrt(x n) real_function(x n, y v) drawn(x n)
        float_error(x n, y n) settled(x n, y n, z n) certain(x n, y n) positive_root(x n)
        within(x n, y n) as_picture(x n, y n, z n) as_picture_rounded(x n, y n, z n) round_to(x n, y n, z v) is_class(x v, y v) edit_text(x v, y v)
        test_date(x n) integer_of_date(x n) integer_of_day(x n) date_of_integer(x n)
        compare(x v, y v) compare_ebcdic(x v, y v) part(x v, y n, z n) overlay(x v, y n, z n, t v)
        upper(x v) lower(x v) reverse(x v) trim(x v) trim_left(x v) trim_right(x v) concatenate(x s) length(x v)
        ord_(x v) ord_ebcdic(x v) char(x n) char_ebcdic(x n) is_alpha(x v) is_upper(x v) is_lower(x v);
    methods
        text_to_num(x v, y n, z n) unedit(x v) unedit_as(x v, y v, z n) numval(x v) numval_c(x v) numval_c_error(x v) test_numval(x v)
        is_numeric(x v) is_numeric_field(x l) clock(x v) environment(x v) command_line() argument_count() current_date()
        at_end(x d) invalid_key(x d) failed(x d) opened_as(x d, y v)
        display(x s) display_no_advancing(x s) display_error(x s) accept(x l) accept_raw(x l) accept_omitted()
        accept_argument(x l) argument_position(x n) sleep(x n, y n) draw(x l, y v) reset(x s) initialize(x l) bind(x r, y l) unbind(x r)
        string_into(x l, y v, z s) string_into_part(x l, y n, z n, t v, u s) unstring(x v, y v, z v, t n, u s)
        inspect_tally(x v, y s) inspect_replace(x l, y s) inspect_replace_part(x l, y n, z n, t s)
        inspect_convert(x l, y v, z v, t v, u v) inspect_convert_part(x l, y n, z n, t v, u v, p v, q v)
        open_input(x d, y n) open_output(x d, y n) open_extend(x d, y n) open_io(x d, y n)
        close_checked(x d, y n) close_lock_checked(x d, y n) close_no_rewind_checked(x d, y n) close_unit_checked(x d, y n)
        read(x d) read_at_end(x d) read_previous(x d, y n) read_key(x d, y n, z n) start(x d, y v, z n, t n, u n)
        write(x d, y v) write_or(x d, y v) write_after(x d, y v, z v) write_before(x d, y v, z v) rewrite(x d, y v, z n) delete(x d, y n)
        file_error(x d) several_files() call_external(x v) call_unknown() past_end() exchange(x v, y n, z s)
        sort_table(x l, y n, z s) sort_begin(x d) release(x d, y v) sort_file(x d, y s) sort_ordered(x d, y s) return_(x d)
        sort_using(x d, y s) sort_giving(x d, y s) sort_end(x d)
    })
}

/// Calls that leave the state alone: the script goes on after an error.
fn pure(name: &str) -> bool {
    const EFFECTS: &str = "display display_no_advancing display_error accept accept_raw accept_omitted accept_argument argument_position \
        draw reset initialize bind unbind string_into string_into_part unstring inspect_tally inspect_replace inspect_replace_part \
        inspect_convert inspect_convert_part open_input open_output open_extend open_io close_checked close_lock_checked \
        close_no_rewind_checked close_unit_checked read read_at_end read_previous read_key start write write_or write_after \
        write_before rewrite delete file_error several_files call_external call_unknown past_end exchange sort_table sort_begin \
        release sort_file sort_ordered return_ sort_using sort_giving sort_end";
    !EFFECTS.split_whitespace().any(|e| e == name)
}

fn script() -> Vec<Vec<String>> {
    let s = std::fs::read_to_string(std::env::var_os("SCRIPT").unwrap()).unwrap();
    s.lines().map(|l| l.split(' ').map(String::from).collect()).collect()
}

fn body(ws: &mut Ws, out: &mut String) -> Flow {
    let lines = script();
    let fields = lines.iter().filter(|w| w[0] == "item" || w[0] == "link").count();
    for w in lines.iter().filter(|w| w[0] == "do") {
        let args: Vec<A> = w[2..].iter().map(|a| arg(a)).collect();
        match step(ws, &w[1], &args) {
            Ok(Out::Num(v)) => {
                let t = in_argument(v.clone());
                writeln!(out, "n {}e-{} {}", t.big(), t.scale(), v.scale()).unwrap()
            }
            Ok(Out::Text(t)) => writeln!(out, "t {}", unhex(&t)).unwrap(),
            Ok(Out::Bool(b)) => writeln!(out, "b {}", u8::from(b)).unwrap(),
            Err(Stop::Size) => writeln!(out, "SIZE").unwrap(),
            Err(Stop::Model(_)) if pure(&w[1]) => writeln!(out, "MODEL").unwrap(),
            Err(e) => {
                writeln!(out, "{}", if matches!(e, Stop::Fatal(_)) { "FATAL" } else { "MODEL" }).unwrap();
                return Err(e);
            }
        }
    }
    for i in 0..fields {
        // a table without subscript is seen through its group
        if let Ok(t) = ws.text(Field(i)) {
            writeln!(out, "= {i} {}", unhex(&t)).unwrap();
        }
    }
    Ok(())
}

fn program(ws: &mut Ws) -> Flow {
    let mut out = String::new();
    let r = body(ws, &mut out);
    std::fs::write(std::env::var_os("RESULT").unwrap(), out).unwrap();
    r
}

fn main() {
    let _ = Kind::Group;
    let lines = script();
    let part = |k: &str| {
        let v: Vec<_> = lines.iter().filter(|w| w[0] == k).map(|w| (node(&w[1..]), w[1..].to_vec())).collect();
        tree(&mut v.into_iter().peekable(), 0)
    };
    let files: Vec<File> = lines.iter().filter(|w| w[0] == "file").map(|w| file_of(w)).collect();
    let mut d = data(part("item"), part("link"), leak(files));
    if lines.iter().any(|w| w[0] == "comma") {
        d = d.decimal_comma();
    }
    if lines.iter().any(|w| w[0] == "ibm") {
        d = d.ibm();
    }
    run(leak(d), &[], program)
}
