//! Runtime of the Rust programs translated from COBOL. Same behaviour as GnuCOBOL 3.1.2, or as IBM Enterprise
//! COBOL in the IBM mode.
//!
//! TRUSTED: modelled in Lean by Cobol/Runtime.lean, and compared with cobolrt.py and GnuCOBOL (tests/). Programs use
//! native Rust for control flow, `+ - *`, comparisons and `&& || !`; everything about COBOL storage (PICTURE, groups,
//! REDEFINES, files) lives here. What the model does not cover stops the program with exit code 77.
mod console;
mod control;
mod data;
mod dec;
mod ebcdic;
mod edit;
mod files;
mod floats;
mod glass;
mod indexed;
mod inspect;
mod num;
mod numbers;
mod numeric;
pub mod outside;
mod raw;
mod real;
mod routines;
mod rules;
mod sorts;
mod strings;
mod terminal;
mod texts;
mod value;
mod ws;

pub use control::{run, run_with, times};
pub use data::{data, double, edited, file, float, group, num, text, text_right, Data, File, Item, Usage};
#[doc(hidden)]
pub use dec::parse_small;
pub use dec::Dec;
pub use floats::{float_max, float_min, float_order};
pub use numbers::{argument_quotient, div, drawn, in_argument, power, sqrt};
pub use numeric::{
    as_picture, as_picture_rounded, certain, cut, date_of_integer, fabs, float_error, floor, fmax, fmin, fmod, frem, integer_of_date,
    integer_of_day, intpart, positive_root, quotient, remainder, round_to, settled, test_date, whole_within, within,
};
pub use real::real_function;
pub use texts::{
    char, char_ebcdic, compare, compare_ebcdic, concatenate, edit_text, is_alpha, is_class, is_lower, is_upper, length, lower, ord_,
    ord_ebcdic, overlay, part, reverse, trim, trim_left, trim_right, upper,
};
pub use value::Stop::{GoBack, GoTo, StopRun};
pub use value::{
    Arg, Field, FileId, Flow, Loc, Para, Stop, Val, ALL, EBCDIC_HIGH_VALUES, HIGH_VALUES, LOW_VALUES, NONE, QUOTES, SPACES, ZEROS,
};
pub use ws::{Paragraph, Ws};
