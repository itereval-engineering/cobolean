       IDENTIFICATION DIVISION.
       PROGRAM-ID. MAINP.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 R.
          05 FILLER-2 PIC X(3) VALUE 'one'.
          05 FILLER   PIC X VALUE '-'.
          05 FILLER   PIC X(3) VALUE 'two'.
          05 FILLER   PIC X VALUE "+".
          05 FILLER-3 PIC X(3) VALUE "six".
       PROCEDURE DIVISION.
           DISPLAY FILLER-2.
           MOVE 'new' TO FILLER-2.
           DISPLAY R FILLER-3.
           STOP RUN.
