       IDENTIFICATION DIVISION.
       PROGRAM-ID. MAINP.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 N PIC 9(2) COMP-3 VALUE 2.
       01 A.
          05 H PIC X(3) VALUE 'hdr'.
          05 G.
             10 Q PIC X(2) VALUE 'qq'.
             10 E PIC 9(2) OCCURS 1 TO 6 DEPENDING ON N.
       01 FLAT PIC X(30) VALUE 'abcdefghijklmnopqrstuvwxyz'.
       PROCEDURE DIVISION.
           MOVE 11 TO E(1). MOVE 22 TO E(2).
           CALL 'S1' USING N A.
           DISPLAY 'A=[' A '] N=' N.
           MOVE 4 TO N.
           DISPLAY 'A=[' A '] N=' N.
           CALL 'S2' USING N FLAT.
           DISPLAY FLAT.
           MOVE 1 TO N.
           CALL 'S2' USING N FLAT.
           DISPLAY FLAT.
           STOP RUN.
       END PROGRAM MAINP.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. S1.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 W PIC X(12) VALUE ALL '-'.
       LINKAGE SECTION.
       01 LN PIC 9(2) COMP-3.
       01 LA.
          05 LH PIC X(3).
          05 LG.
             10 LQ PIC X(2).
             10 LE PIC 9(2) OCCURS 1 TO 6 DEPENDING ON LN.
       PROCEDURE DIVISION USING LN LA.
           DISPLAY 'LA=[' LA '] LG=[' LG ']'.
           DISPLAY FUNCTION LENGTH(LA) ' ' FUNCTION LENGTH(LG).
           MOVE LG TO W. DISPLAY '[' W ']'.
           ADD 1 TO LN. MOVE 33 TO LE(LN).
           MOVE 'QRSTUVWXYZABCDEF' TO LG.
           DISPLAY 'LA=[' LA '] LG=[' LG ']'.
           IF LG = 'QRSTUVWX' DISPLAY 'EQ' ELSE DISPLAY 'NE'.
           DISPLAY 'LA=[' LA '] LG=[' LG ']'.
           MOVE SPACES TO LG.
           DISPLAY 'LA=[' LA '] LG=[' LG ']'.
           MOVE ALL '7' TO LG.
           STRING LG DELIMITED BY SIZE INTO W.
           DISPLAY '[' W ']'.
           DISPLAY 'LA=[' LA '] LG=[' LG ']'.
           GOBACK.
       END PROGRAM S1.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. S2.
       DATA DIVISION.
       LINKAGE SECTION.
       01 LN PIC 9(2) COMP-3.
       01 T.
          05 C PIC X OCCURS 1 TO 30 DEPENDING ON LN.
       PROCEDURE DIVISION USING LN T.
           DISPLAY '[' T ']'.
           MOVE 'Z' TO C(LN).
           MOVE T TO T.
           MOVE '12' TO T(1:2).
           GOBACK.
       END PROGRAM S2.
