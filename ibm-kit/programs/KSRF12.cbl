       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF12.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA12.
           SELECT FB ASSIGN TO FICB12 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC12.
           SELECT FX ASSIGN TO FICD12.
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
           DISPLAY '*START KSRF12'.
           OPEN OUTPUT FA.
           MOVE 'bC' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 2.0 TO CD-A.
           MOVE 39 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE '-Z' TO CA-A.
           MOVE 999 TO CB-A.
           MOVE -7937 TO CC-A.
           MOVE -753.6 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'aB' TO CA-A.
           MOVE 339 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 90 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE 'ZY' TO CA-A.
           MOVE 610 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE -2.2 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'yY' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 9474 TO CC-A.
           MOVE 157.7 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'CB' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 6362 TO CC-A.
           MOVE 7.0 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE 'YC' TO CA-A.
           MOVE -505 TO CB-A.
           MOVE 5265 TO CC-A.
           MOVE 100.0 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'YA' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -2053 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 3 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'XX' TO CA-A.
           MOVE 48 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'yC' TO CA-A.
           MOVE 987 TO CB-A.
           MOVE 2874 TO CC-A.
           MOVE 669.1 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'zY' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE -999.9 TO CD-A.
           MOVE 77 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'zB' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 4 TO CC-A.
           MOVE 999.9 TO CD-A.
           MOVE 84 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON DESCENDING KEY CB-S ON ASCENDING KEY CC-S ON
               DESCENDING KEY CA-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0144 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0144 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0145 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0145 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0146 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0146 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0147 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0147 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0148 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0148 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0149 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0149 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0150 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0150 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0151 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0151 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0152 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0152 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0153 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0153 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0154 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0154 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0155 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0155 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0156 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0156 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF12'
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
