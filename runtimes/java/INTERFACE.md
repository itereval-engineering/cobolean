# The COBOL library in Java: conventions

This page is for contributors. To use the Java target, read [Java and Rust](../../docs/java-and-rust.md).

The library must behave like `runtimes/python/cobolrt.py` and its model, `lean/Cobol/Runtime.lean`. The Rust library is divided in the same way. It needs Java 21 and has no dependency. To compile it alone: `javac -d classes runtimes/java/cobol/*.java`.

## Files

| Area | Classes |
|---|---|
| storage, control, stops | `Item`, `Group`, `Ref`, `Storage`, `Run`, `Control`, `Para`, `Jump`, `Outside`, `Routines`, `CobolError`, `FatalError`, `SizeError` |
| numbers | `Dec`, `Raw`, `Num`, `NumFormat`, `GnuFormats`, `Edited`, `Numbers`, `CoboleanNumber` |
| texts, dates, screen | `Text`, `Fill`, `Texts`, `Dates`, `Console`, `CoboleanText`, `CoboleanInspect` |
| files and sorts | `CobolFile`, `Files`, `Sorts`, `IndexedFile`, `DiskFile`, `SortFile`, `FileHost` |
| IBM | `Ebcdic`, `Ibm`, `IbmFormats`, `IbmEdit` |

The generator (`cobolean/java_writer.py`) and the reader (`readers/Java2Lean.java`) know the `public` signatures. To change one, change all three. Everything else is internal to the package.

`CoboleanNumber`, `CoboleanText` and `CoboleanInspect` hold the rules measured on GnuCOBOL. The other classes call them.

## Types

| COBOL | Java |
|---|---|
| calculated number | `Dec`: immutable, exact, of any size |
| size, number of decimals or flag, known at translation | `int` |
| text as an argument | `CharSequence`: a `String`, or a figurative constant `Fill` |
| text as a result | `String`, one Latin-1 character for each byte |
| field that the statement writes | `Ref` |
| file | `CobolFile` |
| condition | `boolean` |
| missing argument | `null` |

- Outside a `MOVE` or a comparison, `Fill` stands for its pattern (`toString()`), like `_text` in Python.
- A `Raw` is the `Dec` of an unsigned `DISPLAY` field whose bytes are not all digits. `Num.filled()` and `Num.calculated()` give the two numbers that GnuCOBOL can read there; the rest is in `lean/Cobol/Raw.lean`.
- `Dec.isInteger()` is true for a number **declared** without decimals, so not for `3.00`. Python makes the same distinction between `int` and `Decimal`. For any other number, `toIndex()` stops with exit code 77.
- There are two forms when a calculated argument can be written as a literal: `part(s, 1, 2)` and `part(s, dec, dec)`. The calculated arguments after the first are then all `int` or all `Dec`.
- A function that succeeds or fails (`read`, `stringInto`...) returns a `boolean`, as in Python.
- Names are those of `cobolrt.py` in `camelCase`, except `ord_`, which becomes `ord`, `char`, which becomes `char_`, and `return_`, which becomes `returnRecord`.
- The flat lists of Python become objects: `by(d)`, `byAll(d)` and `into(field, delimiter, count)` for `UNSTRING`; `counting(...)` and `replacing(...)` for `INSPECT`; `ascending(ref)` and `descending(ref)` for sorts.

## Access to fields

| Call | Meaning |
|---|---|
| `x.get(i, j)` | value |
| `text`, `digits`, `ref` | characters, digits only, address |
| `show`, `zoned` | what `DISPLAY` shows, in the GnuCOBOL dialect and in IBM mode |
| `x.set(v, i, j)` | `MOVE` |
| `setRaw` | characters, without conversion |
| `setRounded`, `setChecked`, `setCheckedRounded` | rounded, and checked: `SizeError` if the value does not fit |
| `fits(() -> x.setChecked(v, i))` | `ON SIZE ERROR`: returns `false`, and leaves the field unchanged, if the value does not fit or cannot be calculated |

**The value comes before the subscripts**, because Java evaluates from left to right and COBOL calculates the value first.

Inside the library, at an absolute address: `Ref.text()`, `putText(s)` (`MOVE` of characters), `putRaw(s)`, `putInt(n)`, `getInt()`, `size()`, `Num.load(off)` and `Num.store(v, rounded, checked, off, move)`.

The running program is `Run.ws`: its bytes are `Run.ws.mem`, and its modes are `Run.ws.ibm` and `Run.ws.comma` (`DECIMAL-POINT IS COMMA`).

## Number formats

There is one `NumFormat` object for each `USAGE`. `load(byte[], address, field)` accepts any array, so also a record being sorted. `store` receives a `Dec` that already has the scale of the field. `zoned()`, `binary()` and `wholeBytes()` give the family of the format.

`leading()`, `separateTrailing()`, `separateLeading()`, `comp()`, `comp3()`, `comp5()` and `index()` choose the format. In a program declared with `new Storage().ibm()`, the same words take the formats of `IbmFormats` (zdisp, zlead, zcomp, zcomp3, zcomp5).

## Errors and stops

| Situation | Exception | Exit code |
|---|---|---|
| normal end | | 0, or `RETURN-CODE` modulo 256 |
| COBOL stops too (file without `FILE STATUS`, missing program) | `FatalError` | 1, `runtime error: ...` |
| outside the model (invalid digits, subscript out of range, doubtful case) | `CobolError` | 77, `OUT OF MODEL: ...` |
| division by zero, overflow | `SizeError` | caught by `ON SIZE ERROR`, otherwise 77 |
| bug in the library | any other | 77 |

When in doubt, stop with exit code 77 exactly where Python does. With exit code 1, open files are closed and saved (`Files.finishAll`). With exit code 77, `Files.abandonAll` leaves what is already written, and does not save an indexed file.

The screen goes through `Console.OUT`, which `Console.flush()` empties at the end. Standard input goes through `Console.IN` and `Console.readLine()`.

## Declaring files

`ws.file(name, path, record)`, followed by any of `.line()`, `.indexed()`, `.random()`, `.dynamic()`, `.key(k)`, `.alternateKey(k)`, `.alternateKeyWithDuplicates(k)`, `.varying(min)`, `.depending(field)`, `.status(field)`, `.assignTo(field)`, `.optional()` and `.declared()`. Without any, the file is record sequential, with sequential access. On disk, the format is that of `cobolrt.py`, byte for byte.

## Speed

`get`, `set`, `compare`, `plus` and `read` run most often. Keep their case for `long`, without `BigInteger`, regular expressions or `String.format`.

## Generated program

It imports `cobol.*`, and statically only the classes that it uses among `Control`, `Numbers`, `Texts`, `Dates`, `Console`, `Files`, `Sorts`, `Ibm`, `Outside` and `Routines`. Two of these classes must therefore never have a function with the same name and the same arguments.

`checks/java_library.py` holds the tests of the library.
