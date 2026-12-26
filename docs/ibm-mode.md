# IBM mode

> **Not validated on a mainframe.** This mode follows IBM's public documentation for Enterprise COBOL. It has never been run against z/OS. Compare a few programs with your own system before any real use.

By default, Cobolean follows GnuCOBOL 3.1.2. With `--ibm`, it follows IBM Enterprise COBOL:

```sh
cobolean docs/examples/ORDER.cbl -o out/gnu
cobolean docs/examples/ORDER.cbl -o out/ibm --ibm COMPAT
python3 out/gnu/order.py
python3 out/ibm/order.py
```
```text
Written: out/gnu/order.py
Written: out/ibm/order.py
DIGITS COME FIRST
LETTERS COME FIRST
```

The same program gives two answers because letters come before digits in EBCDIC, the character code of the mainframe, and after them in ASCII. Choosing the wrong mode gives wrong results, with a valid proof.

## Which value to choose

Use the value of the `ARITH` option your programs are compiled with: `--ibm COMPAT` for `ARITH(COMPAT)`, IBM's default, or `--ibm EXTEND` for `ARITH(EXTEND)`. It sets the largest number of digits (18 or 31) and the precision of intermediate results. A program with a number of more than 18 digits is read with `ARITH(EXTEND)` even after `--ibm COMPAT`, since the compiler of IBM accepts it with this option only. A message says so.

## What changes

| Subject | In IBM mode |
|---|---|
| Characters | EBCDIC order (code page 037) in comparisons, sorts and keys |
| Files | Sequential and indexed files in EBCDIC, numbers in mainframe format; print files stay readable text |
| Arithmetic | IBM's rules for the decimals and digits of intermediate results |
| Signed `DISPLAY` numbers | EBCDIC sign: the last character is `{`, `}` or a letter |
| `COMP` | 2, 4 or 8 bytes, most significant byte first |
| Main program without `STOP RUN` or `GOBACK` | Stops abnormally, as IBM documents |
| `EXEC SQL`, `EXEC CICS` | Accepted, [experimental](sql-and-cics.md) |

## Compiler options

The model assumes IBM's defaults: `TRUNC(STD)`, `NUMPROC(NOPFD)`, `DISPSIGN(COMPAT)`, `NUMCLS(PRIM)`, `INVDATA(NO)`.

`CBL` and `PROCESS` lines at the top of a source are read. `ARITH` there takes precedence over `--ibm`. An option that changes results in a way that is not modelled, such as `TRUNC(BIN)` or `NUMPROC(PFD)`, makes the program refused. **Options set elsewhere, for example in JCL or in the installation defaults, are not seen by the tool: check them yourself.**

## Choices to check on your system

The documentation does not settle these points. Cobolean makes a choice, which may differ from your system:

- **Fields without `VALUE`** are assumed to hold binary zeros. A calculation with such a number stops with exit code 77.
- **`ROUNDED` in a `COMPUTE` with a division:** the number of decimals kept before rounding.
- **A zero with a minus sign**, for example `-000` read from a file: `MOVE` to another signed field writes a plus sign. IBM says that the zeros made by its arithmetic statements are positive, not what `MOVE` does with such a field.
- **An index that was never set** points to the first occurrence.
- **The record of a closed file** can still be read and written. On a mainframe this may stop the program.
- **Print files** carry no ASA control character.
- **A program accepted here** might be rejected by IBM's compiler.

What each rule was checked against is in [How the IBM rules were chosen](internals/IBM.md).

## More cautious: refused forms

When the documentation is not precise enough, the program is refused. Two examples: a calculation whose result depends on whether the zeros of `0.01`, `01.5` or `.01` count as digits, close to the digit limit, and a `RECORD CONTAINS` larger than the record description, in a file that the program writes. The [list of supported COBOL](supported-cobol.md) shows both modes side by side.

## Test your own compiler

`ibm-kit/` holds small test programs to run on your own IBM compiler, with JCL. The JCL has never been run on z/OS and may need adjusting. Its guide is [ibm-kit/README.md](../ibm-kit/README.md). Check that your compiler licence allows what you do with the results before you share them.

Comparing the results writes `report.json`, which the translator can use:

<!-- not run: needs results from your own IBM compiler; checks/check_docs.py runs the same commands with the values expected by the model -->
```sh
python3 ibm-kit/compare.py results.txt --system zos -o report
cobolean PAYROLL.cbl --ibm COMPAT --profile report.json -o out
```

With `--profile`, an instruction that depends on a rule your compiler did not confirm is refused. This makes the tool more cautious. It never changes a translation.
