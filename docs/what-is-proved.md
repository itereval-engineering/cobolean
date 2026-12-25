# What is proved, and what is not

## The limits

- The proof compares two **models** written in Lean, one of COBOL and one of the target language. If a model is wrong about real COBOL, the proof does not see it.
- The proof is about the program **as the reader of Cobolean understood it**. For example, the reader decides which program the `CALL` of a variable names, before the proof. A mistake there gives two texts with the same mistake, and a proof that passes. Only the runs compared with GnuCOBOL check this part.
- The runtime library that the translated program uses is **tested against its model, not proved**.
- **The two models share one model of the runtime library**, `lean/Cobol/Runtime.lean`: storing a value in a field, conversions, text functions, divisions, powers, files and the screen. Additions, subtractions, multiplications, comparisons of numbers, conditions and the flow of control are modelled separately on each side, and the theorem links them. If the shared part is wrong about COBOL, both sides are wrong in the same way and the proof still passes. Only the runs compared with GnuCOBOL can show it.
- In [IBM mode](ibm-mode.md), the model of COBOL follows documentation. It has **not been validated on a mainframe**.
- [SQL and CICS](sql-and-cics.md) are experimental: nothing is proved about what the database or CICS answers.
- [Full screens](full-screens.md) are experimental: nothing is proved about what the terminal shows or what is typed.
- Speed and memory use are not covered.
- The original program's own bugs are preserved.
- **One known difference with GnuCOBOL.** Moving a `COMP` or `COMP-3` field whose content is already outside its `PICTURE` (for example after text was moved to its group) can give another value, without stopping. So can the `REMAINDER` of a `DIVIDE` of such a field into itself. In the same way, `FUNCTION TRIM` of a signed number that holds spaces does not show the same text.
- **Another known difference with GnuCOBOL.** A `CALL` finds a program whose name differs only by upper and lower case. On Linux, GnuCOBOL does not: see [CALL](supported-cobol.md#call).
- **One known defect of GnuCOBOL 3.1.2 that is not copied.** With `ASSIGN TO WORD`, where `WORD` is not declared, GnuCOBOL can open a file of another name once the program has used a substring or a subscript. Cobolean opens `WORD`. To compare the two, compile with `cobc -fassign-clause=ibm`.
- **A third defect of GnuCOBOL 3.1.2 that is not copied.** When a `WHEN` ends with a plain `EXIT`, or with a `GO TO ... DEPENDING ON` whose number is out of range, GnuCOBOL does not leave the `EVALUATE` or the `SEARCH`: it goes on, and can run the next `WHEN`. Cobolean leaves it, as the COBOL standard says, without a message. Write `CONTINUE` in place of `EXIT` to have the same result everywhere.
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

## What you have to trust

| Part | Where | Why it matters |
|---|---|---|
| The COBOL reader | `cobolean/source.py`, `lexer.py`, `copying.py`, `cobolean/parser/`, `cobolean/lean_writer.py` and the modules they use | If it misreads the source, the proof is about another program |
| The model of COBOL | `lean/Cobol/` | It says what each statement does |
| The model of Python | `lean/Python/` | It says what the generated Python does |
| The Python reader | `cobolean/python_reader.py` | It gives Lean the text of the translation |
| The runtime library | `runtimes/python/cobolrt.py` | It holds fields, numbers and files at run time |
| Lean, and Python itself | | The proof checker and the interpreter |

These parts are tested, by comparing runs with GnuCOBOL and by comparing the runtime library with its model. A bug is still possible in any of them.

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

A translated program can meet a case that the model does not cover, such as letters in a numeric field. It then stops with exit code 77 instead of guessing:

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

On 23 December 2026, once the code was frozen, we measured it once on two sets of programs from public GitHub repositories.

**Against GnuCOBOL 3.1.2.** 1,400 programs. Some give nothing to compare, for example because GnuCOBOL does not compile them. The input was made in two ways: random lines, then lines that follow the `PICTURE` of the fields. The second way favours Cobolean, because its input is cleaner.

| Translation to Python | Random lines | Lines that follow the `PICTURE` |
|---|---|---|
| Programs that can be compared | 816 | 852 |
| Same result as GnuCOBOL | **570 (70%)** | **629 (74%)** |
| Refused, with the reason | 162 | 158 |
| Stopped with exit code 77 instead of guessing | 80 | 63 |
| Too slow | 3 | 2 |
| **Wrong result** | **1** | **0** |

**How a program is counted.** Each one runs with 4 different inputs. It counts as the same only if every run that can be compared is identical: screen, return code and files. If we keep only the programs whose 4 runs can all be compared, the result is 483 of 647 (75%) and 480 of 640 (75%). Three limits: the content of indexed files is not compared (about 46 of the 629 programs declare one), about 168 of the 629 contain neither `ACCEPT` nor `SELECT` and probably read no input, so their 4 runs are the same test, and we did not measure which branches the inputs reach. The scripts, the list of the programs and each verdict are in [checks/blind](../checks/blind/README.md).

The wrong one calls an `ENTRY` of another program of the same file. The figures are those of the version measured. Three corrections came after it, and are in the version published here. This `CALL` is now refused, because of that program. And our own tests found another wrong result, without any message: `CALL P` could run the program that the `VALUE` of `P` names, when a subprogram or a `REDEFINES` had changed `P`. The third one came from another set of programs that we had never opened, and it concerns ordinary COBOL: in `READ ... AT END ... WRITE ... NOT AT END`, without `END-WRITE`, the `WRITE` took the `NOT AT END`, and the records were read but not processed. We then compared thousands of nested statements with GnuCOBOL, and corrected or refused the rarer forms of the same kind that this found. Java and Rust give the same table within one or two programs, and Rust was never too slow. Every program translated from this set was also proved: 987 in Python, 921 in Java and 921 in Rust. Programs of 100 lines or more do less well: 55% and 62% give the same result.

**In IBM mode.** 647 programs from 130 repositories:

- **202 of the 647 were translated (31%).** Without the 193 programs whose copybooks are missing and the 36 that use constructs of GnuCOBOL only, it is 202 of 418 (48%). The others were refused, with the reason.
- All 202 were proved by Lean.
- 297 runs gave the same result as the Lean model of COBOL, and none a different one. 107 were not conclusive: 104 stopped with exit code 77, 3 were too long. No IBM compiler was used as a reference.

### On the programs that helped to develop Cobolean

Also from public GitHub repositories, with GnuCOBOL 3.1.2 as the reference:

| | Programs tried | Translated to Python | Of these, proved by Lean | Runs compared with GnuCOBOL | Different |
|---|---|---|---|---|---|
| GnuCOBOL mode | 4,706 | 3,605 | 3,605 | 9,696 identical | **0** |
| IBM mode (`ARITH(COMPAT)`) | 6,842 | 3,742 | 3,742 | not compared with an IBM compiler | |

- The other programs were refused, with the reason, or are not valid COBOL for the compiler that we compare with.
- This table shows that Cobolean is consistent, not how much of your code it will accept, nor how often a new program is right. Try `cobolean FOLDER --survey table.csv` on your own code.
- Three programs of the IBM mode, counted above, are now refused: they read a file with `AT END` and without `NEXT` when the access is not sequential, and IBM documents `NEXT` as required.
- In IBM mode, the Python programs were compared with the Lean model of COBOL: 5,014 runs are identical and one is different, where Python stops with exit code 77 and the model goes on.
- Java: 2,915 programs of the GnuCOBOL mode translated and proved, and 1,466 in IBM mode. Rust: 3,902 and 194; 8,513 runs identical to GnuCOBOL, none different.

## Before you rely on a translation

1. Translate with the proof, and keep the `.lean` file with the result.
2. Run both programs on the same real data and compare all outputs, byte by byte.
3. Look at every exit code 77.
4. Keep both versions running side by side for a while.
