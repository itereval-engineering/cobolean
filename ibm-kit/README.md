# COBOL test kit for IBM compilers

Purpose: run 10,536 small tests on a real IBM compiler and check that our Lean model gives exactly the same results, rule by rule. The kit contains no customer code and reads none.

**This repository contains no result obtained with an IBM compiler.** Everyone runs the kit on their own, as their licence allows. The kit has not been run on z/OS yet: the JCL follows IBM's documentation and may need adjusting.

The COBOL programs print markers, such as `*START` and `*END`, which `compare.py` reads: do not edit the result files.

## 1. IBM COBOL for Linux

On an x86 Linux machine with the IBM compiler installed (`cob2` in the PATH):

```sh
sh run.sh results.txt
python3 compare.py results.txt        # writes report.md and report.json
```

Everything runs twice: with `CHAR(EBCDIC)`, for the mainframe rules, then with `CHAR(NATIVE)`, which judges the rules that do not depend on EBCDIC. A test that ends its program abnormally is noted and removed, and the program runs again without it.

`run.sh` stops at the first program if it does not compile, and shows the message of the compiler. To replace the options it assumes: `OPTIONS="ARITH(COMPAT),TRUNC(STD)" sh run.sh results.txt`.

This compiler is not the one of the mainframe. The first program looks at how it stores data. The tests that need EBCDIC, or binary fields in mainframe order, are then marked "not applicable", never "verified".

A difference on Linux does not say by itself what z/OS does: the two compilers are distinct products.

## 2. z/OS

**These jobs have never run on a real z/OS.** They follow IBM's documentation. The mini-test is there to find out quickly what needs adjusting.

```sh
python3 jcl.py --card card.txt --jcllib IGY.V6R4M0.SIGYPROC      # rewrites zos/*.jcl with the settings of the site
```

`card.txt` contains the JOB card of the site, with `{name}` in place of the job name. `python3 jcl.py --help` lists the other settings: procedure, data set prefix, unit, options.

1. **Submit `zos/KIT0.jcl` alone.** Read the version of the compiler and its list of options in the compiler output, then run `python3 compare.py RKIT0 --system zos`.
2. If everything went through, submit the others in order. The first ones matter most.
3. Download the result files, as text or binary, then run `python3 compare.py RKIT0 RKIT1 ... RKIT6 --system zos`. `RKIT7` is compared separately: `python3 compare.py RKIT7 --system zos --arith EXTEND -o report-extend`.
4. If a program abended: `python3 jcl.py --resume RKIT0 ... RKIT6` writes `zos/KITS.jcl`, which resumes after the test at fault. Add its result at the end of the comparison command, and start again if it abends once more.

| Job | Contents | Tests | Results |
|---|---|---|---|
| `zos/KIT0.jcl` | **Mini-test**: access, compiler and options, probe, VSAM, SORT, a first answer on rounding | 159 | `<prefix>.RKIT0` |
| `zos/KIT1.jcl` | Rounding and literals: the least documented arithmetic rules | 3219 | `<prefix>.RKIT1` |
| `zos/KIT2.jcl` | Specific to the mainframe: signs, display, bytes, EBCDIC order | 1904 | `<prefix>.RKIT2` |
| `zos/KIT3.jcl` | Undecided cases and cases the translator refuses | 579 | `<prefix>.RKIT3` |
| `zos/KITA.jcl` | Invalid numbers, files without DD, WRITE ADVANCING: what most often stops our translations. **Some jobs must abend** | 120 | `<prefix>.RKITA` |
| `zos/KIT4.jcl` | Files and calls: VSAM, sequential, SORT, MERGE, CALL | 825 | `<prefix>.RKIT4` |
| `zos/KIT5.jcl` | The remaining rules | 4369 | `<prefix>.RKIT5` |
| `zos/KIT6.jcl` | Edge cases: **some jobs must abend** | 112 | `<prefix>.RKIT6` |
| `zos/KIT7.jcl` | Arithmetic again, with ARITH(EXTEND) | 2959 | `<prefix>.RKIT7` |
| `zos/KIT8.jcl` | **Real programs**: the CardDemo batch chain with its data | 29 steps | `<prefix>.RKIT8` |
| `zos/KIT9.jcl` | Real programs: public repositories under open source licences | 21 steps | `<prefix>.RKIT9` |

Everything is in the JCL files, sources included: there is nothing else to transfer. Send them in text mode. A step that abends does not prevent the next ones from running.

`KIT8` and `KIT9` are compared separately: `python3 compare_programs.py RKIT8 RKIT9`. These programs come from CardDemo (Apache-2.0) and from public repositories under open source licences. Their sources, versions and licences are in `real_programs/`. Their expected output comes from the Python translation in IBM mode; Lean does not run them here. Two programs of `KIT9`, refused or stopped by the translator, have no expected output: IBM's answer is only recorded. These programs are meant for z/OS only.

Under z/OS UNIX: `SYSTEM=zos sh run.sh results.txt`, with sources converted to EBCDIC. The programs that use files are skipped there, because they need the JCL.

## 3. At a customer's site

Same as section 2, with their own options: `python3 jcl.py --options "..."`. They send back the `RKIT*` files, which contain only the output of our tests. The options matter as much as the version: `TRUNC`, `ARITH` and `NUMPROC` change the results.

## Reading the report

| Verdict | Meaning |
|---|---|
| verified | every test of the rule gives the result of the model |
| partial | no difference, but some tests did not run or do not apply to this system |
| CONTRADICTED | at least one difference: the model is wrong, the compiler option is not the one assumed, or this compiler has a particularity |
| not tested | no usable result |

To translate a program with only the rules your compiler confirms, run this from the root of the repository: `python3 -m cobolean PROGRAM.cbl --ibm COMPAT --profile report.json -o out`. The guide is [docs/ibm-mode.md](../docs/ibm-mode.md).

The section "Recorded cases" shows IBM's answer in 596 cases that the model refuses or that no public source settles. It helps to write the missing rules.

One tested case is **refused by the translator**, because no source says what z/OS does: `MOVE ALL` of several characters to a `JUSTIFIED RIGHT` field whose length is not a multiple. The expected value there is a guess.

Another question without a public source: how many integer digits does a decimal literal count for, near the limit of 30 digits, depending on the zeros written before its point? The translator refuses the statements whose result depends on it. The tests that contain them have no expected value here and are among the recorded cases.

## What the kit does not prove

- Tests do not prove the model: they check it on 10,536 cases, for one version and one set of options.
- Hardly covered: alternate keys and variable records, seen only in CardDemo. Not covered: relative files, `DECLARATIVES`, dynamic calls, CICS, DB2, IMS, floating-point numbers. `WRITE ADVANCING` is only recorded.

## How the kit itself is checked

- The expected results come from running the Lean semantics. The Python library gives the same ones, otherwise the generation stops.
- `tools/mutants.py` replaces the compiler with 27 wrong versions of the model: all of them are caught, in the right rule.
- `tools/rehearse_zos.py` reads the z/OS jobs, checks their form and runs them with GnuCOBOL, up to the comparison. For CardDemo, the remaining differences come from GnuCOBOL: sign displayed separately, ASCII bytes.
- Arithmetic against GnuCOBOL 3.1.2, patched to use the OSVS arithmetic rules: the 700 LIM tests agree once the limit on digits, which GnuCOBOL does not have, is removed. Out of 1,455 DEC tests, 16 differ. 13 use `ROUNDED`: IBM then keeps one more decimal, which GnuCOBOL does not do and which the published z/OS value 2.990 confirms (see [docs/internals/IBM.md](../docs/internals/IBM.md)). The other 3 come from expressions with several levels; one of them, worked out by hand (DEC0120), does follow IBM's rule.

## Regenerating after a change to the model

From the root of the repository, with Lean in the PATH:

```sh
python3 ibm-kit/tools/generate.py && python3 ibm-kit/tools/mutants.py      # about 3 minutes
```

Real programs: `python3 ibm-kit/tools/real_programs.py CARDDEMO`, with a clone of CardDemo at the commit given in that file. Run it after `generate.py`, which empties `expected/`, then run `python3 ibm-kit/jcl.py`.

The draw is fixed: a test keeps its number. IBM results already obtained can therefore be compared with a new model without running anything again.
