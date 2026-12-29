# What is proved, and what is not

## The limits

- The proof compares two **models** written in Lean, one of COBOL and one of the target language. If a model is wrong about real COBOL, the proof does not see it.
- The proof is about the program **as the reader of Cobolean understood it**. For example, the reader decides which program the `CALL` of a variable names, before the proof. A mistake there gives two texts with the same mistake, and a proof that passes. [A second reading](#the-second-reading) of each program checks a large part of this work, and runs compared with GnuCOBOL check the rest.
- The runtime library that the translated program uses is **tested against its model, not proved**, except the numbers of the Python library: see [The numbers](#the-numbers).
- **The two models share one model of the runtime library**, `lean/Cobol/Runtime.lean`: storing a value in a field, conversions, text functions, divisions, powers, files and the screen. Additions, subtractions, multiplications, comparisons of numbers, conditions and the flow of control are modelled separately on each side, and the theorem links them. If the shared part is wrong about COBOL, both sides are wrong in the same way and the theorem still passes. For the numbers, a second proof compares this part with a definition written apart: see [The numbers](#the-numbers). For the rest, only the runs compared with GnuCOBOL can show it.
- In [IBM mode](ibm-mode.md), the model of COBOL follows documentation. It has **not been validated on a mainframe**.
- [SQL and CICS](sql-and-cics.md) are experimental: nothing is proved about what the database or CICS answers.
- [Full screens](full-screens.md) are experimental: nothing is proved about what the terminal shows or what is typed.
- For a [job](jcl.md), the order of the steps and their conditions are proved, not what `SORT` and `IDCAMS` do.
- Speed and memory use are not covered.
- The original program's own bugs are preserved.
- **One known difference with GnuCOBOL.** Moving a `COMP` or `COMP-3` field whose content is already outside its `PICTURE` (for example after text was moved to its group) can give another value, without stopping. So can the `REMAINDER` of a `DIVIDE` of such a field into itself.
- **A zero with a minus sign**, for example `-000` read from a file or `-` typed for `ACCEPT`, keeps its sign, also in a `MOVE` to another signed `DISPLAY` or `COMP-3` field, as with GnuCOBOL. One case is left: with a `P` in one of the two `PICTURE`s, Cobolean writes a plus sign. The two values are equal, but the byte differs.
- **The sign of a `COMP-3` number that is not the usual one.** `F` in a field with `S`, or `C` in a field without, is read as a plus sign. After `ADD`, or after a `MOVE` between two equal unsigned `PICTURE`s, GnuCOBOL can leave this half byte in the field; Cobolean writes the usual one, `C` with `S` and `F` without. The two values are equal, but the byte differs, for example in an output file.
- **Another known difference with GnuCOBOL.** A `CALL` finds a program whose name differs only by upper and lower case. On Linux, GnuCOBOL does not: see [CALL](supported-cobol.md#call).
- **One known defect of GnuCOBOL 3.1.2 that is not copied.** With `ASSIGN TO WORD`, where `WORD` is not declared, GnuCOBOL can open a file of another name once the program has used a substring or a subscript. Cobolean opens `WORD`. To compare the two, compile with `cobc -fassign-clause=ibm`.
- **A third defect of GnuCOBOL 3.1.2 is copied in `EVALUATE`, and refused in `SEARCH`.** When a `WHEN` ends with a plain `EXIT`, with an `EXIT PROGRAM` that has no effect, or with a `GO TO ... DEPENDING ON` whose number is out of range, GnuCOBOL does not leave the statement: it tries the next `WHEN`. The translated `EVALUATE` does the same. Cobolean refuses such a `WHEN` in every `SEARCH`: write `CONTINUE` in place of `EXIT`. In IBM mode, the statement is left, as the documentation says.
- **A constant that remembers.** After `COMPUTE B = W + 3`, GnuCOBOL 3.1.2 keeps in the constant `3` the decimals of `W`, for the rest of the run. A later division by `3` then has fewer digits after the 38th, and `IF A / 3 = C / 3` can change its answer. Cobolean refuses the calculations where this can show.
- **A `SORT` can stop when it did not need to.** The translation reads every key of every record first, so invalid digits in any key stop it with exit code 77. The model of COBOL reads the second key only when the first ones are equal.
- **Another defect of GnuCOBOL 3.1.2 that is not copied.** When a program cancels a `RECURSIVE` one that has already run, GnuCOBOL sometimes stops giving the data their first values after a few calls, or crashes. Cobolean gives them each time.

## What is proved

For every program that Lean accepts, for every input and however long it runs:

> the model of the translated program gives the same result as the model of the COBOL program: same screen output, same files, same final memory, or the same reason for stopping.

This is done in two steps.

1. **One general theorem**, `Proof.compile_correct`, shows that the translation scheme preserves the behaviour of every program in the supported subset. It was proved once.
2. **One check for each program.** The Python file is read back, and the Lean kernel checks that it is exactly the translation of the COBOL program.

The code that writes the Python is therefore not trusted. If it makes a mistake, the second step fails. No AI takes part in the translation or in the check, and the same source always gives the same result.

Java and Rust each have their own theorem, built in the same way: `JavaProof` and `RustProof`.

## The numbers

The two models of the theorem above share the same arithmetic: a wrong division there would be wrong on both sides, and the theorem would still hold. Three more steps deal with it. They do not depend on your program, and the tests of this repository run them.

1. **The model is proved against a definition written apart** (`lean/Spec/`). `Decimal.lean` says with exact fractions what it means to cut a number, to round it, and what each `ROUNDED MODE` does. `Formats.lean` says how each `USAGE` keeps a number in bytes. The two files are short, they do not mention the model, and they are the ones to read. For every number, Lean proves that:
   - additions, subtractions, multiplications and comparisons are exact, and a division is the exact quotient cut at its last decimal;
   - `ROUNDED` and its modes give the number that the definition names, without rounding twice;
   - `ON SIZE ERROR` happens exactly when the result does not fit the field;
   - a store writes the bytes that the definition names, a read gives that number back, and the other fields do not change.
2. **The numbers of the Python library are proved against the model** (`lean/Library/`). A program rewrites 30 functions of `cobolrt.py` in Lean, from their source. Lean proves that:
   - division, remainder, power, comparison, rounding, cutting, `ON SIZE ERROR` and the number that a statement stores give the number of the model, or stop where the model stops;
   - a store writes the bytes of the model and a read gives its number, for every `USAGE`, every length and every content of the field, invalid ones included;
   - the faster ways that `cobolrt.py` takes when it can do the same, and the last number that it remembers for a field is always the right one.

   If one of these functions changes, a test fails until the proof is done again. `Field.lean` holds the two theorems to read first. They cover every numeric `PICTURE` that Cobolean accepts, for a field at a place inside the memory: how the place of an element of a table or of a `LINKAGE` item is found is not part of them.
3. **The rest is compared with the model, not proved**: the Java and Rust libraries. `checks/numbers_vs_model.py` asks the three libraries and the model the same questions: every number and every content of small fields, then random ones of any size. [The results](../checks/NUMBERS.md) are in the repository.

What these steps leave out: edited pictures, `FUNCTION SQRT`, `RANDOM`, `EXP`, `LOG`, `SIN` and the like, the text that `DISPLAY` shows, and conversions between text and numbers are only tested. That GnuCOBOL and IBM round and store as the definition says comes from their documentation and from measurements: no proof can replace them.

## What you have to trust

| Part | Where | Why it matters |
|---|---|---|
| The COBOL reader | `cobolean/source.py`, `lexer.py`, `copying.py`, `cobolean/parser/`, `cobolean/lean_writer.py` and the modules they use | If it misreads the source, the proof is about another program. [A second reading](#the-second-reading) must agree |
| The model of COBOL | `lean/Cobol/` | It says what each statement does. Its arithmetic is proved against `lean/Spec/Decimal.lean` and `Formats.lean` |
| The model of Python | `lean/Python/` | It says what the generated Python does |
| The Python reader | `cobolean/python_reader.py`, `python_syntax.py` | It gives Lean the text of the translation. What it does not represent, it refuses: a part of the text that was skipped would run without being in the proof |
| The runtime library | `runtimes/python/cobolrt.py` | It holds fields, numbers and files at run time. Its numbers are proved, if `checks/python_library.py` reads their functions right and `lean/Library/Semantics.lean` says what Python does. `checks/semantics_vs_python.py` runs this description against Python |
| Lean, and Python itself | | The proof checker and the interpreter |

These parts are tested, by comparing runs with GnuCOBOL and by comparing the runtime library with its model. A bug is still possible in any of them.

## The second reading

Each time a program is translated, with or without the proof, a second reader (`cobolean/second_reading/`) reads the same source. It was written separately, with other algorithms, and shares no parsing code with the first. The two results are compared. If they differ, or if the second reader does not know a form, the program is refused and the line is named.

It compares:

- the words of the source: columns, comments, continuations, literals, the decimal comma, and what `COPY REPLACING` and `REPLACE` put in them;
- the files: organization, access, keys, status, records;
- the data: levels, position and size of each field, `PICTURE`, `USAGE`, sign, `REDEFINES`, `OCCURS`, indexes, `VALUE`, level 88;
- the statements: which ones there are, in which order, and which `IF`, `ELSE`, `WHEN`, `AT END` or `END-` each belongs to;
- the conditions, abbreviated ones included, the arithmetic expressions, the subscripts and the substrings;
- the operands and the options of each statement, and the paragraphs that `PERFORM` and `GO TO` name;
- the lines that a `WRITE` puts on a page of `LINAGE`, and when the page ends: the second reader runs what the first one wrote from the lines where something changes, and compares with its own count;
- for `COMP-1` and `COMP-2`: which comparisons are exact and which are within a ten-millionth, and which `MOVE` and `ADD` leave the bytes as they are.

It does not compare:

- which file a `COPY` names;
- the words of a source with a directive that the second reader does not know, such as `>>DEFINE CONSTANT` or a `>>IF` on a name that the compiler defines: both readers start from the words of the first. It follows `>>IF`, `>>DEFINE`, `$IF` and the changes of format;
- which program the `CALL` of a variable names;
- a `REPORT SECTION`: both readers start from [the program rewritten without it](supported-cobol.md#report-writer);
- what `EXEC SQL` and `EXEC CICS` ask for, the positions, the colours and the texts of full screens, the files that a `USE AFTER` declarative names, and the arguments of system routines other than `CBL_CHECK_FILE_EXIST`;
- the choices made after the reading, such as how a `MOVE` converts a number: these are part of the translation from COBOL to its model, and only runs compared with GnuCOBOL check them.

**This is a safeguard, not a proof.** The two readers can share a wrong idea of COBOL. In that case, they agree and nothing is reported. `checks/reading_vs_cobol.py` looks for such cases: it makes random programs from cut lines, directives, `COPY REPLACING` and `REPLACE`, and compares the translation with GnuCOBOL.

## Check a proof yourself

The end of each `.lean` file states the theorem for that program:

```sh
cobolean docs/examples/PAYROLL.cbl -o out/proof --prove
tail -n 4 out/proof/payroll.lean
```
```text
Written: out/proof/payroll.py
Equivalence proved by Lean.
theorem Prog.check : Proof.compile Prog.cob = Prog.py := by kernel_rfl
theorem Prog.equivalent (fuel : Nat) (i : Core.Input) : Prog.py.exec fuel i = Prog.cob.exec fuel i :=
  Proof.equivalent Prog.check fuel i
#print axioms Prog.equivalent
```

- `i` is the input: any input.
- `fuel` limits the number of steps. The theorem holds for every limit, so it also covers programs that never end.
- `#print axioms` lists what the proof assumes. The tool only reports success if the list is `propext`, `Classical.choice` and `Quot.sound`, the three usual axioms of Lean.
- Two functions of the COBOL model, the starting values of fields (`initItem`) and `INITIALIZE` (`initFields`), are `partial def`: Lean can run them, but its kernel does not look inside them. Both sides of the theorem use the same two functions, so the equality holds whatever they do. That they match COBOL is tested, not proved.

## Exit code 77: outside the model

A translated program can meet a case that the model does not cover, such as letters in a numeric field with a sign. It then stops with exit code 77 instead of guessing:

```sh
cobolean docs/examples/BADDATA.cbl -o out/baddata
python3 out/baddata/baddata.py; echo "exit code $?"
```
```text
Written: out/baddata/baddata.py
OUT OF MODEL: CobolError invalid digits
  at baddata.py, line 13, in f_start
exit code 77
```

The Python translation names the line and the function, which is the COBOL paragraph. Java does the same; Rust does not.

A paragraph that performs itself without end also stops with exit code 77, with `RecursionError`. The moment of that stop depends on the version of Python and of the library, so the last lines displayed before it can differ from one installation to another, and no line is named.

Your COBOL system may well give an answer in such a case. Files written before the stop may be incomplete.

## Measured results

### On programs that we had never opened

On 29 December 2026, once the code was frozen, we measured it once on 765 programs from 281 public GitHub repositories. Nobody had read them or used them to develop Cobolean before the measure. The rules were written down before, and the scripts that make the inputs and run the proofs are those of [our first measure](../checks/blind/README.md). The reference is GnuCOBOL 3.1.2. All of them compile with it, but some give nothing to compare: with GnuCOBOL they stop on an error, do not end in time, or show something else at each run. The input was made in two ways: random lines, then lines that follow the `PICTURE` of the fields. The second way favours Cobolean, because its input is cleaner.

| Translation to Python | Random lines | Lines that follow the `PICTURE` |
|---|---|---|
| Programs that can be compared | 584 | 585 |
| Same result as GnuCOBOL | **525 (90%)** | **535 (91%)** |
| Refused, with the reason | 34 | 33 |
| Stopped with exit code 77 instead of guessing | 24 | 16 |
| Too slow or crashed | 1 | 1 |
| **Wrong result** | **0** | **0** |

The percentages are those of the programs that can be compared. **Of all the 765 programs, 525 (69%) and 535 (70%) are shown to give the same result.** For the 181 and 180 that cannot be compared, this measure says nothing, good or bad.

- **Zero wrong results in this set does not mean zero in your code.** With this number of programs, a real rate of 0.5% could still show none. Just before the measure, we found by other means that a program was translated wrongly, without a message, when it calls one that does not have the same `DECIMAL-POINT IS COMMA` clause. Such programs are now refused.
- **Programs of 100 lines or more do less well:** 128 of 166 (77%), and 131 of 163 (80%).
- Java and Rust give the same table, except that the program that is too slow in Python gives the same result as GnuCOBOL there: 526 and 536.
- All the translated programs were proved by Lean: 683 of 683, in each language.
- The version before gives 510 and 524 on the same programs. None that it translated correctly was lost.
- With a third kind of input, chosen from the COBOL text to go through more of its branches, 552 of 611 programs give the same result (90%), and none is wrong.
- **SQL and CICS**, counted apart: 46 programs of 107 were translated to Python and proved (43%). They were not run, so nothing says that their results are right. At least 23 of the others need a copybook that is not in their repository.

**How a program is counted.** Each one runs with 4 different inputs. It counts as the same only if every run that can be compared is identical: screen, return code and files. The content of indexed and relative files is not compared. Many programs read no input, so their 4 runs are the same test. We do not publish the list of the programs, because half of them are kept closed for later measures.

**The measure before**, on 27 December 2026, used the version before and 958 other programs: 612 of the 706 that can be compared gave the same result (87%), and 653 of 745 with the second kind of input (88%). Of all the 958, this is 64% and 68%. None was wrong. The sets differ, so the two measures cannot be compared with each other.

**The first measure**, on 23 December 2026, used the first version and 1,400 other programs: 570 of the 816 that can be compared gave the same result (70%), and 629 of 852 with the second kind of input (74%). Of all the 1,400, this is 41% and 45%. One was wrong, and is refused since. The scripts, the list of these programs and each verdict are in [checks/blind](../checks/blind/README.md).

**In IBM mode**, on 23 December 2026 with the first version, 647 programs from 130 repositories:

- **202 of the 647 were translated (31%).** Without the 193 programs whose copybooks are missing and the 36 that use constructs of GnuCOBOL only, it is 202 of 418 (48%). The others were refused, with the reason.
- All 202 were proved by Lean.
- 297 runs gave the same result as the Lean model of COBOL, and none a different one. 107 were not conclusive: 104 stopped with exit code 77, 3 were too long. No IBM compiler was used as a reference.

### On the programs that helped to develop Cobolean

Measured on 25 December 2026, on the version of that day, which translated less, with programs from public GitHub repositories and GnuCOBOL 3.1.2 as the reference:

| | Programs tried | Translated to Python | Of these, proved by Lean | First version |
|---|---|---|---|---|
| GnuCOBOL mode | 4,706 | 3,835 | 3,835 | 3,605 |
| IBM mode (`ARITH(COMPAT)`) | 6,842 | 4,017 | 4,017 | 3,739 |

The 3,835 programs of the GnuCOBOL mode were run in Python and in COBOL, with three sets of input. We compare the screen, the return code and the files:

| Result | Programs |
|---|---|
| Every run identical | 3,439 |
| Some runs identical, the others without a conclusion | 108 |
| No conclusion: exit code 77, no end, or GnuCOBOL crashed | 282 |
| Different: the program shows the date of its compilation (4) or its process number (2) | 6 |
| **Wrong result** | **0** |

- Two mistakes of that version were found later, and are corrected here. In fixed format, the words `DEBUGGING MODE` anywhere, even in a text between quotes, made the lines with a `D` in column 7 run, and the proof held. And `DISPLAY FUNCTION TRIM(N)` of a `COMP` or `COMP-3` number whose first or last byte is a space, such as 32 in a `PIC 9(5) COMP`, showed another number than GnuCOBOL. The program now stops with exit code 77.
- The other programs were refused, with the reason, or are not valid COBOL for the compiler that we compare with.
- This shows that Cobolean is consistent, not how much of your code it will accept, nor how often a new program is right. Try `cobolean FOLDER --survey table.csv` on your own code.
- The 1,400 programs of the first measure have since been used to improve Cobolean, so they no longer say anything about new code. With random lines, 602 of the 818 that can be compared now give the same result, and none is wrong. With lines that follow the `PICTURE`, it is 666 of 854.
- Programs of 100 lines or more still do less well: 245 of 410, and 302 of 446.
- In IBM mode, nothing was compared with an IBM compiler. The Python programs were compared with the Lean model of COBOL: 2,485 are identical on every run, 314 on some, 1,215 have no conclusion, and 3 differ. Two of these show the date of compilation, and in the third Python stops with exit code 77 where the model goes on.
- Java and Rust: the same 3,835 and 4,017 programs were also translated, and all proved. They were run on the sample of 1,400 programs only, with the same results as Python within one program, and none wrong.

## Before you rely on a translation

1. Translate with the proof, and keep the `.lean` file with the result.
2. Run both programs on the same real data and compare all outputs, byte by byte.
3. Look at every exit code 77.
4. Keep both versions running side by side for a while.
