       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF07.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA7.
           SELECT FB ASSIGN TO FICB7 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC7.
           SELECT FX ASSIGN TO FICD7.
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
           DISPLAY '*START KSRF07'.
           OPEN OUTPUT FA.
           MOVE '8B' TO CA-A.
           MOVE -999 TO CB-A.
           MOVE -8946 TO CC-A.
           MOVE -583.8 TO CD-A.
           MOVE 96 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE '9A' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 0.1 TO CD-A.
           MOVE 2 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'BY' TO CA-A.
           MOVE 1 TO CB-A.
           MOVE 217 TO CC-A.
           MOVE -885.2 TO CD-A.
           MOVE 70 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE 'AY' TO CA-A.
           MOVE 790 TO CB-A.
           MOVE 3175 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 37 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE '8a' TO CA-A.
           MOVE 167 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 170.2 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'Ba' TO CA-A.
           MOVE -4 TO CB-A.
           MOVE -8667 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 60 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE 'BZ' TO CA-A.
           MOVE 999 TO CB-A.
           MOVE -3438 TO CC-A.
           MOVE 786.1 TO CD-A.
           MOVE 8 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE '-b' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE -9336 TO CC-A.
           MOVE 999.9 TO CD-A.
           MOVE 0 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'aA' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE -622.9 TO CD-A.
           MOVE 98 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'aC' TO CA-A.
           MOVE 815 TO CB-A.
           MOVE -43 TO CC-A.
           MOVE 999.9 TO CD-A.
           MOVE 56 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'BY' TO CA-A.
           MOVE 6 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 925.3 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'ZB' TO CA-A.
           MOVE 324 TO CB-A.
           MOVE 2 TO CC-A.
           MOVE 77.9 TO CD-A.
           MOVE 3 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON ASCENDING KEY CD-S ON ASCENDING KEY CB-S ON
               DESCENDING KEY CA-S
           WITH DUPLICATES IN ORDER
           INPUT PROCEDURE IS PAR-1
           OUTPUT PROCEDURE IS PAR-2.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0079 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0079 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0080 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0080 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0081 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0081 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0082 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0082 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0083 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0083 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0084 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0084 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0085 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0085 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0086 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0086 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0087 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0087 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0088 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0088 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0089 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0089 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0090 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0090 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0091 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0091 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF07'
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
