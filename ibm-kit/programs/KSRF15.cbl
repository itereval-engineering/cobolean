       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF15.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA15.
           SELECT FB ASSIGN TO FICB15 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC15.
           SELECT FX ASSIGN TO FICD15.
           SELECT FS ASSIGN TO SORTWK1.
           SELECT FM ASSIGN TO SORTWK2.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 REC-A.
           05 CA-A PIC X(2).
           05 CB-A PIC S9(3) COMP-3.
           05 CC-A PIC S9(4) COMP.
           05 CD-A PIC S9(3)V9(1).
           05 CE-A PIC 9(2).
           05 NO-A PIC 9(2).
       FD FB.
       01 REC-B.
           05 CA-B PIC X(2).
           05 CB-B PIC S9(3) COMP-3.
           05 CC-B PIC S9(4) COMP.
           05 CD-B PIC S9(3)V9(1).
           05 CE-B PIC 9(2).
           05 NO-B PIC 9(2).
       FD FC.
       01 REC-C.
           05 CA-C PIC X(2).
           05 CB-C PIC S9(3) COMP-3.
           05 CC-C PIC S9(4) COMP.
           05 CD-C PIC S9(3)V9(1).
           05 CE-C PIC 9(2).
           05 NO-C PIC 9(2).
       FD FX.
       01 REC-D.
           05 CA-D PIC X(2).
           05 CB-D PIC S9(3) COMP-3.
           05 CC-D PIC S9(4) COMP.
           05 CD-D PIC S9(3)V9(1).
           05 CE-D PIC 9(2).
           05 NO-D PIC 9(2).
       SD FS.
       01 REC-S.
           05 CA-S PIC X(2).
           05 CB-S PIC S9(3) COMP-3.
           05 CC-S PIC S9(4) COMP.
           05 CD-S PIC S9(3)V9(1).
           05 CE-S PIC 9(2).
           05 NO-S PIC 9(2).
       SD FM.
       01 REC-M.
           05 CA-M PIC X(2).
           05 CB-M PIC S9(3) COMP-3.
           05 CC-M PIC S9(4) COMP.
           05 CD-M PIC S9(3)V9(1).
           05 CE-M PIC 9(2).
           05 NO-M PIC 9(2).
       WORKING-STORAGE SECTION.
       01 SB PIC XX.
       01 DONE PIC X VALUE 'N'.
       01 VB PIC S9(3) SIGN LEADING SEPARATE.
       01 VC PIC S9(4) SIGN LEADING SEPARATE.
       01 VD PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSRF15'.
           OPEN OUTPUT FA.
           MOVE 'ab' TO CA-A.
           MOVE 709 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 94 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE '9B' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 175.9 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE '9B' TO CA-A.
           MOVE -61 TO CB-A.
           MOVE -5496 TO CC-A.
           MOVE 785.4 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '0C' TO CA-A.
           MOVE -340 TO CB-A.
           MOVE -5145 TO CC-A.
           MOVE -3.4 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'yX' TO CA-A.
           MOVE -846 TO CB-A.
           MOVE 8596 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 91 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE '9a' TO CA-A.
           MOVE 107 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE -537.1 TO CD-A.
           MOVE 5 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE 'BA' TO CA-A.
           MOVE 478 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 80 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'XA' TO CA-A.
           MOVE 3 TO CB-A.
           MOVE -3352 TO CC-A.
           MOVE -212.3 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'YC' TO CA-A.
           MOVE 621 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 110.2 TO CD-A.
           MOVE 4 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE '9C' TO CA-A.
           MOVE -9 TO CB-A.
           MOVE 9999 TO CC-A.
           MOVE 787.6 TO CD-A.
           MOVE 8 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE '0a' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 2.7 TO CD-A.
           MOVE 5 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'AB' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 26 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON DESCENDING KEY CE-S ON ASCENDING KEY CD-S ON
               DESCENDING KEY CA-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0183 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0183 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0184 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0184 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0185 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0185 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0186 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0186 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0187 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0187 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0188 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0188 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0189 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0189 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0190 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0190 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0191 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0191 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0192 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0192 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0193 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0193 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0194 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0194 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0195 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0195 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF15'
           STOP RUN.
       PAR-1.
           OPEN INPUT FA.
           PERFORM UNTIL DONE = 'Y'
           READ FA AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-A TO REC-S
           IF CE-S NOT = 1 RELEASE REC-S END-IF
           END-READ
           END-PERFORM.
           CLOSE FA.
       PAR-2.
           MOVE 'N' TO DONE.
           OPEN OUTPUT FB.
           PERFORM UNTIL DONE = 'Y'
           RETURN FS AT END MOVE 'Y' TO DONE
           NOT AT END
           MOVE REC-S TO REC-B
           ADD 1 TO CB-B
           WRITE REC-B
           END-RETURN
           END-PERFORM.
           CLOSE FB.
