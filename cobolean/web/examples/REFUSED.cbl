       IDENTIFICATION DIVISION.
       PROGRAM-ID. REFUSED.
      * Uses the address of a field, which Cobolean does not translate.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 PLACE           USAGE POINTER.
       01 QUANTITY        PIC 9(3)     VALUE 12.
       PROCEDURE DIVISION.
           SET PLACE TO ADDRESS OF QUANTITY.
           DISPLAY "QUANTITY " QUANTITY.
           STOP RUN.
