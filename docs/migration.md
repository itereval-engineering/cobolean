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

## When a part of a program stays in COBOL

A step often runs a main program and those that it calls. `--in-cobol` names the ones that stay in COBOL; the others are translated, and **each part calls the other**, whichever holds the main program.

<!-- not run: forms, not commands -->
```sh
cobolean-migrate add MIGRATION NIGHT.jcl --programs COBOL --prove --in-cobol RATES --in-cobol ROUNDS
```

Use it for a program with something that Cobolean refuses, or to move a large one in several times. Everything above still applies: in `both`, the two parts together are compared with the original, all in COBOL. When you translate one more program, `add` the job again with a shorter list, and the count of nights starts again.

- **Proved:** the translated part does what its COBOL does, whatever the other part answers.
- **Compared, not proved:** what passes between the two, which are the arguments, `RETURN-CODE`, `STOP RUN` and the order of the lines of `DISPLAY`. The report says so, and names what stays in COBOL.
- **Not read:** the statements of the part in COBOL, except those that say how it uses its files. Its files and the arguments that it receives must be readable.

The two parts are two processes. These are refused before anything is registered:

- a file that both open, unless both only read it;
- `EXTERNAL` data, `ACCEPT` from the input or `FUNCTION RANDOM` in both parts, and `CANCEL` in any of them;
- an argument that holds an address or whose size changes, `BY VALUE` and `RETURNING` in the program that is called;
- a COBOL program, called by a translated main program, that calls a translated one: give it `--in-cobol` too;
- a source that holds several programs, `--ibm`, and `--target rust`.

At run time, the translation gives no answer, so that the COBOL alone does the work, if a call has fewer arguments than the program expects, shorter ones, or ones that overlap.

A call from one part to the other took about 0.1 ms on our computer: 9,000 calls in a second, against less than 0.2 s for the COBOL alone.

## When a program uses a database

A program with `EXEC SQL` moves like the others, and **the database works once a run**, whoever runs. Say where it is, then run the job as usual:

<!-- not run: needs a migration and its database -->
```sh
export COBOLEAN_DATABASE=sqlite:/data/bank.db       # or /opt/bank/ours.py:connect
python3 MIGRATION/jobs/NIGHT/job.py --data DATA --sysout REPORTS
```

| State | Who asks the database |
|---|---|
| `cobol` | the COBOL |
| `both` | the COBOL. The translation receives the same answers, as long as it sends the same statements, with the same values, in the same order |
| `translated` | the translation. `check` gives the same answers to the COBOL the next morning, without the database |

A statement or a value that differs is a difference like any other: the report names the statement. `replay` does not need the database either. If the source has changed, the program may ask something else, so its past nights are not replayed.

**The transaction.** It ends just before the files of the step take their place: committed if the program ended with a return code, undone if it abended. In `both`, it stays open, with its locks, while the translation runs.

**If the translation fails** once it has moved, what it had not committed is undone, and the COBOL does the work. After a `COMMIT`, nothing can be undone: the COBOL first receives the answers of that night up to the last `COMMIT`, then goes on with the database, so that nothing is done twice. Two cases stop the job, and need somebody: a cursor `WITH HOLD` was open at that `COMMIT`, or the COBOL would have committed something else.

**The connection.** `/opt/bank/ours.py:connect` is a function that you write. It returns a Python database connection (DB-API) that takes `?` parameters, with autocommit off. The program receives the `SQLCODE` that the message of an error holds (`SQLCODE=-803`), or the one that Db2 gives for the attribute `sqlstate` of the error. **Any other error stops the program**: no code is made up. A `SELECT INTO` that gives several rows, `NULL` without an indicator and a number that is too large have the codes of Db2. We tried it with SQLite and with a PostgreSQL server, **never with Db2**.

- **Proved:** the translation sends the statements that the COBOL model sends, whatever the answers are.
- **Compared:** the statements and the values that the two programs really send.
- **Neither:** what a real precompiler does. GnuCOBOL has none, so ours prepares the COBOL, with the table that the translation follows too: [which fields a statement reads and fills](sql-and-cics.md#what-is-proved-and-what-is-not). A mistake in this table would be the same on both sides. `EXEC SQL` leaves `RETURN-CODE` as it was.

These are refused before anything is registered: `--ibm`, `--target rust`, `--in-cobol` for a program with SQL, `CONNECT`, `SAVEPOINT`, `CALL`, dynamic SQL, `WHERE CURRENT OF`, statements in a copybook other than declarations, and Windows. `record` does not work for these programs: files alone do not say what the database answered.

60,000 statements took about 11 s on our computer with SQLite, and 14 to 15 s in `both`.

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

- **The unit is the program that a step runs, with all those that it calls.** It moves as a whole, even when [a part of it stays in COBOL](#when-a-part-of-a-program-stays-in-cobol). A subprogram used by ten programs exists on both sides until the last one has moved. Any change to it sends the programs that use it back to `cobol`.
- **Files are the border.** Between two steps they are in one format, the one described in [Data files](command-reference.md#data-files). An indexed file is converted for GnuCOBOL and back. Refused: relative files, and a program that changes an indexed file whose alternate keys can be equal.
- **Time stands still during a run** in `both` and `translated`, so that a run can be done again. A program that waits for the clock to advance would not end.
- **CICS is not covered**: running both would do the work twice.
- **A translation that takes too long is stopped** after 50 times the time of the COBOL, and never before 5 minutes.
- **Two runs that use the same file** at the same time: the second one stops. This only sees the COBOL steps of the same migration, not its sorts and copies, nor other tools. A file that changed during the run is noticed, and nothing is written over it.

## Your data

The folder of the migration holds a copy of **every file of every compared run**, and every row that its SQL received or sent, so that any of them can be done again. It is made readable by its owner only, and nothing is sent anywhere. Treat it as production data, and plan its size: identical files are kept once, and nothing is deleted. The report leaves out the values that differ, unless you add `--values`. The journal and the messages of the job do hold them.

## What can still go wrong

- **A mistake that the proof does not cover and that no compared night showed.** `check` finds it the next morning, when the results may already have been used. It lists the runs done since; what was printed or sent is for you to find.
- **GnuCOBOL and IBM differ.** Identical to GnuCOBOL does not mean identical to z/OS.
- **A step cut in the middle of its last writes**, by a power failure for example. Each file is replaced at once, but not all of them together. `extract` gives the files that the run received.
- **A cut between the database and the files.** The database commits a moment before the files are replaced. If the files cannot be, the message says so, and the new ones are beside them under another name.
- **The journal** shows a line changed afterwards. It does not show a journal cut at its end or written again as a whole: keep the last fingerprint of each report somewhere else.
- **Names are not checked.** `--by` holds what was typed.
