# Checks of the numbers

Lean proves the arithmetic of the model, and the numbers of `cobolrt.py`: see [The numbers](../docs/what-is-proved.md#the-numbers). It does
not prove the libraries of Java and Rust: these checks are their only guarantee. They need Java 21, cargo and Lean for the first, and GnuCOBOL
3.1.2 for the third.

```sh
uv run python checks/numbers_vs_model.py --random 1000000    # Python, Java and Rust against the model
uv run python checks/numbers_vs_python.py 60000 1 --lean     # cases, seed; --lean adds the model
uv run python checks/real_functions.py --cases 100000        # EXP, LOG, SIN and the like of cobolrt.py against GnuCOBOL
uv run python checks/numbers_vs_cobol.py 60 150 1            # programs, cases in each, seed
uv run python checks/semantics_vs_python.py 100000           # cases of each operation of Python
```

`numbers_vs_model.py` asks the four the same questions, in the formats of GnuCOBOL and of IBM. First whole domains: every number up to twice the
capacity of the fields of one and two digits, with up to two more decimals, for each USAGE, scale and way to store; every content of the fields
of one and two bytes; full fields of every length up to 38 digits; small divisions; every rounding near a half. Then random cases of any size.
Python answers twice for a field, with its fast functions and with its general ones.

`numbers_vs_python.py` compares Java with `cobolrt.py` and with the Lean model: the answer, the stop with code 77, and the decimals that a
calculation keeps, on which the next division depends. `numbers_vs_cobol.py` writes COBOL programs and compares the bytes of the fields,
DISPLAY, IS NUMERIC and the comparisons.

`semantics_vs_python.py` is about the proof itself. `lean/Library/Semantics.lean` says what 43 operations of Python do, such as `to_bytes` or the
`quantize` of a `Decimal`; the proof takes it as true. The check runs both on the same cases. Where Lean gives no answer, the proof shows that
`cobolrt.py` never goes there.

| Run | Cases | Differences |
|---|---|---|
| 25 December 2026: Python, Java and Rust against the model | 15,749,224, of which 1,758,820 have no answer, at least in part, on any side, and 2,657,442 are ON SIZE ERROR | 0 |
| 25 December 2026: Python and `Semantics.lean`, 43 operations | 4,300,000, of which 927,057 have no answer of Lean | 0 |
| 22 December 2026: Java and Python | 60,060, of which 5,129 stop on both sides | 0 |
| 22 December 2026: Java, Python and the Lean model | 30,030, of which 2,589 stop on all sides | 0 |
| 22 December 2026: Java and GnuCOBOL | 9,000, of which 543 stop in Java | 0 |

The first runs of `numbers_vs_model.py` found one wrong result, now corrected: on IBM fields, Java read a wrong number in a `DISPLAY` field of 37 or
38 digits and in a `COMP-3` field of 36 to 38. No translated program could reach it, since Cobolean refuses more than 31 digits in IBM mode.

## Numbers without digits

```sh
uv run python checks/raw_numbers.py --programs 500                  # against GnuCOBOL; --target java or rust
```

An unsigned `DISPLAY` field can hold spaces, letters or any other byte. Each program reads records of random bytes into such a field and does one
statement with it: 24 kinds, from `ADD` to a subscript. The translated program may stop, never answer otherwise than GnuCOBOL.

| 27 December 2026 | Programs | Records | Different |
|---|---|---|---|
| Python | 1,000 | 51,982 | 0 |
| Java | 160 | 8,380 | 0 |
| Rust | 300 | 15,591 | 0 |

The first runs found five wrong rules, now corrected: the decimals that `DISPLAY` shows, a fixed `$` before a space, `ADD 0`, the comparison of
two fields of different sizes, and the comparison with an unsigned `COMP-5` field of 8 bytes.

## Do the proofs refuse an error?

```sh
uv run python checks/model_mutants.py                        # errors in the model
uv run python checks/library_mutants.py                      # errors in the numbers of cobolrt.py
```

Of 31 errors in the model, such as a half that rounds down, `lean/Spec` refuses all. The equivalence theorem alone accepts 28 of them, because both
sides share the model. Of 751 errors in the 30 functions of `cobolrt.py` and in the size of a field, 747 are refused:
719 by the proof, and 28 by the program that rewrites the functions, which does not know their new form. The other four, in `_tdiv` and `_fits`, change
no result.

## Limits

- DECIMAL-POINT IS COMMA, FUNCTION RANDOM without a seed and USAGE INDEX are compared with Python, not with GnuCOBOL.
- The IBM formats also have their own check, `ibm_unit.py`, against Python only. No check here runs the compiler of IBM.
