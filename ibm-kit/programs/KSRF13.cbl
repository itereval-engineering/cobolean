       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF13.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA13.
           SELECT FB ASSIGN TO FICB13 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC13.
           SELECT FX ASSIGN TO FICD13.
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
           DISPLAY '*START KSRF13'.
           OPEN OUTPUT FA.
           MOVE 'xB' TO CA-A.
           MOVE -797 TO CB-A.
           MOVE -3 TO CC-A.
           MOVE 90.2 TO CD-A.
           MOVE 96 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE 'zB' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 9762 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'Bb' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 9999 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE 'bB' TO CA-A.
           MOVE 264 TO CB-A.
           MOVE -9841 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'ZY' TO CA-A.
           MOVE -302 TO CB-A.
           MOVE 3413 TO CC-A.
           MOVE -129.7 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'Ab' TO CA-A.
           MOVE 266 TO CB-A.
           MOVE 1376 TO CC-A.
           MOVE -622.6 TO CD-A.
           MOVE 38 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE 'Ab' TO CA-A.
           MOVE 6 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 998.5 TO CD-A.
           MOVE 17 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'zZ' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE -8244 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 48 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE '*a' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 4766 TO CC-A.
           MOVE 208.6 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE '9A' TO CA-A.
           MOVE 410 TO CB-A.
           MOVE 9999 TO CC-A.
           MOVE 2.5 TO CD-A.
           MOVE 38 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'CB' TO CA-A.
           MOVE 4 TO CB-A.
           MOVE -1716 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 35 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE '*B' TO CA-A.
           MOVE 265 TO CB-A.
           MOVE -7077 TO CC-A.
           MOVE 999.9 TO CD-A.
           MOVE 52 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CA-S ON DESCENDING KEY CD-S
           WITH DUPLICATES IN ORDER
           INPUT PROCEDURE IS PAR-1
           OUTPUT PROCEDURE IS PAR-2.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0157 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0157 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0158 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0158 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0159 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0159 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0160 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0160 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0161 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0161 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0162 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0162 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0163 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0163 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0164 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0164 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0165 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0165 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0166 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0166 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0167 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0167 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0168 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0168 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0169 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0169 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF13'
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
