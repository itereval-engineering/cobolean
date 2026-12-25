       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF05.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA5.
           SELECT FB ASSIGN TO FICB5 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC5.
           SELECT FX ASSIGN TO FICD5.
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
           DISPLAY '*START KSRF05'.
           OPEN OUTPUT FA.
           MOVE '0Z' TO CA-A.
           MOVE -910 TO CB-A.
           MOVE 2306 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 38 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE 'aa' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'bc' TO CA-A.
           MOVE 938 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 45.1 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '1C' TO CA-A.
           MOVE 215 TO CB-A.
           MOVE -61 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'Zc' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -9582 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 42 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'cc' TO CA-A.
           MOVE 963 TO CB-A.
           MOVE -601 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CC-S ON ASCENDING KEY CD-S ON
               DESCENDING KEY CE-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FC.
           OPEN OUTPUT FA.
           MOVE 'Yb' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 7 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE '8Y' TO CA-A.
           MOVE -106 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE -866.9 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'ZZ' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 28 TO CC-A.
           MOVE 295.5 TO CD-A.
           MOVE 42 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'Zc' TO CA-A.
           MOVE 580 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE -283.8 TO CD-A.
           MOVE 90 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'ZZ' TO CA-A.
           MOVE 548 TO CB-A.
           MOVE -1218 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 74 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE '-c' TO CA-A.
           MOVE 811 TO CB-A.
           MOVE -63 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 3 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CC-S ON ASCENDING KEY CD-S ON
               DESCENDING KEY CE-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FX.
           MERGE FM ON ASCENDING KEY CC-M ON ASCENDING KEY CD-M ON
               DESCENDING KEY CE-M
           USING FC FX GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0053 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0053 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0054 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0054 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0055 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0055 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0056 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0056 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0057 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0057 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0058 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0058 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0059 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0059 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0060 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0060 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0061 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0061 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0062 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0062 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0063 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0063 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0064 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0064 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0065 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0065 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF05'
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
