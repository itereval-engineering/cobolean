       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF10.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA10.
           SELECT FB ASSIGN TO FICB10 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC10.
           SELECT FX ASSIGN TO FICD10.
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
           DISPLAY '*START KSRF10'.
           OPEN OUTPUT FA.
           MOVE '1b' TO CA-A.
           MOVE -73 TO CB-A.
           MOVE -2465 TO CC-A.
           MOVE -0.7 TO CD-A.
           MOVE 32 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE '1B' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 9947 TO CC-A.
           MOVE 171.3 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'aC' TO CA-A.
           MOVE -911 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '1c' TO CA-A.
           MOVE -307 TO CB-A.
           MOVE -1290 TO CC-A.
           MOVE 999.9 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'BX' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 495 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'AZ' TO CA-A.
           MOVE 340 TO CB-A.
           MOVE 2505 TO CC-A.
           MOVE 999.9 TO CD-A.
           MOVE 80 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE 'yY' TO CA-A.
           MOVE 148 TO CB-A.
           MOVE 7 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE '*Z' TO CA-A.
           MOVE -5 TO CB-A.
           MOVE -2198 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 38 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'YZ' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -7736 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE '0C' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 9999 TO CC-A.
           MOVE -407.6 TO CD-A.
           MOVE 90 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'cB' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 80 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'XZ' TO CA-A.
           MOVE -571 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE -789.6 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON DESCENDING KEY CB-S
           WITH DUPLICATES IN ORDER
           INPUT PROCEDURE IS PAR-1
           OUTPUT PROCEDURE IS PAR-2.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0118 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0118 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0119 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0119 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0120 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0120 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0121 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0121 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0122 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0122 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0123 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0123 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0124 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0124 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0125 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0125 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0126 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0126 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0127 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0127 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0128 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0128 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0129 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0129 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0130 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0130 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF10'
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
