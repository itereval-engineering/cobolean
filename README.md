# Cobolean

**Translates COBOL to Python, Java or Rust, and has [Lean](https://lean-lang.org) check each translation.**

One COBOL paragraph becomes one function that you can read:

<table>
<tr><th>COBOL</th><th>Python, written by Cobolean</th></tr>
<tr><td>

```cobol
COMPUTE-PAY.
    COMPUTE PAY ROUNDED =
        (HOURS + OVERTIME * 1.25) * RATE
       ON SIZE ERROR
          DISPLAY "PAY TOO LARGE"
       NOT ON SIZE ERROR
          MOVE PAY TO PAY-SHOWN
          DISPLAY "PAY " PAY-SHOWN
    END-COMPUTE.
```

</td><td>

```python
def compute_pay():
    try:
        ws.checked_rounded.pay = (ws.hours + ws.overtime * Decimal("1.25")) * ws.rate
    except ArithmeticError:
        display("PAY TOO LARGE")
    else:
        ws.pay_shown = ws.pay
        display("PAY ", ws.text.pay_shown)
```

</td></tr>
</table>

With `--prove`, Lean then checks that the translation behaves like the COBOL **for every input**, as read by our parser and as modelled in Lean. The parser and the runtime libraries are tested, not proved, except [the numbers of the Python library](docs/what-is-proved.md#the-numbers): see [How the proof works](#how-the-proof-works).

- **No partial translation.** If a program uses something Cobolean does not model, it is refused as a whole, with the line, the reason, and what to do about it.
- **No AI in the translation.** The same source always gives the same result.
- **Your source stays on your computer.**

> **Status: early research release.** It has not been validated on a mainframe. Read [Limits](#limits) before relying on it.

![A COBOL program, its Python translation, and the verdict of Lean, in the browser](docs/images/web-interface.png)

## Try it

You need Python 3.10 or later. The proof also needs [Lean 4](https://lean-lang.org/install); Java and Rust are optional.

```sh
git clone https://github.com/itereval-engineering/cobolean
cd cobolean
python3 -m venv .venv && . .venv/bin/activate
pip install .
cobolean docs/examples/PAYROLL.cbl -o out --prove
echo 40 | python3 out/payroll.py
```

`cobolean-web` opens the same thing [in your browser](docs/web-interface.md). `cobolean FOLDER --survey table.csv` says which programs of a folder can be translated, and what blocks the others.

`cobolean-job JOB.jcl` translates the programs of a job and runs them [in the order and under the conditions of its JCL](docs/jcl.md) (experimental).

`cobolean-migrate` moves the programs of a job [one at a time](docs/migration.md): COBOL and translation run on the same files, the results of COBOL are kept until you decide otherwise, and one command goes back (experimental).

The full documentation is in [docs/](docs/README.md).

## A bank's nightly batch

[examples/bank](examples/bank/README.md) migrates CardDemo, the credit card application that AWS publishes to practise mainframe migration. We did not write its programs. One command translates and proves them, runs the night in COBOL, Python, Java and Rust, and compares every file byte for byte.

- 31 of its 44 programs are accepted, and proved in the three languages. The others are refused, with their reasons.
- On CardDemo's data, the files are identical to those of GnuCOBOL.
- The night also runs [from the JCL that AWS publishes](docs/jcl.md), with the same files.
- Some of the work was done by hand: the statement program, refused as published, was repaired to run here, the sort and copy steps of the JCL were rewritten in Python, and an assembler routine was replaced. [The details](examples/bank/README.md#what-was-done-by-hand).

## Results

### On programs that we had never opened

On 29 December 2026, once the code was frozen, we measured it once on 765 programs from 281 public GitHub repositories. Nobody had read them or used them to develop Cobolean before the measure. The rules were written down before, and the scripts that make the inputs and run the proofs are those of [our first measure](checks/blind/README.md). The reference is GnuCOBOL 3.1.2. All of them compile with it, but some give nothing to compare: with GnuCOBOL they stop on an error, do not end in time, or show something else at each run. The input was made in two ways: random lines, then lines that follow the `PICTURE` of the fields. The second way favours Cobolean, because its input is cleaner.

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

**The first measure**, on 23 December 2026, used the first version and 1,400 other programs: 570 of the 816 that can be compared gave the same result (70%), and 629 of 852 with the second kind of input (74%). Of all the 1,400, this is 41% and 45%. One was wrong, and is refused since. The scripts, the list of these programs and each verdict are in [checks/blind](checks/blind/README.md).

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

"Out of model" means that the program stopped with exit code 77 instead of giving an answer it could not justify.

## How the proof works

1. One general theorem for each language, `compile_correct`, shows that the translation preserves the behaviour of every program in the supported subset.
2. For each program translated with `--prove`, the Lean kernel checks that the file, once read back, is exactly the translation of the COBOL source.

The code that writes the translation is therefore not trusted: if it makes a mistake, Lean rejects the result. **The rest is trusted:** the COBOL parser, the readers of Python, Java and Rust, the models and the runtime libraries. A mistake there can go unnoticed by the proof. The parser has a safeguard: a second reader, written separately, reads the same source each time, and the program is refused if the two do not agree. For example, if the division of the Java library were wrong, Lean would still accept the program; the division of the Python library has [its own proof](docs/what-is-proved.md#the-numbers), checked by the tests of this repository. The same goes if the parser picked the wrong program for the `CALL` of a variable. [What is proved, and what is not](docs/what-is-proved.md) gives the details.

## Limits

- **The proof is about models.** It covers COBOL and the target language *as modelled in Lean*, not a compiler or a mainframe.
- **Not validated on z/OS.** The IBM mode follows IBM's public documentation. Where the documentation is silent, the program is refused, or the choice made is listed in [IBM mode](docs/ibm-mode.md#choices-to-check-on-your-system). Compare with your own system before any real migration.
- **SQL, CICS, JCL and the Rust target are experimental.** What Db2 and CICS answer is not modelled, and nothing was compared with a real one.
- **Known differences with GnuCOBOL.** Moving a `COMP` or `COMP-3` field whose content is already outside its `PICTURE` (for example after text was moved to its group) can give another value, without stopping. So can the `REMAINDER` of a `DIVIDE` of such a field into itself. `CALL` also finds a program whose name differs only by upper and lower case, which GnuCOBOL does not do on Linux. [What is proved, and what is not](docs/what-is-proved.md) lists them.
- **Measured mostly on small public programs.** They do not represent the code of a bank or an insurer.
- **Python is slower than compiled COBOL.** On 15 programs that read and write 30,000 records, the median is about 5 times the time of GnuCOBOL, from 2 to 15 depending on the program. Java takes about 1.9 times as long, and Rust about 0.7 times. On one loop of a million calculations (`COMPUTE T ROUNDED = T + I / 1000`), Java and Rust were about as fast as COBOL, and Python took about 10 times as long.
- **Indexed files are kept in memory.**

## What is in this repository

| Folder | Content |
|---|---|
| `cobolean/` | the translator, and the web interface in `cobolean/web/` |
| `lean/` | the models of COBOL, Python, Java and Rust, and the theorems |
| `runtimes/` | the library that a translated program needs, in each language |
| `readers/` | read Java and Rust programs back, for the proof |
| `examples/` | the bank, and a small program with CICS and SQL |
| `ibm-kit/` | test programs to run on your own IBM compiler |
| `docs/` | the documentation |
| `tests/`, `checks/` | the automatic tests, and the comparisons with other compilers |

## Price

Cobolean is free, for companies too, and comes without any service or support.

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## License

[Apache License 2.0](LICENSE). The software is provided "as is", without warranty of any kind. Third-party material keeps its own license: see [THIRD_PARTY.md](THIRD_PARTY.md).

Cobolean is an independent project. It is not affiliated with, sponsored or endorsed by Lean FRO, IBM, the GnuCOBOL project or any other company or project named here. Lean is a trademark of Lean FRO, LLC. IBM, CICS, Db2 and z/OS are trademarks of International Business Machines Corporation. Other names belong to their owners.
