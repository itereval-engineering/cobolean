       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF14.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA14.
           SELECT FB ASSIGN TO FICB14 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC14.
           SELECT FX ASSIGN TO FICD14.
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
           DISPLAY '*START KSRF14'.
           OPEN OUTPUT FA.
           MOVE 'bb' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 64 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE 'BA' TO CA-A.
           MOVE 100 TO CB-A.
           MOVE -8688 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 46 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE '1a' TO CA-A.
           MOVE 6 TO CB-A.
           MOVE 2816 TO CC-A.
           MOVE -368.1 TO CD-A.
           MOVE 10 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE 'Yb' TO CA-A.
           MOVE 9 TO CB-A.
           MOVE 4545 TO CC-A.
           MOVE 2.2 TO CD-A.
           MOVE 15 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'xZ' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 564.3 TO CD-A.
           MOVE 81 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'ZY' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE -6606 TO CC-A.
           MOVE -727.6 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON DESCENDING KEY CD-S ON DESCENDING KEY CA-S ON
               DESCENDING KEY CE-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FC.
           OPEN OUTPUT FA.
           MOVE 'XY' TO CA-A.
           MOVE 9 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 151.1 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'ZB' TO CA-A.
           MOVE 963 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE -659.1 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'Cc' TO CA-A.
           MOVE -100 TO CB-A.
           MOVE 5538 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'cX' TO CA-A.
           MOVE -988 TO CB-A.
           MOVE -7 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 91 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'cc' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 592 TO CC-A.
           MOVE 243.7 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE '0c' TO CA-A.
           MOVE -821 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE -80.5 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON DESCENDING KEY CD-S ON DESCENDING KEY CA-S ON
               DESCENDING KEY CE-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FX.
           MERGE FM ON DESCENDING KEY CD-M ON DESCENDING KEY CA-M ON
               DESCENDING KEY CE-M
           USING FC FX GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0170 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0170 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0171 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0171 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0172 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0172 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0173 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0173 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0174 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0174 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0175 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0175 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0176 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0176 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0177 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0177 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0178 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0178 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0179 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0179 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0180 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0180 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0181 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0181 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0182 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0182 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF14'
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
