# The interface in your browser

`cobolean-web` shows a COBOL program and its translation side by side, asks Lean for the proof, and explains each refusal with its exact line.

<!-- not run: opens a browser and runs until Ctrl+C -->
```sh
cobolean-web                     # opens a bank, and small examples
cobolean-web PROGRAM.cbl         # opens a program, and the folder it is in
cobolean-web folder/ -I copy/    # opens a folder, with another folder of copybooks
```

Your browser opens by itself. If it does not, copy the whole address from the terminal: it holds the key of the session. Press Ctrl+C in the terminal to stop.

`--no-browser` only prints the address. `--port N` chooses the port; without it, the page uses 8765, or a free port if that one is busy.

![A program of the bank in COBOL, its Python translation, and the verdict of Lean](images/web-interface.png)

## The bank it opens with

Without an argument, the page opens [CardDemo](https://github.com/aws-samples/aws-mainframe-modernization-carddemo), a credit card application published by AWS under the Apache License 2.0. Its 44 programs are unchanged, and were not written for Cobolean. The page starts with `CBTRN02C`, which posts the transactions of the day: prove it, run it on CardDemo's own data, and look at the files it writes.

The bank opens in [IBM mode](ibm-mode.md), and its data stays in EBCDIC: the page only converts what it shows. *Check all* accepts 31 programs and says why it refuses the 13 others. The 31 include online programs with `EXEC CICS` or `EXEC SQL`, whose support is [experimental](sql-and-cics.md). Some batch programs need a file that another one writes, or a parameter that JCL gives: on the page, they stop. The [full example](../examples/bank/README.md) runs the whole night in order.

CardDemo is not affiliated with Cobolean, and AWS does not endorse this project.

## What you can do

- **Read both programs.** Point at a line: the lines that go with it light up on the other side. Both sides scroll together.
- **Change the COBOL** and see the new translation at once. Your file is never modified: use *Save a copy* to keep the change.
- **Prove it.** Lean checks the translation on the screen. The first proof prepares the models, which can take a few minutes. If you change the program, a copybook or a setting, the verdict goes away: it only holds for the exact sources that were checked. Copybooks are read when the translation is made: if one changes on the disk while the page is open, the page sees it when you come back to its window, run or download.
- **See why a program is refused.** Each reason has its lines, what to try, and a button when a setting can help.
- **Run the Python translation** with the input that you type. The page shows the output, the exit code and the files written.
- **Check a whole folder.** *Check all* says which programs can be translated and what blocks the others. *Prove all* then has Lean check each translation, one after the other. The list can be saved as CSV.
- **Download** the translation with its library, and its proof if Lean accepted it.
- Rust, `EXEC SQL` and `EXEC CICS` are **experimental**. The page says so beside the verdict, and the download repeats it.

| Key | Action |
|---|---|
| Ctrl+Enter, or Cmd+Enter | prove the program, or run it when you are typing its input |
| `/` | find a program |
| Escape | close the panel at the bottom |

## What is needed

Reading, translating and running need only Python. The proof needs Lean, and also a JDK for Java or Cargo for Rust (experimental): see [Installation](installation.md). The page says what is missing.

## What a green verdict means

*Proved by Lean* is about two models: one of COBOL, one of the target language. The COBOL reader and the runtime libraries are tested, not proved, and nothing has been validated on a mainframe. Read [What is proved, and what is not](what-is-proved.md), or press *What does this prove?* on the page.

## What was not tested

- **On a mainframe:** nothing. This includes IBM mode.
- **Browsers:** the page was tried on Linux, in Chromium and in WebKitGTK, which shares its engine with Safari. It was not tried in Firefox or in Safari itself.
- **Systems:** it was not tried on Windows or macOS.

## Your programs stay on your computer

- The server only listens on `127.0.0.1`, and only shows programs to a page that has the key of the session.
- It only reads the folder that you open and those that you give with `-I`. A `COPY` or a link that leads elsewhere is treated as a missing file.
- The page loads nothing from the internet, and its security policy forbids it to contact any other address.
- Opening, translating and proving a program do not run it. It only runs when you press *Run now*.
- A run uses a temporary folder and copies of your data files. It stops after 20 seconds, and with exit code 78 if it tries to open a file elsewhere. This is a safety net, not a sandbox: only run programs that you trust.
- The files of the session are deleted when you stop the command. The compiled Rust library stays in `~/.cache/cobolean`.
