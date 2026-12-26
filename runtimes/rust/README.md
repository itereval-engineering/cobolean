# `cobol`: run-time library of the translated Rust programs

A translated program uses native Rust for control flow, `+ - *` and comparisons. Everything about COBOL storage (PICTURE, groups, REDEFINES, files) is here.
[INTERFACE.md](INTERFACE.md) describes how programs call the library. The model is [`lean/Cobol/Runtime.lean`](../../lean/Cobol/Runtime.lean): if the two disagree, the library is wrong.

**Lean does not prove this library. The tests below, and the comparison of its numbers with the model (`checks/numbers_vs_model.py`), are its only guarantee.** It contains no `unsafe` code (`unsafe_code = "forbid"`).

| File | Content |
|---|---|
| `dec.rs` | exact decimal numbers, `dec!` |
| `data.rs`, `ws.rs` | description of the data, storage, reads and writes |
| `num.rs`, `edit.rs`, `ebcdic.rs` | numeric formats, edited fields, EBCDIC |
| `numeric.rs`, `texts.rs`, `strings.rs` | functions, texts, STRING, UNSTRING, INSPECT |
| `rules.rs`, `numbers.rs`, `inspect.rs` | rules of arithmetic, editing, text to number and INSPECT TRAILING, written from measurements |
| `files.rs`, `indexed.rs`, `sorts.rs` | sequential, line sequential and indexed files, SORT |
| `console.rs`, `control.rs`, `outside.rs` | screen, keyboard, clock, PERFORM, CALL, end of the run, EXEC SQL and CICS |

## Exit codes

- 0, or RETURN-CODE modulo 256.
- 1: an error that also stops the COBOL program.
- 77: the model does not say what COBOL would do. The program stops rather than guess. Indexed files that are still open are not saved.

## Tests

Run them from this folder. The scripts need Python 3.10; the last two also need `cobc` (GnuCOBOL 3.1.2).

```sh
cargo test --release                      # whole programs: PERFORM, GO TO, CALL, end of the run
cargo build --release --examples
python3 tests/fuzz.py all 1000 1          # against cobolrt.py, call by call
python3 tests/numbers_gnucobol.py 100 250 1   # numbers, against GnuCOBOL
python3 tests/programs_gnucobol.py 300 1      # texts, files and SORT, against GnuCOBOL
target/release/examples/speed             # one million COMPUTE ROUNDED
```

`fuzz.py` draws sequences of calls at random. Rust and Python must give the same results, storage, screen, files and exit code.

## Where Rust stops (77) and `cobolrt.py` answers

- UPPER-CASE, REVERSE, TRIM and similar functions of a figurative constant other than SPACE. The translator already refuses them.
- INSPECT TRAILING in the IBM mode. The translator already refuses it.
- Two files of the program open at the same time on the same data, under two names, unless both only read.
- A file name that ends with `/`.

## Limits of the tests

- The IBM mode is only compared with `cobolrt.py`: no IBM compiler was used.
- PERFORM can be nested 20,000 levels deep. Beyond that, the program stops with 77.
