       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF16.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA16.
           SELECT FB ASSIGN TO FICB16 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC16.
           SELECT FX ASSIGN TO FICD16.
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
           DISPLAY '*START KSRF16'.
           OPEN OUTPUT FA.
           MOVE '9Z' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 7414 TO CC-A.
           MOVE 748.1 TO CD-A.
           MOVE 53 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE 'bC' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE -7942 TO CC-A.
           MOVE 128.0 TO CD-A.
           MOVE 7 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'aY' TO CA-A.
           MOVE -757 TO CB-A.
           MOVE -2752 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '*a' TO CA-A.
           MOVE 8 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 0.9 TO CD-A.
           MOVE 50 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE '8B' TO CA-A.
           MOVE -865 TO CB-A.
           MOVE 4047 TO CC-A.
           MOVE 72.4 TO CD-A.
           MOVE 9 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'Aa' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 67 TO CC-A.
           MOVE -934.2 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE '*Y' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE -0.2 TO CD-A.
           MOVE 8 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'yZ' TO CA-A.
           MOVE 999 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE '*B' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'zY' TO CA-A.
           MOVE 88 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 694.7 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE '0Y' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE '*Y' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.6 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON DESCENDING KEY CE-S ON ASCENDING KEY CD-S ON
               DESCENDING KEY CA-S
           WITH DUPLICATES IN ORDER
           INPUT PROCEDURE IS PAR-1
           OUTPUT PROCEDURE IS PAR-2.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0196 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0196 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0197 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0197 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0198 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0198 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0199 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0199 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0200 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0200 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0201 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0201 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0202 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0202 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0203 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0203 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0204 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0204 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0205 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0205 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0206 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0206 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0207 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0207 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0208 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0208 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF16'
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
