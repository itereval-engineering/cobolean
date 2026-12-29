"""Checks docs/supported-cobol.md: one small program for each construct, in both dialects.

    python3 constructs.py REPOSITORY [--target java|rust] [--prove] [--table]

Prints what is translated (yes) or refused (no), and fails if it differs from the expected value below.
--prove also asks Lean to check every translated program; --table prints the result for the documentation."""

import argparse
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SEQ = "SELECT F ASSIGN TO 'F.DAT' FILE STATUS IS FS."
LINE = "SELECT F ASSIGN TO 'F.DAT' ORGANIZATION LINE SEQUENTIAL."
IDX = "SELECT F ASSIGN TO 'F.DAT' ORGANIZATION INDEXED ACCESS DYNAMIC RECORD KEY K ALTERNATE RECORD KEY A WITH DUPLICATES FILE STATUS FS."
REL = "SELECT F ASSIGN TO 'F.DAT' ORGANIZATION RELATIVE ACCESS SEQUENTIAL."
FD = "FD F.\n01 R.\n05 K PIC 9(4).\n05 A PIC X(6)."
FS = "01 FS PIC XX."
N = "01 N PIC 9(4) VALUE 5.\n01 M PIC 9(4) VALUE 2.\n01 T PIC X(10) VALUE 'AB CD'."
TAB = N + "\n01 TB.\n05 E PIC 9(3) OCCURS 5 INDEXED BY I."
KEYED = N + "\n01 TB.\n05 E OCCURS 5 ASCENDING KEY IS EK INDEXED BY I.\n10 EK PIC 9(3)."
SORT = "SELECT F ASSIGN TO 'F.DAT'.\nSELECT G ASSIGN TO 'G.DAT'.\nSELECT S ASSIGN TO 'S.TMP'."
SFD = "FD F.\n01 R PIC X(10).\nFD G.\n01 Q PIC X(10).\nSD S.\n01 SR.\n05 SK PIC X(4).\n05 FILLER PIC X(6)."
REPORT = "REPORT SECTION.\nRD R1 PAGE 20 FIRST DETAIL 2.\n01 G1 TYPE DETAIL LINE PLUS 1.\n02 COLUMN 1 VALUE 'A'."
SQLCA = "EXEC SQL INCLUDE SQLCA END-EXEC.\n01 H PIC S9(9) COMP."
TWO = """CALL 'INNER' USING N.
STOP RUN.
END PROGRAM DOC.
IDENTIFICATION DIVISION.
PROGRAM-ID. INNER.
DATA DIVISION.
LINKAGE SECTION.
01 L PIC 9(4).
PROCEDURE DIVISION USING L.
Q1.
ADD 1 TO L.
GOBACK.
END PROGRAM INNER."""

SHARED = """CALL 'INNER' USING X X1 N.
STOP RUN.
END PROGRAM DOC.
IDENTIFICATION DIVISION.
PROGRAM-ID. INNER.
DATA DIVISION.
LINKAGE SECTION.
01 J PIC 9(4).
01 K PIC 9(4).
01 L PIC 9(4).
PROCEDURE DIVISION USING J K L.
Q1.
COMPUTE K L = J + 1.
GOBACK.
END PROGRAM INNER."""
CURRENCY = "SPECIAL-NAMES.\nCURRENCY SIGN IS 'EUR' WITH PICTURE SYMBOL '{}'."

# group, construct, expected (GnuCOBOL dialect, IBM dialect), data, procedure, SELECT, FD
C = [
    (
        "Data",
        "`DISPLAY` numbers, signed or not, `SIGN LEADING` or `TRAILING`, `SEPARATE`",
        "yy",
        "01 A PIC S9(5)V99.\n01 B PIC S9(3) SIGN LEADING SEPARATE.",
        "MOVE -1.5 TO A. MOVE A TO B. DISPLAY A B.",
    ),
    ("Data", "A field without `PICTURE` under a group, with a text as `VALUE`", "yn", "01 G.\n05 A VALUE 'ABC'.\n05 VALUE ' - '.", "DISPLAY G."),
    (
        "Data",
        "`COMP`, `COMP-3`, `COMP-5`, `BINARY`, `PACKED-DECIMAL`",
        "yy",
        "01 A PIC S9(5) COMP.\n01 B PIC S9(5)V99 COMP-3.\n01 D PIC 9(4) COMP-5.\n01 E PIC 9(4) BINARY.\n01 G PIC 9(4) PACKED-DECIMAL.",
        "MOVE 1 TO A B D E G.",
    ),
    (
        "Data",
        "Edited numbers (`Z`, `*`, `$`, `+`, `-`, `CR`, `DB`, `,`, `/`, `B`)",
        "yy",
        "01 A PIC $ZZ,ZZ9.99CR.\n01 B PIC -(5)9.",
        "MOVE -12.5 TO A. MOVE -12 TO B. DISPLAY A B.",
    ),
    (
        "Data",
        "Groups, `REDEFINES` no longer than its target (at level 01, it can be longer), level 88, level 77",
        "yy",
        "77 Z PIC 9.\n01 A.\n05 B PIC X(4).\n05 C REDEFINES B PIC 9(4).\n88 HI VALUE 9.\n01 G REDEFINES A PIC X(4).",
        "MOVE 9 TO C. IF HI DISPLAY 'HI'. DISPLAY G.",
    ),
    (
        "Data",
        "`OCCURS`, several dimensions, `INDEXED BY`",
        "yy",
        "01 A.\n05 B OCCURS 3.\n10 C PIC 9 OCCURS 4 INDEXED BY J.",
        "MOVE 1 TO C (2 3). SET J TO 2. DISPLAY C (1 J).",
    ),
    (
        "Data",
        "`OCCURS ... DEPENDING ON` in `WORKING-STORAGE`, elements used one by one",
        "yy",
        N + "\n01 A.\n05 B PIC 9 OCCURS 1 TO 9 DEPENDING ON N.",
        "MOVE 1 TO B (2). DISPLAY B (2).",
    ),
    (
        "Data",
        '`CURRENCY SIGN` with `PICTURE SYMBOL "$"`: the program prints `$`, like GnuCOBOL 3.1.2, not the sign',
        "yn",
        "01 A PIC $$$9.99.",
        "MOVE 12.5 TO A.",
        CURRENCY.format("$"),
    ),
    ("Data", "Other forms of `CURRENCY SIGN`", "nn", "01 A PIC EEE9.99.", "MOVE 12.5 TO A.", CURRENCY.format("E")),
    (
        "Data",
        "`COMP-1`, `COMP-2` and literals like `1.5E-3` (floating point): calculations, `MOVE` from and to numbers, comparisons, `DISPLAY`, `ABS`, `SQRT`, `EXP`, `LOG`, `SIN` and the like, `INTEGER`, `INTEGER-PART`, `MAX` and `MIN`. Other uses are refused: see [Floating point](#floating-point)",
        "yn",
        "01 A COMP-1.\n01 B COMP-2 VALUE 1.5E-3.",
        "COMPUTE A = B / 3. IF A < FUNCTION SQRT(B) DISPLAY A.",
    ),
    ("Data", "`USAGE POINTER`", "ny", "01 A POINTER.", "DISPLAY 'X'."),
    ("Data", "`ADDRESS OF`", "nn", "01 A PIC X.\nLINKAGE SECTION.\n01 L PIC X.", "SET ADDRESS OF L TO ADDRESS OF A."),
    ("Data", "`GLOBAL`", "nn", "01 A PIC X GLOBAL.", "DISPLAY A."),
    ("Data", "`BINARY-LONG` and similar types", "yn", "01 A BINARY-LONG.", "MOVE 1 TO A."),
    ("Data", "`SYNCHRONIZED` on a simple field, outside tables", "yy", "01 A PIC 9(4) COMP SYNC.", "MOVE 1 TO A."),
    (
        "Data",
        "`SYNCHRONIZED` in a table, when no byte has to be added to align its fields",
        "yy",
        "01 T. 03 R OCCURS 2. 05 A PIC 9(4) COMP SYNC. 05 B PIC XX.",
        "MOVE 1 TO A (2).",
    ),
    (
        "Data",
        "`COMP-X` on 1, 2, 4 or 8 bytes: `PIC X`, `X(2)`, `X(4)`, `X(8)`, or 1 to 4, 8, 9, 17 or 18 digits. The program stops when it compares an unsigned one of 8 bytes that is over 18 digits",
        "yn",
        "01 A PIC X(4) COMP-X.",
        "ADD 1 TO A. DISPLAY A.",
    ),
    (
        "Data",
        "The special register `TALLY`, outside contained programs",
        "yn",
        N,
        "INSPECT T TALLYING TALLY FOR ALL 'A'. DISPLAY TALLY.",
    ),
    (
        "Data",
        "A number with `SIGN SEPARATE` that `REDEFINES` an item of level 01 or 77",
        "yy",
        "01 A PIC X(4).\n01 B REDEFINES A PIC S9(3) SIGN LEADING SEPARATE.",
        "MOVE -12 TO B. DISPLAY A.",
    ),
    ("Data", "`PICTURE` with `P`, `USAGE DISPLAY`", "yn", "01 A PIC 99PP.", "MOVE 100 TO A."),
    ("Data", "Alphanumeric edited `PICTURE` (`XXBXX`)", "yy", "01 A PIC XXBXX.", "MOVE 'ABCD' TO A."),
    ("Data", "Numbers of 19 to 31 digits, `DISPLAY` or `COMP-3`", "yy", "01 A PIC 9(25).", "MOVE 1 TO A."),
    ("Data", "`LOCAL-STORAGE SECTION`", "yy", "LOCAL-STORAGE SECTION.\n01 A PIC 9.", "MOVE 1 TO A."),
    ("Data", "`SCREEN SECTION` ([experimental](full-screens.md))", "yn", "SCREEN SECTION.\n01 S.\n05 LINE 1 COLUMN 1 VALUE 'X'.", "DISPLAY S."),
    (
        "Data",
        "`REPORT SECTION` ([Report Writer](#report-writer))",
        "yn",
        REPORT,
        "OPEN OUTPUT F INITIATE R1 GENERATE G1 TERMINATE R1 CLOSE F.",
        LINE,
        "FD F REPORT R1.",
    ),
    (
        "Statements",
        "`MOVE`, `MOVE CORRESPONDING`, reference modification",
        "yy",
        N + "\n01 G1.\n05 X PIC 9.\n01 G2.\n05 X PIC 99.",
        "MOVE T (1:2) TO T. MOVE CORRESPONDING G1 TO G2. MOVE 'Z' TO T (3:1).",
    ),
    (
        "Statements",
        '`MOVE` of a text literal that is no whole number, such as `"3.5"`, to a `DISPLAY` number. Refused: a literal that begins with `$` or holds only spaces',
        "yn",
        N,
        "MOVE '3.5' TO N.",
    ),
    (
        "Statements",
        "`ADD`, `SUBTRACT`, `MULTIPLY`, `DIVIDE`, `COMPUTE`, with `ROUNDED` and `ON SIZE ERROR`",
        "yy",
        N,
        "ADD 1 TO N. SUBTRACT 1 FROM N. MULTIPLY 2 BY N. DIVIDE N BY M GIVING N REMAINDER M. COMPUTE N ROUNDED = N * 1.5 ON SIZE ERROR DISPLAY 'E' END-COMPUTE.",
    ),
    ("Statements", "A calculation with several results that share bytes with what it reads", "nn", N + "\n01 R REDEFINES N PIC 9(4).", "COMPUTE R M = N + 1."),
    ("Statements", "`ON SIZE ERROR` with several receiving fields", "yy", N, "ADD 1 TO N M ON SIZE ERROR DISPLAY 'E' END-ADD."),
    (
        "Statements",
        "`ON SIZE ERROR` on an edited field, without a floating `$`",
        "yy",
        N + "\n01 E PIC ZZ9.9.",
        "COMPUTE E = N * M ON SIZE ERROR DISPLAY 'E' END-COMPUTE.",
    ),
    ("Statements", "A receiving field that is also an operand of `COMPUTE A B = ...` or `... GIVING A B`", "yy", N, "COMPUTE N M = N + M."),
    ("Statements", "Power with a small whole exponent (`N ** 2`)", "yy", N, "COMPUTE N = M ** 2."),
    ("Statements", "Power with a variable exponent (`N ** M`)", "yy", N, "COMPUTE N = N ** M."),
    ("Statements", "Division inside a condition", "yn", N, "IF N / M > 2 DISPLAY 'X'."),
    (
        "Statements",
        "Division in the argument of a function, without `ON SIZE ERROR` in the same statement",
        "yn",
        N,
        "COMPUTE N = FUNCTION SQRT (N / (M + 1)). IF FUNCTION ABS (N / M) > 2 DISPLAY N.",
    ),
    (
        "Statements",
        "`IF`, `EVALUATE` (with `ALSO`, `THRU`, `TRUE`), abbreviated conditions, class conditions",
        "yy",
        N,
        "IF N = 1 OR 5 DISPLAY 'A'. IF T IS NUMERIC DISPLAY 'N'. EVALUATE N ALSO TRUE WHEN 1 THRU 6 ALSO M = 2 DISPLAY 'B' WHEN OTHER CONTINUE END-EVALUATE.",
    ),
    (
        "Statements",
        "`PERFORM` (`TIMES`, `UNTIL`, `VARYING ... AFTER`, `THRU`, inline)",
        "yy",
        N,
        "PERFORM P1 THRU P2 2 TIMES. PERFORM VARYING N FROM 1 BY 1 UNTIL N > 2 CONTINUE END-PERFORM. PERFORM P1 VARYING N FROM 1 BY 1 UNTIL N > 2 AFTER M FROM 1 BY 1 UNTIL M > 2. STOP RUN.\nP1. DISPLAY N.\nP2. EXIT.",
    ),
    (
        "Statements",
        "`GO TO`, `GO TO ... DEPENDING ON`, `EXIT PARAGRAPH`, `EXIT PERFORM`, `NEXT SENTENCE`",
        "yy",
        N,
        "IF N = 9 NEXT SENTENCE ELSE DISPLAY 'A'. PERFORM 2 TIMES EXIT PERFORM END-PERFORM. GO TO P1 P2 DEPENDING ON M.\nP1. EXIT PARAGRAPH.\nP2. GO TO P3.\nP3. DISPLAY 'C'.",
    ),
    ("Statements", "`ALTER` of a paragraph that is a single `GO TO`", "yy", N, "ALTER P1 TO PROCEED TO P2.\nP1. GO TO P2.\nP2. STOP RUN."),
    (
        "Statements",
        "`SEARCH`, `SEARCH ALL`",
        "yy",
        KEYED,
        "SET I TO 1. SEARCH E AT END DISPLAY 'NO' WHEN EK (I) = 3 DISPLAY 'YES' END-SEARCH. SEARCH ALL E WHEN EK (I) = 3 DISPLAY 'YES' END-SEARCH.",
    ),
    (
        "Statements",
        "`STRING`, `UNSTRING`, `INSPECT`, `INITIALIZE`, `SET`",
        "yy",
        TAB,
        "STRING 'A' DELIMITED BY SIZE T DELIMITED BY ' ' INTO T2. UNSTRING T DELIMITED BY ' ' INTO T2 T3. INSPECT T TALLYING N FOR ALL 'A' REPLACING ALL 'A' BY 'B'. INITIALIZE TB. SET I UP BY 1.",
        "",
        "",
        "01 T2 PIC X(20).\n01 T3 PIC X(5).",
    ),
    (
        "Statements",
        "`ACCEPT` from the keyboard, `DATE`, `DAY`, `TIME`, `DAY-OF-WEEK`",
        "yy",
        "01 D PIC 9(8).\n01 E PIC X(8).",
        "ACCEPT E. ACCEPT D FROM DATE YYYYMMDD. ACCEPT D FROM DAY. ACCEPT D FROM TIME. ACCEPT D FROM DAY-OF-WEEK.",
    ),
    ("Statements", "`DISPLAY ... AT`, `ACCEPT ... AT` (full screen, [experimental](full-screens.md))", "yn", N, "DISPLAY 'X' AT 0101. ACCEPT N LINE 2 COL 3."),
    ("Statements", "`CALL` of a missing program, `ON EXCEPTION`", "yy", N, "CALL 'NOSUCH' USING N ON EXCEPTION DISPLAY 'E' END-CALL."),
    ("Statements", "`CALL` of a nested program", "yy", N, TWO.replace("END PROGRAM DOC.\n", "") + "\nEND PROGRAM DOC."),
    ("Statements", "`CALL` of a second program in the same file, with `END PROGRAM`", "yy", N, TWO),
    (
        "Statements",
        "`CALL` with arguments that share bytes, when the called program reads one after it writes the other",
        "nn",
        N + "\n01 X.\n05 X1 PIC 9(4) VALUE 1.",
        SHARED,
    ),
    (
        "Statements",
        "`CALL` of a translated program with an `EXTERNAL` record as argument",
        "nn",
        "01 X EXTERNAL.\n05 N PIC 9(4).",
        TWO.replace("USING N.", "USING X."),
    ),
    ("Statements", '`CALL "SYSTEM"` with one command', "yn", N, "CALL 'SYSTEM' USING T."),
    (
        "Statements",
        "`CALL` of `CBL_CHECK_FILE_EXIST`",
        "yn",
        "01 A PIC X(16).",
        "CALL 'CBL_CHECK_FILE_EXIST' USING 'F.DAT' A.",
    ),
    (
        "Statements",
        "`SET ENVIRONMENT`, `DISPLAY UPON ENVIRONMENT-NAME` then `ENVIRONMENT-VALUE`. Refused: a name that begins with `COB`",
        "yn",
        N,
        "SET ENVIRONMENT 'A' TO T. DISPLAY 'B' UPON ENVIRONMENT-NAME. DISPLAY T UPON ENVIRONMENT-VALUE.",
    ),
    (
        "Statements",
        "`STRING` into one of its own sources, `UNSTRING` whose last receiving field is its source",
        "yn",
        N,
        "STRING 'X' T DELIMITED BY SIZE INTO T. UNSTRING T DELIMITED BY 'B' INTO N T.",
    ),
    (
        "Statements",
        "`WHEN` with `AND` and `OR` between the relations of one subject",
        "yn",
        N,
        "EVALUATE N WHEN > 1 AND < 4 OR = 9 DISPLAY 'A' END-EVALUATE.",
    ),
    ("Statements", "`CALL` of another system routine (most `CBL_` and `C$` names)", "nn", N, "CALL 'CBL_OR' USING N M."),
    ("Statements", "`ALLOCATE`, `FREE`", "nn", "01 A PIC X(5) BASED.", "ALLOCATE A."),
    ("Statements", "`JSON`, `XML`", "nn", N + "\n01 G.\n05 V PIC X.", "JSON GENERATE T FROM G."),
    (
        "Functions",
        "`LENGTH`, `UPPER-CASE`, `LOWER-CASE`, `REVERSE`, `TRIM`, `NUMVAL`, `NUMVAL-C`, `ORD`, `CURRENT-DATE`",
        "yy",
        N + "\n01 D PIC X(21).",
        "MOVE FUNCTION UPPER-CASE (T) TO T. MOVE FUNCTION LOWER-CASE (T) TO T. MOVE FUNCTION REVERSE (T) TO T. MOVE FUNCTION TRIM (T) TO T. COMPUTE N = FUNCTION NUMVAL (T). COMPUTE N = FUNCTION NUMVAL-C (T). COMPUTE N = FUNCTION ORD (T (1:1)). COMPUTE N = FUNCTION LENGTH (T). MOVE FUNCTION CURRENT-DATE TO D.",
    ),
    (
        "Functions",
        "`MOD`, `REM`, `ABS`, `INTEGER`, `INTEGER-PART`, `MAX`, `MIN` of numbers",
        "yy",
        N,
        "COMPUTE N = FUNCTION MOD (N M). COMPUTE N = FUNCTION REM (N M). COMPUTE N = FUNCTION ABS (N). COMPUTE N = FUNCTION INTEGER (N). COMPUTE N = FUNCTION INTEGER-PART (N). COMPUTE N = FUNCTION MAX (N M). COMPUTE N = FUNCTION MIN (N M).",
    ),
    (
        "Functions",
        "`INTEGER-OF-DATE`, `DATE-OF-INTEGER`",
        "yy",
        "01 D PIC 9(8) VALUE 20261225.",
        "COMPUTE D = FUNCTION INTEGER-OF-DATE (D). COMPUTE D = FUNCTION DATE-OF-INTEGER (D).",
    ),
    (
        "Functions",
        "`TRIM` of a number in `DISPLAY`, `MOVE` or `STRING`; of a binary or packed number, in `DISPLAY` only, and the program stops if its first or last byte is a space",
        "yn",
        N + "\n01 A PIC S9(3)V9.\n01 B PIC 9(4) COMP.",
        "DISPLAY FUNCTION TRIM (A) FUNCTION TRIM (B). MOVE FUNCTION TRIM (A) TO T. STRING FUNCTION TRIM (A) DELIMITED BY SIZE INTO T.",
    ),
    ("Functions", "`CONCATENATE` of whole numbers, and of other numbers outside IBM mode", "yy", N, "MOVE FUNCTION CONCATENATE (N M) TO T."),
    ("Functions", "`SQRT`, `INTEGER-OF-DAY`", "yy", N, "COMPUTE N = FUNCTION SQRT (N)."),
    (
        "Functions",
        "`DAY-OF-INTEGER`",
        "yn",
        N,
        "DISPLAY FUNCTION DAY-OF-INTEGER (N).",
    ),
    ("Functions", "Functions of whole numbers inside a larger expression", "yy", N, "COMPUTE N = FUNCTION ABS (N) + 1."),
    (
        "Functions",
        "`NUMVAL` of a whole number inside a larger expression without division; with decimals, the IBM version stops",
        "yy",
        N,
        "COMPUTE N = FUNCTION NUMVAL (T) + 1.",
    ),
    ("Functions", "Most functions of decimal numbers inside a larger expression", "yy", N, "COMPUTE N = FUNCTION SQRT (N) + 1."),
    ("Functions", "`SUM`, `RANGE`, `MIDRANGE`, `PI`, `E`", "yn", N, "COMPUTE N = FUNCTION SUM (N M) + FUNCTION RANGE (N M)."),
    (
        "Functions",
        "`EXP`, `EXP10`, `LOG`, `LOG10`, `SIN`, `COS`, `TAN`, `ASIN`, `ACOS`, `ATAN`, except in `DISPLAY` (0 where there is no value, like `LOG` of 0, as in GnuCOBOL; stops when the last of the 96 digits is not sure)",
        "yn",
        N,
        "COMPUTE N = FUNCTION EXP (N) * FUNCTION SIN (N / 3).",
    ),
    ("Functions", "Other functions: `FACTORIAL`, `ANNUITY`, `VARIANCE`...", "nn", N, "COMPUTE N = FUNCTION FACTORIAL (N)."),
    ("Files", "Record sequential files", "yy", FS, "OPEN OUTPUT F. WRITE R. CLOSE F. OPEN INPUT F. READ F AT END DISPLAY 'E' END-READ. CLOSE F.", SEQ, FD),
    ("Files", "Line sequential files", "yy", "", "OPEN OUTPUT F. WRITE R. CLOSE F.", LINE, FD),
    (
        "Files",
        "Indexed files, alternate keys with duplicates, `START`, `READ NEXT`, `REWRITE`, `DELETE`",
        "yy",
        FS,
        "OPEN I-O F. READ F KEY IS A. START F KEY >= K. READ F NEXT AT END CONTINUE END-READ. REWRITE R. DELETE F. CLOSE F.",
        IDX,
        FD,
    ),
    (
        "Files",
        "Indexed files with records of several sizes, when every `WRITE` and `REWRITE` names a record of the largest size",
        "yn",
        FS,
        "OPEN I-O F. READ F KEY IS K. REWRITE R. WRITE R. CLOSE F.",
        IDX,
        FD + "\n01 R2 PIC X(6).",
    ),
    (
        "Files",
        "`DECLARATIVES` with `USE AFTER ERROR`",
        "yy",
        "",
        "DECLARATIVES.\nD1 SECTION. USE AFTER ERROR PROCEDURE ON F.\nD2. DISPLAY 'E'.\nEND DECLARATIVES.\nM1 SECTION.\nM2. OPEN INPUT F.",
        SEQ,
        FD,
        FS,
    ),
    ("Files", "Relative files with records of one size. Refused: `OPEN EXTEND`, `READ PREVIOUS`", "yy", "", "OPEN INPUT F. CLOSE F.", REL, FD),
    (
        "Files",
        "`WRITE ... ADVANCING` lines or `PAGE`",
        "yy",
        "",
        "OPEN OUTPUT F. WRITE R AFTER ADVANCING 2 LINES. WRITE R AFTER ADVANCING PAGE. CLOSE F.",
        SEQ.replace(" FILE STATUS IS FS", ""),
        FD,
    ),
    (
        "Files",
        "`LINAGE` with numbers, `LINAGE-COUNTER`, `WRITE ... AT END-OF-PAGE`. Refused: sizes given by a field, a program that sets `LINAGE-COUNTER`, `DECLARATIVES` in the same program",
        "yn",
        "",
        "OPEN OUTPUT F. WRITE R AFTER 1 AT END-OF-PAGE DISPLAY 'P' END-WRITE. CLOSE F.",
        SEQ.replace(" FILE STATUS IS FS", ""),
        FD.replace("FD F.", "FD F LINAGE IS 60 LINES."),
    ),
    (
        "Files",
        "`SORT` with `USING`, `GIVING`, `INPUT PROCEDURE`, `OUTPUT PROCEDURE`",
        "yy",
        "01 EOF PIC 9.",
        "SORT S ON ASCENDING KEY SK USING F GIVING G. SORT S ON DESCENDING KEY SK INPUT PROCEDURE P1 OUTPUT PROCEDURE P2. STOP RUN.\nP1. MOVE 'A' TO SR. RELEASE SR.\nP2. RETURN S AT END MOVE 1 TO EOF END-RETURN.",
        SORT,
        SFD,
    ),
    (
        "Files",
        "`SORT` with indexed files",
        "yn",
        "",
        "SORT S ON ASCENDING KEY SK USING F GIVING G. STOP RUN.",
        SORT.replace("'F.DAT'.", "'F.DAT' ORGANIZATION INDEXED RECORD KEY FK."),
        SFD.replace("01 R PIC X(10).", "01 R.\n05 FK PIC X(4).\n05 FILLER PIC X(6)."),
    ),
    (
        "Files",
        "`MERGE`",
        "yy",
        "",
        "MERGE S ON ASCENDING KEY SK USING F G GIVING H. STOP RUN.",
        SORT + "\nSELECT H ASSIGN TO 'H.DAT'.",
        SFD + "\nFD H.\n01 HR PIC X(10).",
    ),
    ("Files", "`SORT` of a table in memory", "yy", TAB, "SORT E ON ASCENDING KEY E."),
    (
        "Files",
        "`SORT` of a table without `KEY`: the first key of its `OCCURS`, or the whole entry",
        "yn",
        KEYED,
        "SORT E.",
    ),
    (
        "Outside",
        "`EXEC SQL` with host variables, cursors, `WHENEVER`",
        "yy",
        SQLCA,
        "EXEC SQL SELECT COUNT(*) INTO :H FROM T END-EXEC. EXEC SQL DECLARE C1 CURSOR FOR SELECT A FROM T END-EXEC. EXEC SQL OPEN C1 END-EXEC. EXEC SQL FETCH C1 INTO :H END-EXEC. EXEC SQL CLOSE C1 END-EXEC.",
    ),
    ("Outside", "Dynamic SQL with descriptors, rowsets", "nn", SQLCA, "EXEC SQL DESCRIBE S1 INTO :SQLDA END-EXEC."),
    (
        "Outside",
        "`EXEC CICS` (`SEND`, `RECEIVE`, `READ`, `WRITE`, `LINK`, `RETURN`...)",
        "ny",
        "01 A PIC X(8).\n01 RC PIC S9(8) COMP.",
        "EXEC CICS READ FILE('F') INTO(A) RIDFLD(A) RESP(RC) END-EXEC. EXEC CICS RETURN END-EXEC.",
    ),
    (
        "Outside",
        "`EXEC CICS` with `SET(ADDRESS OF ...)`",
        "ny",
        "01 A PIC X(8).\nLINKAGE SECTION.\n01 L PIC X(8).",
        "EXEC CICS READ FILE('F') SET(ADDRESS OF L) RIDFLD(A) END-EXEC.",
    ),
    ("Outside", "`EXEC DLI` (IMS)", "nn", N, "EXEC DLI GU END-EXEC."),
]


def source(data, proc, select="", fd="", more=""):
    out = ["IDENTIFICATION DIVISION.", "PROGRAM-ID. DOC."]
    if select.startswith("SPECIAL-NAMES"):
        out += ["ENVIRONMENT DIVISION.", "CONFIGURATION SECTION."] + select.split("\n")
    elif select:
        out += ["ENVIRONMENT DIVISION.", "INPUT-OUTPUT SECTION.", "FILE-CONTROL."] + select.split("\n")
    out.append("DATA DIVISION.")
    if fd:
        out += ["FILE SECTION."] + fd.split("\n")
    out += ["WORKING-STORAGE SECTION."] + more.split("\n") + data.split("\n") + ["PROCEDURE DIVISION."]
    if not proc.startswith("DECLARATIVES"):
        out.append("MAIN-P.")
    text = "\n".join(x if x[:4] in ("P1. ", "P2. ", "P3. ") else "    " + x for x in proc.split("\n"))
    return "       >>SOURCE FORMAT FREE\n" + "\n".join(out) + "\n" + text + ("\n" if "END PROGRAM" in proc else "\n    STOP RUN.\n")


def run(job: tuple[Path, tuple, bool, argparse.Namespace, str]) -> tuple[int, str]:
    """Translate one program, as a user does."""
    root, (_, _, _, data, proc, *rest), ibm, options, cargo = job
    with tempfile.TemporaryDirectory() as t:
        file = Path(t) / "DOC.cbl"
        file.write_text(source(data, proc, *rest))
        command = [sys.executable, "-m", "cobolean", str(file), "-o", f"{t}/out", "--target", options.target]
        command += ["--ibm", "COMPAT"] * ibm + ["--prove"] * options.prove
        # one build folder for all the Rust programs, so that the library is compiled once
        r = subprocess.run(command, capture_output=True, text=True, cwd=root, env={**os.environ, "CARGO_TARGET_DIR": cargo})
        return r.returncode, r.stdout + r.stderr


def report(construct: tuple, results: tuple[tuple[int, str], tuple[int, str]], table: bool) -> bool:
    """Print one construct. Returns whether it is as documented."""
    got = "".join({0: "y", 2: "n"}.get(code, "!") for code, _ in results)
    ok = got == construct[2]
    if table:
        print(f"| {construct[0]} | {construct[1]} | {got[0]} | {got[1]} |")
        return ok
    print("ok  " if ok else "DIFF", got, construct[2], construct[1][:70])
    if not ok:
        for _, text in results:
            print("       ", text.strip().replace("\n", "\n        ")[:500])
    return ok


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("repository", type=Path)
    a.add_argument("--target", choices=["python", "java", "rust"], default="python")
    a.add_argument("--prove", action="store_true")
    a.add_argument("--table", action="store_true")
    o = a.parse_args()
    with tempfile.TemporaryDirectory() as cargo:
        jobs = [(o.repository.resolve(), c, ibm, o, cargo) for c in C for ibm in (False, True)]
        first = [run(jobs[0])]  # alone: it compiles the Lean model and the libraries for the others
        with ThreadPoolExecutor(4) as x:
            results = first + list(x.map(run, jobs[1:]))
    bad = sum(not report(c, pair, o.table) for c, *pair in zip(C, results[::2], results[1::2], strict=True))
    print(f"{len(C)} constructs, {bad} different from the documentation", file=sys.stderr)
    return int(bad > 0)


if __name__ == "__main__":
    sys.exit(main())
