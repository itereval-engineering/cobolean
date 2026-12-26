       IDENTIFICATION DIVISION.
       PROGRAM-ID. TOOCLOSE.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 T PIC X(5) VALUE "12.45".
       01 J PIC 9(3)V9.
       01 I PIC 9(3)V99.
       PROCEDURE DIVISION.
           COMPUTE I = FUNCTION NUMVAL(T).
           DISPLAY I.
      * 12.45 in floating point may be a little less, or more: 12.4 or 12.5
           COMPUTE J = FUNCTION NUMVAL(T).
           DISPLAY J.
           GOBACK.
