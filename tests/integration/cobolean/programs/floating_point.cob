       IDENTIFICATION DIVISION.
       PROGRAM-ID. FLOATS.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 D COMP-2 VALUE 1.5.
       01 F COMP-1 VALUE -2.25.
       01 G.
          05 T COMP-2 OCCURS 3.
          05 X PIC X(8) VALUE "ABCDEFGH".
       01 N PIC S9(5)V99 VALUE 12.34.
       01 E PIC Z(5)9.99-.
       01 I PIC 9(3).
       01 P COMP-2.
       88 IS-TEN VALUE 10.
       PROCEDURE DIVISION.
           DISPLAY D " " F.
           COMPUTE D = N / 3.
           DISPLAY D.
           MOVE D TO E DISPLAY E.
           MOVE 0.1 TO F ADD F TO D. DISPLAY D.
           PERFORM VARYING I FROM 1 BY 1 UNTIL I > 3
             COMPUTE T(I) ROUNDED = I / 7
             DISPLAY T(I)
           END-PERFORM.
           PERFORM VARYING P FROM 0 BY 0.1 UNTIL P >= 1
             DISPLAY P
           END-PERFORM.
           MOVE 10 TO P IF IS-TEN DISPLAY "TEN".
           IF D > N DISPLAY "GT" ELSE DISPLAY "LE".
           IF F = 0.1 DISPLAY "EQ".
           DISPLAY FUNCTION LENGTH(D) LENGTH OF F.
           INITIALIZE G DISPLAY T(2) X.
           COMPUTE D = FUNCTION MAX(P F). DISPLAY D.
           COMPUTE D = FUNCTION MIN(P F 0.05) + FUNCTION SQRT(N / P).
           DISPLAY D.
           EVALUATE F WHEN 0 THRU 0.1 DISPLAY "LOW" WHEN OTHER
             DISPLAY "HIGH" END-EVALUATE.
           IF F * 10 = 1 DISPLAY "ONE" ELSE DISPLAY "NOT QUITE".
           STOP RUN.
