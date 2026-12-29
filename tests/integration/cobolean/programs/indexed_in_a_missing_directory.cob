       IDENTIFICATION DIVISION.
       PROGRAM-ID. MISSING-DIRECTORY.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT OPTIONAL F ASSIGN 'nodir/f.dat' ORGANIZATION INDEXED
               ACCESS DYNAMIC RECORD KEY K FILE STATUS S.
       DATA DIVISION.
       FILE SECTION.
       FD F.
       01 R.
          05 K PIC X(4).
          05 V PIC X(6).
       WORKING-STORAGE SECTION.
       01 S PIC XX.
       PROCEDURE DIVISION.
           OPEN I-O F.
           DISPLAY 'OPEN ' S.
           MOVE 'abcdefghij' TO R.
           WRITE R.
           DISPLAY 'WRITE ' S.
           READ F NEXT.
           DISPLAY 'READ ' S.
           CLOSE F.
           DISPLAY 'CLOSE ' S.
           OPEN I-O F.
           DISPLAY 'OPEN ' S.
           STOP RUN.
