       IDENTIFICATION DIVISION.
       PROGRAM-ID. MAINP.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT G ASSIGN TO 'g.dat' ORGANIZATION SEQUENTIAL
              FILE STATUS IS ST.
           SELECT K ASSIGN TO 'k.dat' ORGANIZATION SEQUENTIAL
              FILE STATUS IS ST.
           SELECT X ASSIGN TO 'x.dat' ORGANIZATION LINE SEQUENTIAL
              FILE STATUS IS ST.
           SELECT Y ASSIGN TO 'y.dat' ORGANIZATION SEQUENTIAL
              FILE STATUS IS ST.
       DATA DIVISION.
       FILE SECTION.
       FD G.
       01 Q.
          05 M PIC 9(3).
          05 U PIC X(2) OCCURS 1 TO 5 DEPENDING ON M.
       FD K RECORD CONTAINS 13 CHARACTERS.
       01 KR.
          05 KM PIC 9(3).
          05 KU PIC X(2) OCCURS 1 TO 5 DEPENDING ON KM.
       FD X.
       01 XR.
          05 XM PIC 9(3).
          05 XU PIC X(2) OCCURS 1 TO 5 DEPENDING ON XM.
       FD Y RECORD CONTAINS 2 TO 20 CHARACTERS.
       01 YR.
          05 YM PIC 9(3).
          05 YU PIC X(2) OCCURS 1 TO 5 DEPENDING ON YM.
       01 YS PIC X(4).
       WORKING-STORAGE SECTION.
       01 ST PIC XX.
       01 W PIC X(20).
       01 V PIC X(9).
       01 I PIC 9.
       PROCEDURE DIVISION.
           OPEN OUTPUT G K X Y.
           MOVE 5 TO M KM XM YM.
           MOVE 'aabbccddee' TO Q(4:10) KR(4:10) XR(4:10)
               YR(4:10).
           PERFORM VARYING I FROM 5 BY -1 UNTIL I = 0
           MOVE I TO M KM XM YM
           WRITE Q DISPLAY 'G' ST WRITE KR DISPLAY 'K' ST
           WRITE XR DISPLAY 'X' ST WRITE YR DISPLAY 'Y' ST
           END-PERFORM.
           MOVE 'pqrs' TO YS. WRITE YS. DISPLAY 'Y' ST.
           CLOSE G K X Y.
           OPEN INPUT G K X Y.
           PERFORM 6 TIMES
           MOVE ALL '-' TO W V
           READ G INTO W AT END DISPLAY 'END'
              NOT AT END DISPLAY ST ' ' M ' [' Q '][' W ']'
           END-READ 
           READ K INTO W AT END DISPLAY 'END'
              NOT AT END DISPLAY ST ' ' KM ' [' KR '][' W ']'
           END-READ 
           READ X AT END DISPLAY 'END'
              NOT AT END DISPLAY ST ' ' XM ' [' XR ']'
           END-READ 
           READ Y AT END DISPLAY 'END'
              NOT AT END DISPLAY ST ' [' YS ']'
           END-READ 
           END-PERFORM. CLOSE G K X Y.
           STOP RUN.
