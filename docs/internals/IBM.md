# How the IBM rules were chosen

> **Nothing has been run on z/OS.** To use this mode, read [IBM mode](../ibm-mode.md), which also lists the choices to check on your system. This page says where each rule comes from.

The rules follow IBM's public documentation for Enterprise COBOL on z/OS. The compiler options assumed are IBM's defaults, from the [Customization Guide 6.4](https://www.ibm.com/docs/en/SS6SG3_6.4.0/pdf/cg.pdf).

## What each rule was checked against

`ironwork` is another program that imitates Enterprise COBOL 6.4: see [below](#an-independent-reading-ironwork). When it agrees, two independent readings of IBM's documentation agree. That is not the agreement of an IBM compiler.

| Rule | Checked against |
|---|---|
| Decimals kept by intermediate results | GnuCOBOL `-farithmetic-osvs` with two bugs fixed, without `ROUNDED`; ironwork, with and without `ROUNDED`; two published values |
| Limit of 30 digits on these results (31 with `EXTEND`) | ironwork |
| EBCDIC order of characters (comparisons, sorts, keys) | GnuCOBOL with `ALPHABET ... IS EBCDIC`; ironwork, for every pair of printable characters, including `^` and `\|`, for which GnuCOBOL uses another code page |
| Sign of `DISPLAY` numbers (`{`, `A` to `R`), size of `COMP` fields | GnuCOBOL `-fsign=EBCDIC -fbinary-size=2-4-8`; ironwork |
| Display of a signed number without a separate sign, `X"..."` as EBCDIC bytes, `ACCEPT` without conversion | ironwork |
| Edited numbers | ironwork, on random pictures |
| Calculations in floating point, functions and whole powers inside an expression | ironwork, on random calculations |
| Main program without `STOP RUN`: abnormal end [IGZ0037S](https://community.ibm.com/community/user/blogs/dan-zhang1/2020/04/02/why-does-a-iwz037i-message-occur-when-i-run-a-cobol-program) | ironwork |
| Relative files: numbers given to the records, file status, `READ NEXT` after another access | ironwork, on random series of statements |
| `PICTURE` of 18 digits at most (31 with `EXTEND`) | documentation only |
| `REDEFINES` longer than the area it redefines, below level 01: allowed, and the group takes the longer size | documentation, [IBM extensions](https://www.ibm.com/docs/en/SS6SG3_6.2.0/lr/ref/rlext.html) |
| `INITIALIZE` leaves `POINTER` and `INDEX` fields alone, because they belong to none of the categories it fills | documentation, [INITIALIZE](https://www.ibm.com/docs/en/SS6SG3_6.4.0/lr/ref/rlpsinit.html) |

The two published values:

- `((399/100)-(211/100))*100` gives 100 ([Enterprise COBOL 4.2](https://sourceforge.net/p/gnucobol/feature-requests/175/)).
- `((12024546.51/11674330.16)-1.0)*100`, rounded into `PIC S9(3)V999`, gives 2.990 ([ibmmainframes.com](https://ibmmainframes.com/about65722.html)). GnuCOBOL with `-std=ibm` gives 3.000.

IBM mode gives both.

**Measured on whole programs, on 25 December 2026.** With `ARITH(COMPAT)`, 4,017 of 6,842 public programs are translated, and all are proved. With `ARITH(EXTEND)`, measured on the first version, 63 programs that `COMPAT` refused were accepted, and all were proved. These programs were compared with our model of COBOL, not with an IBM compiler.

## More assumptions

These add to the list in [IBM mode](../ibm-mode.md#choices-to-check-on-your-system).

- **Fields without `VALUE`:** IBM says that their content is [unpredictable](https://www.ibm.com/docs/en/SS6SG3_6.4.0/lr/ref/rlddeval.html). The option [`STORAGE`](https://www.ibm.com/docs/en/SS6SG3_6.3.0/perf/storage.html) sets it.
- **Code page:** 037. Code page 1140 only differs by the euro sign.
- **Record of a closed file:** a mainframe may stop with S0C4 where this mode lets the program use the record.
- **Floating point.** IBM evaluates in floating point the whole expression that contains `NUMVAL`, `NUMVAL-C`, `SQRT` or an exponent with decimals ([Intermediate results and arithmetic precision](https://www.ibm.com/support/knowledgecenter/SS6SG3_6.1.0/com.ibm.cobol61.ent.doc/PGandLR/concepts/cpinr02.html)), and rounds the result as it is stored, with or without `ROUNDED` (Programming Guide 6.4, "Conversions and precision"). It does not publish the accuracy of each operation. `cobolean/ibm_floating.py` computes the exact value with a bound of the error: one part in 10 ** 13 for each operation, 10 ** 28 with `ARITH(EXTEND)`, a hundred times more than these formats lose. The program stops when this bound reaches the middle of two values of the receiving field.
- **`MAX`, `MIN`, `ABS`, `INTEGER` and `INTEGER-PART`** inside an expression have the digits that the Programming Guide gives them ("Intrinsic functions evaluated in fixed-point arithmetic").
- **`MERGE`** needs files whose records are in order: each file is read once before, to check it.
- **Line width of SYSOUT:** not modelled.
- **An empty indexed file** opened again by a program that declares other keys opens normally here. This case is known and not handled.

## Why some forms are refused

The documentation does not say precisely enough what happens for:

- a function with a division in its arguments, inside an expression, unless it is made of whole numbers that stay below 10 ** 15 (`cobolean/ibm_functions.py`): these are exact whatever the representation;
- a division in a condition;
- a power of a number with decimals whose exponent is a field: IBM says that it keeps more digits than its rules give, not how many;
- `FUNCTION MOD` of a signed number shorter than the divisor;
- decimals inside a divisor;
- `MAX` and `MIN` of texts;
- `MOVE ALL 'AB'` to a `JUSTIFIED RIGHT` field whose length is not a multiple of the length of the literal;
- a literal such as `0.01`, `01.5` or `.01`, when the result depends on how its zeros are counted;
- `RECORD CONTAINS` larger than the record described, in a file that the program writes: the documentation says that it is the [size of the record](https://www.ibm.com/support/knowledgecenter/en/SS6SG3_6.2.0/com.ibm.cobol62.ent.doc/PGandLR/ref/rppgm25.html), not what the part left out contains;
- `CANCEL`.

`BINARY-LONG` and similar types, and `ASSIGN` to `KEYBOARD`, `DISPLAY` or `PRINTER`, belong to GnuCOBOL and are refused too.

## Where the program stops with exit code 77

- division by zero without `ON SIZE ERROR`;
- text that is not a number moved to a number;
- an edited field moved to a number, when it holds a text that its `PICTURE` cannot give;
- a binary number larger than its `PICTURE`;
- a negative number whose edited form only keeps zeros;
- a floating-point result too close to the middle of two values of the field that receives it;
- a square root of a negative number;
- a `MERGE` of a file whose records are not in order;
- a called program that uses an argument which the `CALL` does not give;
- `STOP RUN` during a `SORT`, or a `SORT` of a file that does not open;
- an error on a closed indexed file without `FILE STATUS`;
- `READ NEXT` of an indexed file after a read by key that found nothing;
- an indexed file whose records are not sorted by key;
- one file opened twice, at least once for writing.

## Two bugs of GnuCOBOL 3.1.2

GnuCOBOL can imitate IBM's arithmetic with `-farithmetic-osvs`, but is wrong in two cases:

1. When a result has fewer decimals than expected, it is shifted the wrong way and loses digits: `A - (A - 1.5)` gives 0.00.
2. `cobc` forgets the decimals of some literals, and does not align the result on their left.

`checks/ibm_arithmetic.py` therefore needs a GnuCOBOL where both are fixed. With the original version, some of its calculations differ.

## An independent reading: ironwork

[`ironwork`](https://github.com/Portll/ironwork) 0.9.0 is free software (AGPL) that runs COBOL following the manuals of Enterprise COBOL 6.4. It was run in a sandbox, without network. It is neither copied nor redistributed here.

Its authors write that no IBM compiler has run their tests, and that most of their assumptions are choices. It can therefore be wrong in the same way as Cobolean. It was mostly useful to find our mistakes, such as:

- a main program that runs past its last statement did not stop;
- edited numbers followed peculiarities of GnuCOBOL;
- `RETURN-CODE` and `LENGTH OF` were displayed with the wrong width;
- `MOVE` accepted a text that is not a number into a number;
- accented characters of a UTF-8 source counted as two;
- `CBL` and `PROCESS` options were ignored, and so was `RECORDING MODE V`;
- an empty `UNSTRING` result gave zero in a binary number;
- `OPEN OUTPUT` of a missing `OPTIONAL` file gave status 05 instead of 00;
- names such as `CARD-READER` in `ASSIGN` were taken for devices.

The comparison does not cover print files, the content of indexed files, or programs that one of the two refuses.

## Run the checks again

These scripts need GnuCOBOL, ironwork or a corpus of programs that is not in this repository.

| Script | What it checks |
|---|---|
| `checks/ibm_arithmetic.py` | arithmetic, against a fixed GnuCOBOL named by `GCFIX` |
| `checks/ibm_ebcdic.py` | order of characters |
| `checks/ibm_vs_cobol.py` | programs of the corpus, against GnuCOBOL set as close to IBM as possible |
| `checks/ibm_vs_ironwork.py`, `checks/ibm_editing.py` | random calculations and edited numbers, against ironwork named by `IRONWORK` |
| `checks/ibm_corpus_ironwork.py` | programs of the corpus, against ironwork |
| `checks/prove.py`, `checks/lean_vs_cobol.py` | proofs, and runs of the Lean model |

Set `IBM=COMPAT` for the scripts that use the corpus.
