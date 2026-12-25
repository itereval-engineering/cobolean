# Questions and answers

> Cobolean is an early research release, not validated on a mainframe.

### Can I use it for a production migration?

Not on its own. Use it to study programs, to try translations, and to compare them with your system. If a translation is to be used for real work, run it side by side with the original first.

### Does "proved" mean that there are no bugs?

No. It means that the translation behaves like the original, as both are modelled in Lean. A wrong model, a source read wrongly or a bug in the runtime library is still possible. Bugs of the original program are kept. See [What is proved](what-is-proved.md).

### Was it tested on z/OS?

No. IBM mode follows IBM's public documentation. The points that still need checking are listed in [IBM mode](ibm-mode.md).

### Is my code sent anywhere?

No. The translator contacts no service and uses no AI. Installing Lean or Rust libraries does download files.

### Why was my whole program refused for one line?

Because a partial translation could look usable and be wrong. The message gives the line and the cause. You can often rewrite the statement, or move that part to another program. [Supported COBOL](supported-cobol.md) lists what is refused.

### Do I need Lean to use the result?

No. Lean is only needed for `--prove`. The translated Python needs Python and `cobolrt.py`.

### Can I edit the translated program?

Yes, but the proof covers the file as it was written. After a change, it no longer applies, and there is no command to prove an edited file.

### My program stops with exit code 77. Why?

It met a case outside the model, such as invalid digits in a number or, in IBM mode, a calculation with a field that never received a value. The message on standard error says which. Check the data first.

### A `COPY` file is not found.

Add its folder with `-I`. The option can be repeated.

### How do I know which dialect to use?

If the program runs on a mainframe, use `--ibm` with the value of its `ARITH` option. If it is compiled with GnuCOBOL, use no option. Other compilers, such as Micro Focus, are not modelled.

### Which language should I choose?

Python is the reference target and the easiest to install. Java is available with its own proof. Rust is experimental. See [Java and Rust](java-and-rust.md).

### Is the translated program fast?

Including the start of the program, on 15 programs that read and write 30,000 records, compared with GnuCOBOL 3.1.2 on the same Linux machine:

| Language | Median time, GnuCOBOL = 1 | From | To |
|---|---|---|---|
| Python | 6.4 | 3.3 | 17.7 |
| Java | 2.6 | 1.6 | 5.2 |
| Rust | 0.7 | 0.2 | 2.0 |

These programs mostly handle files. **Long calculations are another matter.** On one loop of a million calculations (median of 5 runs), GnuCOBOL took 0.31 s, Java 0.30 s, Rust 1.10 s and Python 2.87 s: there, Rust is slower than COBOL. We did not compare with a mainframe.

### How does it compare with other tools?

We have not published a comparison. Two things to look at in any tool: whether you can check its result yourself, and what it does with a statement that it does not know. Cobolean gives a proof for each translation, which you can check again on your computer, and it refuses the whole program rather than guess.

### I found a wrong translation. What should I send?

The smallest COBOL program that shows it, its input, the output you expected and where that output comes from, and whether the proof passed. Only send code that you are allowed to publish. `CONTRIBUTING.md` has the details.
