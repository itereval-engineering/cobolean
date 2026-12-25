       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSEQ01.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FQ ASSIGN TO FICQ1 FILE STATUS IS SQ.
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
           DISPLAY '*START KSEQ01'.
           OPEN OUTPUT FQ.
           DISPLAY 'SEQ0001 ' SQ.
           MOVE ')zYT3' TO TQ.
           MOVE -0.33 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0002 ' SQ.
           MOVE 's,rSS' TO TQ.
           MOVE 0.00 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0003 ' SQ.
           MOVE 'KVg_d' TO TQ.
           MOVE -367.28 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0004 ' SQ.
           CLOSE FQ.
           OPEN EXTEND FQ.
           DISPLAY 'SEQ0005 ' SQ.
           MOVE '.wsTc' TO TQ.
           MOVE -418.76 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0006 ' SQ.
           CLOSE FQ.
           DISPLAY 'SEQ0007 ' SQ.
           OPEN INPUT FQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0008 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0008 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0009 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0009 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0010 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0010 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0011 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0011 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0012 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0012 ' SQ END-IF.
           WRITE EQ.
           DISPLAY 'SEQ0013 ' SQ.
           CLOSE FQ.
           OPEN I-O FQ.
           DISPLAY 'SEQ0014 ' SQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0015 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0015 ' SQ END-IF.
           MOVE 'J2%Xp' TO TQ.
           ADD 1 TO NQ.
           REWRITE EQ.
           DISPLAY 'SEQ0016 ' SQ.
           REWRITE EQ.
           DISPLAY 'SEQ0017 ' SQ.
           CLOSE FQ.
           CLOSE FQ.
           DISPLAY 'SEQ0018 ' SQ.
           OPEN INPUT FQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0019 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0019 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0020 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0020 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0021 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0021 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0022 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0022 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0023 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0023 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0024 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0024 ' SQ END-IF.
           OPEN INPUT FQ.
           DISPLAY 'SEQ0025 ' SQ.
           CLOSE FQ.
           DISPLAY '*END KSEQ01'
           STOP RUN.
