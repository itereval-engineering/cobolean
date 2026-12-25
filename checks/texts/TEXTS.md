# Checks of the texts, the dates and the console in Java

Lean does not prove the library: these checks are its only guarantee. They need Java 21; `texts_vs_cobol.py` and `console_test.py` need
GnuCOBOL 3.1.2, and the second one also `libfaketime`, which freezes the clock for the three programs.

```sh
uv run python checks/texts/texts_vs_python.py 25000 1     # calls per process, seed
uv run python checks/texts/texts_vs_cobol.py 60 1         # programs per process, seed
uv run python checks/texts/console_test.py 60             # runs
uv run python checks/texts/texts_mutants.py 80 1          # bugs, seed
uv run cobolean checks/texts/limits.cbl -o OUT --target java --prove
```

| Run of 22 December 2026 | Against | Identical | Stops of Java | Differences |
|---|---|---|---|---|
| `texts_vs_python.py`, 100,391 random calls | `cobolrt.py` | 83,221 | 17,170, of which 1,662 where Python answers | 0 |
| `texts_vs_cobol.py`, 14,400 calls | GnuCOBOL | 12,718 | 1,658; `cobc` refuses 24 more | 0 |
| `console_test.py`, 60 runs with a frozen clock | GnuCOBOL and Python | 53 | 7 | 0 |
| `limits.cbl`, translated and proved | GnuCOBOL | same output | 0 | 0 |

In 391 of the 17,170 stops, `cobolrt.py` raises a Python error: the check gives a text field as the `COUNT` of `UNSTRING`.

`texts_mutants.py` plants bugs in `Texts` and `Dates`. Of 80 tried, 72 are seen, 3 do not compile and 5 are not seen. Two of these five
change nothing; `limits.cbl` was added for the other three. This check does not cover `CoboleanText` and `CoboleanInspect`.

## Where GnuCOBOL 3.1.2 surprises

| Case, outside the IBM mode | GnuCOBOL | Java and Python |
|---|---|---|
| `NUMVAL("5CR")`, `NUMVAL-C("5DB")`: a sign at the very end of the field | 5, the sign is lost | the same |
| `abc` moved to COMP | 0 | the same |
| `12a` moved to COMP or COMP-3 | 0 | stop |
| a text of 20 digits moved to COMP | the last digits | stop |
| TALLYING or POINTER over its PICTURE | the first digits are lost | stop |
| `INSPECT TALLYING ... FOR TRAILING` with a pattern of two characters that fills the area | sometimes a wrong count | stop |
| `UPPER-CASE(QUOTES)`, `TEST-NUMVAL-C` | a result | refused by the translator |

## Limits

- The IBM mode is compared with Python only.
- `C$SLEEP` has no automatic check.
- An argument or an environment variable that is not ASCII, or a time zone that Java does not know, stops the program with code 77.
- Java sometimes stops without need.
