       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF18.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA18.
           SELECT FB ASSIGN TO FICB18 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC18.
           SELECT FX ASSIGN TO FICD18.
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
           DISPLAY '*START KSRF18'.
           OPEN OUTPUT FA.
           MOVE '8a' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 130 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 8 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE '-b' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 5.8 TO CD-A.
           MOVE 8 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'cc' TO CA-A.
           MOVE -231 TO CB-A.
           MOVE 6389 TO CC-A.
           MOVE -820.8 TO CD-A.
           MOVE 28 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '1Z' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 80 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE '1c' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE -3 TO CC-A.
           MOVE 2.0 TO CD-A.
           MOVE 82 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'yc' TO CA-A.
           MOVE -100 TO CB-A.
           MOVE -8 TO CC-A.
           MOVE -811.8 TO CD-A.
           MOVE 54 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE '*a' TO CA-A.
           MOVE 6 TO CB-A.
           MOVE 8 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 90 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'xb' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -1605 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 16 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'AX' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 343.5 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'cC' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE -439.2 TO CD-A.
           MOVE 67 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE '1C' TO CA-A.
           MOVE 994 TO CB-A.
           MOVE 6087 TO CC-A.
           MOVE 737.3 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'yX' TO CA-A.
           MOVE -475 TO CB-A.
           MOVE 6091 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CA-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0222 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0222 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0223 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0223 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0224 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0224 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0225 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0225 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0226 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0226 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0227 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0227 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0228 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0228 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0229 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0229 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0230 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0230 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0231 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0231 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0232 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0232 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0233 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0233 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0234 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0234 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF18'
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
