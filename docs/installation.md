# Installation

> The tests run on Linux, macOS and Windows for each change: they translate, run and prove programs in Python, Java and Rust. The commands of this page were typed on Linux only. On Windows, full screens are not tested.

| To do this | You need |
|---|---|
| Translate to Python and run the result | Python 3.10 or later |
| Check the proof | Lean 4.36.0 as well |
| Translate to Java | A Java 21 JDK as well |
| Translate to Rust (experimental) | Rust, with `cargo`, as well |

## Install the translator

Download or clone this repository. From its root:

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install --quiet .
cobolean --help
```

`cobolean --help` lists the options. The [command reference](command-reference.md) explains them. The package has no Python dependency.

The virtual environment has to be activated again in each new terminal, with `. .venv/bin/activate`.

## Install Lean, for the proof

Skip this step if you only want to translate. Lean is installed with its version manager, `elan`:

<!-- not run: the test machine cannot reach release.lean-lang.org; Lean 4.36.0 was installed there from its GitHub release -->
```sh
curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -o elan-init.sh
sh elan-init.sh -y --default-toolchain none
. "$HOME/.elan/env"
```

The first proof then downloads the exact Lean version that Cobolean asks for. If your network blocks that download, take Lean 4.36.0 from its [GitHub release](https://github.com/leanprover/lean4/releases/tag/v4.36.0), unpack it, and add its `bin` folder to your `PATH`.

Check that the proof works:

```sh
cobolean docs/examples/PAYROLL.cbl -o out/install-check --prove
```
```text
Written: out/install-check/payroll.py
First proof: Lean compiles the model, which takes a minute or two.
Equivalence proved by Lean.
```

The compiled model is kept in `~/.cache/cobolean`, so the next proofs of small programs take seconds.

Several first proofs can start together: only one compiles the model, and the others wait for it.

If something goes wrong, the exit code says what happened:

| Code | What happened | What to do |
|---|---|---|
| 0 | translated, and proved with `--prove` | |
| 1 | Lean **rejected** the proof | Do not use the translation. Please report the program |
| 2 | program refused, wrong option, or a tool is missing | Read the message: it names the line, the option or the tool |
| 3 | translated, but **not proved**: the proof could not run, for example because Lean could not be downloaded | Check the network, then run the command again |

## Uninstall

Delete the `.venv` folder and `~/.cache/cobolean`.

Next: [your first program](first-program.md).
