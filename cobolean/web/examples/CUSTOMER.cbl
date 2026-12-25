       IDENTIFICATION DIVISION.
       PROGRAM-ID. CUSTOMER.
      * Embedded SQL: this program needs the IBM mode.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
           EXEC SQL INCLUDE SQLCA END-EXEC.
       01 CUSTOMER-ID     PIC S9(9) COMP.
       01 CUSTOMER-NAME   PIC X(30).
       PROCEDURE DIVISION.
       MAIN-LINE.
           MOVE 42 TO CUSTOMER-ID.
           EXEC SQL
               SELECT NAME INTO :CUSTOMER-NAME
               FROM CUSTOMER WHERE ID = :CUSTOMER-ID
           END-EXEC.
           IF SQLCODE = 0
              DISPLAY "FOUND " CUSTOMER-NAME
           ELSE
              DISPLAY "NOT FOUND"
           END-IF.
           STOP RUN.
