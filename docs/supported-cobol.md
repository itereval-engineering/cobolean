# Supported COBOL

> **A "yes" means that common forms of the construct are translated**, not every variant that a compiler accepts. If a form is not supported, the program is refused with the line and the cause. The surest answer for your own programs is a survey: `cobolean FOLDER --survey survey.csv`.

"Default" is the GnuCOBOL dialect. "IBM" is [IBM mode](ibm-mode.md) with `--ibm COMPAT`. IBM mode refuses more, because it refuses whatever the documentation does not settle.

Each line was checked with a small program in both dialects. The script is `docs/checks/constructs.py`. Every program that was translated was also proved.

The table is the same for the three targets: `docs/checks/constructs.py` translates and proves one small program for each "yes" in Python, Java and Rust.

## Data

| Construct | Default | IBM |
|---|---|---|
| `DISPLAY` numbers, signed or not, `SIGN LEADING` or `TRAILING`, `SEPARATE` | yes | yes |
| A number with `SIGN SEPARATE` that `REDEFINES` an item of level 01 or 77. GnuCOBOL sets it to zero at the start | yes | yes |
| A field without `PICTURE` under a group, with a text as `VALUE` | yes | **no** |
| `COMP`, `COMP-3`, `COMP-5`, `BINARY`, `PACKED-DECIMAL` | yes | yes |
| Edited numbers (`Z`, `*`, `$`, `+`, `-`, `CR`, `DB`, `,`, `/`, `B`) | yes | yes |
| Groups, `REDEFINES` no longer than its target (at level 01, it can be longer), level 88, level 77 | yes | yes |
| Level 66, `RENAMES`. Refused for GnuCOBOL: another name for one field that has `USAGE`, `SIGN`, `JUSTIFIED` or `BLANK WHEN ZERO` (GnuCOBOL forgets them) | yes | yes |
| `OCCURS`, several dimensions, `INDEXED BY` | yes | yes |
| `OCCURS ... DEPENDING ON` in `WORKING-STORAGE` and `LINKAGE`, at the end of its group. The group has the size of the present occurrences | yes | yes |
| `OCCURS ... DEPENDING ON` in the records of a sequential file. IBM: only when the program reads the file, and without `INTO` unless `RECORD ... DEPENDING ON` gives the size | yes | partly |
| `INITIALIZE`, `INSPECT REPLACING` and `INSPECT CONVERTING` of a group that ends with such a table. `INITIALIZE`: a table of groups, without `FILLER` or `REDEFINES` in the group | yes | **no** |
| `CURRENCY SIGN` with `PICTURE SYMBOL "$"`: the program prints `$`, like GnuCOBOL 3.1.2, not the sign | yes | **no** |
| Other forms of `CURRENCY SIGN` | **no** | **no** |
| `COMP-1`, `COMP-2` and literals like `1.5E-3` (floating point): calculations, `MOVE` from and to numbers, comparisons, `DISPLAY`, `ABS`, `SQRT`, `EXP`, `LOG`, `SIN` and the like, `INTEGER`, `INTEGER-PART`, `MAX` and `MIN`. Other uses are refused: see [Floating point](#floating-point) | yes | **no** |
| `USAGE POINTER` | **no** | yes |
| `ADDRESS OF` | **no** | **no** |
| `GLOBAL` | **no** | **no** |
| `BINARY-LONG` and similar types | yes | **no** |
| `COMP-X` on 1, 2, 4 or 8 bytes: `PIC X`, `X(2)`, `X(4)`, `X(8)`, or 1 to 4, 8, 9, 17 or 18 digits. The program stops when it compares an unsigned one of 8 bytes that is over 18 digits | yes | **no** |
| The special register `TALLY`, outside contained programs | yes | **no** |
| `SYNCHRONIZED` on a simple field, outside tables. IBM: when no byte has to be added to align it | yes | partly |
| `SYNCHRONIZED` in a table, when no byte has to be added to align its fields | yes | yes |
| `SYNCHRONIZED` on a group at level 01. GnuCOBOL: refused when the group has binary fields. IBM: the clause holds for each field, when no byte has to be added | partly | partly |
| `LENGTH OF` a group that ends with a table `OCCURS ... DEPENDING ON`: the size of the present occurrences | yes | yes |
| `PICTURE` with `P`, `USAGE DISPLAY`. Refused: `DISPLAY` of a field with `P` on the right (GnuCOBOL shows a wrong character). A text moved to it must be made of digits, or the program stops | yes | **no** |
| Alphanumeric edited `PICTURE` (`XX/XX/XX`). IBM: refused after `MOVE ALL "..."` or `HIGH-VALUES` | yes | yes |
| Numbers of 19 to 31 digits, `DISPLAY` or `COMP-3`. IBM: read with `ARITH(EXTEND)` | yes | yes |
| `LOCAL-STORAGE SECTION` | yes | yes |
| `SCREEN SECTION` ([experimental](full-screens.md)) | yes | **no** |
| `REPORT SECTION` ([Report Writer](#report-writer)) | yes | **no** |

A `DISPLAY` number of 18 digits at most can hold spaces, or other characters when it is unsigned, for example after text was read into its group. GnuCOBOL goes on, and what it reads depends on the statement. Without `--ibm`, the translated program does the same in `MOVE`, `DISPLAY`, calculations, comparisons, subscripts, `PERFORM` and `SORT`. It stops with exit code 77 where the answer of GnuCOBOL is not established: `ADD 0` to such a field, a comparison whose result depends on the way GnuCOBOL compares, `FUNCTION MAX`, letters in a field with a sign or moved to a `PICTURE` with a floating symbol, and any other `USAGE`, except the case below.

A `COMP-3` number of 18 digits at most can end with a half byte `0` instead of a sign, as in a field full of spaces or of binary zeros. GnuCOBOL reads its digits as a positive number, and so does the translated program without `--ibm`. It stops with exit code 77 for `ADD` of a whole number to such a field without decimals, for `COMPUTE B = A` or an unsigned `MOVE A TO B` between two equal `PICTURE`s, and for a comparison with a text or a `MOVE` to a text. An unsigned `COMP-3` number with the sign `D` always stops the program.

## Floating point

What `COMP-1` and `COMP-2` do is what GnuCOBOL 3.1.2 does, which is not what a C program would do:

- A calculation is made with decimal numbers, and is exact. Only the result is cut to the 53 or the 24 bits of the field. `0.1 + 0.2` in a `COMP-2` field is `0.3`.
- Two numbers are equal when they differ by less than a ten-millionth of the larger one, except when a field is compared with a whole number on its right, or with a calculation.
- `DISPLAY` shows 16 digits of a `COMP-2` field and 8 of a `COMP-1` field, always with a point.

Refused: as text (`STRING`, `MOVE` to `PIC X`, `INSPECT`), `ACCEPT`, `IS NUMERIC`, `SYNCHRONIZED`, `REMAINDER`, `ROUNDED MODE`, a key of a file or of a `SORT`, `FUNCTION MOD`, and a literal like `1.0E3` in a comparison or a calculation, because GnuCOBOL compares with 10: write `1.000E3` or `1000`. So is a `MOVE` like `MOVE 9.5E-2 TO B`, if `B` is a binary field without room for any digit of the literal: GnuCOBOL never ends it. The program stops on infinity, on "not a number", on a zero with a minus sign, and on a result too small or too large for the field.

## Report Writer

A program with a `REPORT SECTION` is first rewritten without it: `INITIATE`, `GENERATE` and `TERMINATE` become paragraphs of ordinary COBOL, which count the lines, keep the controls and add the totals. The translation and the proof start from that program. **The rewriting itself is not proved.** The places of the lines in the pages are those of GnuCOBOL 3.1.2, found by comparing thousands of random reports with `checks/reports.py`. They are not always what the COBOL standard says.

- **Supported:** all the types of group but `CONTROL HEADING FINAL`, `CONTROL` with several fields and `FINAL`, the `PAGE` clause, `LINE` and `COLUMN` with a number or `PLUS`, `SOURCE`, `VALUE`, `SUM`, `GROUP INDICATE`, `BLANK WHEN ZERO`, `NEXT GROUP PLUS` in a `CONTROL FOOTING`, `LINE-COUNTER` and `PAGE-COUNTER`.
- **Without a `PAGE` clause,** GnuCOBOL writes the lines one after the other: `LINE PLUS` gives no blank line, except in the `REPORT FOOTING`, and `LINE-COUNTER` stays 0. The translation does the same. Refused in such a report: `PAGE HEADING`, `PAGE FOOTING`, `NEXT GROUP`, `PAGE-COUNTER`, and `LINE` and `COLUMN` in one entry, because its `INITIATE` fails in GnuCOBOL.
- **Refused:** without `FIRST DETAIL`, a body group with `LINE PLUS 2` or more, or a `REPORT HEADING` without a `PAGE HEADING`; a body group at a line number, `NEXT PAGE`, `USE BEFORE REPORTING`, `SUM ... UPON` and `RESET`, `CODE`, `OCCURS`, `GENERATE` of the report itself, items that overlap, several control headings, and the places where the layout of GnuCOBOL depends on more than the report says, such as `NEXT GROUP` before a `DETAIL` of several lines.
- When a control footing with `NEXT GROUP` ends on the line of `LAST DETAIL`, the program stops.
- When the `SOURCE` of a number holds letters or signs instead of digits, the program stops. Spaces print as zeros, as in GnuCOBOL.

## Statements

| Construct | Default | IBM |
|---|---|---|
| `MOVE`, `MOVE CORRESPONDING`, reference modification. A part of length 0 is an empty text; IBM: the program stops | yes | yes |
| `MOVE` of a text literal that is no whole number, such as `"3.5"`, to a `DISPLAY` number. Refused: a literal that begins with `$` or holds only spaces | yes | **no** |
| `ADD`, `SUBTRACT`, `MULTIPLY`, `DIVIDE`, `COMPUTE`, with `ROUNDED` and `ON SIZE ERROR` | yes | yes |
| A calculation with several results that share bytes with what it reads | **no** | **no** |
| `ON SIZE ERROR` with several receiving fields | yes | yes |
| `ON SIZE ERROR` on an edited field, without a floating `$` (IBM: also with one before the point) | yes | yes |
| A receiving field that is also an operand of `COMPUTE A B = ...` or `... GIVING A B` | yes | yes |
| Power with a small whole exponent (`N ** 2`) | yes | yes |
| Power of whole numbers with a variable exponent (`2 ** N`) | yes | yes |
| Power of a number with decimals and a variable exponent (`(1 + RATE) ** N`) | yes | **no** |
| Exponent of `0.25`, `0.5`, `1.5`... (IBM: stops when the rounded result is not sure) | **no** | yes |
| `A = (B OR C)`: several objects in parentheses | yes | yes |
| Division inside a condition | yes | **no** |
| Division in the argument of a function, without `ON SIZE ERROR` in the same statement | yes | **no** |
| `IF`, `EVALUATE` (with `ALSO`, `THRU`, `TRUE`), abbreviated conditions, class conditions | yes | yes |
| `PERFORM` (`TIMES` with a counter that fits in a signed 64-bit number, `UNTIL`, `VARYING ... AFTER`, `THRU`, inline) | yes | yes |
| `GO TO`, `GO TO ... DEPENDING ON`, `EXIT PARAGRAPH`, `EXIT PERFORM`, `NEXT SENTENCE` | yes | yes |
| `ALTER` of a paragraph that is a single `GO TO` | yes | yes |
| `SEARCH`, `SEARCH ALL` | yes | yes |
| `STRING`, `UNSTRING`, `INSPECT`, `INITIALIZE`, `SET` | yes | yes |
| `ACCEPT` and `UNSTRING` into an edited number. A text that is not a plain number gives 0 | yes | **no** |
| A `POINTER` or `COUNT` field too small for its number: the high-order digits are lost, as by `MOVE`. The program stops for `COMP-5`, and for the counter of `TALLYING` | yes | **no** |
| `STRING` into one of its own sources, `UNSTRING` whose last receiving field is its source | yes | **no** |
| `WHEN` with `AND` and `OR` between the relations of one subject | yes | **no** |
| `ACCEPT` from the keyboard, `DATE`, `DAY`, `TIME`, `DAY-OF-WEEK` | yes | yes |
| `ACCEPT ... ON EXCEPTION`, from the keyboard, `ENVIRONMENT` or `ARGUMENT-VALUE` | yes | **no** |
| `SET ENVIRONMENT`, `DISPLAY UPON ENVIRONMENT-NAME` then `ENVIRONMENT-VALUE`. Refused: a name that begins with `COB` | yes | **no** |
| `DISPLAY ... AT`, `ACCEPT ... AT` (full screen, [experimental](full-screens.md)) | yes | **no** |
| `CALL` of a missing program, `ON EXCEPTION` | yes | yes |
| `CALL` of a nested program | yes | yes |
| `CALL` of a second program in the same file, with `END PROGRAM` | yes | yes |
| `CALL` with arguments that share bytes, when the called program reads one after it writes the other | **no** | **no** |
| `CALL` of a translated program with an `EXTERNAL` record as argument | **no** | **no** |
| `CALL "SYSTEM"` with one command | yes | **no** |
| `CALL` of `CBL_RENAME_FILE`, `CBL_COPY_FILE`, `CBL_DELETE_FILE`, `CBL_CREATE_DIR`, `CBL_DELETE_DIR`, `C$GETPID` | yes | **no** |
| `CALL` of `CBL_CHECK_FILE_EXIST` | yes | **no** |
| `CALL` of another system routine (most `CBL_` and `C$` names), or of a function of the C, `ncurses`, `gmp`, `db` or `xml2` libraries | **no** | **no** |
| `ALLOCATE`, `FREE` | **no** | **no** |
| `JSON`, `XML` | **no** | **no** |

## Functions

| Construct | Default | IBM |
|---|---|---|
| `SUM`, `RANGE`, `MIDRANGE`, `PI`, `E` | yes | **no** |
| `LENGTH`, `UPPER-CASE`, `LOWER-CASE`, `REVERSE`, `TRIM`, `NUMVAL`, `NUMVAL-C`, `ORD`, `CURRENT-DATE` | yes | yes |
| `MOD`, `REM` of whole numbers; of numbers with decimals in the default mode only. IBM: the result of a calculation on whole numbers is accepted, like `D / 100`, and the program stops when it is not whole | yes | yes |
| `ABS`, `INTEGER`, `INTEGER-PART`, `MAX`, `MIN` of numbers | yes | yes |
| `INTEGER-OF-DATE`, `DATE-OF-INTEGER` | yes | yes |
| `INTEGER-OF-DAY` | yes | yes |
| `DAY-OF-INTEGER` | yes | **no** |
| `TRIM` of a number in `DISPLAY`, `MOVE` or `STRING`; of a binary or packed number, in `DISPLAY` only, and the program stops if its first or last byte is a space | yes | **no** |
| `CONCATENATE` of whole numbers, and of other numbers outside IBM mode | yes | yes |
| `SQRT` (IBM: stops when the rounded result is not sure) | yes | yes |
| Functions of whole numbers inside a larger expression | yes | yes |
| `NUMVAL`, `NUMVAL-C` inside a larger expression (IBM: stops when the rounded result is not sure) | yes | yes |
| `MAX`, `MIN`, `ABS`, `INTEGER`, `INTEGER-PART` of decimal numbers inside a larger expression; IBM: without a division in their arguments | yes | yes |
| Other functions of decimal numbers inside a larger expression | yes | **no** |
| `EXP`, `EXP10`, `LOG`, `LOG10`, `SIN`, `COS`, `TAN`, `ASIN`, `ACOS`, `ATAN`, except in `DISPLAY` (0 where there is no value, like `LOG` of 0, as in GnuCOBOL; stops when the last of the 96 digits is not sure) | yes | **no** |
| Other functions: `FACTORIAL`, `ANNUITY`, `VARIANCE`... | **no** | **no** |

## Files

| Construct | Default | IBM |
|---|---|---|
| Record sequential files. When the last record of a file with a fixed length is cut, `READ` gives the status `04` and the end of the area keeps what it held. IBM: the program stops | yes | yes |
| Line sequential files | yes | yes |
| Indexed files, alternate keys with duplicates, `START`, `READ NEXT`, `REWRITE`, `DELETE` | yes | yes |
| Indexed files with records of several sizes, when every `WRITE` and `REWRITE` names a record of the largest size | yes | **no** |
| `DECLARATIVES` with `USE AFTER ERROR` | yes | yes |
| Relative files with records of one size. Refused: `OPEN EXTEND`, `READ PREVIOUS` | yes | yes |
| `WRITE ... ADVANCING` lines or `PAGE` | yes | yes |
| `LINAGE` with numbers, `LINAGE-COUNTER`, `WRITE ... AT END-OF-PAGE`. Refused: sizes given by a field, a program that sets `LINAGE-COUNTER`, `DECLARATIVES` in the same program | yes | **no** |
| `SORT` with `USING`, `GIVING`, `INPUT PROCEDURE`, `OUTPUT PROCEDURE` | yes | yes |
| `SORT` with indexed files | yes | **no** |
| `MERGE` (IBM: stops if the records of a file are not in order) | yes | yes |
| `SORT` of a table in memory | yes | yes |
| `SORT` of a table without `KEY`: the first key of its `OCCURS`, or the whole entry | yes | **no** |

## SQL, CICS and IMS (experimental)

| Construct | Default | IBM |
|---|---|---|
| `EXEC SQL` with host variables, cursors, `WHENEVER` | yes | yes |
| Dynamic SQL with descriptors, rowsets | **no** | **no** |
| `EXEC CICS` (`SEND`, `RECEIVE`, `READ`, `WRITE`, `LINK`, `RETURN`...) | **no** | yes |
| `EXEC CICS` with `SET(ADDRESS OF ...)`, for storage that only this program sees ([which](sql-and-cics.md#addresses)) | **no** | yes |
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
- `DECIMAL-POINT IS COMMA` must be in all the programs of a run and of a source file, or in none of them. It is refused in a copybook.
- `CALL "SYSTEM"` runs the same shell command as the COBOL program did. What the command does is not part of the proof, which holds whatever it answers and whatever it does to the files. If a file is open, only a command that touches none (`clear`, `sleep`, `echo`...) is run: any other one stops the program with exit code 77. A Java program also stops with exit code 77 when the command ends with an exit code above 128, which Java cannot tell from a signal, or when the command has a character outside ASCII. Python and Rust go on in both cases.
- `CALL` of `CBL_RENAME_FILE` and the other routines about files does the same thing to the files as the COBOL program did, under the same terms as `CALL "SYSTEM"`: the proof holds whatever the routine answers. The program stops with exit code 77 if a file is open, or if the name has a quote or a backslash. `CBL_CHECK_FILE_EXIST` gives the size of the file and the time of its last change, and stops only for a file that the program itself has open; its second argument must have 16 bytes or more. The size of an indexed file is that of the translated program, which does not write it as GnuCOBOL does.

## Pointers in IBM mode

A program may keep the address of a field in a `POINTER`, but not use what it points to: see [Addresses](sql-and-cics.md#addresses).

## Refused for a reason that is not about COBOL

- A `COPY` file that is not found: add its folder with `-I`.
- In IBM mode, a compiler option at the top of the source that is not modelled, such as `TRUNC(BIN)`.
- A source format that was recognised wrongly: use `--free` for free format or `--fixed` for fixed format.
