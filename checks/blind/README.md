# The first measure on programs that we had never opened

This folder holds what is behind the first measure of [Results](../../README.md#on-programs-that-we-had-never-opened), on 23 December 2026 with the first version: the scripts, the list of the programs and the verdict of each one.

```sh
python3 checks/blind/summary.py    # counts the table again from programs.csv
```

## How a program is judged

1. The compiled COBOL program (GnuCOBOL 3.1.2) runs **4 times, with 4 different inputs**, and each time twice. Run 0 has a fixed keyboard input and no input file. The others have random keyboard lines and files.
2. A run is **comparable** if GnuCOBOL ends normally and gives the same result twice. A program is comparable if at least one of its 4 runs is, and if it does not display its date of compilation.
3. The translation gets the same inputs, the same frozen clock and 20 seconds. The screen, the return code and the files must be identical, byte for byte.
4. A program counts as **the same only if all its comparable runs are identical**. One run that differs, stops with exit code 77 or is too slow is enough to lose it.

| Python | Random lines | Lines that follow the `PICTURE` |
|---|---|---|
| Published rule: all the comparable runs are identical | 570 of 816 (70%) | 629 of 852 (74%) |
| Only the programs whose 4 runs are comparable | 483 of 647 (75%) | 480 of 640 (75%) |
| Of the 1,400 programs, comparable or not | 570 (41%) | 629 (45%) |
| Published rule, programs of 100 lines or more | 225 of 410 (55%) | 276 of 446 (62%) |

The input files come from a file of the same name in the repository of the program or, if there is none, from a generator that uses nothing of Cobolean (`entrees.py` for the lines that follow the `PICTURE`).

## What this measure does not see

- **The content of indexed files is not compared**, because GnuCOBOL and Cobolean store them in different formats. What the program reads from them and shows is compared. About 46 of the 629 programs declare an indexed file.
- **About 168 of the 629 programs contain neither `ACCEPT` nor `SELECT`.** They probably read nothing, so their 4 runs are the same test.
- **Four inputs are few.** The share of the branches that they reach was not measured.
- The programs are public and mostly small. Several can come from the same repository, so they are not independent.

## Files

| | |
|---|---|
| `programs.csv` | one line for each program: repository, commit, path, lines of code, number of comparable runs, and the verdict in each language for both kinds of input. `indexed_file` and `accept_or_select` come from a search for these words in the source |
| `summary.py` | counts `programs.csv` |
| `scripts/` | the scripts of the measure, with their comments in French. After the measure, we removed from `banc.py` and `bilan.py` the parts that ran other translators, and their names. Nothing else was changed. `.txt` is added to their names because they are a record: they need folders that are not here |

`banc.py` runs the programs, `entrees.py` makes the input files, `bilan.py` counts, `preuve.py` runs the proofs.

The sources are not included, because they belong to their authors and most of the repositories have no licence. The repository, the commit and the path are enough to find them, as long as their authors keep them online.

The SHA-256 of `entrees.py` and `preuve.py` were written down before the measure, and these two files are unchanged:

```text
154c1bccd44c2535ef97041fe056096c685b48505758cec2187f7d06a717d11b  entrees.py
7a1ff39099e031ef06143119cf6b4d7bad75bc44422693485b8bc57e80dd7b1b  preuve.py
```

`checks/difftest.py` is another script, used during development. It tries 3 inputs, makes them with the parser of Cobolean, and accepts a program as soon as one run agrees and none differs. The table above does not come from it.
