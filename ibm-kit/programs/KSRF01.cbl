       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSRF01.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA1.
           SELECT FB ASSIGN TO FICB1 FILE STATUS IS SB.
           SELECT FC ASSIGN TO FICC1.
           SELECT FX ASSIGN TO FICD1.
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
           DISPLAY '*START KSRF01'.
           OPEN OUTPUT FA.
           MOVE 'Yc' TO CA-A.
           MOVE 2 TO CB-A.
           MOVE 1726 TO CC-A.
           MOVE -100.0 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 1 TO NO-A.
           WRITE REC-A.
           MOVE 'xC' TO CA-A.
           MOVE 4 TO CB-A.
           MOVE 34 TO CC-A.
           MOVE 0.0 TO CD-A.
           MOVE 40 TO CE-A.
           MOVE 2 TO NO-A.
           WRITE REC-A.
           MOVE 'Ac' TO CA-A.
           MOVE 0 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE -335.3 TO CD-A.
           MOVE 5 TO CE-A.
           MOVE 3 TO NO-A.
           WRITE REC-A.
           MOVE 'cb' TO CA-A.
           MOVE 11 TO CB-A.
           MOVE -1985 TO CC-A.
           MOVE 0.2 TO CD-A.
           MOVE 46 TO CE-A.
           MOVE 4 TO NO-A.
           WRITE REC-A.
           MOVE 'CZ' TO CA-A.
           MOVE 15 TO CB-A.
           MOVE -3475 TO CC-A.
           MOVE 145.8 TO CD-A.
           MOVE 16 TO CE-A.
           MOVE 5 TO NO-A.
           WRITE REC-A.
           MOVE 'Ba' TO CA-A.
           MOVE 300 TO CB-A.
           MOVE -7057 TO CC-A.
           MOVE -592.8 TO CD-A.
           MOVE 90 TO CE-A.
           MOVE 6 TO NO-A.
           WRITE REC-A.
           MOVE 'cC' TO CA-A.
           MOVE 419 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE 55.9 TO CD-A.
           MOVE 46 TO CE-A.
           MOVE 7 TO NO-A.
           WRITE REC-A.
           MOVE 'ca' TO CA-A.
           MOVE 936 TO CB-A.
           MOVE -2786 TO CC-A.
           MOVE 652.3 TO CD-A.
           MOVE 10 TO CE-A.
           MOVE 8 TO NO-A.
           WRITE REC-A.
           MOVE 'AB' TO CA-A.
           MOVE 852 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE 764.6 TO CD-A.
           MOVE 22 TO CE-A.
           MOVE 9 TO NO-A.
           WRITE REC-A.
           MOVE 'CC' TO CA-A.
           MOVE -933 TO CB-A.
           MOVE 1 TO CC-A.
           MOVE -834.7 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 10 TO NO-A.
           WRITE REC-A.
           MOVE 'YZ' TO CA-A.
           MOVE 100 TO CB-A.
           MOVE 9999 TO CC-A.
           MOVE 100.0 TO CD-A.
           MOVE 64 TO CE-A.
           MOVE 11 TO NO-A.
           WRITE REC-A.
           MOVE 'aZ' TO CA-A.
           MOVE -205 TO CB-A.
           MOVE 0 TO CC-A.
           MOVE -612.9 TO CD-A.
           MOVE 1 TO CE-A.
           MOVE 12 TO NO-A.
           WRITE REC-A.
           CLOSE FA.
           SORT FS ON DESCENDING KEY CE-S ON DESCENDING KEY CD-S
           WITH DUPLICATES IN ORDER
           INPUT PROCEDURE IS PAR-1
           OUTPUT PROCEDURE IS PAR-2.
           OPEN INPUT FB.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0001 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0001 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0002 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0002 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0003 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0003 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0004 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0004 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0005 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0005 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0006 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0006 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0007 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0007 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0008 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0008 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0009 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0009 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0010 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0010 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0011 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0011 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0012 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0012 ' SB END-IF.
           READ FB.
           IF SB = '00' MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD
           DISPLAY 'SRF0013 ' NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' '
               CE-B
           ELSE DISPLAY 'SRF0013 ' SB END-IF.
           CLOSE FB.
           DISPLAY '*END KSRF01'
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
