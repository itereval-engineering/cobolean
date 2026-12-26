       IDENTIFICATION DIVISION.
       PROGRAM-ID. TOTALS.
      * One line for each employee. Return code 4 if there is nothing.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT HOURS-FILE  ASSIGN TO HOURS.
           SELECT TOTALS-FILE ASSIGN TO TOTALS.
       DATA DIVISION.
       FILE SECTION.
       FD  HOURS-FILE.
       01  HOURS-LINE.
           05  EMPLOYEE   PIC X(6).
           05  WORKED     PIC 9(3).
           05  FILLER     PIC X(71).
       FD  TOTALS-FILE.
       01  TOTALS-LINE.
           05  WHO        PIC X(6).
           05  TOTAL      PIC 9(5).
       WORKING-STORAGE SECTION.
       01  FINISHED       PIC X       VALUE "N".
       01  EMPLOYEES      PIC 9(3)    VALUE 0.
       PROCEDURE DIVISION.
       MAIN-LINE.
           OPEN INPUT HOURS-FILE OUTPUT TOTALS-FILE.
           PERFORM NEXT-LINE.
           PERFORM ONE-EMPLOYEE UNTIL FINISHED = "Y".
           CLOSE HOURS-FILE TOTALS-FILE.
           DISPLAY "EMPLOYEES: " EMPLOYEES.
           IF EMPLOYEES = 0
              MOVE 4 TO RETURN-CODE
           END-IF.
           STOP RUN.
       ONE-EMPLOYEE.
           MOVE EMPLOYEE TO WHO.
           MOVE 0 TO TOTAL.
           PERFORM UNTIL FINISHED = "Y" OR EMPLOYEE NOT = WHO
              ADD WORKED TO TOTAL
              PERFORM NEXT-LINE
           END-PERFORM.
           WRITE TOTALS-LINE.
           ADD 1 TO EMPLOYEES.
       NEXT-LINE.
           READ HOURS-FILE AT END MOVE "Y" TO FINISHED END-READ.
