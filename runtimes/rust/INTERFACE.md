# Rust: what the generated code, the proof and the `cobol` library agree on

| Part | Folder |
|---|---|
| Meaning of Rust (`Rust/`) and proof (`RustProof/`) | `lean/` |
| Reads the Rust text back into Lean | `readers/rust2lean/` |
| Writes the Rust text | `cobolean/rust_writer.py` |
| Run-time library, crate `cobol` | `runtimes/rust/` |

## A generated program

```rust
//! JUMPS.cbl
use cobol::*;

static ITEMS: &[Item] = &[
    num("n", 3, 0).number("0"),
    num("q", 5, 2).signed().number("0"),
    group("tb", &[num("case_t", 4, 0).occurs(5)]),
];
static LINKAGE: &[Item] = &[];
static FILES: &[File] = &[];
static DATA: Data = data(ITEMS, LINKAGE, FILES);

const N: Field = Field(0);
const Q: Field = Field(1);
const TB: Field = Field(2);
const CASE_T: Field = Field(3);

/// The paragraphs reached by a jump, a range or a CALL.
mod para {
    use cobol::Para;
    pub const BOUCLE: Para = Para(1);
    pub const FIN_BOUCLE: Para = Para(3);
}

fn debut(ws: &mut Ws) -> Flow {
    ws.perform(para::BOUCLE, para::FIN_BOUCLE)?;
    for _ in times(7)? {
        calcul(ws)?;
    }
    ws.set(N, 1)?;
    while ws.get(N)? <= 5 {
        ws.set_at(CASE_T, ws.get(N)? * ws.get(N)? * 7, &[ws.get(N)?])?;
        ws.display(&[b"CASE ", &ws.show(N)?, b" ", &ws.show_at(CASE_T, &[ws.get(N)?])?])?;
        ws.set(N, ws.get(N)? + 1)?;
    }
    return Err(GoTo(para::TERMINE));
}

fn calcul(ws: &mut Ws) -> Flow {
    if ws.fits(|ws| ws.set_checked_rounded(Q, div(100, ws.get(N)?)?))? {
        ws.display(&[b"Q ", &ws.show(Q)?])?;
    } else {
        ws.display(&[b"SIZE ERROR"])?;
    }
    Ok(())
}

fn program(ws: &mut Ws) -> Flow {
    ws.perform(para::DEBUT, para::TERMINE)?;
    Ok(())
}

fn main() {
    run(&DATA, &[debut, boucle, saute, fin_boucle, calcul, termine], program)
}
```

## Rules that the proof depends on

1. **`?` on every call, without exception.** The library always returns a `Result<_, Stop>`, and `type Flow = Result<(), Stop>`. The reader refuses a call without `?`. `Stop` must implement neither `PartialEq` nor `PartialOrd`.
2. `enum Stop { Size, Model(..), Fatal(..), StopRun, GoBack, GoTo(Para) }`, with `pub use Stop::{GoTo, GoBack, StopRun}`. No panic is intended, except to carry a `Stop::Model` out of an operator on a number without digits (`raw.rs`): `execute` catches it.
3. **Order**: Rust evaluates from left to right, and COBOL computes the value BEFORE the subscripts. Hence `set_at(field, value, &[subscripts])`.
4. **A write that fails has written nothing.** Reads and functions do not change the state (`&self`).
5. **ON SIZE ERROR**: `ws.fits(|ws| ws.set_…(…))?` is `true` if the assignment succeeds and `false` on `Stop::Size`; any other error is returned. Signature: `fn fits(&mut self, f: impl FnOnce(&mut Ws) -> Flow) -> Result<bool, Stop>`. A size error in the subscripts counts too, as in the model.
6. Subscripts that are not integers are refused (`Stop::Model`) after all of them are evaluated.
7. `ws.perform(a, b)?` is `walk` of `Rust/Semantics.lean`: paragraphs a, a+1…, ending after b. `Err(GoTo(l))` starts again at l, still looking for b. Falling off the last paragraph is `Err(StopRun)`. `ws.call(a, b)?` is the same, and turns `Err(GoBack)` into `Ok(())`.
8. `times(n)?`: the number of turns, evaluated once. Negative means none, and a number that is not an integer is `Stop::Model`.

## Calls

| Lean (`Load` / `Store`) | Without subscripts | With subscripts |
|---|---|---|
| `value` `filled` `calculated` `text` `show` `zoned` `digits` | `ws.get(A)?` `ws.filled(A)?` `ws.calculated(A)?` `ws.text(A)?` `ws.show(A)?` `ws.zoned(A)?` `ws.digits(A)?` | `ws.get_at(A, &[i, j])?` … |
| `ref` (address, `V.loc`) | `ws.loc(A)?` | `ws.loc_at(A, &[i])?` |
| `move` `raw` `round` `check` `checkround` | `ws.set(A, v)?` `ws.set_raw` `ws.set_rounded` `ws.set_checked` `ws.set_checked_rounded` | `ws.set_at(A, v, &[i])?` `ws.set_raw_at` … |

`set` takes a number or a text, depending on the field: there is no `set_text`. Subscripts are a `&[Dec]`.

**Values** (`V` in Lean): a number is a `Dec`; a text is owned Latin-1 bytes (nothing is borrowed from `ws`); `V.fill` is `SPACES`, `ZEROS`, `HIGH_VALUES`, `LOW_VALUES`, `QUOTES`, `EBCDIC_HIGH_VALUES` or `ALL(b"..")`; `V.none` is `NONE`; a truth value is a `bool`.

**Literals**: a text is `b"…"`. A number is `5` or `-5` (`i64`, the only native type) as an argument or on the RIGHT of an operator. Elsewhere, and as soon as it has a decimal point or is too large for `i64`, it is `dec!(5)` or `dec!(-3.250)`. The scale is the number of digits written after the point; any size is allowed.

**Numbers**: `+ - *`, `-x` and `== != < <= > >=` are the operators of `Dec`, with a `Dec` or an `i64` on the right. They are exact, and only fail on a number without digits. As in the model, the scale of a `Dec` is never reduced silently: `1.0` keeps scale 1, which matters for "is an integer".

**Functions**: the names and arguments of `prim` and `effect` in `Cobol/Runtime.lean`, in the same order. A function that reads only its arguments is free (`div(a, b)?`); the others are methods of `ws`. Methods among `prim`: `text_to_num unedit numval numval_c numval_c_error test_numval is_numeric is_numeric_field moved clock environment command_line argument_count current_date at_end invalid_key failed opened_as`. Every `effect` is a method.

- A numeric argument accepts `Dec` and `i64`; a text argument accepts a text, a literal and a figurative constant.
- A file is passed as a `FileId`. The field named by `bind` and `unbind` (first argument) or by `reset` is passed as a `Field`.
- `as_picture(n, i, d)?`, `as_picture_rounded(n, i, d)?`, `round_to(n, d, b"MODE")?` and `within(n, digits)?` give a `Dec`; `is_class(text, b"…")?` gives a `bool`; `edit_text(v, b"MASK")?` gives a text.
- **Variable number of arguments**: the fixed arguments, then ONE array `&[&dyn Arg]`, whose elements are written `&x`, or `b"…"` as it is. Number of fixed arguments:
  `display display_no_advancing display_error concatenate fmax fmin reset` 0; `inspect_tally inspect_replace sort_file sort_using sort_giving` 1; `string_into sort_table exchange` 2; `inspect_replace_part` 3; `string_into_part unstring` 4.
  `Arg` is implemented by `Dec i64 i32`, texts, `[u8; N]`, figurative constants, `NONE`, addresses, `Field` and `FileId` (a bare literal in this array is an `i32`).
- `close close_lock close_no_rewind close_unit`: `ws.close(F)?`, or `ws.close_checked(F, c)?` when Lean has a second argument.
- `inspect_tally` takes an address or a text first.
- An effect used as a condition returns `Result<bool, Stop>` (`if ws.read_at_end(F)? { … }`). The value can be ignored: `ws.read(F)?;`.

## Signatures

`checks/signatures.rs` holds every signature, without any behaviour: the generated programs compile against it. The library may be stricter about types, but not narrower than the generated code needs. `compare(a, b)?` gives a `Dec`.

The names are those of the Lean model. `ord_` and `return_` keep their underscore, and `char` has none.

Exit codes and messages are those of [Errors and stops](../java/INTERFACE.md#errors-and-stops) in the Java library.

## Data

`const fn` constructors: `group(name, &[..])`, `num(name, digits, decimals)`, `text(name, size)`, `text_right(name, size)`, `edited(name, "pic")`.
Options: `.signed()`, `.usage(Usage::Comp3)` (`Usage` has the names of Lean in CamelCase: `Lead SepT SepL Comp3 Comp Comp5 Index Zdisp Zlead Zcomp3 Zcomp Zcomp5`), `.blank_when_zero()`, `.comma()` (edited picture), `.occurs(n)`, `.redefines("name")`, and the value: `.number("3.25")`, `.chars(b"..")` or `.all(b" ")`.

`file(name, assign, record)` with `.line()`, `.indexed()` (sequential otherwise), `.random()`, `.dynamic()`, `.key("x")`, `.alternate_key("x")`, `.alternate_key_duplicates("x")`, `.varying(n)`, `.depending("x")`, `.status("x")`, `.assign_to("x")`, `.optional()`, `.declared()`. `assign` is a `&str` that stands for Latin-1 bytes: a byte over 127 is written `\u{e9}`, and the library turns it back into one byte.

`data(ITEMS, LINKAGE, FILES)`, then `.decimal_comma()` and `.ibm()`.

`Field(n)` is the rank of the item in preorder, `ITEMS` then `LINKAGE`. `FileId(n)` is the rank in `FILES`. `Para(n)` is the rank in the list given to `run`. The reader checks that the name of the constant is that of the field, file or paragraph of this rank.

## Reserved names

A local name hides a name imported by `use cobol::*` without any warning. So the generated code never defines a name of the library that it could call, and the reader refuses such a definition. The two lists are in `cobolean/rust_writer.py` and `readers/rust2lean/src/main.rs`: **a function added to the library must be added to both before the generated code may call it.** `run_with`, `parse_small` and `outside` are reserved too. The types (`Paragraph`, `Val`, `Arg`) are not concerned, because no generated name is in CamelCase.
