# Leave COBOL one program at a time

> **Experimental.** Tried on the jobs of [CardDemo](../examples/bank/README.md#one-program-at-a-time) with GnuCOBOL, never on z/OS. It lowers the risk of a migration. It does not remove it: see [What can still go wrong](#what-can-still-go-wrong).

`cobolean-migrate` runs a [JCL job](jcl.md) whose programs are partly in COBOL and partly translated. Each program is in one of three states:

| State | What runs | Whose results are kept |
|---|---|---|
| `cobol`, at the start | the original | COBOL |
| `both` | both, on copies of the same files, at the same time of day | **COBOL, always**. Any difference is reported |
| `translated` | the translation, on copies | the translation, if it ended with a return code. Otherwise the COBOL runs on the files as they were, its results are kept, and the program goes back to `cobol` |

So a translation that was not compared never writes a file of the job, and going back is one command that is never refused.

## Commands

<!-- not run: forms, not commands -->
```sh
cobolean-migrate create MIGRATION --runs 3 --cycles month-end      # the rule, written before any result
cobolean-migrate add MIGRATION NIGHT.jcl --programs COBOL --prove  # translate, prove, compile the original
python3 MIGRATION/jobs/NIGHT/job.py --data DATA --sysout REPORTS   # run the job, as before

cobolean-migrate both MIGRATION PAYROLL --by "Ada" --because "first nights"
cobolean-migrate status MIGRATION                                  # what is still missing
cobolean-migrate move MIGRATION PAYROLL --by "Ada" --because "3 identical nights, month end included"
cobolean-migrate check MIGRATION                                   # next morning: the COBOL again, on the same data
cobolean-migrate back MIGRATION PAYROLL --by "Ada" --because "a doubt"

cobolean-migrate explain MIGRATION RUN --cause cobol|translation|environment --by "Ada" --because "..."
cobolean-migrate replay MIGRATION PAYROLL                          # a new version, on the data of all the past runs
cobolean-migrate extract MIGRATION RUN -o FOLDER                   # the files of a run: received, by COBOL, by the translation
cobolean-migrate report MIGRATION -o report.md                     # for an auditor
```

To run the original here, you need Linux and GnuCOBOL 3. To give both programs the same time, install `faketime`; without it, a program that writes the time differs each time.

Set `COBOLEAN_CYCLE=month-end` when you run the job of a special night: the run then counts for that name of `--cycles`.

Exit codes: 0 done, 1 a difference was found, 2 refused. The script of the job stops with 77 if a step cannot be done safely; it writes nothing for that step.

## When a program may move

`move` is refused, with the reasons, until all of this is true. There is no option to skip it.

- Lean has accepted the translation.
- The last runs in `both` were identical, on as many different sets of data as `--runs` says. The same night twice counts once, and a difference starts the count again.
- These runs include each name of `--cycles`.
- Somebody has explained each difference. If the translation was the cause, another one is registered.
- The data that once gave a difference were tried again with the present translation.
- The COBOL source and its copybooks are still those that were translated.

A new version of a program goes back to `cobol`: what was decided for one translation says nothing of another. The same happens if a file of the translation changes by one byte.

## What is compared

The whole return code or the abend, the screen, and every byte of every file, those that the program only reads included. A file that no DD statement names is a difference. The report gives the record, the column and the field.

## When the COBOL stays on the mainframe

Register the job with `--ibm`. The COBOL is not run here: give the files that the step read and wrote on z/OS, transferred **in binary**, each with the name of its DD.

<!-- not run: forms, not commands -->
```sh
cobolean-migrate record MIGRATION PAYROLL --before READ --after WRITTEN --code 0 \
    --source "z/OS 3.1, Enterprise COBOL 6.4, night of 31 January" --ignore TRANFILE:305,26
```

`--ignore` leaves out columns that cannot be equal, such as the time when each record was written. The report shows them as not compared. This way of working was tested with files made by hand, **never with files of a real mainframe**.

If the translation gives no answer once it has moved, its job stops and its files stay as they were: you run the COBOL yourself.

## Choices

- **The unit is the program that a step runs, with all those that it calls.** COBOL does not call a translation inside one run, nor the other way round: they would have to share open files and storage. A subprogram used by ten programs exists on both sides until the last one has moved. Any change to it sends the programs that use it back to `cobol`.
- **Files are the border.** Between two steps they are in one format, the one described in [Data files](command-reference.md#data-files). An indexed file is converted for GnuCOBOL and back. Refused: relative files, and a program that changes an indexed file whose alternate keys can be equal.
- **Time stands still during a run** in `both` and `translated`, so that a run can be done again. A program that waits for the clock to advance would not end.
- **SQL and CICS are not covered**: running both would do the work twice.
- **A translation that takes too long is stopped** after 50 times the time of the COBOL, and never before 5 minutes.
- **Two runs that use the same file** at the same time: the second one stops. This only sees the COBOL steps of the same migration, not its sorts and copies, nor other tools. A file that changed during the run is noticed, and nothing is written over it.

## Your data

The folder of the migration holds a copy of **every file of every compared run**, so that any of them can be done again. It is made readable by its owner only, and nothing is sent anywhere. Treat it as production data, and plan its size: identical files are kept once, and nothing is deleted. The report leaves out the values that differ, unless you add `--values`. The journal and the messages of the job do hold them.

## What can still go wrong

- **A mistake that the proof does not cover and that no compared night showed.** `check` finds it the next morning, when the results may already have been used. It lists the runs done since; what was printed or sent is for you to find.
- **GnuCOBOL and IBM differ.** Identical to GnuCOBOL does not mean identical to z/OS.
- **A step cut in the middle of its last writes**, by a power failure for example. Each file is replaced at once, but not all of them together. `extract` gives the files that the run received.
- **The journal** shows a line changed afterwards. It does not show a journal cut at its end or written again as a whole: keep the last fingerprint of each report somewhere else.
- **Names are not checked.** `--by` holds what was typed.
