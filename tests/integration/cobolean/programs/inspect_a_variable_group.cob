       IDENTIFICATION DIVISION.
       PROGRAM-ID. MAINP.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 N PIC 9 VALUE 3.
       01 I PIC 9.
       01 C PIC 9(3).
       01 A.
          05 H PIC X(3).
          05 M PIC 9(3).
          05 E OCCURS 1 TO 5 DEPENDING ON N.
             10 X PIC X(2).
             10 D PIC 9(2).
       01 G1.
          05 P1 PIC X(2).
          05 G2.
             10 NG PIC 9.
             10 G3.
                15 TG PIC X OCCURS 1 TO 5 DEPENDING ON NG.
       PROCEDURE DIVISION.
           PERFORM VARYING I FROM 1 BY 1 UNTIL I > 5
           DISPLAY 'I=' I
           PERFORM FG MOVE I TO NG INSPECT G1 REPLACING ALL 'z' BY '#'
           PERFORM SG
           PERFORM FG MOVE I TO NG INSPECT G3 REPLACING ALL 'z' BY '#'
           PERFORM SG
           PERFORM FG MOVE I TO NG INSPECT G1 CONVERTING 'z' TO '#'
           PERFORM SG
           PERFORM FA MOVE I TO N INSPECT A CONVERTING 'z' TO '#'
           PERFORM SA
           PERFORM FA MOVE I TO N INSPECT A REPLACING CHARACTERS BY '7'
           AFTER 'zzzzzz'
           PERFORM SA
           PERFORM FG MOVE I TO NG
           MOVE 0 TO C INSPECT G1 TALLYING C FOR ALL 'z' DISPLAY C
           MOVE 0 TO C INSPECT G3 TALLYING C FOR CHARACTERS DISPLAY C
           END-PERFORM.
           STOP RUN.
       FA. MOVE 5 TO N. MOVE ALL 'z' TO A.
       SA. MOVE 5 TO N. DISPLAY 'A[' A ']'.
       FG. MOVE 5 TO NG. MOVE 'zz' TO P1. MOVE 'zzzzz' TO G3.
       SG. DISPLAY NG. MOVE 5 TO NG. DISPLAY 'G[' G1 ']'.
