# How the inputs of the comparisons with GnuCOBOL are made

| Script | Inputs | Use |
|---|---|---|
| `difftest.py` | 3 for each program, made with the parser of Cobolean | quick, after each change |
| `explore.py` | made from the text of the program alone, then changed to reach new branches | slower, to look for errors |
| `explore_java.py` | those that `explore.py` kept | the same search of errors, for the Java translation |

Both compare the screen, the return code and the files with those of GnuCOBOL 3.1.2, on the same clock. Both read the indexed files record by record, with the order of equal alternate keys (`indexed_files.py`).

A program is `ok` only if no run differs, stops outside the model or fails to end. If some runs agree and others do not end or stop with exit code 77, it is `partly ok`.

## How `explore.py` looks for branches

1. `source_text.py` reads the program: its input files, their keys and fields, and the constants that it compares. It uses nothing of Cobolean, so that a mistake of our parser does not shape the inputs meant to find it. What it does not understand gets no file.
2. `source_inputs.py` makes three inputs. Files of the same name in the repository of the program are used first. Indexed files are loaded by a small COBOL program (`indexed_loader.py`).
3. `branches.py` marks each decision of the Python translation, and notes the values that it compares.
4. An input is changed: a line typed, a field, or a value that the program compared, replaced by the value that it was compared with. If the translation takes a new branch, the input is kept, and changed again.
5. GnuCOBOL and the translation, without marks, run every input kept.

## What it does not do

- **The branches are those of the translation.** If the parser dropped a statement, its branches are not counted. The comparison with GnuCOBOL can still see it.
- Many branches cannot be reached this way: what follows a missing module, a screen, a file in an absolute folder, or the failure messages of a program that tests itself.
- `RELATIVE` files are not prepared.
- A program that shows its process number differs at each run. It is counted as a difference: read the detail before looking for a mistake.
- When a run differs, GnuCOBOL runs again with `-fassign-clause=ibm`. If the difference is gone, it came from the defect of GnuCOBOL 3.1.2 on `ASSIGN TO WORD`, and the run is counted as `reference crash`.

## What it finds

Measured on 25 December 2026 with bugs planted by `mutants.py` in 298 translated programs. Lean refused them all.

| Inputs | Detected |
|---|---|
| `difftest.py` | 134 |
| `explore.py` | 139 |
| one or the other | 155 |

Run both: each finds bugs that the other misses. Of the 48 programs where `explore.py` took nine branches in ten, it found 37 bugs. Most of the others are missed because the inputs do not reach them.
