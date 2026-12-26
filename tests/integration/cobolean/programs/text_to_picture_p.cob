       IDENTIFICATION DIVISION.
       PROGRAM-ID. TOP.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 VU PIC S9(9)V9(6) SIGN LEADING SEPARATE.
       01 P0 PIC 9P.
       01 P1 PIC 9(3)P(2).
       01 P2 PIC S9(4)P.
       01 P3 PIC S99PPP.
       01 P4 PIC P(2)9(3).
       01 P5 PIC SVP(3)9(2).
       01 X0 PIC X(4) VALUE "0120".
       01 X1 PIC X(4) VALUE "0123".
       01 X2 PIC X(4) VALUE "1 2,".
       01 X3 PIC X(1) VALUE "5".
       01 X4 PIC X(5) VALUE "12345".
       PROCEDURE DIVISION.
       DEBUT.
           MOVE X0 TO P0
           MOVE P0 TO VU
           DISPLAY "9P 0120 " VU
           MOVE X1 TO P0
           MOVE P0 TO VU
           DISPLAY "9P 0123 " VU
           MOVE X2 TO P0
           MOVE P0 TO VU
           DISPLAY "9P 1 2, " VU
           MOVE X3 TO P0
           MOVE P0 TO VU
           DISPLAY "9P 5 " VU
           MOVE X4 TO P0
           MOVE P0 TO VU
           DISPLAY "9P 12345 " VU
           MOVE X0 TO P1
           MOVE P1 TO VU
           DISPLAY "9(3)P(2) 0120 " VU
           MOVE X1 TO P1
           MOVE P1 TO VU
           DISPLAY "9(3)P(2) 0123 " VU
           MOVE X2 TO P1
           MOVE P1 TO VU
           DISPLAY "9(3)P(2) 1 2, " VU
           MOVE X3 TO P1
           MOVE P1 TO VU
           DISPLAY "9(3)P(2) 5 " VU
           MOVE X4 TO P1
           MOVE P1 TO VU
           DISPLAY "9(3)P(2) 12345 " VU
           MOVE X0 TO P2
           MOVE P2 TO VU
           DISPLAY "S9(4)P 0120 " VU
           MOVE X1 TO P2
           MOVE P2 TO VU
           DISPLAY "S9(4)P 0123 " VU
           MOVE X2 TO P2
           MOVE P2 TO VU
           DISPLAY "S9(4)P 1 2, " VU
           MOVE X3 TO P2
           MOVE P2 TO VU
           DISPLAY "S9(4)P 5 " VU
           MOVE X4 TO P2
           MOVE P2 TO VU
           DISPLAY "S9(4)P 12345 " VU
           MOVE X0 TO P3
           MOVE P3 TO VU
           DISPLAY "S99PPP 0120 " VU
           MOVE X1 TO P3
           MOVE P3 TO VU
           DISPLAY "S99PPP 0123 " VU
           MOVE X2 TO P3
           MOVE P3 TO VU
           DISPLAY "S99PPP 1 2, " VU
           MOVE X3 TO P3
           MOVE P3 TO VU
           DISPLAY "S99PPP 5 " VU
           MOVE X4 TO P3
           MOVE P3 TO VU
           DISPLAY "S99PPP 12345 " VU
           MOVE X0 TO P4
           MOVE P4 TO VU
           DISPLAY "P(2)9(3) 0120 " VU
           MOVE X1 TO P4
           MOVE P4 TO VU
           DISPLAY "P(2)9(3) 0123 " VU
           MOVE X2 TO P4
           MOVE P4 TO VU
           DISPLAY "P(2)9(3) 1 2, " VU
           MOVE X3 TO P4
           MOVE P4 TO VU
           DISPLAY "P(2)9(3) 5 " VU
           MOVE X4 TO P4
           MOVE P4 TO VU
           DISPLAY "P(2)9(3) 12345 " VU
           MOVE X0 TO P5
           MOVE P5 TO VU
           DISPLAY "SVP(3)9(2) 0120 " VU
           MOVE X1 TO P5
           MOVE P5 TO VU
           DISPLAY "SVP(3)9(2) 0123 " VU
           MOVE X2 TO P5
           MOVE P5 TO VU
           DISPLAY "SVP(3)9(2) 1 2, " VU
           MOVE X3 TO P5
           MOVE P5 TO VU
           DISPLAY "SVP(3)9(2) 5 " VU
           MOVE X4 TO P5
           MOVE P5 TO VU
           DISPLAY "SVP(3)9(2) 12345 " VU
           STOP RUN.
