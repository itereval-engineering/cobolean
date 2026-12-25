       IDENTIFICATION DIVISION.
       PROGRAM-ID. REFUSED.
      * Uses a floating-point field, which Cobolean does not translate.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 PRICE           COMP-2.
       01 QUANTITY        PIC 9(3)     VALUE 12.
       01 TOTAL           PIC 9(5)V99.
       PROCEDURE DIVISION.
           MOVE 1.5 TO PRICE.
           COMPUTE TOTAL = PRICE * QUANTITY.
           DISPLAY "TOTAL " TOTAL.
           STOP RUN.
