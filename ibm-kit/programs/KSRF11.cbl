       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF11.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA11.
           SELECT FB ASSIGN TO FICB11 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC11.
           SELECT FX ASSIGN TO FICD11.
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
           DISPLAY '*START KSRF11'.
           OPEN OUTPUT FA.
           MOVE 'XB' TO CA-A.
           MOVE -4 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 158.8 TO CD-A.
           MOVE 77 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE '1Z' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 70 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'YY' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -2 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '-B' TO CA-A.
           MOVE 565 TO CB-A.
           MOVE 7162 TO CC-A.
           MOVE -961.4 TO CD-A.
           MOVE 96 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE '0b' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 8138 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 62 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'CX' TO CA-A.
           MOVE 834 TO CB-A.
           MOVE 4145 TO CC-A.
           MOVE 265.9 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CC-S ON DESCENDING KEY CE-S ON
               DESCENDING KEY CB-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FC.
           OPEN OUTPUT FA.
           MOVE 'aZ' TO CA-A.
           MOVE 380 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE -177.1 TO CD-A.
           MOVE 77 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE '8C' TO CA-A.
           MOVE -606 TO CB-A.
           MOVE 92 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'Bb' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 9999 TO CC-A.
           MOVE 821.4 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'ZZ' TO CA-A.
           MOVE 932 TO CB-A.
           MOVE -63 TO CC-A.
           MOVE 962.3 TO CD-A.
           MOVE 53 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'YZ' TO CA-A.
           MOVE -124 TO CB-A.
           MOVE -8065 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 92 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE '*A' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -9979 TO CC-A.
           MOVE 415.3 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CC-S ON DESCENDING KEY CE-S ON
               DESCENDING KEY CB-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FX.
           MERGE FM ON ASCENDING KEY CC-M ON DESCENDING KEY CE-M ON
               DESCENDING KEY CB-M
           USING FC FX GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0131 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0131 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0132 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0132 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0133 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0133 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0134 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0134 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0135 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0135 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0136 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0136 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0137 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0137 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0138 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0138 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0139 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0139 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0140 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0140 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0141 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0141 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0142 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0142 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0143 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0143 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF11'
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
