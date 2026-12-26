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
       01 B.
          05 NB PIC 9.
          05 HB PIC X(2).
          05 EB OCCURS 1 TO 5 DEPENDING ON NB.
             10 XB PIC X(2).
             10 DB PIC 9(2).
       01 J.
          05 HJ PIC X(2).
          05 K1 PIC S9(3) COMP-3.
          05 SUBG.
             10 S1 PIC X(2).
             10 S2 PIC 9(2).
             10 NJ PIC 9(2) COMP.
             10 EJ OCCURS 0 TO 5 DEPENDING ON N.
                15 J2 PIC X OCCURS 2.
                15 J3 PIC 9.
       01 G1.
          05 P1 PIC X(2).
          05 G2.
             10 NG PIC 9.
             10 G3.
                15 TG PIC X OCCURS 1 TO 5 DEPENDING ON NG.
       PROCEDURE DIVISION.
           PERFORM VARYING I FROM 0 BY 1 UNTIL I > 4
           DISPLAY 'I=' I
           PERFORM FA MOVE I TO N INITIALIZE A PERFORM SA
           MOVE 5 TO N MOVE ALL 'q' TO J MOVE I TO N INITIALIZE J
           MOVE 5 TO N MOVE 1 TO NJ MOVE 1 TO K1 DISPLAY '[' J ']'
           PERFORM FB MOVE I TO NB INITIALIZE B PERFORM SB
           PERFORM FG MOVE I TO NG ADD 1 TO NG INITIALIZE G3 PERFORM SG
           PERFORM SG
           PERFORM SG
           PERFORM SG
           PERFORM SA
           END-PERFORM.
           STOP RUN.
       FA. MOVE 5 TO N. MOVE ALL 'z' TO A.
       SA. MOVE 5 TO N. DISPLAY 'A[' A ']'.
       FB. MOVE 5 TO NB. MOVE ALL 'z' TO B(2:22).
       SB. DISPLAY NB. MOVE 5 TO NB. DISPLAY 'B[' B ']'.
       FG. MOVE 5 TO NG. MOVE 'zz' TO P1. MOVE 'zzzzz' TO G3.
       SG. DISPLAY NG. MOVE 5 TO NG. DISPLAY 'G[' G1 ']'.
