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

With `--prove`, Lean then checks that the translation behaves like the COBOL **for every input**, as read by our parser and as modelled in Lean. The parser and the runtime libraries are tested, not proved: see [How the proof works](#how-the-proof-works).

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

The full documentation is in [docs/](docs/README.md).

## A bank's nightly batch

[examples/bank](examples/bank/README.md) migrates CardDemo, the credit card application that AWS publishes to practise mainframe migration. We did not write its programs. One command translates and proves them, runs the night in COBOL, Python, Java and Rust, and compares every file byte for byte.

- 31 of its 44 programs are accepted, and proved in the three languages. The others are refused, with their reasons.
- On CardDemo's data, the files are identical to those of GnuCOBOL.
- Some of the work was done by hand: the statement program, refused as published, was repaired to run here, the sort and copy steps of the JCL were rewritten in Python, and an assembler routine was replaced. [The details](examples/bank/README.md#what-was-done-by-hand).

## Results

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

**How a program is counted.** Each one runs with 4 different inputs. It counts as the same only if every run that can be compared is identical: screen, return code and files. If we keep only the programs whose 4 runs can all be compared, the result is 483 of 647 (75%) and 480 of 640 (75%). Three limits: the content of indexed files is not compared (about 46 of the 629 programs declare one), about 168 of the 629 contain neither `ACCEPT` nor `SELECT` and probably read no input, so their 4 runs are the same test, and we did not measure which branches the inputs reach. The scripts, the list of the programs and each verdict are in [checks/blind](checks/blind/README.md).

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

"Out of model" means that the program stopped with exit code 77 instead of giving an answer it could not justify.

## How the proof works

1. One general theorem for each language, `compile_correct`, shows that the translation preserves the behaviour of every program in the supported subset.
2. For each program translated with `--prove`, the Lean kernel checks that the file, once read back, is exactly the translation of the COBOL source.

The code that writes the translation is therefore not trusted: if it makes a mistake, Lean rejects the result. **The rest is trusted:** the COBOL parser, the readers of Python, Java and Rust, the models and the runtime libraries. A mistake there can go unnoticed by the proof. For example, if the division of the runtime library were wrong, Lean would still accept the program. The same goes if the parser picked the wrong program for the `CALL` of a variable. [What is proved, and what is not](docs/what-is-proved.md) gives the details.

## Limits

- **The proof is about models.** It covers COBOL and the target language *as modelled in Lean*, not a compiler or a mainframe.
- **Not validated on z/OS.** The IBM mode follows IBM's public documentation. Where the documentation is silent, the program is refused, or the choice made is listed in [IBM mode](docs/ibm-mode.md#choices-to-check-on-your-system). Compare with your own system before any real migration.
- **SQL, CICS and the Rust target are experimental.** What Db2 and CICS answer is not modelled, and nothing was compared with a real one.
- **Known differences with GnuCOBOL.** Moving a `COMP` or `COMP-3` field whose content is already outside its `PICTURE` (for example after text was moved to its group) can give another value, without stopping. So can the `REMAINDER` of a `DIVIDE` of such a field into itself. `CALL` also finds a program whose name differs only by upper and lower case, which GnuCOBOL does not do on Linux. [What is proved, and what is not](docs/what-is-proved.md) lists them.
- **Measured mostly on small public programs.** They do not represent the code of a bank or an insurer.
- **Python is slower than compiled COBOL.** On 15 programs that read and write 30,000 records, the median is about 6 times the time of GnuCOBOL, from 3 to 18 depending on the program. Java takes about 2.6 times as long, and Rust about 0.7 times. On a loop of a million calculations, Java was as fast as COBOL, but Rust took 3.5 times as long and Python 9 times.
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
