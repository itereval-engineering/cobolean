       IDENTIFICATION DIVISION.
       PROGRAM-ID. MAINP.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT F ASSIGN TO 'f.dat' ORGANIZATION SEQUENTIAL
              FILE STATUS IS ST.
           SELECT G ASSIGN TO 'g.dat' ORGANIZATION SEQUENTIAL
              FILE STATUS IS ST.
       DATA DIVISION.
       FILE SECTION.
       FD F RECORD IS VARYING IN SIZE FROM 3 TO 13 CHARACTERS
           DEPENDING ON L.
       01 R.
          05 N PIC 9(3).
          05 T PIC X(2) OCCURS 0 TO 5 DEPENDING ON N.
       FD G.
       01 Q.
          05 M PIC 9(3).
          05 U PIC X(2) OCCURS 0 TO 5 DEPENDING ON M.
       WORKING-STORAGE SECTION.
       01 ST PIC XX.
       01 L PIC 9(3) VALUE 7.
       01 W PIC X(20).
       PROCEDURE DIVISION.
           OPEN OUTPUT F. DISPLAY ST.
           MOVE 5 TO N. MOVE 'aabbccddee' TO R(4:10). MOVE 13 TO L.
           WRITE R. DISPLAY ST.
           MOVE 2 TO N. MOVE 7 TO L. WRITE R. DISPLAY ST.
           MOVE 3 TO N. MOVE 7 TO L. WRITE R. DISPLAY ST.
           MOVE 1 TO N. MOVE 11 TO L. WRITE R. DISPLAY ST.
           CLOSE F.
           OPEN OUTPUT G. DISPLAY ST.
           MOVE 5 TO M. MOVE 'aabbccddee' TO Q(4:10).
           WRITE Q. DISPLAY ST.
           MOVE 2 TO M. WRITE Q. DISPLAY ST.
           MOVE 0 TO M. WRITE Q. DISPLAY ST.
           CLOSE G.
           OPEN INPUT F.
           PERFORM 5 TIMES
           MOVE ALL '-' TO W
           READ F INTO W AT END DISPLAY 'END'
              NOT AT END DISPLAY ST ' ' L ' ' N ' [' R '][' W ']'
           END-READ END-PERFORM. CLOSE F.
           OPEN INPUT G.
           PERFORM 4 TIMES
           READ G AT END DISPLAY 'END'
              NOT AT END DISPLAY ST ' ' M ' [' Q ']'
           END-READ END-PERFORM. CLOSE G.
           STOP RUN.
