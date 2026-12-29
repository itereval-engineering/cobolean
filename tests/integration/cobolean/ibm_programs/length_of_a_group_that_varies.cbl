       IDENTIFICATION DIVISION.
       PROGRAM-ID. VARIES.
      *> IBM: LENGTH OF gives the size of the present occurrences
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 N PIC 9(4) VALUE 2.
       01 O.
          05 A PIC X VALUE 'A'.
          05 T PIC X(3) OCCURS 1 TO 5 DEPENDING ON N VALUE 'ABC'.
       01 F PIC 9(9).
       PROCEDURE DIVISION.
           MOVE LENGTH OF O TO F.
           DISPLAY F.
           ADD 1 TO N.
           MOVE LENGTH OF O TO F.
           DISPLAY F.
           STOP RUN.
