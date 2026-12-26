# Run a job from its JCL

> **Experimental, and never compared with a mainframe.** The order of the steps and their conditions are proved, as modelled in Lean. The JCL reader, `SORT`, `IDCAMS` and the handling of data sets are tested, not proved.

`cobolean-job` reads a JCL job, translates the COBOL programs that it runs, and writes a Python script that runs the steps in order, with the right files and the right stop conditions. If one statement is not supported, the whole job is refused with its line, and nothing is written. A file that holds several jobs gives one folder for each.

## An example

[`PAYDAY.jcl`](examples/job/PAYDAY.jcl) sorts the hours of the week, adds them up with the COBOL program [`TOTALS`](examples/job/TOTALS.cbl), and prints a warning if nobody worked.

```sh
cobolean-job docs/examples/job/PAYDAY.jcl -o out/payday --prove
python3 out/payday/job.py --data out/data --sysout out/sysout
cat out/sysout/COUNT.SYSOUT
```
```text
Written: out/payday/programs/totals
Written: out/payday/job.py
Note: step SORTED: records with the same key keep their order. On z/OS, this depends on the option EQUALS
Proved by Lean: the steps of the job
Proved by Lean: TOTALS
CLEAN              code 0
SORTED             code 0
COUNT              code 0
PAYDAY: ended, highest code 0
EMPLOYEES: 002
```

In the script, each step keeps its line of JCL as a comment. `COND` reads backwards in JCL (the test says when *not* to run); here it is written the right way round:

<!-- not run: a part of the script -->
```text
    # 17: //COUNT EXEC PGM=TOTALS,COND=(0,NE)
    if not job.abended() and all(rc == 0 for rc in job.codes()):
        job.step("COUNT", cobol("TOTALS"), {
            "HOURS": old("&&HOURS", "delete"),
            "TOTALS": new("PAY.TOTALS", "catalog", "delete"),
            "SYSOUT": sysout(),
        })
```

## Commands

<!-- not run: forms, not commands -->
```sh
cobolean-job JOB.jcl -o FOLDER --programs COBOL [--procs PROCLIB] [options]
cobolean-job FOLDER --survey survey.csv [--procs PROCLIB]      # which jobs can be read, and what blocks the others
python3 FOLDER/job.py --data DATA --sysout REPORTS
```

| Option | Meaning |
|---|---|
| `--programs FOLDER` | where the COBOL programs are; can be repeated |
| `--procs FOLDER` | where the procedures, `INCLUDE` members and control statements are; can be repeated |
| `--symbol NAME=VALUE` | a symbol that the system gives, such as `SYSUID` |
| `--assume-done NAME` | do not run this program, step or procedure: its steps count as done, with return code 0. The script says it each time |
| `--target`, `-I`, `--ibm`, `--quote`, `--prove` | as for [`cobolean`](command-reference.md) |

A data set is a file of the folder `--data` that has its name, such as `PAY.MASTER` or `PAY.DAILY.G0001V00`. What a file does not say (length of the records, key) is kept beside them in `.catalog.json`. For a file that comes from a mainframe, say it the first time: `--describe PAY.MASTER=FB,80`.

The script ends with the highest return code (63 if it is larger than 62), 64 after an abend, 65 after a JCL error, and 77 when it meets a case that is not modelled.

## What is supported

| | |
|---|---|
| Statements | `JOB`, `EXEC`, `DD`, `PROC`, `PEND`, `SET`, `INCLUDE`, `JCLLIB`, `IF`/`ELSE`/`ENDIF`, procedures of the job or of a folder, with their symbols and overrides; `EXPORT SYMLIST` and `SYMBOLS=` in the data |
| Conditions | `COND` of the job and of the steps, `EVEN`, `ONLY`, and `IF` on `RC`, `ABEND` and `RUN` |
| Data sets | `DISP` with its defaults, temporary and passed data sets, generations, libraries and their members, concatenation, `DUMMY`, data in the job, references to an earlier DD |
| COBOL | `PARM`, files, `SYSIN` read by `ACCEPT`, `SYSOUT` written by `DISPLAY`; also under `IKJEFT01` and `IKJEFT1B` with `RUN PROGRAM`. The source can be in the job, for the usual compile procedures (`IGYWCL`, `IGYWCLG`...) |
| `SORT` and its other names | `SORT`, `MERGE`, `COPY`, `INCLUDE`, `OMIT`, `INREC`, `OUTREC` (`FIELDS`, `BUILD`, `OVERLAY`, `IFTHEN` with `INIT`, a condition or `NONE`), `TO=`, `EDIT=` without a sign, `SEQNUM`, `SUM`, `SKIPREC`, `STOPAFT`, `OUTFIL` with `FNAMES`, `SYMNAMES`; formats `CH`, `ZD`, `PD`, `BI`, `FI` |
| `IDCAMS` | `DELETE` and `LISTCAT` with lists and generic names, `ALTER` (`NEWNAME`, `LIMIT`), `DEFINE` of clusters, generation groups, alternate indexes and paths, `REPRO`, `VERIFY`, `BLDINDEX`, `SET`, `IF`; `PRINT` and `LISTCAT` without their report |
| Libraries | `IEBCOPY` (`COPY`, `SELECT`, `EXCLUDE`, new names, `R`), `IEBUPDTE` with `ADD`, `REPL` and `NUMBER` |
| Others | `IEFBR14`, `IEBGENER`, also with `RECORD FIELD=` and `MEMBER` without conversion; steps that compile or link a program are replaced by the translation |

**Refused:** `ICETOOL`, `JOINKEYS`, FTP, SDSF, IMS, other TSO commands, `RESTART` at another step than the first, `DISP=(NEW,KEEP)` on a volume, numbered VSAM files, the reports of `OUTFIL`. **Stopped with code 77 when it happens:** a record shorter than the others in a VSAM file, a data set with `RECFM=U`, `IEBCOPY` of a member that is already there without `R`.

## How much real JCL this covers

Measured on 23 December 2026 on public GitHub repositories. A third of them was set aside: nobody looked at them, and they were only counted, first for the version before this one, then for this one:

| | Repositories set aside | The others |
|---|---|---|
| Jobs that can be read | 962 of 2,018 (48%); before: 822 (41%) | 1,460 of 2,479 (59%); before: 1,153 (47%) |
| Average for each repository | 52%; before: 44% | 56%; before: 48% |
| Jobs whose COBOL is in other files of the repository: read, and all their programs accepted | 51 of 218 (23%); before: 47 (22%) | 176 of 421 (42%); before: 144 (34%) |
| The same, with the jobs that hold their COBOL | 59 of 271 (22%) | 190 of 449 (42%) |

"Read" does not mean that the job was run: its data is almost never published. Many of these repositories are courses. Of the 1,019 jobs still refused in the others, about a quarter are not valid JCL (a name of more than 8 characters between two periods, a statement cut in two, a template that nobody filled in), and another quarter lack a procedure, a program, a symbol or control statements.

**CardDemo's own JCL.** `python3 examples/bank/run_jcl.py` runs 19 jobs of the bank as AWS publishes them, from the loading of the files to the statements. The 18 different jobs and their COBOL programs are proved, and the return codes and the 9 files compared are identical to GnuCOBOL's, in Python, Java and Rust. The steps that ask SDSF to close and open files for the online programs are taken as done.

## What is proved

For the job, Lean checks a general theorem and one equality:

> for any behaviour of the programs, of the data sets and of the utilities, the script runs the same steps as the job, in the same order, on the same data sets with the same dispositions, or stops for the same reason.

Each COBOL program has its own proof as well, with the way it receives `PARM`. The rest is trusted: `cobolean/jcl/` except `script_writer.py`, the models in `lean/Jcl/` and `lean/JobScript/`, and `runtimes/python/jobrt/`. In particular, nothing is proved about what `SORT` and `IDCAMS` do.

## Choices to check on your system

- **Without `--ibm`**, texts are in ASCII: `SORT` puts the digits before the letters, and z/OS puts them after.
- **A total of `SUM` in `ZD`** has a printable last digit, as with the option `ZDPRINT`.
- **`DISP=(NEW,KEEP)` without a volume** catalogs the data set, as SMS does. There is one catalog: `CATALOG(...)` in `IDCAMS` is not looked at.
- **`DELETE` of a generic name** that nothing matches ends with code 8, as for a name that is not there.
- **Equal keys in `SORT`** keep their order. On z/OS, this depends on the option `EQUALS`.
- **Records shorter than the LRECL of `SORTOUT`** are filled with binary zeros, and longer ones are cut, as with the options `PAD=RC0` and `TRUNC=RC0`.
- **A new data set that exists already** stops the job as a JCL error.
- **A program that abends under `IKJEFT01`** stops the script with code 77: TSO turns the abend into a return code.
- **Compile and link steps** end with return code 0.
- **`OPEN OUTPUT` on an indexed file that holds records** stops the script, unless the cluster has `REUSE`.
