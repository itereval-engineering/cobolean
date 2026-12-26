# Your first program

> The proof shown here covers the program *as modelled in Lean*. Read [What is proved](what-is-proved.md) before you rely on it.

The commands are run from the root of the repository, after the [installation](installation.md).

## The COBOL program

[`docs/examples/PAYROLL.cbl`](examples/PAYROLL.cbl) computes a weekly pay. Hours over 35 are paid 25% more.

```cobol
       COMPUTE-PAY.
           COMPUTE PAY ROUNDED = (HOURS + OVERTIME * 1.25) * RATE
              ON SIZE ERROR DISPLAY "PAY TOO LARGE"
              NOT ON SIZE ERROR
                 MOVE PAY TO PAY-SHOWN
                 DISPLAY "PAY " PAY-SHOWN
           END-COMPUTE.
```

## Translate it

```sh
cobolean docs/examples/PAYROLL.cbl -o out/payroll
```
```text
Written: out/payroll/payroll.py
```

The folder also holds `cobolrt.py`, the runtime library that the program needs. Keep the two files together. Cobolean never overwrites a file that it did not write: if one is in the way, nothing is written.

Each paragraph became one function:

```python
def compute_pay():
    try:
        ws.checked_rounded.pay = (ws.hours + ws.overtime * Decimal("1.25")) * ws.rate
    except ArithmeticError:
        display("PAY TOO LARGE")
    else:
        ws.pay_shown = ws.pay
        display("PAY ", ws.text.pay_shown)
```

## Run it

```sh
echo 30 | python3 out/payroll/payroll.py
echo 40 | python3 out/payroll/payroll.py
echo 999 | python3 out/payroll/payroll.py
```
```text
PAY   374.10
PAY   514.39
PAY TOO LARGE
```

The result no longer needs Cobolean or a COBOL compiler: only Python and `cobolrt.py`.

## Prove it

```sh
cobolean docs/examples/PAYROLL.cbl -o out/payroll --prove
```
```text
Written: out/payroll/payroll.py
Equivalence proved by Lean.
```

The proof is in `out/payroll/payroll.lean`. If Lean rejects it, the tool prints `PROOF REFUSED` and ends with exit code 1: do not use that translation, and please report it.

If you edit the Python by hand afterwards, the proof no longer covers it.

## When a program is refused

[`docs/examples/REFUSED.cbl`](examples/REFUSED.cbl) uses a floating-point number, which is not modelled:

```sh
cobolean docs/examples/REFUSED.cbl -o out/refused; echo "exit code $?"
```
```text
Refused, nothing is written:
  line 5: floating-point numbers are not modelled. A COMP-3 decimal number gives the same calculation without binary rounding.
  1 other line could not be read, probably because of the above.
exit code 2
```

Take the advice with care: a `COMP-3` field has a fixed number of decimals, so changing the type can change results.

You never get a partial translation.

## Survey a whole folder

Before translating many programs, ask which ones can be translated:

```sh
cobolean docs/examples --survey out/survey.csv
```
```text
4 programs out of 5 can be translated. Details: out/survey.csv
     1 program: floating-point numbers are not modelled
```

Only files ending in `.cbl`, `.cob` or `.cobol` are read, so rename mainframe sources that have no extension. The CSV file gives the line and the cause for each refused program. Nothing else is written.

Next: [what is proved, and what is not](what-is-proved.md).
