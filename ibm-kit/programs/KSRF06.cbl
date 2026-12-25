       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF06.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA6.
           SELECT FB ASSIGN TO FICB6 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC6.
           SELECT FX ASSIGN TO FICD6.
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
           DISPLAY '*START KSRF06'.
           OPEN OUTPUT FA.
           MOVE '1Z' TO CA-A.
           MOVE 667 TO CB-A.
           MOVE 9307 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 53 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE 'Zb' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 1482 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'AA' TO CA-A.
           MOVE 613 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 598.3 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '8Z' TO CA-A.
           MOVE 674 TO CB-A.
           MOVE -9999 TO CC-A.
           MOVE -100.0 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'aA' TO CA-A.
           MOVE -34 TO CB-A.
           MOVE 8331 TO CC-A.
           MOVE -1.3 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'XY' TO CA-A.
           MOVE 969 TO CB-A.
           MOVE -1000 TO CC-A.
           MOVE -730.2 TO CD-A.
           MOVE 86 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE '0A' TO CA-A.
           MOVE 831 TO CB-A.
           MOVE -1 TO CC-A.
           MOVE -735.5 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'aC' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 9999 TO CC-A.
           MOVE -452.9 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'BX' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 5759 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE '1b' TO CA-A.
           MOVE 933 TO CB-A.
           MOVE -1235 TO CC-A.
           MOVE 999.9 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE '*C' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 8 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'CB' TO CA-A.
           MOVE -2 TO CB-A.
           MOVE -7527 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CC-S ON ASCENDING KEY CD-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0066 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0066 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0067 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0067 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0068 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0068 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0069 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0069 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0070 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0070 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0071 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0071 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0072 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0072 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0073 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0073 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0074 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0074 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0075 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0075 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0076 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0076 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0077 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0077 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0078 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0078 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF06'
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
