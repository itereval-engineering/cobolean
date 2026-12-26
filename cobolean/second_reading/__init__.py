"""A second reading of the COBOL source, to catch the mistakes of the first one.

Lean proves the translation of the tree that `cobolean/parser` builds. If that tree is not the program that was written, the proof
is about another program, and nothing says so. This package reads the same words with other algorithms, written from the
documentation of the language, and compares what it finds with the tree. A disagreement refuses the program.

Rule for contributors: it shares no code with `cobolean/parser`, and a change is never copied from one to the other."""
