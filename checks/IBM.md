# IBM mode in Java: checks of 22 December 2026

**Nothing ran on z/OS.** Agreeing with the model does not confirm anything on a mainframe.

| Check | Result |
|---|---|
| `ibm_unit.py`: IBM functions, counters and NUMVAL against `cobolrt.py` | 746,069 cases, 0 differences |
| `ibm_mutants.py`: deliberate errors | 32 out of 32 caught |
| `ibm_kit_java.py`, `ARITH(COMPAT)`: screen, return code and files against Python | 308 programs identical, 0 different, 34 refused by the translator |
| `ibm_kit_java.py`, `ARITH(EXTEND)` | 309 identical, 0 different, 33 refused |
| Tests of the kit that give the expected value, in each mode | 10,576 out of 10,576 |

Of the 308 identical programs, 111 stop with code 77 in both languages: they leave the model, for example on invalid digits.

```sh
uv run python checks/ibm_unit.py
uv run python checks/ibm_mutants.py
uv run python checks/ibm_kit_java.py --arith COMPAT
```
