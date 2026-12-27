# Command reference

> A successful translation is not a proof: only `--prove` runs the proof. For its limits, see [What is proved](what-is-proved.md).

## Commands

<!-- not run: forms, not commands -->
```sh
cobolean PROGRAM.cbl [-o FOLDER] [options]      # translate one program
cobolean FOLDER --survey survey.csv [options]    # say which programs can be translated
```

For a JCL job, `cobolean-job` has [its own page](jcl.md). `cobolean-migrate`, which moves its programs one at a time, [too](migration.md).

| Option | Meaning |
|---|---|
| `-o`, `--output FOLDER` | where to write the result (default: the current folder). Use one folder for each language: a proof already written for another one stops the command |
| `--target python`, `--target java`, `--target rust` | the language to write (default: Python). Rust is experimental. See [Java and Rust](java-and-rust.md) |
| `-I`, `--copybooks FOLDER` | where to look for `COPY` files, DCLGEN and BMS screens; can be repeated. The folder of the source is always searched |
| `--prove` | check the equivalence with Lean |
| `--survey FILE.csv` | survey a folder and its subfolders, without translating. Only files ending in `.cbl`, `.cob` or `.cobol` are read |
| `--ibm COMPAT`, `--ibm EXTEND` | [IBM mode](ibm-mode.md), with the value of the `ARITH` option. Without it, the dialect is GnuCOBOL |
| `--quote double`, `--quote single` | what `QUOTE` means: `"` or `'`. Only asked for if a CICS program uses it |
| `--profile report.json` | refuse what your compiler did not confirm: see [IBM mode](ibm-mode.md) |
| `--version` | print the version, to quote in a bug report |
| `--free`, `--fixed` | free or fixed source format. Without either, the format is recognised |

A program reached by `CALL` is looked for in the folder of the source, by its `PROGRAM-ID`, and translated into the same file. If it is not found, the call behaves as in GnuCOBOL when a module is missing.

## Exit codes of the translator

| Code | Meaning |
|---|---|
| 0 | translated, and proved if you asked for it |
| 1 | the proof was rejected: do not use the translation |
| 2 | program refused, wrong options, or a file in the way that Cobolean did not write. Also when a tool is missing, or when `javac` or `rustc` rejects the program: do not use what was written |
| 3 | translated, but the proof could not run, for example because Lean was not downloaded: not proved |

When a program uses `EXEC SQL`, `EXEC CICS`, full screens or the Rust target, a line on standard error says that this support is experimental. It does not change the exit code.

## Exit codes of a translated program

| Code | Meaning |
|---|---|
| the program's own | normal end: 0, or `RETURN-CODE` modulo 256 |
| 1, with `runtime error` | an error that also stops the COBOL program, such as a missing file without `FILE STATUS` |
| 77, with `OUT OF MODEL` | a case that the model does not cover: the program stops instead of guessing |

A COBOL program can also set these values in `RETURN-CODE`, so check the message on standard error too.

## Data files

- The name in `ASSIGN` is the name of the file, looked for from the current folder.
- By default, files follow GnuCOBOL's formats for sequential and line sequential files.
- In IBM mode, sequential and indexed files are in EBCDIC with mainframe number formats. A file transferred **in binary** can be read as it is.
- In IBM mode, an indexed file is a series of fixed-length records sorted by key, which is what `REPRO` gives for a KSDS. If it has alternate keys, the order of duplicates is kept at the end of the file, in a format of our own. A program that does not declare these keys can read the file, but not change it.
- A relative file is kept in a format of our own: the number of each record on 10 digits, then the record. A file made by GnuCOBOL is not read: the program stops with exit code 77. By default, the program also stops where GnuCOBOL's own answer depends on the holes of its file: `REWRITE` or `DELETE` of a record that does not exist, and `READ NEXT` after a random access to another record.

## Environment variables

| Variable | Meaning |
|---|---|
| `COBOLEAN_OUTSIDE` | what answers `EXEC SQL` and `EXEC CICS` (experimental): see [SQL and CICS](sql-and-cics.md) |
| `COBOLEAN_DATABASE` | the database of the programs that [leave COBOL one at a time](migration.md#when-a-program-uses-a-database): `sqlite:/FOLDER/FILE.db`, or `/FOLDER/FILE.py:FUNCTION` |
| `COBOLEAN_ENDING` | a file that receives the whole `RETURN-CODE`, or `abend`: used by the script of a [job](jcl.md) |
| `COBOLEAN_REGION` | the configuration file of the simulator `region.py` |
| `COBOLEAN_RUST_RUNTIME` | another place to copy the Rust library from |
| `XDG_CACHE_HOME` | where the compiled Lean model is kept (default: `~/.cache`) |

**The variables of GnuCOBOL are not followed.** GnuCOBOL can take the place of a file from `DD_CLIENT`, `dd_CLIENT`, `CLIENT` or `COB_FILE_PATH`. If one of them is set and would change the name of a file, the translation stops with exit code 77 and names the variable: put the file under the name that the program gives, and unset the variable. The other variables, such as `COB_CURRENT_DATE` or `COB_LS_FIXED`, have no effect and give no warning.

**If the program is killed** (`kill -9`, a power cut), the last records that it wrote may be missing from the files. GnuCOBOL writes each record of a sequential file at once. Start again from the input files.

**An empty indexed file** opened with `OPEN INPUT` gives file status 00. GnuCOBOL gives 30 if it did not create the file itself.

**A file name longer than 255 bytes** gives file status 35 when the file is opened for reading. GnuCOBOL gives 30.
