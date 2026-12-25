# Third-party material

Everything not listed here is covered by the [Apache License 2.0](LICENSE).

| Where | Origin | License |
|---|---|---|
| `ibm-kit/real_programs/KIT8.json`, `ibm-kit/zos/KIT8.jcl`, `ibm-kit/expected/KIT8.txt` | [CardDemo](https://github.com/aws-samples/aws-mainframe-modernization-carddemo) by Amazon, with `COPY` files inlined and test programs added | Apache-2.0, text and notice in `ibm-kit/real_programs/` |
| `ibm-kit/real_programs/collection/`, `ibm-kit/real_programs/KIT9.json`, `ibm-kit/zos/KIT9.jcl` | 13 public repositories, listed with commit and path in `ibm-kit/real_programs/collection/sources.json` | MIT, Unlicense or Apache-2.0, texts in `ibm-kit/real_programs/collection/licences/` |
| `cobolean/web/static/fonts/archivo.woff2` | [Archivo](https://github.com/Omnibus-Type/Archivo), Latin subset | OFL-1.1, text in the same folder |
| `cobolean/web/static/fonts/jetbrains-mono.woff2` | [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), Latin subset | OFL-1.1, text in the same folder |
| `examples/bank/carddemo/`, unchanged, and `examples/bank/repaired/`, modified as shown in `CHANGES.diff` | [CardDemo](https://github.com/aws-samples/aws-mainframe-modernization-carddemo) by Amazon, commit `59cc6c2` | Apache-2.0, text and notice in `examples/bank/carddemo/` |

`ibm-kit/real_programs/collection/9a1d6874216c1775.cbl` was itself copied by its source repository from [phe-sto/CoBOL-GraalVM](https://github.com/phe-sto/CoBOL-GraalVM), published under the WTFPL version 2.

No IBM software, and no output obtained from an IBM compiler, is included.

## Downloaded when you build, not in this repository

| Used by | Libraries | License |
|---|---|---|
| The check of a Rust proof (`readers/rust2lean/`) | `syn`, `quote`, `proc-macro2`, `unicode-ident` | MIT or Apache-2.0; `unicode-ident` also Unicode-3.0 |
| Each program translated to Rust (`runtimes/rust/`) | `num-bigint`, `num-integer`, `num-traits`, `chrono`, `iana-time-zone`, `autocfg`, and on some systems the libraries that `iana-time-zone` needs | MIT or Apache-2.0 for those named; MIT for one of the others (`slab`) |

If you deliver a program translated to Rust, their notices go with it. Programs translated to Python or Java need no library but ours.
