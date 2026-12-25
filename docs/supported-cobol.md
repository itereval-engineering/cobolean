# Supported COBOL

> **A "yes" means that common forms of the construct are translated**, not every variant that a compiler accepts. If a form is not supported, the program is refused with the line and the cause. The surest answer for your own programs is a survey: `cobolean FOLDER --survey survey.csv`.

"Default" is the GnuCOBOL dialect. "IBM" is [IBM mode](ibm-mode.md) with `--ibm COMPAT`. IBM mode refuses more, because it refuses whatever the documentation does not settle.

Each line was checked with a small program in both dialects. The script is `docs/checks/constructs.py`. Every program that was translated was also proved.

The table is the same for the three targets: `docs/checks/constructs.py` translates and proves one small program for each "yes" in Python, Java and Rust. Full screens are the exception: they are refused in Java and Rust.

## Data

| Construct | Default | IBM |
|---|---|---|
| `DISPLAY` numbers, signed or not, `SIGN LEADING` or `TRAILING`, `SEPARATE` | yes | yes |
| `COMP`, `COMP-3`, `COMP-5`, `BINARY`, `PACKED-DECIMAL` | yes | yes |
| Edited numbers (`Z`, `*`, `$`, `+`, `-`, `CR`, `DB`, `,`, `/`, `B`) | yes | yes |
| Groups, `REDEFINES` no longer than its target (at level 01, it can be longer), level 88, level 77 | yes | yes |
| `OCCURS`, several dimensions, `INDEXED BY` | yes | yes |
| `OCCURS ... DEPENDING ON` in `WORKING-STORAGE`, elements used one by one | yes | yes |
| `CURRENCY SIGN` with `PICTURE SYMBOL "$"`: the program prints `$`, like GnuCOBOL 3.1.2, not the sign | yes | **no** |
| Other forms of `CURRENCY SIGN` | **no** | **no** |
| `COMP-1`, `COMP-2` (floating point) | **no** | **no** |
| `USAGE POINTER` | **no** | yes |
| `ADDRESS OF` | **no** | **no** |
| `GLOBAL` | **no** | **no** |
| `BINARY-LONG` and similar types | yes | **no** |
| `SYNCHRONIZED` on a simple field, outside tables | yes | yes |
| `PICTURE` with `P` | **no** | **no** |
| Alphanumeric edited `PICTURE` (`XXBXX`) | yes | **no** |
| Numbers of 19 to 31 digits, `DISPLAY` or `COMP-3` | yes | **no** |
| `LOCAL-STORAGE SECTION` | yes | yes |
| `SCREEN SECTION` ([experimental](full-screens.md)) | yes | **no** |
| `REPORT SECTION` (Report Writer) | **no** | **no** |

## Statements

| Construct | Default | IBM |
|---|---|---|
| `MOVE`, `MOVE CORRESPONDING`, reference modification | yes | yes |
| `ADD`, `SUBTRACT`, `MULTIPLY`, `DIVIDE`, `COMPUTE`, with `ROUNDED` and `ON SIZE ERROR` | yes | yes |
| A calculation with several results that share bytes with what it reads | **no** | **no** |
| `ON SIZE ERROR` with several receiving fields | yes | **no** |
| Power with a small whole exponent (`N ** 2`) | yes | yes |
| Power with a variable exponent (`N ** M`) | yes | **no** |
| Division inside a condition | yes | **no** |
| `IF`, `EVALUATE` (with `ALSO`, `THRU`, `TRUE`), abbreviated conditions, class conditions | yes | yes |
| `PERFORM` (`TIMES` with a counter that fits in a signed 64-bit number, `UNTIL`, `VARYING ... AFTER`, `THRU`, inline) | yes | yes |
| `GO TO`, `GO TO ... DEPENDING ON`, `EXIT PARAGRAPH`, `EXIT PERFORM`, `NEXT SENTENCE` | yes | yes |
| `ALTER` of a paragraph that is a single `GO TO` | yes | yes |
| `SEARCH`, `SEARCH ALL` | yes | yes |
| `STRING`, `UNSTRING`, `INSPECT`, `INITIALIZE`, `SET` | yes | yes |
| `ACCEPT` from the keyboard, `DATE`, `DAY`, `TIME`, `DAY-OF-WEEK` | yes | yes |
| `DISPLAY ... AT`, `ACCEPT ... AT` (full screen, [experimental](full-screens.md)) | yes | **no** |
| `CALL` of a missing program, `ON EXCEPTION` | yes | yes |
| `CALL` of a nested program | yes | yes |
| `CALL` of a second program in the same file, with `END PROGRAM` | yes | yes |
| `CALL` with arguments that share bytes, when the called program reads one after it writes the other | **no** | **no** |
| `CALL` of a translated program with an `EXTERNAL` record as argument | **no** | **no** |
| `CALL "SYSTEM"` with one command | yes | **no** |
| `CALL` of another system routine (most `CBL_` and `C$` names) | **no** | **no** |
| `ALLOCATE`, `FREE` | **no** | **no** |
| `JSON`, `XML` | **no** | **no** |

## Functions

| Construct | Default | IBM |
|---|---|---|
| `SUM`, `PI`, `E` | yes | **no** |
| `LENGTH`, `UPPER-CASE`, `LOWER-CASE`, `REVERSE`, `TRIM`, `NUMVAL`, `NUMVAL-C`, `ORD`, `CURRENT-DATE` | yes | yes |
| `MOD`, `REM`, `ABS`, `INTEGER`, `INTEGER-PART`, `MAX`, `MIN` of numbers | yes | yes |
| `INTEGER-OF-DATE`, `DATE-OF-INTEGER` | yes | yes |
| `SQRT`, `INTEGER-OF-DAY` | yes | **no** |
| Functions of whole numbers inside a larger expression | yes | yes |
| Most functions of decimal numbers inside a larger expression, `NUMVAL` | yes | **no** |
| Other functions: `SIN`, `LOG`, `ANNUITY`... | **no** | **no** |

## Files

| Construct | Default | IBM |
|---|---|---|
| Record sequential files | yes | yes |
| Line sequential files | yes | yes |
| Indexed files, alternate keys with duplicates, `START`, `READ NEXT`, `REWRITE`, `DELETE` | yes | yes |
| `DECLARATIVES` with `USE AFTER ERROR` | yes | yes |
| Relative files | **no** | **no** |
| `WRITE ... ADVANCING` lines or `PAGE` | yes | yes |
| `WRITE ... AT END-OF-PAGE` | **no** | **no** |
| `SORT` with `USING`, `GIVING`, `INPUT PROCEDURE`, `OUTPUT PROCEDURE` | yes | yes |
| `SORT` with indexed files | yes | **no** |
| `MERGE` | yes | **no** |
| `SORT` of a table in memory | yes | yes |

## SQL, CICS and IMS (experimental)

| Construct | Default | IBM |
|---|---|---|
| `EXEC SQL` with host variables, cursors, `WHENEVER` | **no** | yes |
| Dynamic SQL with descriptors, rowsets | **no** | **no** |
| `EXEC CICS` (`SEND`, `RECEIVE`, `READ`, `WRITE`, `LINK`, `RETURN`...) | **no** | yes |
| `EXEC CICS` with `SET(ADDRESS OF ...)` | **no** | **no** |
| `EXEC DLI` (IMS) | **no** | **no** |

## Limits on size

| | Default | `--ibm COMPAT` | `--ibm EXTEND` |
|---|---|---|---|
| Digits in a `DISPLAY` or `COMP-3` number | 38 | 18 | 31 |
| Digits in a `COMP` or `COMP-5` number | 18 | 18 | 18 |

## CALL

- The called program is looked for in the folder of the calling one, by its `PROGRAM-ID`.
- A file can hold several programs. The first one is the main program. A program that no `CALL` reaches is not translated, and a message names it.
- The name in a `CALL` is found in upper or lower case. **This differs from GnuCOBOL on Linux**, which distinguishes the two: there, `CALL "proga"` does not find a program named `PROGA`, and stops or runs `ON EXCEPTION`. The translation calls it, without a message.
- Arguments `BY REFERENCE` and `BY CONTENT` are supported. `BY VALUE` is refused when the called program is found.
- A program name held in a field is accepted only if its possible values are literals in the source.
- A program that calls itself, directly or not, is refused.
- `CALL "SYSTEM"` runs the same shell command as the COBOL program did. What the command does is not part of the proof, which holds whatever it answers and whatever it does to the files. If a file is open, only a command that touches none (`clear`, `sleep`, `echo`...) is run: any other one stops the program with exit code 77. A Java program also stops with exit code 77 when the command ends with an exit code above 128, which Java cannot tell from a signal, or when the command has a character outside ASCII. Python and Rust go on in both cases.

## Pointers in IBM mode

A program may keep the address of a field in a `POINTER`, but not use what it points to: see [Addresses](sql-and-cics.md#addresses).

## Refused for a reason that is not about COBOL

- A `COPY` file that is not found: add its folder with `-I`.
- In IBM mode, a compiler option at the top of the source that is not modelled, such as `TRUNC(BIN)`.
- A source format that was recognised wrongly: use `--free` for free format or `--fixed` for fixed format.
