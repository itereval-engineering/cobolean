# Checks of the numbers in Java

Lean does not prove the library: these checks are its only guarantee. They need Java 21, and GnuCOBOL 3.1.2 for the second.

```sh
uv run python checks/numbers_vs_python.py 60000 1 --lean     # cases, seed; --lean adds the model
uv run python checks/numbers_vs_cobol.py 60 150 1            # programs, cases in each, seed
```

`numbers_vs_python.py` compares Java with `cobolrt.py` and with the Lean model: the answer, the stop with code 77, and the decimals that a
calculation keeps, on which the next division depends. `numbers_vs_cobol.py` writes COBOL programs and compares the bytes of the fields,
DISPLAY, IS NUMERIC and the comparisons.

| Run of 22 December 2026 | Cases | Differences |
|---|---|---|
| Java and Python | 60,060, of which 5,129 stop on both sides | 0 |
| Java, Python and the Lean model | 30,030, of which 2,589 stop on all sides | 0 |
| Java and GnuCOBOL | 9,000, of which 543 stop in Java | 0 |

## Limits

- DECIMAL-POINT IS COMMA, FUNCTION RANDOM without a seed and USAGE INDEX are compared with Python, not with GnuCOBOL.
- The IBM formats have their own check, `ibm_unit.py`, against Python only.
