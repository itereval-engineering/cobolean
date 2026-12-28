# SQL and CICS

> **Experimental.** Nothing here has been compared with a real Db2 or a real CICS. The simulator is for tests and demonstrations, not for production.

`EXEC CICS` needs [IBM mode](ibm-mode.md) (`--ibm COMPAT` or `--ibm EXTEND`). `EXEC SQL` works in both modes.

Without IBM mode, a program with `EXEC SQL` is read as one for GnuCOBOL and a precompiler such as GixSQL or Open-COBOL-ESQL:

- its `SQLCA` is the copybook of your folders, or the one of Db2 if there is none;
- the precompiler puts a `CALL` in place of each statement, and GnuCOBOL sets `RETURN-CODE` after a `CALL`, so each statement may change `RETURN-CODE`;
- the names that a precompiler adds to the program (`GIXSQL-...`) are not known, and a program that uses them is refused;
- nothing here has been compared with a precompiler.

## What is proved, and what is not

Each command becomes a call that sends the command and its values, then stores the answer in the fields of the program.

- **Proved:** the COBOL model and the translated program send the same commands with the same values, and do the same thing with the answer, whatever the answer is.
- **Not modelled:** what Db2 or CICS answers.

- **Trusted:** the table that says which options of a CICS command are sent, and which ones the answer fills (`cobolean/cics_options.py`). It follows the IBM documentation, but it was not compared with a CICS translator. Every option that names a field is listed as sent, filled, or both (`cobolean/cics_documented.py`, with the pages of IBM). *Both* is for the fields that IBM reads and writes, and for the few whose description leaves a doubt: no answer is lost then. A program that uses an option outside the list is refused. The same holds for SQL: a host variable is sent, filled or both according to the statement (`cobolean/host_variables.py`), and a statement that is not known to do either is refused.
- **Trusted:** which host variables an SQL statement reads, and which it writes (`cobolean/host_variables.py`). A statement whose variables we cannot sort is refused.

To run a program with `EXEC SQL` beside its original COBOL on the same database, see [Leave COBOL one program at a time](migration.md#when-a-program-uses-a-database).

## CICS programs that reach each other by CALL

CICS adds `DFHEIBLK` and `DFHCOMMAREA` before the arguments of any program that has `EXEC CICS`. So the `CALL` must give them:

```cobol
CALL "SUBP" USING DFHEIBLK DFHCOMMAREA WS-AMOUNT
```

`SUBP` then works on the areas of its caller, and `EXEC CICS RETURN` in `SUBP` ends the task. These are refused:

- a `CALL` that does not give both areas to a program with `EXEC CICS`;
- a `CALL` that gives `DFHEIBLK` to a program without `EXEC CICS`, unless it names `DFHEIBLK` first after `USING`;
- `HANDLE` in any of the programs, when more than one has `EXEC CICS`.

## Random numbers

IBM does not say how `FUNCTION RANDOM` draws its numbers, so no translation can draw the same ones. In IBM mode, `COMPUTE X = ((999 - 1) * FUNCTION RANDOM(SEED)) + 1` is sent to the outside, as a command with the formula and the values of its fields, and the answer fills `X`.

- **Proved:** both programs send the same formula with the same values, and do the same thing with the answer.
- **Not proved:** that the answer is the result of the formula. `region.py` computes it with the random numbers of Python.

The `COMPUTE` must have one field to fill, without `ROUNDED` and without `ON SIZE ERROR`, and only numbers, fields, `+ - * /`, `FUNCTION INTEGER` and `FUNCTION INTEGER-PART`. Other forms are refused.

## Addresses

A program may keep the address of one of its fields (`SET P TO ADDRESS OF X`, `EXEC CICS ... SET(P)`), compare it, and copy it into another pointer. The value is asked of the outside with the command `ADDRESS OF name=>0`, and the proof holds whatever it is. What an address points to is not modelled, so these are refused:

- `SET ADDRESS OF X TO P`;
- `EXEC CICS ... SET(ADDRESS OF X)`, apart from the case below;
- a program that takes an address and could then show it, send it or share it.

`GETMAIN`, `READ`, `READNEXT`, `READPREV`, `READQ`, `RECEIVE` and `RETRIEVE` give storage that no other program sees. Their `SET(ADDRESS OF X)` is accepted when `X` is a level 01 of the `LINKAGE SECTION` that is not a parameter, or `DFHCOMMAREA`. The command is sent with `AREA=>k`: the answer fills this storage. It also fills the number `GIVEN=>k` with 1 when the command succeeds; otherwise `X` keeps the address that it had. A program that uses `X` before it has an address stops. `region.py` fills the storage of a `GETMAIN` without `INITIMG` with binary zeros, where CICS leaves anything.

## Try the example

`examples/branch` holds an online program (`BRANCH01`), a screen, and a batch program that reads a table (`LISTING`).

```sh
rm -rf out/branch && mkdir -p out && cp -r examples/branch out/branch
cd out/branch
cobolean BRANCH01.cbl --ibm COMPAT -o py > /dev/null
cobolean LISTING.cbl --ibm COMPAT -o py > /dev/null
python3 -c "import sqlite3; sqlite3.connect('branch.db').executescript(open('accounts.sql').read())"
```

`region.py` and `answers.py` are copied next to the translation. They answer SQL from a SQLite database and play a small CICS: one terminal, keyed files, queues, screens, `LINK`, `XCTL` and `RETURN`. This command runs a screen session, with the keys listed in `keys.json`:

```sh
python3 py/region.py region.json keys.json
```
```text
{"send map": "BRMAP1", "program": "BRANCH01", "fields": {"MESS": "ACCOUNT NUMBER ?"}}
{"send map": "BRMAP1", "program": "BRANCH01", "fields": {"NUM": "999999", "MESS": "UNKNOWN ACCOUNT"}}
{"send map": "BRMAP1", "program": "BRANCH01", "fields": {"NUM": "100200", "NAME": "DURAND", "BAL": "      1520.35"}}
{"send map": "BRMAP1", "program": "BRANCH01", "fields": {"NUM": "100200", "NAME": "DURAND", "BAL": "      1620.85", "MESS": "ACCOUNT CREDITED"}}
{"send map": "BRMAP1", "program": "BRANCH01", "fields": {"MESS": "INVALID AMOUNT"}}
{"send map": "BRMAP1", "program": "BRANCH01", "fields": {"MESS": "UNKNOWN KEY"}}
{"send text": "GOODBYE", "program": "BRANCH01"}
```

The session asks for an unknown account, then for account 100200, credits it with 100.50, tries an invalid amount and an unknown key, and leaves. The batch program then sees the new balance:

```sh
COBOLEAN_OUTSIDE=region:from_file COBOLEAN_REGION=region.json python3 py/listing.py
```
```text
100200 DURAND              LYON              1620.85
100201 MARTIN              (UNKNOWN)           80.00
TOTAL       1700.85
```

## Connect your own system

Set `COBOLEAN_OUTSIDE=module:function`. The function takes no argument and returns an object with one method:

```python
def ask(self, command, values, areas):
    ...
    return ends, answers
```

- `command` is the text of the command: it starts with `SQL`, `CICS` or `ADDRESS OF`. `<1` stands for the first value sent and `>1` for the first field that the answer fills.
- `values` are the values sent, as bytes with their field description.
- `areas` describe the fields to fill.
- `ends` is true if the task ends there.
- `answers` gives the bytes of each field, or `None` to leave it unchanged.

`runtimes/python/region.py` is a complete example. Its `Sql` class works with a Python database connection that uses `?` parameters. It also expects error messages that look like those of SQLite, so you will have to adapt it to your driver.

## Screens and supplied copybooks

A copybook is looked for under its name alone, then with `.cpy`, `.copy`, `.cbl`, `.cob`, `.dcl`, `.inc` or `.txt`, in upper or lower case. If the assembled map is missing, screens are read from their BMS source, whatever the extension of its file. `EXEC SQL INCLUDE SQLCA` always takes the supplied one, as the Db2 precompiler does. `SQLCA`, `DFHEIBLK`, `DFHAID` and `DFHBMSCA` are supplied. Any other missing copybook is refused by its name, with the product that delivers it when we know it: none is invented. A CICS program that uses `QUOTE` also needs the option `--quote`: see the [command reference](command-reference.md).

## Refused

Dynamic SQL with descriptors, rowsets, tables used as host variables, `SET (:A, :B) = ...`, host structures whose indicator table has another number of elements, the commands `EXEC CICS DOCUMENT`, IMS (`EXEC DLI`), and `DFHVALUE` outside a CICS command unless it is moved to, or compared with, a field `PIC S9(8) COMP`. `EXEC SQL` without an `SQLCA` is refused, as by Db2.
