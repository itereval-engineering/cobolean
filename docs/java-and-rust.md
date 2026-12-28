# Java and Rust

> **Rust is experimental.** Both targets are newer than the Python one, and have the same limits: see [What is proved](what-is-proved.md). Their runtime libraries are tested, not proved. Neither has been validated on a mainframe.

Choose the language with `--target`. Each target has its own proof. All the other options are the same. The commands below start from the root of the repository, after the [installation](installation.md).

| | Python | Java | Rust (experimental) |
|---|---|---|---|
| Option | none, or `--target python` | `--target java` | `--target rust` |
| Needs | Python 3.10+ | JDK 21 | `cargo` and `rustc` |
| A paragraph becomes | a function | a static method | a function |
| Simulator for SQL and CICS (experimental) | yes | no | no |

Java and Rust accept every "yes" of the [list of supported COBOL](supported-cobol.md): each was translated and proved in the three languages. At run time, they can stop with exit code 77 in a few cases where Python gives an answer.

## Java

```sh
cobolean docs/examples/PAYROLL.cbl -o out/java --target java --prove
echo 40 | java -cp out/java/classes Payroll
```
```text
Written: out/java/Payroll.java
To run it: java -cp out/java/classes Payroll
First proof: Lean compiles the model, which takes a minute or two.
Equivalence proved by Lean.
PAY   514.39
```

The class is named after the program: `PAY-ROLL` gives `PayRoll`. If the library already has a class of that name, `Program` is added: `TEXTS` gives `TextsProgram`.

`out/java` contains the program, the source of its library in `cobol/`, and the compiled classes. It no longer needs Cobolean.

What you trust, besides the COBOL side: `lean/Java/Semantics.lean` (the model of Java), `readers/Java2Lean.java` (reads the program back, using the parser of `javac`), the library in `runtimes/java/cobol/`, and the JDK.

A very long paragraph is split into several private methods, because a Java method is limited to 64 KB. The JVM does not optimise methods over 8,000 bytes by default. For programs with very long paragraphs, run Java with `-XX:-DontCompileHugeMethods`.

## Rust (experimental)

```sh
cobolean docs/examples/PAYROLL.cbl -o out/rust --target rust --prove
echo 40 | out/rust/target/release/payroll
```
```text
Written: out/rust/src/main.rs
To run it: out/rust/target/release/payroll
The Rust target is experimental.
Equivalence proved by Lean.
PAY   514.39
```

The result is a Cargo project. Use one output folder for each program. The first run downloads a few Rust libraries from crates.io.

`out/rust` contains the program and the source of its library in `cobol/`. You can move it to another machine that has `cargo`: it no longer needs Cobolean.

What you trust, besides the COBOL side: `lean/Rust/Semantics.lean`, the reader `readers/rust2lean/`, the library in `runtimes/rust/`, and `rustc`. **A program that `rustc` rejects is not covered by the proof.** If `cargo` is not installed, the program is written but not compiled, and it cannot be proved. A paragraph that performs itself without end stops the program with exit code 77, unless it does nothing else at all: the stack then overflows. The library contains no `unsafe` code. [How the Rust target works](internals/RUST.md) gives the details.

## SQL and CICS in Java and Rust (experimental)

The commands are translated, but nothing answers them out of the box. You have to write that part:

- **Java:** a class that implements `cobol.Outside`, named in the environment variable `COBOLEAN_OUTSIDE`.
- **Rust:** a type that implements `cobol::outside::Outside`, given to `run_with` in place of `run`. This changes the generated `main`, which the proof then no longer covers as written.

Without it, the program stops with exit code 77 at the first command.

## Speed

Including the start of the program, on 9 programs with files of 120,000 records or a long calculation, compared with GnuCOBOL 3.1.2 (`-O2`) on the same Linux machine, on 25 December 2026. Time of GnuCOBOL = 1:

| Language | Median time | From | To |
|---|---|---|---|
| Python | 12.3 | 5.7 | 15.0 |
| Java | 1.0 | 0.7 | 2.4 |
| Rust | 0.6 | 0.3 | 1.7 |

Rust was faster than GnuCOBOL on 7 of the 9 programs. We did not compare with a mainframe.
