       IDENTIFICATION DIVISION.
       PROGRAM-ID. BADDATA.
      * Adds to a field that holds no number. The translation is proved,
      * but running it stops with code 77 instead of guessing a result.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 RECORD-IN.
          05 QUANTITY     PIC S9(3).
       PROCEDURE DIVISION.
           MOVE "A?C" TO RECORD-IN.
           ADD 1 TO QUANTITY.
           DISPLAY QUANTITY.
           STOP RUN.
