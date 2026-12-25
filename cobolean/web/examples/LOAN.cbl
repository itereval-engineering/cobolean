       IDENTIFICATION DIVISION.
       PROGRAM-ID. LOAN.
      * Repays a loan in equal parts, and lists the interest each year.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 LOAN.
          05 AMOUNT       PIC 9(7)V99  COMP-3 VALUE 12000.
          05 YEARLY-RATE  PIC 9V9(4)   COMP-3 VALUE 0.0425.
          05 YEARS        PIC 99       COMP   VALUE 6.
       01 WORK.
          05 LEFT-TO-PAY  PIC S9(7)V99 COMP-3.
          05 PART         PIC 9(7)V99  COMP-3.
          05 INTEREST     PIC 9(5)V99  COMP-3.
          05 TOTAL        PIC 9(7)V99  COMP-3 VALUE 0.
          05 YEAR-NUMBER  PIC 99       COMP.
       01 LINE-OUT.
          05 OUT-YEAR     PIC Z9.
          05 FILLER       PIC X(3)     VALUE SPACES.
          05 OUT-LEFT     PIC ZZ,ZZ9.99.
          05 FILLER       PIC X(3)     VALUE SPACES.
          05 OUT-INTEREST PIC ZZ9.99.
       PROCEDURE DIVISION.
       MAIN-LINE.
           MOVE AMOUNT TO LEFT-TO-PAY.
           DIVIDE AMOUNT BY YEARS GIVING PART ROUNDED.
           DISPLAY "YEAR   LEFT     INTEREST".
           PERFORM ONE-YEAR VARYING YEAR-NUMBER FROM 1 BY 1
               UNTIL YEAR-NUMBER > YEARS.
           MOVE TOTAL TO OUT-LEFT.
           DISPLAY "TOTAL INTEREST " OUT-LEFT.
           STOP RUN.
       ONE-YEAR.
           COMPUTE INTEREST ROUNDED = LEFT-TO-PAY * YEARLY-RATE.
           ADD INTEREST TO TOTAL.
           IF YEAR-NUMBER = YEARS
              MOVE 0 TO LEFT-TO-PAY
           ELSE
              SUBTRACT PART FROM LEFT-TO-PAY
           END-IF.
           MOVE YEAR-NUMBER TO OUT-YEAR.
           MOVE LEFT-TO-PAY TO OUT-LEFT.
           MOVE INTEREST TO OUT-INTEREST.
           DISPLAY LINE-OUT.
