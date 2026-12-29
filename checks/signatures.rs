//! The signatures that the generated code needs, without any behaviour: every translated program must compile against them.
//! rustc --edition 2021 --crate-type lib --crate-name cobol checks/signatures.rs
#![allow(unused_variables)]
use std::cmp::Ordering;
pub enum Stop { Size, Model(String), Fatal(String), StopRun, GoBack, GoTo(Para) }
pub use Stop::{GoBack, GoTo, StopRun};
pub type Flow = Result<(), Stop>;
type R<T> = Result<T, Stop>;
#[derive(Clone, Copy)] pub struct Para(pub usize);
#[derive(Clone, Copy)] pub struct Field(pub usize);
#[derive(Clone, Copy)] pub struct FileId(pub usize);
#[derive(Clone)] pub struct Dec; #[derive(Clone)] pub struct Text; #[derive(Clone, Copy)] pub struct Fill; #[derive(Clone, Copy)] pub struct NoneV; pub struct Loc; pub struct V;
pub const SPACES: Fill = Fill; pub const ZEROS: Fill = Fill; pub const HIGH_VALUES: Fill = Fill; pub const LOW_VALUES: Fill = Fill; pub const QUOTES: Fill = Fill; pub const EBCDIC_HIGH_VALUES: Fill = Fill;
#[allow(non_snake_case)] pub fn ALL(b: &'static [u8]) -> Fill { Fill }
pub const NONE: NoneV = NoneV;
impl From<i64> for Dec { fn from(_: i64) -> Dec { Dec } }
macro_rules! v { ($($t:ty),*) => { $(impl From<$t> for V { fn from(_: $t) -> V { V } })* } }
v!(Dec, i64, Text, Fill, NoneV, Loc);
impl<const N: usize> From<&[u8; N]> for V { fn from(_: &[u8; N]) -> V { V } }
pub trait Arg {} impl Arg for Dec {} impl Arg for i32 {} impl Arg for i64 {} impl Arg for Text {} impl Arg for Fill {} impl Arg for NoneV {} impl Arg for Loc {} impl Arg for Field {} impl Arg for FileId {} impl<const N: usize> Arg for [u8; N] {}
macro_rules! op { ($($t:ident $f:ident),*) => { $(impl std::ops::$t<Dec> for Dec { type Output = Dec; fn $f(self, _: Dec) -> Dec { Dec } } impl std::ops::$t<i64> for Dec { type Output = Dec; fn $f(self, _: i64) -> Dec { Dec } })* } }
op!(Add add, Sub sub, Mul mul);
impl std::ops::Neg for Dec { type Output = Dec; fn neg(self) -> Dec { Dec } }
impl PartialEq for Dec { fn eq(&self, _: &Dec) -> bool { true } } impl PartialEq<i64> for Dec { fn eq(&self, _: &i64) -> bool { true } }
impl PartialOrd for Dec { fn partial_cmp(&self, _: &Dec) -> Option<Ordering> { None } } impl PartialOrd<i64> for Dec { fn partial_cmp(&self, _: &i64) -> Option<Ordering> { None } }
#[macro_export] macro_rules! dec { ($($t:tt)+) => { $crate::parse(concat!($(stringify!($t)),+)) } }
pub fn parse(_: &str) -> Dec { Dec }
pub fn times(n: impl Into<Dec>) -> R<std::ops::Range<u64>> { Ok(0..1) }
#[derive(Clone, Copy)] pub struct Item; #[derive(Clone, Copy)] pub struct File; #[derive(Clone, Copy)] pub struct Data;
pub enum Usage { Lead, SepT, SepL, Comp3, Comp, Comp5, Index, Zdisp, Zlead, Zcomp3, Zcomp, Zcomp5 }
type S = &'static str;
pub const fn group(n: S, k: &'static [Item]) -> Item { Item } pub const fn num(n: S, d: u32, s: u32) -> Item { Item } pub const fn text(n: S, z: usize) -> Item { Item }
pub const fn text_right(n: S, z: usize) -> Item { Item } pub const fn edited(n: S, p: S) -> Item { Item } pub const fn file(n: S, a: S, r: S) -> File { File }
pub const fn data(i: &'static [Item], l: &'static [Item], f: &'static [File]) -> Data { Data }
impl Data { pub const fn decimal_comma(self) -> Data { self } pub const fn ibm(self) -> Data { self } }
impl Item { pub const fn signed(self) -> Item { self } pub const fn usage(self, u: Usage) -> Item { self } pub const fn blank_when_zero(self) -> Item { self } pub const fn comma(self) -> Item { self }
 pub const fn occurs(self, n: usize) -> Item { self } pub const fn redefines(self, n: S) -> Item { self } pub const fn number(self, n: S) -> Item { self } pub const fn chars(self, b: &'static [u8]) -> Item { self } pub const fn all(self, b: &'static [u8]) -> Item { self } }
impl File { pub const fn varying(self, n: usize) -> File { self }
 pub const fn line(self) -> File { self }
 pub const fn indexed(self) -> File { self }
 pub const fn random(self) -> File { self }
 pub const fn dynamic(self) -> File { self }
 pub const fn optional(self) -> File { self }
 pub const fn declared(self) -> File { self }
 pub const fn key(self, k: S) -> File { self }
 pub const fn alternate_key(self, k: S) -> File { self }
 pub const fn alternate_key_duplicates(self, k: S) -> File { self }
 pub const fn depending(self, k: S) -> File { self }
 pub const fn status(self, k: S) -> File { self }
 pub const fn assign_to(self, k: S) -> File { self }
}
pub struct Ws;
pub fn run(d: &'static Data, p: &[fn(&mut Ws) -> Flow], main: fn(&mut Ws) -> Flow) {}
pub fn div(a0: impl Into<Dec>, a1: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn power(a0: impl Into<Dec>, a1: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn compare(a0: impl Into<V>, a1: impl Into<V>) -> R<Dec> { todo!() }
pub fn compare_ebcdic(a0: impl Into<V>, a1: impl Into<V>) -> R<Dec> { todo!() }
pub fn quotient(a0: impl Into<Dec>, a1: impl Into<Dec>, a2: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn cut(a0: impl Into<Dec>, a1: impl Into<Dec>, a2: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn ord_ebcdic(a0: impl Into<V>) -> R<Dec> { todo!() }
pub fn char_ebcdic(a0: impl Into<Dec>) -> R<Text> { todo!() }
pub fn part(a0: impl Into<V>, a1: impl Into<Dec>, a2: impl Into<Dec>) -> R<Text> { todo!() }
pub fn overlay(a0: impl Into<V>, a1: impl Into<Dec>, a2: impl Into<Dec>, a3: impl Into<V>) -> R<Text> { todo!() }
pub fn remainder(a0: impl Into<Dec>, a1: impl Into<Dec>, a2: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn upper(a0: impl Into<V>) -> R<Text> { todo!() }
pub fn lower(a0: impl Into<V>) -> R<Text> { todo!() }
pub fn reverse(a0: impl Into<V>) -> R<Text> { todo!() }
pub fn trim(a0: impl Into<V>) -> R<Text> { todo!() }
pub fn trim_left(a0: impl Into<V>) -> R<Text> { todo!() }
pub fn trim_right(a0: impl Into<V>) -> R<Text> { todo!() }
pub fn length(a0: impl Into<V>) -> R<Dec> { todo!() }
pub fn ord_(a0: impl Into<V>) -> R<Dec> { todo!() }
pub fn fmax(a0: &[&dyn Arg]) -> R<Dec> { todo!() }
pub fn fmin(a0: &[&dyn Arg]) -> R<Dec> { todo!() }
pub fn fmod(a0: impl Into<Dec>, a1: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn frem(a0: impl Into<Dec>, a1: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn is_alpha(a0: impl Into<V>) -> R<bool> { todo!() }
pub fn is_upper(a0: impl Into<V>) -> R<bool> { todo!() }
pub fn is_lower(a0: impl Into<V>) -> R<bool> { todo!() }
pub fn concatenate(a0: &[&dyn Arg]) -> R<Text> { todo!() }
pub fn char(a0: impl Into<Dec>) -> R<Text> { todo!() }
pub fn floor(a0: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn intpart(a0: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn fabs(a0: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn drawn(a0: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn sqrt(a0: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn as_picture(a0: impl Into<Dec>, a1: impl Into<Dec>, a2: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn as_picture_rounded(a0: impl Into<Dec>, a1: impl Into<Dec>, a2: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn float_error(a0: impl Into<Dec>, a1: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn settled(a0: impl Into<Dec>, a1: impl Into<Dec>, a2: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn certain(a0: impl Into<Dec>, a1: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn positive_root(a0: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn within(a0: impl Into<Dec>, a1: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn real_function(a0: impl Into<Dec>, a1: impl Into<V>) -> R<Dec> { todo!() }
pub fn round_to(a0: impl Into<Dec>, a1: impl Into<Dec>, a2: impl Into<V>) -> R<Dec> { todo!() }
pub fn is_class(a0: impl Into<V>, a1: impl Into<V>) -> R<bool> { todo!() }
pub fn edit_text(a0: impl Into<V>, a1: impl Into<V>) -> R<Text> { todo!() }
pub fn integer_of_date(a0: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn integer_of_day(a0: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn date_of_integer(a0: impl Into<Dec>) -> R<Dec> { todo!() }
pub fn test_date(a0: impl Into<Dec>) -> R<Dec> { todo!() }
impl Ws {
 pub fn fits(&mut self, f: impl FnOnce(&mut Ws) -> Flow) -> R<bool> { todo!() }
 pub fn perform(&mut self, a: Para, b: Para) -> Flow { todo!() }
 pub fn call(&mut self, a: Para, b: Para) -> Flow { todo!() }
 pub fn get(&self, a: Field) -> R<Dec> { todo!() }
 pub fn get_at(&self, a: Field, i: &[Dec]) -> R<Dec> { todo!() }
 pub fn text(&self, a: Field) -> R<Text> { todo!() }
 pub fn text_at(&self, a: Field, i: &[Dec]) -> R<Text> { todo!() }
 pub fn show(&self, a: Field) -> R<Text> { todo!() }
 pub fn show_at(&self, a: Field, i: &[Dec]) -> R<Text> { todo!() }
 pub fn zoned(&self, a: Field) -> R<Text> { todo!() }
 pub fn zoned_at(&self, a: Field, i: &[Dec]) -> R<Text> { todo!() }
 pub fn digits(&self, a: Field) -> R<Text> { todo!() }
 pub fn digits_at(&self, a: Field, i: &[Dec]) -> R<Text> { todo!() }
 pub fn loc(&self, a: Field) -> R<Loc> { todo!() }
 pub fn loc_at(&self, a: Field, i: &[Dec]) -> R<Loc> { todo!() }
 pub fn set(&mut self, a: Field, v: impl Into<V>) -> Flow { todo!() }
 pub fn set_at(&mut self, a: Field, v: impl Into<V>, i: &[Dec]) -> Flow { todo!() }
 pub fn set_raw(&mut self, a: Field, v: impl Into<V>) -> Flow { todo!() }
 pub fn set_raw_at(&mut self, a: Field, v: impl Into<V>, i: &[Dec]) -> Flow { todo!() }
 pub fn set_rounded(&mut self, a: Field, v: impl Into<V>) -> Flow { todo!() }
 pub fn set_rounded_at(&mut self, a: Field, v: impl Into<V>, i: &[Dec]) -> Flow { todo!() }
 pub fn set_checked(&mut self, a: Field, v: impl Into<V>) -> Flow { todo!() }
 pub fn set_checked_at(&mut self, a: Field, v: impl Into<V>, i: &[Dec]) -> Flow { todo!() }
 pub fn set_checked_rounded(&mut self, a: Field, v: impl Into<V>) -> Flow { todo!() }
 pub fn set_checked_rounded_at(&mut self, a: Field, v: impl Into<V>, i: &[Dec]) -> Flow { todo!() }
 pub fn text_to_num(&self, a0: impl Into<V>, a1: impl Into<Dec>, a2: impl Into<Dec>) -> R<Dec> { todo!() }
 pub fn unedit(&self, a0: impl Into<V>) -> R<Dec> { todo!() }
 pub fn unedit_as(&self, a0: impl Into<V>, a1: impl Into<V>, a2: impl Into<Dec>) -> R<Dec> { todo!() }
 pub fn numval(&self, a0: impl Into<V>) -> R<Dec> { todo!() }
 pub fn numval_c(&self, a0: impl Into<V>) -> R<Dec> { todo!() }
 pub fn numval_c_error(&self, a0: impl Into<V>) -> R<Dec> { todo!() }
 pub fn test_numval(&self, a0: impl Into<V>) -> R<Dec> { todo!() }
 pub fn is_numeric(&self, a0: impl Into<V>) -> R<bool> { todo!() }
 pub fn is_numeric_field(&self, a0: impl Into<V>) -> R<bool> { todo!() }
 pub fn moved(&self, a0: impl Into<V>, a1: impl Into<V>) -> R<Text> { todo!() }
 pub fn clock(&self, a0: impl Into<V>) -> R<Text> { todo!() }
 pub fn environment(&self, a0: impl Into<V>) -> R<Text> { todo!() }
 pub fn command_line(&self) -> R<Text> { todo!() }
 pub fn argument_count(&self) -> R<Dec> { todo!() }
 pub fn current_date(&self) -> R<Text> { todo!() }
 pub fn at_end(&self, a0: FileId) -> R<bool> { todo!() }
 pub fn invalid_key(&self, a0: FileId) -> R<bool> { todo!() }
 pub fn failed(&self, a0: FileId) -> R<bool> { todo!() }
 pub fn opened_as(&self, a0: FileId, a1: impl Into<V>) -> R<bool> { todo!() }
 pub fn display(&mut self, a0: &[&dyn Arg]) -> R<bool> { todo!() }
 pub fn display_no_advancing(&mut self, a0: &[&dyn Arg]) -> R<bool> { todo!() }
 pub fn display_error(&mut self, a0: &[&dyn Arg]) -> R<bool> { todo!() }
 pub fn accept(&mut self, a0: impl Into<V>) -> R<bool> { todo!() }
 pub fn accept_raw(&mut self, a0: impl Into<V>) -> R<bool> { todo!() }
 pub fn accept_omitted(&mut self) -> R<bool> { todo!() }
 pub fn accept_argument(&mut self, a0: impl Into<V>) -> R<bool> { todo!() }
 pub fn call_external(&mut self, a0: impl Into<V>) -> R<bool> { todo!() }
 pub fn past_end(&mut self) -> R<bool> { todo!() }
 pub fn call_unknown(&mut self) -> R<bool> { todo!() }
 pub fn several_files(&mut self) -> R<bool> { todo!() }
 pub fn file_error(&mut self, a0: FileId) -> R<bool> { todo!() }
 pub fn reset(&mut self, a0: &[&dyn Arg]) -> R<bool> { todo!() }
 pub fn initialize(&mut self, a0: impl Into<V>) -> R<bool> { todo!() }
 pub fn string_into(&mut self, a0: impl Into<V>, a1: impl Into<V>, a2: &[&dyn Arg]) -> R<bool> { todo!() }
 pub fn string_into_part(&mut self, a0: impl Into<V>, a1: impl Into<Dec>, a2: impl Into<Dec>, a3: impl Into<V>, a4: &[&dyn Arg]) -> R<bool> { todo!() }
 pub fn unstring(&mut self, a0: impl Into<V>, a1: impl Into<V>, a2: impl Into<V>, a3: impl Into<Dec>, a4: &[&dyn Arg]) -> R<bool> { todo!() }
 pub fn inspect_tally(&mut self, a0: impl Into<V>, a1: &[&dyn Arg]) -> R<bool> { todo!() }
 pub fn inspect_replace(&mut self, a0: impl Into<V>, a1: &[&dyn Arg]) -> R<bool> { todo!() }
 pub fn inspect_replace_part(&mut self, a0: impl Into<V>, a1: impl Into<Dec>, a2: impl Into<Dec>, a3: &[&dyn Arg]) -> R<bool> { todo!() }
 pub fn inspect_convert(&mut self, a0: impl Into<V>, a1: impl Into<V>, a2: impl Into<V>, a3: impl Into<V>, a4: impl Into<V>) -> R<bool> { todo!() }
 pub fn inspect_convert_part(&mut self, a0: impl Into<V>, a1: impl Into<Dec>, a2: impl Into<Dec>, a3: impl Into<V>, a4: impl Into<V>, a5: impl Into<V>, a6: impl Into<V>) -> R<bool> { todo!() }
 pub fn sort_table(&mut self, a0: impl Into<V>, a1: impl Into<Dec>, a2: &[&dyn Arg]) -> R<bool> { todo!() }
 pub fn unbind(&mut self, a0: Field) -> R<bool> { todo!() }
 pub fn sleep(&mut self, a0: impl Into<Dec>, a1: impl Into<Dec>) -> R<bool> { todo!() }
 pub fn argument_position(&mut self, a0: impl Into<Dec>) -> R<bool> { todo!() }
 pub fn exchange(&mut self, a0: impl Into<V>, a1: impl Into<Dec>, a2: &[&dyn Arg]) -> R<bool> { todo!() }
 pub fn draw(&mut self, a0: impl Into<V>, a1: impl Into<V>) -> R<bool> { todo!() }
 pub fn bind(&mut self, a0: Field, a1: impl Into<V>) -> R<bool> { todo!() }
 pub fn open_input(&mut self, a0: FileId, a1: impl Into<Dec>) -> R<bool> { todo!() }
 pub fn open_output(&mut self, a0: FileId, a1: impl Into<Dec>) -> R<bool> { todo!() }
 pub fn open_extend(&mut self, a0: FileId, a1: impl Into<Dec>) -> R<bool> { todo!() }
 pub fn open_io(&mut self, a0: FileId, a1: impl Into<Dec>) -> R<bool> { todo!() }
 pub fn close(&mut self, a0: FileId) -> R<bool> { todo!() }
 pub fn close_lock(&mut self, a0: FileId) -> R<bool> { todo!() }
 pub fn close_no_rewind(&mut self, a0: FileId) -> R<bool> { todo!() }
 pub fn close_unit(&mut self, a0: FileId) -> R<bool> { todo!() }
 pub fn close_checked(&mut self, a0: FileId, a1: impl Into<Dec>) -> R<bool> { todo!() }
 pub fn close_lock_checked(&mut self, a0: FileId, a1: impl Into<Dec>) -> R<bool> { todo!() }
 pub fn close_no_rewind_checked(&mut self, a0: FileId, a1: impl Into<Dec>) -> R<bool> { todo!() }
 pub fn close_unit_checked(&mut self, a0: FileId, a1: impl Into<Dec>) -> R<bool> { todo!() }
 pub fn read(&mut self, a0: FileId) -> R<bool> { todo!() }
 pub fn read_at_end(&mut self, a0: FileId) -> R<bool> { todo!() }
 pub fn read_previous(&mut self, a0: FileId, a1: impl Into<Dec>) -> R<bool> { todo!() }
 pub fn read_key(&mut self, a0: FileId, a1: impl Into<Dec>, a2: impl Into<Dec>) -> R<bool> { todo!() }
 pub fn start(&mut self, a0: FileId, a1: impl Into<V>, a2: impl Into<Dec>, a3: impl Into<Dec>, a4: impl Into<Dec>) -> R<bool> { todo!() }
 pub fn write(&mut self, a0: FileId, a1: impl Into<V>) -> R<bool> { todo!() }
 pub fn write_or(&mut self, a0: FileId, a1: impl Into<V>) -> R<bool> { todo!() }
 pub fn write_after(&mut self, a0: FileId, a1: impl Into<V>, a2: impl Into<V>) -> R<bool> { todo!() }
 pub fn write_before(&mut self, a0: FileId, a1: impl Into<V>, a2: impl Into<V>) -> R<bool> { todo!() }
 pub fn rewrite(&mut self, a0: FileId, a1: impl Into<V>, a2: impl Into<Dec>) -> R<bool> { todo!() }
 pub fn delete(&mut self, a0: FileId, a1: impl Into<Dec>) -> R<bool> { todo!() }
 pub fn sort_begin(&mut self, a0: FileId) -> R<bool> { todo!() }
 pub fn release(&mut self, a0: FileId, a1: impl Into<V>) -> R<bool> { todo!() }
 pub fn sort_ordered(&mut self, a0: FileId, a1: &[&dyn Arg]) -> R<bool> { todo!() }
 pub fn sort_file(&mut self, a0: FileId, a1: &[&dyn Arg]) -> R<bool> { todo!() }
 pub fn sort_end(&mut self, a0: FileId) -> R<bool> { todo!() }
 pub fn return_(&mut self, a0: FileId) -> R<bool> { todo!() }
 pub fn sort_using(&mut self, a0: FileId, a1: &[&dyn Arg]) -> R<bool> { todo!() }
 pub fn sort_giving(&mut self, a0: FileId, a1: &[&dyn Arg]) -> R<bool> { todo!() }
}
