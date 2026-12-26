# Cobolean documentation

Cobolean translates a COBOL program to Python, Java or Rust. For each program, [Lean](https://lean-lang.org) can then check a proof that the translation behaves like the original.

## Read this first

- **This is an early research release.** Nothing it produces has been validated on a mainframe.
- **The proof is about models.** It covers COBOL and the target language as they are described in Lean. The COBOL reader, the descriptions themselves and the runtime libraries are trusted: tested, not proved. The source is read by two readers, which must agree. See [What is proved](what-is-proved.md).
- **Not all of COBOL is supported.** A program that uses anything else is refused as a whole. See [Supported COBOL](supported-cobol.md).
- **SQL, CICS, JCL, `cobolean-migrate`, full screens and the Rust target are experimental.**
- **Before a real migration, compare the results with your own system**, on your own data.

## Pages

| Page | What you will find |
|---|---|
| [Installation](installation.md) | What to install, with and without the proof |
| [Your first program](first-program.md) | Translate, run and prove a small payroll program |
| [The interface in your browser](web-interface.md) | See the COBOL, its translation, the proof and the refusals side by side |
| [A bank's nightly batch](../examples/bank/README.md) | A full example: CardDemo, published by AWS, in Python, Java and Rust, compared with GnuCOBOL |
| [Run a job from its JCL](jcl.md) | Chain the translated programs with their files and conditions, experimental |
| [Leave COBOL one program at a time](migration.md) | Run both, compare, move, go back, and a report for an auditor, experimental |
| [What is proved, and what is not](what-is-proved.md) | The theorem, and everything it relies on |
| [Supported COBOL](supported-cobol.md) | What is translated and what is refused |
| [Java and Rust](java-and-rust.md) | The two other target languages; Rust is experimental |
| [IBM mode](ibm-mode.md) | The rules of IBM Enterprise COBOL |
| [Full screens](full-screens.md) | `SCREEN SECTION`, `DISPLAY AT`, `ACCEPT AT`, experimental |
| [SQL and CICS](sql-and-cics.md) | `EXEC SQL` and `EXEC CICS`, experimental |
| [Command reference](command-reference.md) | Options, exit codes, data files |
| [Questions and answers](faq.md) | Short answers to common questions |

For contributors, `docs/internals/` explains [how the IBM rules were chosen and checked](internals/IBM.md) and [how the Rust target works](internals/RUST.md).
