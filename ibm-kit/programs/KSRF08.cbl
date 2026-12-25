       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF08.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA8.
           SELECT FB ASSIGN TO FICB8 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC8.
           SELECT FX ASSIGN TO FICD8.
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
           DISPLAY '*START KSRF08'.
           OPEN OUTPUT FA.
           MOVE '8B' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 7123 TO CC-A.
           MOVE -206.7 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE '-Y' TO CA-A.
           MOVE 728 TO CB-A.
           MOVE 4542 TO CC-A.
           MOVE 244.2 TO CD-A.
           MOVE 56 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'YA' TO CA-A.
           MOVE 276 TO CB-A.
           MOVE 5925 TO CC-A.
           MOVE -0.5 TO CD-A.
           MOVE 65 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE 'yC' TO CA-A.
           MOVE -231 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 3 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'yA' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE -756.8 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE '-X' TO CA-A.
           MOVE 130 TO CB-A.
           MOVE 3785 TO CC-A.
           MOVE -145.0 TO CD-A.
           MOVE 25 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CB-S ON ASCENDING KEY CC-S ON
               ASCENDING KEY CD-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FC.
           OPEN OUTPUT FA.
           MOVE 'YY' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE -8 TO CC-A.
           MOVE -0.3 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE '-b' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 5294 TO CC-A.
           MOVE 725.2 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'Bc' TO CA-A.
           MOVE 787 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'bB' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -2479 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 84 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'bc' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -8391 TO CC-A.
           MOVE 747.5 TO CD-A.
           MOVE 10 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'cB' TO CA-A.
           MOVE 3 TO CB-A.
           MOVE -140 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CB-S ON ASCENDING KEY CC-S ON
               ASCENDING KEY CD-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FX.
           MERGE FM ON ASCENDING KEY CB-M ON ASCENDING KEY CC-M ON
               ASCENDING KEY CD-M
           USING FC FX GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0092 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0092 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0093 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0093 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0094 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0094 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0095 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0095 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0096 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0096 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0097 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0097 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0098 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0098 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0099 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0099 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0100 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0100 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0101 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0101 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0102 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0102 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0103 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0103 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0104 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0104 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF08'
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
