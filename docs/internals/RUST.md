# How the Rust target works

> The Rust target is experimental. To use it, read [Java and Rust](../java-and-rust.md). This page is for contributors.

`RustProof.compile_correct`, in `lean/RustProof/Correct.lean`, is the general theorem for Rust. It says the same as the one for Python: see [What is proved](../what-is-proved.md).

## What is trusted

| Part | Role | Trusted? |
|---|---|---|
| `lean/Rust/Semantics.lean` | the meaning of the subset of Rust | yes |
| `readers/rust2lean/` | reads the Rust program back, with `syn` | yes |
| `runtimes/rust/` (crate `cobol`) | the runtime library, assumed to follow `lean/Cobol/` | yes |
| `rustc` | gives their types to the expressions: a program that it rejects is not covered | yes |
| `lean/Cobol/`, `cobolean/parser/`, `cobolean/lean_writer.py` | the model and the reader of COBOL, shared by the three targets | yes |
| `lean/RustProof/` | the translation and its proof | no, checked by Lean |
| `cobolean/rust_writer.py`, `rustfmt` | write the Rust program | no, checked by Lean |

## What is specific to Rust

- **No exceptions.** The model has a real `Result<(), Stop>`. An error or a jump (`GO TO`, `STOP RUN`, `GOBACK`) leaves the function through `?`, with the state of that moment. The reader requires `?` on every call, because a missing one would silently lose the error.
- **`ON SIZE ERROR`** is `if ws.fits(|ws| ws.set_checked(X, …))?`. Inside the closure, `?` only leaves the closure. The value and the subscripts are both covered, as in the COBOL model.
- **Order of evaluation.** The value is written before the subscripts, because Rust evaluates from left to right and COBOL computes the value first.
- **Shadowing.** `use cobol::*` silently gives way to a local name. The reader refuses any definition that has a name of the library, and any macro, `impl` or attribute (`cfg`...).
- **Native integers.** A literal `5` is an `i64`. It is refused on the left of an operator, where two literals would make a native calculation, which can overflow.
- **Overflow**: Cargo ignores the profile of a library, so the `Cargo.toml` written with each program turns `overflow-checks` on.

## Checks

Several scripts need GnuCOBOL or a corpus of programs that is not in this repository.

| Script | What it checks |
|---|---|
| `checks/prove_rust.py` | translates and proves a list of programs |
| `checks/mutants_rust.py` | plants bugs in translated programs: the reader or Lean must refuse them |
| `checks/difftest_rust.py` | runs the programs and compares screen, files and exit code with GnuCOBOL |
| `runtimes/rust/tests/` | compares the library with `cobolrt.py` and with GnuCOBOL |

IBM mode was compared with the translated Python only: no IBM compiler served as a reference. In indexed files, the order of duplicate alternate keys is only checked through what the programs read. That the library follows the model is tested, not proved.

## Measures of 23 December 2026

- **Proof**: 4,097 programs from 102 public repositories, and 220 in IBM mode (`ARITH(EXTEND)`). Translated and proved: **3,902 and 194; none refused by Lean**. The others are refused while reading the COBOL. 2,110 of these programs were chosen because an earlier version accepted them, so these proportions do not measure how much COBOL is supported.
- **Compilation**: rustc accepts the 4,096 proved programs with the library.
- **Slipped bugs**: 1,200, of which 377 were refused by the reader and 821 by Lean. The last two have no effect: they read back as exactly the same program.
- **Runs against GnuCOBOL 3.1.2** (3 sets of inputs per program): screen, files and return code are the same in 8,513 runs, with **no difference**. Not conclusive: 204 stops with exit code 77 (outside the model), 117 endless runs (same beginning) and 31 crashes of GnuCOBOL. 947 programs were not run, because `cobc` refuses them.
  - 1,216 programs contain the word CALL. Many call a program that is absent, or have the word only in a text.
  - Indexed files are compared record by record. The order of duplicates in alternate keys is only checked through what the programs read.
- **IBM mode**: 433 runs are the same as the Python translation, with no difference; 146 stops with exit code 77, all shared with Python; 3 endless runs. **No IBM compiler was used as a reference.**

These programs helped to develop the translator. They do not say how often a new program is translated correctly.
