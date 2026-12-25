       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSEQ03.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FQ ASSIGN TO FICQ3 FILE STATUS IS SQ.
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
           DISPLAY '*START KSEQ03'.
           OPEN OUTPUT FQ.
           DISPLAY 'SEQ0061 ' SQ.
           MOVE '%_Zgd' TO TQ.
           MOVE -999.99 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0062 ' SQ.
           MOVE 'DS:e ' TO TQ.
           MOVE -653.56 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0063 ' SQ.
           MOVE 'NEb?;' TO TQ.
           MOVE -932.30 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0064 ' SQ.
           MOVE 'rLe_H' TO TQ.
           MOVE -0.01 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0065 ' SQ.
           CLOSE FQ.
           OPEN EXTEND FQ.
           DISPLAY 'SEQ0066 ' SQ.
           MOVE 'yPf*,' TO TQ.
           MOVE 980.82 TO NQ.
           WRITE EQ.
           DISPLAY 'SEQ0067 ' SQ.
           CLOSE FQ.
           DISPLAY 'SEQ0068 ' SQ.
           OPEN INPUT FQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0069 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0069 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0070 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0070 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0071 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0071 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0072 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0072 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0073 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0073 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0074 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0074 ' SQ END-IF.
           WRITE EQ.
           DISPLAY 'SEQ0075 ' SQ.
           CLOSE FQ.
           OPEN I-O FQ.
           DISPLAY 'SEQ0076 ' SQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0077 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0077 ' SQ END-IF.
           MOVE 'FfF Q' TO TQ.
           ADD 1 TO NQ.
           REWRITE EQ.
           DISPLAY 'SEQ0078 ' SQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0079 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0079 ' SQ END-IF.
           MOVE 'p,b5E' TO TQ.
           ADD 1 TO NQ.
           REWRITE EQ.
           DISPLAY 'SEQ0080 ' SQ.
           REWRITE EQ.
           DISPLAY 'SEQ0081 ' SQ.
           CLOSE FQ.
           CLOSE FQ.
           DISPLAY 'SEQ0082 ' SQ.
           OPEN INPUT FQ.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0083 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0083 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0084 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0084 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0085 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0085 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0086 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0086 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0087 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0087 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0088 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0088 ' SQ END-IF.
           READ FQ.
           IF SQ = '00' MOVE NQ TO ZQ DISPLAY 'SEQ0089 ' SQ ' <' TQ '> '
               ZQ ELSE DISPLAY 'SEQ0089 ' SQ END-IF.
           OPEN INPUT FQ.
           DISPLAY 'SEQ0090 ' SQ.
           CLOSE FQ.
           DISPLAY '*END KSEQ03'
           STOP RUN.
