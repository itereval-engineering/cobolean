       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF04.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA4.
           SELECT FB ASSIGN TO FICB4 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC4.
           SELECT FX ASSIGN TO FICD4.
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
           DISPLAY '*START KSRF04'.
           OPEN OUTPUT FA.
           MOVE 'Xb' TO CA-A.
           MOVE 6 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 97 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE 'XC' TO CA-A.
           MOVE 882 TO CB-A.
           MOVE 8444 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 4 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE '1b' TO CA-A.
           MOVE 904 TO CB-A.
           MOVE 436 TO CC-A.
           MOVE -3.3 TO CD-A.
           MOVE 53 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '-X' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE -6320 TO CC-A.
           MOVE -423.1 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'Zb' TO CA-A.
           MOVE 224 TO CB-A.
           MOVE 9999 TO CC-A.
           MOVE 727.0 TO CD-A.
           MOVE 59 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE '8c' TO CA-A.
           MOVE 468 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE -999.9 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE '0Y' TO CA-A.
           MOVE 791 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 999.9 TO CD-A.
           MOVE 74 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'bX' TO CA-A.
           MOVE -801 TO CB-A.
           MOVE 1866 TO CC-A.
           MOVE 43.2 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'CZ' TO CA-A.
           MOVE -279 TO CB-A.
           MOVE 4470 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 69 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'xA' TO CA-A.
           MOVE -546 TO CB-A.
           MOVE -42 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 37 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'zc' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -9999 TO CC-A.
           MOVE 58.8 TO CD-A.
           MOVE 25 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE '9Z' TO CA-A.
           MOVE -999 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 821.8 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON DESCENDING KEY CC-S ON ASCENDING KEY CE-S
           WITH DUPLICATES IN ORDER
           INPUT PROCEDURE IS PAR-1
           OUTPUT PROCEDURE IS PAR-2.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0040 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0040 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0041 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0041 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0042 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0042 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0043 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0043 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0044 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0044 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0045 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0045 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0046 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0046 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0047 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0047 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0048 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0048 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0049 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0049 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0050 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0050 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0051 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0051 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0052 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0052 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF04'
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
