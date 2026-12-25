       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF02.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA2.
           SELECT FB ASSIGN TO FICB2 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC2.
           SELECT FX ASSIGN TO FICD2.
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
           DISPLAY '*START KSRF02'.
           OPEN OUTPUT FA.
           MOVE 'cB' TO CA-A.
           MOVE -725 TO CB-A.
           MOVE 9 TO CC-A.
           MOVE -626.8 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE 'aY' TO CA-A.
           MOVE -365 TO CB-A.
           MOVE 5135 TO CC-A.
           MOVE 814.9 TO CD-A.
           MOVE 34 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'ZC' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -4009 TO CC-A.
           MOVE 864.6 TO CD-A.
           MOVE 25 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE '-c' TO CA-A.
           MOVE -859 TO CB-A.
           MOVE -5 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'bb' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE -1999 TO CC-A.
           MOVE 602.9 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'Yb' TO CA-A.
           MOVE 549 TO CB-A.
           MOVE 4057 TO CC-A.
           MOVE 0.8 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CB-S ON ASCENDING KEY CE-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FC.
           OPEN OUTPUT FA.
           MOVE 'bc' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -943 TO CC-A.
           MOVE 1.4 TO CD-A.
           MOVE 30 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'AA' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 9999 TO CC-A.
           MOVE -68.5 TO CD-A.
           MOVE 20 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE '-Z' TO CA-A.
           MOVE 452 TO CB-A.
           MOVE -9999 TO CC-A.
           MOVE -904.3 TO CD-A.
           MOVE 47 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'BC' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 1940 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 39 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'Ca' TO CA-A.
           MOVE 605 TO CB-A.
           MOVE -9464 TO CC-A.
           MOVE 484.1 TO CD-A.
           MOVE 88 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'aY' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE -9999 TO CC-A.
           MOVE 76.0 TO CD-A.
           MOVE 96 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CB-S ON ASCENDING KEY CE-S
           WITH DUPLICATES IN ORDER
           USING FA GIVING FX.
           MERGE FM ON ASCENDING KEY CB-M ON ASCENDING KEY CE-M
           USING FC FX GIVING FB.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0014 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0014 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0015 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0015 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0016 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0016 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0017 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0017 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0018 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0018 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0019 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0019 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0020 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0020 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0021 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0021 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0022 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0022 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0023 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0023 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0024 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0024 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0025 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0025 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0026 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0026 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF02'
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
