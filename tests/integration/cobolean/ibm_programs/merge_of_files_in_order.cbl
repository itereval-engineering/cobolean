       IDENTIFICATION DIVISION.
       PROGRAM-ID. M.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT A ASSIGN TO AAA.
           SELECT B ASSIGN TO BBB.
           SELECT O ASSIGN TO OOO.
           SELECT W ASSIGN TO WWW.
       DATA DIVISION.
       FILE SECTION.
       FD A.
       01 AR PIC X(6).
       FD B.
       01 BR PIC X(6).
       FD O.
       01 OREC PIC X(6).
       SD W.
       01 WR.
          05 WK PIC 9(3).
          05 WT PIC X(3).
       WORKING-STORAGE SECTION.
       01 EOF PIC 9 VALUE 0.
       PROCEDURE DIVISION.
       MAIN-P.
           OPEN OUTPUT A. MOVE "001A1" TO AR. WRITE AR.
           MOVE "003A2" TO AR. WRITE AR. MOVE "003A3" TO AR. WRITE AR.
           CLOSE A.
           OPEN OUTPUT B. MOVE "002B1" TO BR. WRITE BR.
           MOVE "003B2" TO BR. WRITE BR. MOVE "009B3" TO BR. WRITE BR.
           CLOSE B.
           MERGE W ON ASCENDING KEY WK USING A B GIVING O.
           OPEN INPUT O.
           PERFORM UNTIL EOF = 1
              READ O AT END MOVE 1 TO EOF
              NOT AT END DISPLAY OREC END-READ
           END-PERFORM.
           CLOSE O.
           MERGE W ON ASCENDING KEY WK USING B A
             OUTPUT PROCEDURE IS OUT-P.
           MERGE W ON DESCENDING KEY WK USING B A GIVING O.
           DISPLAY "NOT REACHED".
           STOP RUN.
       OUT-P.
           MOVE 0 TO EOF.
           PERFORM UNTIL EOF = 1
              RETURN W AT END MOVE 1 TO EOF
              NOT AT END DISPLAY WK "-" WT END-RETURN
           END-PERFORM.
