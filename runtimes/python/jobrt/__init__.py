"""Runs a job written by Cobolean: the steps, their data sets, and the catalog that remembers them.

    python3 job.py [--data FOLDER] [--sysout FOLDER]

A data set is a file of FOLDER that has its name: PAY.MASTER, PAY.LIB(MEMBER), PAY.DAILY.G0001V00. What a file does not say
(the length of its records, its key) is in `.catalog.json`, beside them.

Exit code: the highest return code, 63 if it is larger than 62; 64 after an abend; 65 after a JCL error; 77 when the job meets
a case that is not modelled: it stops there instead of guessing.

TRUSTED: tested, not proved."""

import argparse
import shutil
import sys
from pathlib import Path

from jobrt import access_methods, libraries, sorter
from jobrt.catalog import JclError, Outside
from jobrt.programs import run_cobol
from jobrt.steps import Job, Place

__all__ = [
    "run",
    "new",
    "old",
    "mod",
    "dummy",
    "sysout",
    "data",
    "cobol",
    "sort",
    "idcams",
    "iebgener",
    "iebcopy",
    "iebupdte",
    "iefbr14",
    "compiled",
    "assumed_done",
]

ABEND, JCL_ERROR, OUTSIDE = 64, 65, 77


# -- what the script says
def _dataset(mode, name, after, after_abend, recfm, lrecl, library):
    return Place(mode, name, after, after_abend or after, recfm, lrecl, library=library)


def new(name, after, after_abend="", recfm="", lrecl=0, library=False):
    """A data set that must not exist yet. `after`: what becomes of it when the step ends."""
    return _dataset("new", name, after, after_abend, recfm, lrecl, library)


def old(name, after="keep", after_abend="", recfm="", lrecl=0, library=False):
    """A data set that must exist (DISP=OLD or SHR)."""
    return _dataset("old", name, after, after_abend, recfm, lrecl, library)


def mod(name, after, after_abend="", recfm="", lrecl=0, library=False):
    """A data set to add to, or a new one if there is none."""
    return _dataset("mod", name, after, after_abend, recfm, lrecl, library)


def dummy(recfm="", lrecl=0):
    """Nothing to read, and what is written is lost."""
    return Place("dummy", recfm=recfm, lrecl=lrecl)


def sysout(recfm="", lrecl=0):
    """A report: a file of the folder `sysout`."""
    return Place("sysout", recfm=recfm, lrecl=lrecl)


def data(*lines):
    """The records written in the job itself, 80 characters each."""
    return Place("data", recfm="F", lrecl=80, lines=lines)


def cobol(name, parm=None):
    """A translated COBOL program."""
    return lambda step: run_cobol(step, name, parm)


def sort(keys=(), mode=(), include=(), before=(), total=(), after=(), limits=(), outputs=()):
    """SORT. `before` and `after`: the form of the records before and after they are sorted (INREC and OUTREC)."""
    return lambda step: sorter.run(step, keys, mode, include, before, total, after, limits, outputs)


def idcams(*commands):
    """IDCAMS."""
    return lambda step: access_methods.run(step, commands)


def iebgener(fields=(), member=""):
    """IEBGENER: copies SYSUT1 to SYSUT2, or to this member of it. A field: length, column or text, and column in the new record."""
    return lambda step: libraries.copied(step, fields, member)


def iebcopy(*groups):
    """IEBCOPY: [output, [[input, replace]...], "select" or "exclude", members] for each COPY."""
    return lambda step: libraries.iebcopy(step, groups)


def iebupdte(*members):
    """IEBUPDTE: [member, first record of SYSIN, end, number of the first record, increment, replace]."""
    return lambda step: libraries.iebupdte(step, members)


def iefbr14():
    """Does nothing: its data sets are allocated and disposed of."""
    return lambda step: 0


def compiled():
    """A step that compiled or linked a program. Nothing is left to do."""
    return lambda step: 0


def assumed_done(program):
    """A step that whoever wrote this script chose not to run: --assume-done."""

    def action(step):
        print(f"{step.name}: {program} is NOT run. It is taken as done, with return code 0", file=sys.stderr)
        return 0

    return action


def run(name, main, ibm=False):
    """Run the job, then exit."""
    parser = argparse.ArgumentParser(description=f"Runs the job {name}.")
    parser.add_argument("--data", type=Path, default=Path("."), help="folder of the data sets")
    parser.add_argument("--describe", action="append", default=[], metavar="NAME=RECFM,LRECL", help="the records of a data set that comes from elsewhere")
    parser.add_argument("--sysout", type=Path, default=Path("sysout"), help="folder that receives the reports")
    args = parser.parse_args()
    args.data.mkdir(parents=True, exist_ok=True)
    args.sysout.mkdir(parents=True, exist_ok=True)
    job = None
    try:
        job = Job(name, args.data.resolve(), args.sysout.resolve(), ibm)
        for text in args.describe:
            job.catalog.describe(text)
        main(job)
        code = ABEND if job.abended() else min([63, *job.highest_code()]) if job.highest_code() else 0
    except JclError as e:
        print(f"JCL ERROR: {e}", file=sys.stderr)
        code = JCL_ERROR
    except Outside as e:
        print(f"OUT OF MODEL: {e}", file=sys.stderr)
        code = OUTSIDE
    if job and code in (ABEND, JCL_ERROR) and (lost := job.unreceived()):
        print(f"OUT OF MODEL: {lost} was passed, with another disposition after an abend, and no step received it", file=sys.stderr)
        code = OUTSIDE
    if job:
        job.finish()
        shutil.rmtree(job.work, ignore_errors=True)
    print(
        f"{name}: {({ABEND: 'abend', JCL_ERROR: 'JCL error', OUTSIDE: 'stopped, outside the model'}).get(code, f'ended, highest code {job.highest_code()[0] if job and job.codes() else 0}')}"
    )
    sys.exit(code)
