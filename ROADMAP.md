# Roadmap

What is known to be missing. No dates: this project is maintained on a best-effort basis.

## Before anyone relies on it

- **A comparison with z/OS.** The [test kit](ibm-kit/README.md) is ready to run. Results from a real system are the most useful contribution, if your licence allows you to share them.
- **A comparison with a real CICS and a real Db2.** Until then, both stay experimental.
- **More programs that we have never seen.** Each one finds something.

## Translation

- Indexed files on disk instead of in memory, for files larger than memory.
- `INSPECT` with a figurative constant as the second operand, IMS (`EXEC DLI`), `ENTRY`, `ALLOCATE`.
- JCL: `ICETOOL`, `JOINKEYS`, the reports of `OUTFIL`, `LIKE=`, VSAM records of variable size, numbered VSAM files, `RESTART`.
- Faster Python.

## Code

- Some functions are longer than 40 lines and some files longer than 300. `tests/unit/cobolean/size_baseline.json` lists them, and a test stops them from growing.
- `runtimes/python/cobolrt.py` stays one file on purpose: it is copied beside each translated program.
- Several scripts in `checks/` need GnuCOBOL or a collection of programs that is not here, and are run by hand.
