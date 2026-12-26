       IDENTIFICATION DIVISION.
       PROGRAM-ID. P.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 D PIC XX/XX/XX.
       01 D2 PIC XX/XX/XX VALUE '12/34/56'.
       01 N PIC 9(6) VALUE 311225.
       01 S PIC S9(3) VALUE -45.
       01 B PIC BX(4)B0X.
       01 M PIC 999/99.
       01 G. 05 G1 PIC XX/XX. 05 G2 PIC Z9.
       01 T PIC X(6) VALUE 'ABCDEF'.
       01 C PIC S9(5) COMP VALUE 123.
       PROCEDURE DIVISION.
           DISPLAY '[' D2 ']'.
           MOVE N TO D. DISPLAY '[' D ']'.
           MOVE S TO D. DISPLAY '[' D ']'.
           MOVE T TO D. DISPLAY '[' D ']'.
           MOVE 'A' TO D. DISPLAY '[' D ']'.
           MOVE SPACES TO D. DISPLAY '[' D ']'.
           MOVE ZERO TO D. DISPLAY '[' D ']'.
           MOVE 'WXYZ1' TO B. DISPLAY '[' B ']'.
           INITIALIZE D. DISPLAY '[' D ']'.
           INITIALIZE G. DISPLAY '[' G ']'.
           MOVE 'ABCD' TO G1. DISPLAY '[' G ']'.
           MOVE C TO D. DISPLAY '[' D ']'.
           MOVE D2 TO D. DISPLAY '[' D ']'.
           MOVE D2 TO T. DISPLAY '[' T ']'.
           IF D2 = '12/34/56' DISPLAY 'EQ'.
           MOVE 1234 TO D. DISPLAY '[' D ']'.
           INSPECT D2 REPLACING ALL '/' BY '-'. DISPLAY '[' D2 ']'.
           GOBACK.
