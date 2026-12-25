       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSEQ02.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FQ ASSIGN TO FICQ2 FILE STATUS IS SQ.
       DATA DIVISION.
       FILE SECTION.
       FD FQ.
       01 EQ.
           05 TQ PIC X(5).
           05 NQ PIC S9(3)V9(2) COMP-3.
       WORKING-STORAGE SECTION.
       01 SQ PIC XX.
       01 ZQ PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSEQ02'.
           OPEN OUTPUT FQ.
           DISPLAY 'SEQ0026 ' SQ.
           MOVE 'g?pT)' TO TQ.
           MOVE 999.99 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0027 ' SQ.
           MOVE ';,b5b' TO TQ.
           MOVE 891.72 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0028 ' SQ.
           MOVE ':vNt<' TO TQ.
           MOVE 999.99 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0029 ' SQ.
           CLOSE FQ.
           OPEN EXTEND FQ.
           DISPLAY 'SEQ0030 ' SQ.
           MOVE 'zoX<X' TO TQ.
           MOVE -33.01 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0031 ' SQ.
           MOVE 'hVsJn' TO TQ.
           MOVE -577.47 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0032 ' SQ.
           MOVE 'q22eI' TO TQ.
           MOVE 405.51 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0033 ' SQ.
           CLOSE FQ.
           DISPLAY 'SEQ0034 ' SQ.
           OPEN INPUT FQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0035 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0035 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0036 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0036 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0037 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0037 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0038 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0038 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0039 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0039 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0040 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0040 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0041 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0041 ' SQ END-IF.
           WRITE EQ.
           DISPLAY 'SEQ0042 ' SQ.
           CLOSE FQ.
           OPEN I-O FQ.
           DISPLAY 'SEQ0043 ' SQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0044 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0044 ' SQ END-IF.
           MOVE 'ZZ?h:' TO TQ.
           ADD 1 TO NQ.
           REWRITE EQ.
           DISPLAY 'SEQ0045 ' SQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0046 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0046 ' SQ END-IF.
           MOVE 'OoLS(' TO TQ.
           ADD 1 TO NQ.
           REWRITE EQ.
           DISPLAY 'SEQ0047 ' SQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0048 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0048 ' SQ END-IF.
           MOVE 't1p>t' TO TQ.
           ADD 1 TO NQ.
           REWRITE EQ.
           DISPLAY 'SEQ0049 ' SQ.
           REWRITE EQ.
           DISPLAY 'SEQ0050 ' SQ.
           CLOSE FQ.
           CLOSE FQ.
           DISPLAY 'SEQ0051 ' SQ.
           OPEN INPUT FQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0052 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0052 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0053 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0053 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0054 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0054 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0055 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0055 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0056 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0056 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0057 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0057 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0058 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0058 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0059 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0059 ' SQ END-IF.
           OPEN INPUT FQ.
           DISPLAY 'SEQ0060 ' SQ.
           CLOSE FQ.
           DISPLAY '*END KSEQ02'
           STOP RUN.
