# Checks of the files and of SORT in Java

Lean does not prove `CobolFile`, `IndexedFile`, `DiskFile`, `SortFile`, `Files` and `Sorts`: these checks are their only guarantee.
They need Java 21, `lake` and, for `gnu` and `position`, GnuCOBOL 3.1.2.

```sh
bash checks/files/run.sh WORK build                   # compiles the Java library and the Lean model
bash checks/files/run.sh WORK model SEED CASES IBM    # Python against Java, then Lean against Java (IBM: 0 or 1)
bash checks/files/run.sh WORK gnu SEED CASES          # GnuCOBOL against Java
bash checks/files/run.sh WORK position SEED CASES     # the same, on the position of READ NEXT and PREVIOUS in an indexed file
```

A case is a random sequence of operations. After each one, the result, the FILE STATUS codes and the whole memory are compared; at the end,
the bytes of the files on disk and the standard output. `gnu` writes each case as a COBOL program.

## Agreement with Python and the Lean model

Python, Lean and Java give the same results and stop at the same places, except that:

- Java stops (code 77) on a file name that is not ASCII, and on a `RELATIVE` file, which the model does not have.
- Java sees that two open files share the same data even under two names (links); Python and Lean compare the names.
- OPEN OUTPUT of an indexed file over a file of another kind: Java and Python stop rather than destroy it, Lean empties it.
- On an invalid digit in a sort key, Java and Python always stop, Lean only if it compares that key.

Known difference from GnuCOBOL, without a stop: an indexed file opened again with other keys (GnuCOBOL gives 30, Java 00).
