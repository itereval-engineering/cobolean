       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF09.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA9.
           SELECT FB ASSIGN TO FICB9 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC9.
           SELECT FX ASSIGN TO FICD9.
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
           DISPLAY '*START KSRF09'.
           OPEN OUTPUT FA.
           MOVE 'bc' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 1000 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 7 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE 'aZ' TO CA-A.
           MOVE 606 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE -365.4 TO CD-A.
           MOVE 26 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE '*c' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 91 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '1c' TO CA-A.
           MOVE 336 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'cA' TO CA-A.
           MOVE 596 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 77 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'xY' TO CA-A.
           MOVE 908 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 499.5 TO CD-A.
           MOVE 88 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE '-a' TO CA-A.
           MOVE -999 TO CB-A.
           MOVE -8789 TO CC-A.
           MOVE 999.9 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'AA' TO CA-A.
           MOVE 710 TO CB-A.
           MOVE -9999 TO CC-A.
           MOVE -793.8 TO CD-A.
           MOVE 45 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'xB' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 30 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'AY' TO CA-A.
           MOVE 372 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 98 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE '8a' TO CA-A.
           MOVE 900 TO CB-A.
           MOVE -2582 TO CC-A.
           MOVE -0.9 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'ZC' TO CA-A.
           MOVE 14 TO CB-A.
           MOVE 8815 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 99 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CB-S ON ASCENDING KEY CA-S ON
               DESCENDING KEY CE-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0105 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0105 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0106 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0106 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0107 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0107 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0108 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0108 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0109 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0109 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0110 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0110 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0111 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0111 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0112 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0112 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0113 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0113 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0114 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0114 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0115 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0115 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0116 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0116 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0117 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0117 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF09'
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
