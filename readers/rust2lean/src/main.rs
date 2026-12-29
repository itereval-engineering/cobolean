//! Rust text -> Lean term `Rust.Program`, with the parser `syn`. TRUSTED: it says which Rust program the
//! theorem talks about. Anything unexpected is an error, never skipped. The program must also compile with
//! rustc against the crate `cobol`: that is what gives each expression its type.
//!
//! Every call must carry its `?`. No item of the program may hide a name of the library that is read here.
use quote::ToTokens;
use std::collections::HashSet;
use std::fmt::Display;
use syn::*;

type R<T> = std::result::Result<T, String>;
fn bad<T>(why: &str, at: &impl ToTokens) -> R<T> {
    Err(format!("{why}: {}", at.to_token_stream().to_string().chars().take(200).collect::<String>()))
}
macro_rules! need { ($c:expr, $why:expr, $at:expr) => { if !$c { return bad($why, $at); } } }

// -- the names of the library (see INTERFACE.md)
fn load(m: &str) -> Option<&'static str> {
    Some(match m { "get" => "value", "text" => "text", "show" => "show", "zoned" => "zoned", "digits" => "digits", "filled" => "filled", "calculated" => "calculated", "loc" => "ref", _ => return None })
}
fn store(m: &str) -> Option<&'static str> {
    Some(match m { "set" => "move", "set_raw" => "raw", "set_rounded" => "round", "set_checked" => "check", "set_checked_rounded" => "checkround", _ => return None })
}
/// Functions that give a value: free functions, and methods of `ws`.
const FREE: &str = "div argument_quotient power compare compare_ebcdic quotient cut ord_ebcdic char_ebcdic part overlay remainder upper lower reverse trim \
    trim_left trim_right length ord_ fmax fmin float_max float_min float_order floor intpart fabs fmod frem is_alpha is_upper is_lower concatenate char integer_of_date \
    integer_of_day date_of_integer test_date drawn sqrt real_function as_picture as_picture_rounded round_to is_class edit_text within whole_within float_error settled certain positive_root";
const METHODS: &str = "text_to_num unedit unedit_as numval numval_c numval_c_error test_numval is_numeric is_numeric_field moved clock environment command_line \
    argument_count current_date at_end invalid_key failed opened_as";
const EFFECTS: &str = "display display_no_advancing display_error accept has_environment set_environment accept_raw accept_omitted accept_argument call_external past_end \
    call_unknown several_files file_error reset initialize string_into string_into_part unstring inspect_tally inspect_replace \
    inspect_replace_part inspect_convert inspect_convert_part sort_table sleep run_command system_routine argument_position exchange draw bind unbind open_input open_output \
    open_extend open_io close close_lock close_no_rewind close_unit read read_at_end read_previous read_key start write write_or write_after \
    write_before rewrite delete sort_begin release sort_file sort_ordered sort_end return_ sort_using sort_giving";
/// Functions whose first argument is a file.
const ON_FILE: &str = "at_end invalid_key failed opened_as file_error open_input open_output open_extend open_io close close_lock close_no_rewind \
    close_unit read read_at_end read_previous read_key start write write_or write_after write_before rewrite delete sort_begin release \
    sort_file sort_ordered sort_end return_ sort_using sort_giving";
const OTHER: &str = "ws program main run times data file group num text text_right edited para run_with parse_small outside";
const CONSTS: &str = "SPACES ZEROS HIGH_VALUES LOW_VALUES QUOTES EBCDIC_HIGH_VALUES ALL NONE ITEMS LINKAGE FILES DATA";
fn within(list: &str, x: &str) -> bool { list.split_whitespace().any(|y| y == x) }
/// Functions with any number of arguments: how many come before the array.
fn fixed(f: &str) -> Option<usize> {
    Some(match f {
        "display" | "display_no_advancing" | "display_error" | "concatenate" | "fmax" | "fmin" | "reset" => 0,
        "inspect_tally" | "inspect_replace" | "sort_file" | "sort_ordered" | "sort_using" | "sort_giving" => 1,
        "string_into" | "sort_table" | "exchange" => 2,
        "inspect_replace_part" => 3,
        "string_into_part" | "unstring" => 4,
        _ => return None,
    })
}
fn figurative(n: &str) -> Option<&'static [u8]> {
    Some(match n { "SPACES" => b" ", "ZEROS" => b"0", "HIGH_VALUES" => b"\xff", "LOW_VALUES" => b"\0", "QUOTES" => b"\"", "EBCDIC_HIGH_VALUES" => b"\x9f", _ => return None })
}

// -- Lean text
fn ls(b: &[u8]) -> String {
    let mut s = String::from("\"");
    for &c in b {
        match c { b'\\' | b'"' => { s.push('\\'); s.push(c as char) } 32..=126 => s.push(c as char), _ => s += &format!("\\x{c:02x}") }
    }
    s + "\""
}
fn lst<T: Display>(x: impl IntoIterator<Item = T>) -> String { format!("[{}]", x.into_iter().map(|t| t.to_string()).collect::<Vec<_>>().join(", ")) }
/// `-12.50` -> `(.negSucc 1249) 2`. The digits are kept as text: no limit of size.
fn decimal(t: &str) -> Option<String> {
    let (minus, d) = match t.strip_prefix('-') { Some(d) => (true, d), None => (false, t) };
    let (i, f) = match d.split_once('.') { Some((_, "")) => return None, Some(x) => x, None => (d, "") };
    if i.is_empty() || !(i.to_string() + f).bytes().all(|c| c.is_ascii_digit()) { return None }
    let all = i.to_string() + f;
    let n = all.trim_start_matches('0');
    let v = if n.is_empty() { "(.ofNat 0)".into() } else if !minus { format!("(.ofNat {n})") } else { format!("(.negSucc {})", pred(n)) };
    Some(format!("{v} {}", f.len()))
}
/// n - 1, for a number without leading zeros, not 0.
fn pred(n: &str) -> String {
    let mut b = n.as_bytes().to_vec();
    for c in b.iter_mut().rev() { if *c == b'0' { *c = b'9' } else { *c -= 1; break } }
    let s = String::from_utf8(b).unwrap();
    let t = s.trim_start_matches('0');
    if t.is_empty() { "0".into() } else { t.into() }
}

// -- small readers
fn ident(e: &Expr) -> R<String> {
    if let Expr::Path(p) = e { if let (true, true, Some(i)) = (p.qself.is_none(), p.attrs.is_empty(), p.path.get_ident()) { return Ok(i.to_string()) } }
    bad("name expected", e)
}
fn is(e: &Expr, n: &str) -> bool { ident(e).is_ok_and(|x| x == n) }
fn text(e: &Expr) -> R<String> {
    if let Expr::Lit(ExprLit { lit: Lit::Str(s), attrs }) = e { if attrs.is_empty() && s.suffix().is_empty() && s.value().is_ascii() { return Ok(s.value()) } }
    bad("ASCII text expected", e)
}
/// The name of a file outside the program: Latin-1, one character per byte.
fn latin(e: &Expr) -> R<Vec<u8>> {
    let Expr::Lit(ExprLit { lit: Lit::Str(s), attrs }) = e else { return bad("text expected", e) };
    need!(attrs.is_empty() && s.suffix().is_empty(), "text expected", e);
    let Some(bytes) = s.value().chars().map(|c| u8::try_from(u32::from(c)).ok()).collect() else { return bad("Latin-1 text expected", e) };
    Ok(bytes)
}
fn byte_text(e: &Expr) -> Option<Vec<u8>> {
    match e { Expr::Lit(ExprLit { lit: Lit::ByteStr(s), attrs }) if attrs.is_empty() && s.suffix().is_empty() => Some(s.value()), _ => None }
}
fn natural(e: &Expr) -> R<String> {
    if let Expr::Lit(ExprLit { lit: Lit::Int(i), attrs }) = e {
        let t = i.to_string();
        if attrs.is_empty() && t.bytes().all(|c| c.is_ascii_digit()) { return Ok(t) }
    }
    bad("plain integer expected", e)
}
/// A native integer, `5` or `-5`.
fn native(e: &Expr) -> Option<R<i64>> {
    let (t, at) = match e {
        Expr::Lit(ExprLit { lit: Lit::Int(_) | Lit::Float(_), .. }) => (natural(e), e),
        Expr::Unary(ExprUnary { op: UnOp::Neg(_), expr, attrs }) if attrs.is_empty() && matches!(**expr, Expr::Lit(_)) => (natural(expr).map(|t| format!("-{t}")), e),
        _ => return None,
    };
    Some(t.and_then(|t| t.parse().or_else(|_| bad("integer over 64 bits", at))))
}
/// `&[a, b]`
fn array(e: &Expr) -> R<Vec<&Expr>> {
    if let Expr::Reference(ExprReference { mutability: None, expr, attrs, .. }) = e {
        if let Expr::Array(a) = &**expr { if attrs.is_empty() && a.attrs.is_empty() { return Ok(a.elems.iter().collect()) } }
    }
    bad("&[...] expected", e)
}
/// `x?` -> x
fn asked(e: &Expr) -> R<&Expr> {
    match e { Expr::Try(t) if t.attrs.is_empty() => Ok(&t.expr), _ => bad("call without `?`", e) }
}
struct Call { on_ws: bool, name: String, args: Vec<Expr> }
/// `f(a)` or `ws.f(a)`
fn call(e: &Expr) -> R<Call> {
    match e {
        Expr::Call(c) if c.attrs.is_empty() => Ok(Call { on_ws: false, name: ident(&c.func)?, args: c.args.iter().cloned().collect() }),
        Expr::MethodCall(m) if m.attrs.is_empty() && m.turbofish.is_none() && is(&m.receiver, "ws") =>
            Ok(Call { on_ws: true, name: m.method.to_string(), args: m.args.iter().cloned().collect() }),
        _ => bad("call expected", e),
    }
}
/// The tokens, one by one: spaces do not count.
fn flat(t: proc_macro2::TokenStream, out: &mut Vec<String>) {
    for x in t {
        match x {
            proc_macro2::TokenTree::Group(g) => { out.push(format!("{:?}", g.delimiter())); flat(g.stream(), out); out.push("end".into()) }
            x => out.push(x.to_string()),
        }
    }
}
fn same(e: &impl ToTokens, text: &str) -> bool {
    let Ok(t) = text.parse() else { return false };
    let (mut a, mut b) = (vec![], vec![]);
    flat(e.to_token_stream(), &mut a);
    flat(t, &mut b);
    a == b
}
fn attributes(a: &[Attribute]) -> R<()> { for x in a { need!(x.path().is_ident("doc"), "attribute", x) } Ok(()) }
/// The constant `X` stands for `x`, or `X_` if `X` is taken.
fn stands(c: &str, name: &str) -> bool { c.trim_end_matches('_') == name.to_ascii_uppercase().trim_end_matches('_') }

#[derive(Default)]
struct Reader { fields: Vec<(String, String)>, files: Vec<(String, String)>, funcs: Vec<String>, paras: Vec<(String, usize)> }

impl Reader {
    // -- expressions
    fn field(&self, e: &Expr) -> R<String> { let n = ident(e)?; self.fields.iter().find(|x| x.0 == n).map_or_else(|| bad("field expected", e), |x| Ok(ls(x.1.as_bytes()))) }
    fn file(&self, e: &Expr) -> R<String> { let n = ident(e)?; self.files.iter().find(|x| x.0 == n).map_or_else(|| bad("file expected", e), |x| Ok(ls(x.1.as_bytes()))) }

    fn expr(&self, e: &Expr) -> R<String> {
        if let Some(n) = native(e) { return Ok(format!("(.num {})", decimal(&n?.to_string()).unwrap())) }
        if let Some(b) = byte_text(e) { return Ok(format!("(.str {})", ls(&b))) }
        match e {
            Expr::Macro(m) if m.attrs.is_empty() && m.mac.path.is_ident("dec") => {
                let t: String = m.mac.tokens.to_string().split_whitespace().collect();
                decimal(&t).map_or_else(|| bad("decimal expected", e), |t| Ok(format!("(.num {t})")))
            }
            Expr::Path(_) => {
                let n = ident(e)?;
                if n == "NONE" { return Ok(".none".into()) }
                figurative(&n).map_or_else(|| bad("unknown name", e), |b| Ok(format!("(.all {})", ls(b))))
            }
            Expr::Paren(p) if p.attrs.is_empty() => { need!(native(&p.expr).is_none(), "native integer", e); self.expr(&p.expr) }
            Expr::Unary(ExprUnary { op: UnOp::Neg(_), expr, attrs }) if attrs.is_empty() => Ok(format!("(.neg {})", self.expr(expr)?)),
            Expr::Binary(b) if b.attrs.is_empty() => {
                let op = match b.op { BinOp::Add(_) => "add", BinOp::Sub(_) => "sub", BinOp::Mul(_) => "mul", _ => return bad("operator", e) };
                need!(native(&b.left).is_none(), "native arithmetic", e);
                Ok(format!("(.{op} {} {})", self.expr(&b.left)?, self.expr(&b.right)?))
            }
            Expr::Call(c) if is(&c.func, "ALL") => {
                need!(c.args.len() == 1, "ALL", e);
                byte_text(&c.args[0]).map_or_else(|| bad("ALL", e), |b| Ok(format!("(.all {})", ls(&b))))
            }
            _ => {
                let c = call(asked(e)?)?;
                let (base, at) = match c.name.strip_suffix("_at") { Some(b) if load(b).is_some() => (b, true), _ => (&*c.name, false) };
                if let (true, Some(m)) = (c.on_ws, load(base)) {
                    need!(c.args.len() == 1 + at as usize, "arguments", e);
                    return Ok(format!("(.read .{m} {} {})", self.field(&c.args[0])?, if at { self.subs(&c.args[1])? } else { "[]".into() }));
                }
                need!(within(if c.on_ws { METHODS } else { FREE }, &c.name), "unknown function", e);
                Ok(format!("(.call {} {})", ls(c.name.as_bytes()), self.args(&c.name, &c.args, e)?))
            }
        }
    }
    fn subs(&self, e: &Expr) -> R<String> {
        let a = array(e)?;
        need!(!a.is_empty() && a.iter().all(|x| native(x).is_none()), "subscripts", e);
        Ok(lst(a.into_iter().map(|x| self.expr(x)).collect::<R<Vec<_>>>()?))
    }
    /// The `i`-th argument of `f`. Files, and the fields of `bind`, `unbind` and `reset`, are passed as constants: the model names them.
    fn arg(&self, f: &str, i: usize, e: &Expr) -> R<String> {
        if i == 0 && within(ON_FILE, f) || f == "sort_using" || f == "sort_giving" { return Ok(format!("(.str {})", self.file(e)?)) }
        if i == 0 && (f == "bind" || f == "unbind") || f == "reset" { return Ok(format!("(.str {})", self.field(e)?)) }
        self.expr(e)
    }
    fn args(&self, f: &str, a: &[Expr], at: &Expr) -> R<String> {
        let n = fixed(f).unwrap_or(a.len());
        need!(fixed(f).is_none() || a.len() == n + 1, "arguments", at);
        let mut out = vec![];
        for (i, x) in a[..n].iter().enumerate() { out.push(self.arg(f, i, x)?) }
        if let Some(t) = a.get(n) {
            for (i, x) in array(t)?.into_iter().enumerate() {
                out.push(match x {
                    Expr::Reference(r) if r.mutability.is_none() && r.attrs.is_empty() => {
                        if let Some(v) = native(&r.expr) { need!(i32::try_from(v?).is_ok(), "integer over 32 bits", x) }
                        need!(byte_text(&r.expr).is_none(), "&b", x);
                        self.arg(f, n + i, &r.expr)?
                    }
                    _ => { need!(byte_text(x).is_some() && f != "reset", "& expected", x); self.arg(f, n + i, x)? }
                });
            }
        }
        Ok(lst(out))
    }

    fn cond(&self, e: &Expr) -> R<String> {
        match e {
            Expr::Paren(p) if p.attrs.is_empty() => self.cond(&p.expr),
            Expr::Unary(ExprUnary { op: UnOp::Not(_), expr, attrs }) if attrs.is_empty() => Ok(format!("(.not {})", self.cond(expr)?)),
            Expr::Binary(b) if b.attrs.is_empty() => {
                let l = match b.op { BinOp::And(_) => Some("and"), BinOp::Or(_) => Some("or"), _ => None };
                if let Some(l) = l { return Ok(format!("(.{l} {} {})", self.cond(&b.left)?, self.cond(&b.right)?)) }
                let c = match b.op { BinOp::Eq(_) => "eq", BinOp::Ne(_) => "ne", BinOp::Lt(_) => "lt", BinOp::Le(_) => "le", BinOp::Gt(_) => "gt", BinOp::Ge(_) => "ge",
                    _ => return bad("operator", e) };
                need!(native(&b.left).is_none(), "native comparison", e);
                Ok(format!("(.cmp .{c} {} {})", self.expr(&b.left)?, self.expr(&b.right)?))
            }
            Expr::Try(_) => Ok(format!("(.test {})", self.expr(e)?)),
            _ => bad("condition", e),
        }
    }

    // -- statements
    fn para(&self, e: &Expr) -> R<usize> {
        if let Expr::Path(p) = e {
            let s: Vec<String> = p.path.segments.iter().map(|s| s.to_token_stream().to_string()).collect();
            if p.qself.is_none() && p.attrs.is_empty() && p.path.leading_colon.is_none() && s.len() == 2 && s[0] == "para" {
                if let Some(x) = self.paras.iter().find(|x| x.0 == s[1]) { return Ok(x.1) }
            }
        }
        bad("paragraph expected", e)
    }
    fn block(&self, b: &Block) -> R<String> { Ok(lst(b.stmts.iter().map(|s| self.stmt(s)).collect::<R<Vec<_>>>()?)) }
    /// The body of a function: its last expression is `Ok(())`, or its end is out of reach (rustc checks it).
    fn body(&self, b: &Block) -> R<String> {
        let s = match b.stmts.split_last() { Some((Stmt::Expr(e, None), r)) if same(e, "Ok(())") => r, _ => &b.stmts[..] };
        Ok(lst(s.iter().map(|s| self.stmt(s)).collect::<R<Vec<_>>>()?))
    }
    fn stmt(&self, s: &Stmt) -> R<String> {
        let Stmt::Expr(e, semi) = s else { return bad("unexpected statement", s) };
        match e {
            Expr::If(i) => return self.if_(i),
            Expr::While(w) if w.attrs.is_empty() && w.label.is_none() => return Ok(format!(".while_ (some {}) {}", self.cond(&w.cond)?, self.block(&w.body)?)),
            Expr::Loop(l) if l.attrs.is_empty() && l.label.is_none() => return Ok(format!(".while_ none {}", self.block(&l.body)?)),
            Expr::ForLoop(f) if f.attrs.is_empty() && f.label.is_none() && matches!(*f.pat, Pat::Wild(_)) => {
                let c = call(asked(&f.expr)?)?;
                need!(!c.on_ws && c.name == "times" && c.args.len() == 1, "for", s);
                return Ok(format!(".forTimes {} {}", self.expr(&c.args[0])?, self.block(&f.body)?));
            }
            _ => need!(semi.is_some(), "`;` expected", s),
        }
        match e {
            Expr::Break(b) if b.attrs.is_empty() && b.label.is_none() && b.expr.is_none() => Ok(".break_".into()),
            Expr::Continue(c) if c.attrs.is_empty() && c.label.is_none() => Ok(".continue_".into()),
            Expr::Return(r) if r.attrs.is_empty() => {
                let Some(v) = &r.expr else { return bad("return", s) };
                if same(v, "Ok(())") { return Ok(".returnOk".into()) }
                if same(v, "Err(StopRun)") { return Ok(".returnStop".into()) }
                if same(v, "Err(GoBack)") { return Ok(".returnBack".into()) }
                let c = call(v)?;
                need!(!c.on_ws && c.name == "Err" && c.args.len() == 1, "return", s);
                let g = call(&c.args[0])?;
                need!(!g.on_ws && g.name == "GoTo" && g.args.len() == 1, "return", s);
                Ok(format!(".returnGoto {}", self.para(&g.args[0])?))
            }
            _ => self.run(asked(e)?),
        }
    }
    /// `ws.set_at(X, v, &[i])`, without `?`
    fn set(&self, c: &Call, e: &Expr) -> R<Option<String>> {
        let (base, at) = match c.name.strip_suffix("_at") { Some(b) => (b, true), None => (&*c.name, false) };
        let (true, Some(m)) = (c.on_ws, store(base)) else { return Ok(None) };
        need!(c.args.len() == 2 + at as usize, "arguments", e);
        Ok(Some(format!(".{m} {} {} {}", self.field(&c.args[0])?, if at { self.subs(&c.args[2])? } else { "[]".into() }, self.expr(&c.args[1])?)))
    }
    fn effect(&self, c: &Call, e: &Expr) -> R<Option<String>> {
        let (f, n) = match c.name.strip_suffix("_checked") { Some(f) if within("close close_lock close_no_rewind close_unit", f) => (f, 2), _ => (&*c.name, 1) };
        if !c.on_ws || !within(EFFECTS, f) { return Ok(None) }
        if f.starts_with("close") { need!(c.args.len() == n, "arguments", e) }
        Ok(Some(format!("{} {}", ls(f.as_bytes()), self.args(f, &c.args, e)?)))
    }
    fn run(&self, e: &Expr) -> R<String> {
        let c = call(e)?;
        if let Some(s) = self.set(&c, e)? { return Ok(format!(".set {s}")) }
        if let Some(s) = self.effect(&c, e)? { return Ok(format!(".eff {s}")) }
        if c.on_ws && (c.name == "perform" || c.name == "call") {
            need!(c.args.len() == 2, "arguments", e);
            return Ok(format!(".{} {} {}", if c.name == "call" { "callProg" } else { "perform" }, self.para(&c.args[0])?, self.para(&c.args[1])?));
        }
        match self.funcs.iter().position(|f| *f == c.name) {
            Some(i) if !c.on_ws && c.args.len() == 1 && is(&c.args[0], "ws") => Ok(format!(".callPara {i}")),
            _ => bad("unknown function", e),
        }
    }
    fn if_(&self, i: &ExprIf) -> R<String> {
        need!(i.attrs.is_empty(), "attribute", i);
        let a = self.block(&i.then_branch)?;
        let b = match &i.else_branch {
            None => "[]".into(),
            Some((_, e)) => match &**e { Expr::If(x) => format!("[{}]", self.if_(x)?), Expr::Block(x) if x.attrs.is_empty() && x.label.is_none() => self.block(&x.block)?, _ => return bad("else", e) },
        };
        let (no, c) = match &*i.cond { Expr::Unary(ExprUnary { op: UnOp::Not(_), expr, attrs }) if attrs.is_empty() => (true, &**expr), e => (false, e) };
        if let Expr::Try(t) = c {
            let k = call(&t.expr)?;
            if k.on_ws && k.name == "fits" {
                need!(k.args.len() == 1 && t.attrs.is_empty(), "fits", c);
                let Expr::Closure(f) = &k.args[0] else { return bad("closure expected", c) };
                need!(same(f, &format!("|ws| {}", f.body.to_token_stream())), "closure", c);
                // rustfmt puts a long body between braces
                let e = match &*f.body {
                    Expr::Block(b) if b.attrs.is_empty() && b.label.is_none() => match &b.block.stmts[..] { [Stmt::Expr(e, None)] => e, _ => return bad("closure", c) },
                    e => e,
                };
                let Some(s) = self.set(&call(e)?, c)? else { return bad("assignment expected", c) };
                need!(!no || i.else_branch.is_none(), "else", i);
                return Ok(if no { format!(".ifFits {s} [] {a}") } else { format!(".ifFits {s} {a} {b}") });
            }
            if !no { if let Some(s) = self.effect(&k, c)? { return Ok(format!(".effIf {s} {a} {b}")) } }
        }
        Ok(format!(".ite {} {a} {b}", self.cond(&i.cond)?))
    }

    // -- data
    /// `make(a, b).option(c)...` -> make, its arguments, the options
    fn chain<'a>(&self, e: &'a Expr) -> R<(String, Vec<&'a Expr>, Vec<(String, Vec<&'a Expr>)>)> {
        match e {
            Expr::Call(c) if c.attrs.is_empty() => Ok((ident(&c.func)?, c.args.iter().collect(), vec![])),
            Expr::MethodCall(m) if m.attrs.is_empty() && m.turbofish.is_none() => {
                let (f, a, mut o) = self.chain(&m.receiver)?;
                need!(o.iter().all(|x| x.0 != m.method.to_string() || x.0.starts_with("alternate_key")), "option given twice", e);
                o.push((m.method.to_string(), m.args.iter().collect()));
                Ok((f, a, o))
            }
            _ => bad("declaration", e),
        }
    }
    fn item(&self, e: &Expr, names: &mut Vec<String>) -> R<String> {
        let (mk, a, opts) = self.chain(e)?;
        need!(!a.is_empty(), "declaration", e);
        let name = text(a[0])?;
        need!(!names.contains(&name), "duplicate item", e);
        names.push(name.clone());
        let want = match &*mk { "num" => 3, "group" | "text" | "text_right" | "edited" => 2, "float" | "double" => 1, _ => return bad("declaration", e) };
        need!(a.len() == want, "arguments", e);
        let (mut signed, mut usage, mut bwz, mut comma) = (false, "disp", false, false);
        let (mut occurs, mut redefines, mut value) = ("0".to_string(), String::new(), ".none".to_string());
        for (o, x) in &opts {
            match (&**o, &x[..], &*mk) {
                ("signed", [], "num") => signed = true,
                ("usage", [u], "num") => usage = match &*u.to_token_stream().to_string().replace(' ', "") {
                    "Usage::Lead" => "lead", "Usage::SepT" => "sepT", "Usage::SepL" => "sepL", "Usage::Comp3" => "comp3", "Usage::Comp" => "comp", "Usage::Comp5" => "comp5", "Usage::Compx" => "compx",
                    "Usage::Index" => "index", "Usage::Zdisp" => "zdisp", "Usage::Zlead" => "zlead", "Usage::Zcomp3" => "zcomp3", "Usage::Zcomp" => "zcomp", "Usage::Zcomp5" => "zcomp5",
                    _ => return bad("usage", *u) },
                ("blank_when_zero", [], "edited") => bwz = true,
                ("comma", [], "edited") => comma = true,
                ("occurs", [n], _) => occurs = natural(n)?,
                ("redefines", [n], _) => redefines = text(n)?,
                ("number" | "chars" | "all", [v], _) => {
                    need!(value == ".none", "two values", e);
                    value = match &**o {
                        "number" => decimal(&text(v)?).map_or_else(|| bad("decimal expected", *v), |d| Ok(format!("(.num {d})")))?,
                        k => byte_text(v).map_or_else(|| bad("b\"..\" expected", *v), |b| Ok(format!("(.{} {})", if k == "all" { "fill" } else { "str" }, ls(&b))))?,
                    }
                }
                _ => return bad(&format!("option {o}"), e),
            }
        }
        let mut kids = vec![];
        let kind = match &*mk {
            "group" => { for k in array(a[1])? { kids.push(self.item(k, names)?) } ".group".to_string() }
            "num" => format!("(.num {} {} {signed} .{usage})", natural(a[1])?, natural(a[2])?),
            "float" | "double" => format!("(.float {})", mk == "double"),
            "edited" => format!("(.edited {} {bwz} {comma})", ls(text(a[1])?.as_bytes())),
            _ => format!("(.text {} {})", natural(a[1])?, mk == "text_right"),
        };
        Ok(format!(".mk {} {kind} {occurs} {} {value} {}", ls(name.as_bytes()), ls(redefines.as_bytes()), lst(kids)))
    }
    fn file_decl(&self, e: &Expr, names: &mut Vec<String>) -> R<String> {
        let (mk, a, opts) = self.chain(e)?;
        need!(mk == "file" && a.len() == 3, "file(...) expected", e);
        let name = text(a[0])?;
        need!(!names.contains(&name), "duplicate file", e);
        names.push(name.clone());
        let (mut org, mut access, mut alt, mut varying) = ("sequential", "sequential", vec![], "0".to_string());
        let (mut key, mut depending, mut status, mut to, mut optional, mut declared) = (String::new(), String::new(), String::new(), String::new(), false, false);
        for (o, x) in &opts {
            match (&**o, &x[..]) {
                ("line", []) if org == "sequential" => org = "line",
                ("indexed", []) if org == "sequential" => org = "indexed",
                ("random", []) if access == "sequential" => access = "random",
                ("dynamic", []) if access == "sequential" => access = "dynamic",
                ("key", [k]) => key = text(k)?,
                ("alternate_key", [k]) => alt.push(format!("({}, false)", ls(text(k)?.as_bytes()))),
                ("alternate_key_duplicates", [k]) => alt.push(format!("({}, true)", ls(text(k)?.as_bytes()))),
                ("varying", [n]) => varying = natural(n)?,
                ("depending", [k]) => depending = text(k)?,
                ("status", [k]) => status = text(k)?,
                ("assign_to", [k]) => to = text(k)?,
                ("optional", []) => optional = true,
                ("declared", []) => declared = true,
                _ => return bad(&format!("option {o}"), e),
            }
        }
        let s = |x: &str| ls(x.as_bytes());
        Ok(format!("⟨{}, {}, {}, .{org}, .{access}, {}, {}, {varying}, {}, {}, {}, {optional}, {declared}⟩",
            s(&name), ls(&latin(a[1])?), s(&text(a[2])?), s(&key), lst(alt), s(&depending), s(&status), s(&to)))
    }

    // -- the program
    fn program(&mut self, f: &File) -> R<String> {
        for a in &f.attrs {
            need!(a.path().is_ident("doc") || same(a, "#![allow(dead_code, nonstandard_style, clippy::all)]"), "attribute", a);
        }
        let mut statics = std::collections::HashMap::new();
        let (mut consts, mut fns, mut paras, mut uses, mut seen) = (vec![], vec![], vec![], 0, HashSet::new());
        for i in &f.items {
            match i {
                Item::Use(u) if same(u, "use cobol::*;") => uses += 1,
                Item::Static(s) => {
                    attributes(&s.attrs)?;
                    let n = s.ident.to_string();
                    let ty = match &*n { "ITEMS" | "LINKAGE" => "&[Item]", "FILES" => "&[File]", "DATA" => "Data", _ => return bad("static", s) };
                    need!(same(s, &format!("{} static {n}: {ty} = {};", s.attrs.iter().map(|a| a.to_token_stream().to_string()).collect::<String>(), s.expr.to_token_stream())), "static", s);
                    need!(statics.insert(n, &*s.expr).is_none(), "duplicate static", s);
                }
                Item::Const(c) => {
                    attributes(&c.attrs)?;
                    need!(same(c, &format!("{} const {}: {} = {};", c.attrs.iter().map(|a| a.to_token_stream().to_string()).collect::<String>(), c.ident, c.ty.to_token_stream(), c.expr.to_token_stream())), "const", c);
                    let n = c.ident.to_string();
                    need!(!within(CONSTS, &n) && seen.insert(n), "this name is taken", &c.ident);
                    consts.push(c);
                }
                Item::Mod(m) => {
                    attributes(&m.attrs)?;
                    need!(m.ident == "para" && paras.is_empty() && matches!(m.vis, Visibility::Inherited) && m.unsafety.is_none(), "mod", m);
                    let Some((_, x)) = &m.content else { return bad("mod", m) };
                    need!(x.first().is_some_and(|u| same(u, "use cobol::Para;")) && x.len() > 1, "mod", m);
                    for c in &x[1..] {
                        let Item::Const(c) = c else { return bad("const expected", c) };
                        need!(c.attrs.is_empty(), "attribute", c);
                        let n = c.ident.to_string();
                        need!(same(c, &format!("pub const {n}: Para = {};", c.expr.to_token_stream())), "const", c);
                        need!(paras.iter().all(|p: &(String, usize)| p.0 != n), "duplicate paragraph", c);
                        paras.push((n, self.rank(&c.expr, "Para")?));
                    }
                }
                Item::Fn(g) => {
                    attributes(&g.attrs)?;
                    let n = g.sig.ident.to_string();
                    let sig = if n == "main" { "fn main()".to_string() } else { format!("fn {n}(ws: &mut Ws) -> Flow") };
                    need!(same(&g.sig, &sig) && matches!(g.vis, Visibility::Inherited), "signature", &g.sig);
                    need!(n == "main" || n == "program" || !within(FREE, &n) && !within(OTHER, &n) && !n.bytes().any(|c| c.is_ascii_uppercase()), "this name is taken", &g.sig.ident);
                    need!(seen.insert(n.clone()), "duplicate function", &g.sig.ident);
                    fns.push((n, &g.block));
                }
                _ => return bad("unexpected item", i),
            }
        }
        need!(uses == 1 && statics.len() == 4, "use cobol::*, ITEMS, LINKAGE, FILES and DATA expected", &f.items[0]);

        let mut names = vec![];
        let items = array(statics["ITEMS"])?.into_iter().map(|e| self.item(e, &mut names)).collect::<R<Vec<_>>>()?;
        let linkage = array(statics["LINKAGE"])?.into_iter().map(|e| self.item(e, &mut names)).collect::<R<Vec<_>>>()?;
        let mut fnames = vec![];
        let files = array(statics["FILES"])?.into_iter().map(|e| self.file_decl(e, &mut fnames)).collect::<R<Vec<_>>>()?;
        let (mk, a, opts) = self.chain(statics["DATA"])?;
        need!(mk == "data" && a.len() == 3 && is(a[0], "ITEMS") && is(a[1], "LINKAGE") && is(a[2], "FILES"), "data(ITEMS, LINKAGE, FILES) expected", statics["DATA"]);
        let has = |n: &str| opts.iter().any(|o| o.0 == n);
        need!(opts.iter().all(|o| o.1.is_empty() && (o.0 == "decimal_comma" || o.0 == "ibm")), "option", statics["DATA"]);

        for c in consts {
            let (n, field) = (c.ident.to_string(), same(&c.ty, "Field"));
            need!(field || same(&c.ty, "FileId"), "const", c);
            let k = self.rank(&c.expr, if field { "Field" } else { "FileId" })?;
            let Some(name) = (if field { &names } else { &fnames }).get(k) else { return bad("rank", c) };
            need!(stands(&n, name), "this constant has the name of another field", c);
            (if field { &mut self.fields } else { &mut self.files }).push((n, name.clone()));
        }

        // fn main() { run(&DATA, &[a, b], program) }
        let block_of = |n: &str| fns.iter().find(|x| x.0 == n).map_or_else(|| Err(format!("no fn {n}")), |x| Ok(x.1));
        let main = block_of("main")?;
        let [Stmt::Expr(Expr::Call(r), None)] = &main.stmts[..] else { return bad("main", main) };
        need!(r.attrs.is_empty() && is(&r.func, "run") && r.args.len() == 3 && same(&r.args[0], "&DATA") && is(&r.args[2], "program"), "main", main);
        for e in array(&r.args[1])? {
            let n = ident(e)?;
            need!(n != "main" && n != "program" && !self.funcs.contains(&n), "paragraph listed twice", e);
            self.funcs.push(n);
        }
        need!(self.funcs.len() + 2 == fns.len(), "every paragraph must be listed once", main);
        for (n, k) in paras {
            let Some(g) = self.funcs.get(k) else { return Err(format!("para::{n}: no such paragraph")) };
            if g.to_ascii_uppercase() != n { return Err(format!("para::{n} is not the number of {g}")) }
            self.paras.push((n, k));
        }

        let mut out = String::new();
        for (i, n) in self.funcs.iter().enumerate() { out += &format!("/-- {n} -/\ndef Prog.r{i} : List Rust.Stmt :=\n  {}\n", self.body(block_of(n)?)?) }
        out += &format!("def Prog.rust : Rust.Program where\n  data := {{\n  items :=\n  [{}]\n  linkage := {}\n  files := {}\n  comma := {}\n  ibm := {} }}\n  funcs := {}\n  main := {}\n",
            items.join(",\n   "), lst(linkage), lst(files), has("decimal_comma"), has("ibm"), lst((0..self.funcs.len()).map(|i| format!("Prog.r{i}"))), self.body(block_of("program")?)?);
        Ok(out)
    }
    /// `Field(3)` -> 3
    fn rank(&self, e: &Expr, ty: &str) -> R<usize> {
        let c = call(e)?;
        need!(!c.on_ws && c.name == ty && c.args.len() == 1, "rank expected", e);
        natural(&c.args[0])?.parse().or_else(|_| bad("rank", e))
    }
}

fn main() {
    let path = std::env::args().nth(1).expect("rust2lean PROG.rs");
    let read = std::fs::read_to_string(&path).map_err(|e| e.to_string());
    // A deep program needs a deep stack.
    let t = std::thread::Builder::new().stack_size(1 << 30).spawn(move || {
        read.and_then(|t| parse_file(&t).map_err(|e| format!("line {}: {e}", e.span().start().line))).and_then(|f| Reader::default().program(&f))
    });
    match t.unwrap().join().unwrap() {
        Ok(s) => print!("{s}"),
        Err(e) => { eprintln!("{e}"); std::process::exit(1) }
    }
}
