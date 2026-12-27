# A bank's nightly batch, from COBOL to Python, Java and Rust

This example migrates [CardDemo](https://github.com/aws-samples/aws-mainframe-modernization-carddemo), the credit card application that AWS publishes to practise mainframe migration. Its 44 COBOL programs were not written for Cobolean. **13 of them are refused, and one of those, the statement program, was repaired by hand to run here.** Both are detailed below.

```sh
python3 examples/bank/replay.py
```

This one command translates and proves the programs, runs the nightly batch in COBOL and in the three languages, and compares everything byte for byte. It takes about 5 minutes on 4 cores.

It needs Linux, Python 3.10, GnuCOBOL 3, a JDK 21, Rust (tested with 1.97), `faketime` and [Lean 4](https://lean-lang.org/install). On Ubuntu 24.04: `apt install gnucobol3 openjdk-21-jdk faketime`, and [rustup](https://rustup.rs) for Rust. Without Lean, add `--no-proofs`.

## Results

Measured on 23 December 2026 with GnuCOBOL 3.1.2 on 4 cores at 2.1 GHz.

**Translation.** 31 of the 44 programs are accepted, and all 31 are proved in Python, in Java and in Rust. 13 are refused:

| Refused | Reason |
|---|---|
| `CBSTM03A` (statements) | reads z/OS control blocks through pointers, and uses `ALTER` |
| `CBEXPORT`, `CBIMPORT` | the key of an indexed file is declared outside its record; GnuCOBOL refuses them too |
| `CBPAUP0C`, `COPAUS0C`, `COPAUS1C` | IMS commands (`EXEC DLI`) |
| `DBUNLDGS`, `PAUDBLOD`, `PAUDBUNL` | IMS programs (`ENTRY`) |
| `COPAUA0C`, `COACCT01`, `CODATE01` | IBM MQ copybooks, which CardDemo does not include |
| `COTRTLIC` | a form of `INSPECT` that Cobolean does not read yet |

**Execution.** On CardDemo's own data (50 accounts, 300 transactions), the screen, the return code and every file are identical to GnuCOBOL's in the three languages:

| Job | Program | What it does | Bytes compared |
|---|---|---|---|
| POSTTRAN | `CBTRN02C` | posts the transactions of the day, writes the rejects | 131,434 |
| INTCALC | `CBACT04C` | computes the interest | 43,676 |
| TRANREPT | `CBTRN03C` | prints the transaction report | 178,705 |
| CREASTMT | `CBSTM03A`, repaired, and `CBSTM03B` | writes the statements, as text and HTML | 764,160 |
| five listings | `CBACT01C`, `CBACT02C`, `CBACT03C`, `CBCUS01C`, `CBTRN01C` | read and print the files | 264,164 |
| WAITSTEP | `COBSWAIT` | calls an assembler program that is missing here: all four stop with code 1 | 0 |

**Speed.** 100 copies of the bank: 5,000 accounts, 30,000 transactions. Median of 3 runs in seconds, start included, outputs identical:

| Job | GnuCOBOL | Python | Java | Rust |
|---|---|---|---|---|
| POSTTRAN | 0.34 | 2.15 | 0.54 | 0.32 |
| INTCALC | 0.15 | 0.59 | 0.33 | 0.08 |
| TRANREPT | 0.31 | 1.85 | 0.53 | 0.16 |

GnuCOBOL keeps indexed files on disk, the translations keep them in memory: these times say nothing about files larger than memory, or about a mainframe.

**A wrong translation is caught.** The command also divides the interest by 1201 instead of 1200 in the Python. Lean refuses the proof, and the files differ.

## One program at a time

```sh
python3 examples/bank/migrate.py
```

A bank does not change everything in one night. This command moves the four programs of the night from COBOL to Python [one after the other](../../docs/migration.md), with CardDemo's own JCL. It takes about a minute, and needs neither Java nor Rust. Measured on 26 December 2026:

- Three nights with both: the COBOL is kept, and the four translations are identical to it.
- Then one program more moves each night. The files stay those of a night in COBOL alone.
- All 16 mixtures of COBOL and Python give the same files.
- The statement program is also [cut in two](../../docs/migration.md#when-a-part-of-a-program-stays-in-cobol): `CBSTM03A` in Python calls `CBSTM03B` in COBOL, then the opposite. Same files.

It also makes faults on purpose:

| Fault | What stops it | Harm done |
|---|---|---|
| A translation changed after its proof | its fingerprint: it is not run | none |
| A quotient rounded instead of cut, in the library, which Lean does not read | the first night with both: 28 accounts of 50 differ | none, the COBOL is kept |
| An argument damaged between the two parts of a program | the first night with both | none, the COBOL is kept |
| Letters in an amount, after the move | the translation stops, the COBOL does the night again on the same files | none |
| The same rounding, but only for large amounts | **nothing on the night itself**: three identical nights had not shown it. The check of the next morning finds it | one wrong interest was written |

The last line is there on purpose: this way of working lowers the risk, it does not remove it.

On 5,000 accounts and 30,000 transactions, the three programs of the speed table above were also run with both, in Python, Java and Rust: identical.

## Two findings to check for yourself

A faithful translation keeps what the original does, so all three languages do this too. Line numbers are those of `carddemo/cbl/`, at the commit in `carddemo/COMMIT`.

| | `CBACT04C.cbl` | `CBTRN03C.cbl` |
|---|---|---|
| Observed | The interest of the last account is written as a transaction, but not added to its balance | The last transaction is counted twice in the totals |
| Where | The loop of line 188 ends as soon as the file does, so the update of line 220 is never reached | Lines 200 and 201 add the amount again at the end of the file, after line 287 did |
| Example | Account 50: interest 18.77, balance 1,945.87 before and after | Grand total 79,254.29, for transactions worth 79,233.86. The last one is 20.43 |
| Check | With `PERFORM 1050-UPDATE-ACCOUNT` added after the loop, account 50 gets 1,964.64 and no other balance changes | Without these two lines, the grand total is 79,233.86 |

Both checks were made with GnuCOBOL alone, without Cobolean. We do not know whether this behaviour is intended.

## What was done by hand

- **The statement program.** Cobolean refuses `CBSTM03A` as published, and it still counts as refused above. `repaired/` holds a version without the control blocks (they only displayed the job name and its files) and without `ALTER`. The comparison is between this repaired COBOL and its translations. `CHANGES.diff` shows every change, and nothing proves the repair itself.
- **An assembler routine.** `CBACT01C` calls `COBDATFT`, written in IBM assembler. `glue/COBDATFT.cbl` replaces it, for COBOL and translations alike.
- **JCL.** `glue/INTDRV.cbl` passes the date that JCL gives to `CBACT04C`. The sort and copy steps are done by `nightly.py`. `run_jcl.py` does without both: it runs AWS's own JCL, unchanged, and gets the same files. See [Run a job from its JCL](../../docs/jcl.md).
- **Db2 declarations.** The `.dcl` files are copied with the extension `.cpy`. This is no longer necessary: Cobolean also finds a copybook that ends in `.dcl`.

## What this does not show

- **The proof is about our model of COBOL**, not about a mainframe. The COBOL reader, the models and the runtime libraries are trusted: tested, not proved. See [What is proved, and what is not](../../docs/what-is-proved.md).
- **No IBM compiler was used.** The four main jobs also run in IBM mode on the EBCDIC files as shipped. Their files match GnuCOBOL's after conversion to ASCII, with GnuCOBOL set to fill storage without a `VALUE` with zeros, as our IBM model assumes. Two readings of COBOL agree; that is not a run on z/OS.
- **The online programs are translated and proved, not run.** CICS and SQL support is experimental. For CICS and Db2, the proof covers the commands sent and what is done with the answers, not the answers.
- **`CSUTLDTC` is not run either**: it only calls a date service of z/OS.
- **The data is small and invented by AWS.** Its people, cards and accounts are not real.

## Files

| | |
|---|---|
| `carddemo/` | the COBOL programs, copybooks, batch JCL, procedures and data of CardDemo, unchanged, with its licence, notice and commit |
| `repaired/`, `glue/` | what was changed or added for this example |
| `replay.py` and the other Python files | the command above |
| `run_jcl.py`, `expected-jcl.json` | the same night from its JCL, and the fingerprints for its test |
| `migrate.py` | the move of one program at a time |
| `expected.json` | fingerprints of GnuCOBOL's results, used by `tests/integration/cobolean/test_bank_example.py` |

CardDemo is copyright Amazon.com, Inc. or its affiliates, under the [Apache License 2.0](carddemo/LICENSE). This example is not affiliated with or endorsed by AWS.
