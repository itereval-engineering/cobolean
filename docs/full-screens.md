# Full screens

> **Experimental.** The screens were compared with GnuCOBOL 3.1.2 in a simulated terminal of 24 lines and 80 columns, on a Linux machine. They were not compared with another COBOL compiler, nor on a real terminal by a person.

Cobolean translates the full-screen statements of GnuCOBOL: `SCREEN SECTION`, `DISPLAY` and `ACCEPT` with `AT`, `LINE`, `COLUMN`, colours or attributes, `CRT STATUS` and `ACCEPT ... FROM ESCAPE KEY`. IBM mode refuses them, because IBM Enterprise COBOL does not have them.

## Run a translated program

```sh
cobolean tests/integration/cobolean/screens/positions.cob --free -o py
```

<!-- not run: it waits for a person at the keyboard -->
```sh
python3 py/positions.py
```

`terminal.py` is copied next to the translation. It uses `curses`, which comes with Python on Linux and macOS, but not on Windows.

With `--target java` or `--target rust`, the library drives the terminal itself: it needs the command `stty`, on Linux and macOS, and a terminal that knows the ANSI sequences. In Rust, Control-C stops the program only when it waits for a key.

## What is proved, and what is not

Each statement becomes a call that sends the positions and the values, then stores what was typed in the fields of the program.

- **Proved:** the COBOL model and the translated program send the same commands with the same values, and do the same thing with the answer, whatever is typed.
- **Not proved:** how `terminal.py`, or the Java and Rust libraries, draw the screen, and what they do with each key.
- **Trusted:** the reading of the statements, as for the rest of COBOL. For example, that an attribute stays for the next operands of the same `DISPLAY`, as in GnuCOBOL.

## What is refused

A form that we could not compare, or where GnuCOBOL behaves in a surprising way, is refused:

- `SCREEN SECTION`: `OCCURS`, `BLANK SCREEN` on a group, a relative position on a group, `BLANK LINE` or `ERASE` on a field that is not the first of its line;
- a field that is typed with a sign, with an edited `PICTURE` of other characters than `Z`, `9`, comma and point, or a number with decimals or an edited one that also has `SECURE`, `REQUIRED` or `FULL`;
- `ACCEPT` of a screen without a field to type, or that types the same data twice;
- two different `ERASE` or `BLANK` in one `DISPLAY`;
- `ACCEPT` whose `ON EXCEPTION` shows something at a position;
- `SPECIAL-NAMES` with `CURSOR` or `CONSOLE IS CRT`;
- texts outside printable ASCII, such as the box-drawing characters of MS-DOS.

A program stops with exit code 77 when it shows something outside the terminal, or when it receives a key whose effect is not known: Escape, or for example a character inserted (key Insert) in a field of the `SCREEN SECTION`.

A number with decimals is typed as GnuCOBOL 3.1.2 does it: each time the cursor leaves the field, its digits are taken for a whole number. With `PIC 99V99`, typing `1234` then Tab leaves `3400`. An edited `PICTURE`, such as `ZZ9.99`, gives the amount that was typed.

These rules were also tested in Python with a few thousand small programs, with random statements and random keys, compared with GnuCOBOL screen by screen, and in Java and Rust with about a hundred.

## Compare a program with GnuCOBOL

`checks/screens.py` types the same keys in both programs and shows the first difference. It needs `cobc`, and a source in free format. The keys are in a comment of the program, such as `*> KEYS: 12 ENTER F1`. `--target java` or `--target rust` runs the program in the other languages:

<!-- not run: needs GnuCOBOL -->
```sh
python3 checks/screens.py tests/integration/cobolean/screens/positions.cob
```
