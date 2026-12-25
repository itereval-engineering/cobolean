       IDENTIFICATION DIVISION.
       PROGRAM-ID. PAYROLL.
      * Weekly pay: hours over 35 are paid 25% more.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 HOURS       PIC 9(3).
       01 OVERTIME    PIC 9(3)      VALUE 0.
       01 RATE        PIC 9(2)V99   VALUE 12.47.
       01 PAY         PIC 9(4)V99.
       01 PAY-SHOWN   PIC Z,ZZ9.99.
       PROCEDURE DIVISION.
       MAIN-LINE.
           ACCEPT HOURS.
           IF HOURS > 35
              SUBTRACT 35 FROM HOURS GIVING OVERTIME
              MOVE 35 TO HOURS
           END-IF.
           PERFORM COMPUTE-PAY.
           STOP RUN.
       COMPUTE-PAY.
           COMPUTE PAY ROUNDED = (HOURS + OVERTIME * 1.25) * RATE
              ON SIZE ERROR DISPLAY "PAY TOO LARGE"
              NOT ON SIZE ERROR
                 MOVE PAY TO PAY-SHOWN
                 DISPLAY "PAY " PAY-SHOWN
           END-COMPUTE.
