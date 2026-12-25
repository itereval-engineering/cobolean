       IDENTIFICATION DIVISION.
       PROGRAM-ID. STOCK.
      * Reads STOCK.DAT and writes the items to order in ORDERS.TXT.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT STOCK-FILE ASSIGN TO "STOCK.DAT"
               ORGANIZATION IS LINE SEQUENTIAL
               FILE STATUS IS STOCK-STATUS.
           SELECT ORDER-FILE ASSIGN TO "ORDERS.TXT"
               ORGANIZATION IS LINE SEQUENTIAL.
       DATA DIVISION.
       FILE SECTION.
       FD STOCK-FILE.
       01 STOCK-RECORD.
          05 ITEM-CODE    PIC X(6).
          05 ITEM-NAME    PIC X(20).
          05 IN-STOCK     PIC 9(4).
          05 MINIMUM      PIC 9(4).
       FD ORDER-FILE.
       01 ORDER-RECORD.
          05 ORDER-CODE   PIC X(6).
          05 FILLER       PIC X(2).
          05 ORDER-NAME   PIC X(20).
          05 ORDER-COUNT  PIC Z,ZZ9.
       WORKING-STORAGE SECTION.
       01 STOCK-STATUS    PIC XX.
       01 END-OF-FILE     PIC X        VALUE "N".
          88 NO-MORE                   VALUE "Y".
       01 COUNTERS.
          05 READ-COUNT   PIC 9(4)     VALUE 0.
          05 ORDERS       PIC 9(4)     VALUE 0.
       PROCEDURE DIVISION.
       MAIN-LINE.
           OPEN INPUT STOCK-FILE.
           IF STOCK-STATUS NOT = "00"
              DISPLAY "CANNOT OPEN STOCK.DAT, STATUS " STOCK-STATUS
              MOVE 8 TO RETURN-CODE
              STOP RUN
           END-IF.
           OPEN OUTPUT ORDER-FILE.
           PERFORM READ-ITEM.
           PERFORM CHECK-ITEM UNTIL NO-MORE.
           CLOSE STOCK-FILE ORDER-FILE.
           DISPLAY READ-COUNT " ITEMS READ, " ORDERS " TO ORDER".
           STOP RUN.
       READ-ITEM.
           READ STOCK-FILE
               AT END SET NO-MORE TO TRUE
               NOT AT END ADD 1 TO READ-COUNT
           END-READ.
       CHECK-ITEM.
           IF IN-STOCK < MINIMUM
              MOVE SPACES TO ORDER-RECORD
              MOVE ITEM-CODE TO ORDER-CODE
              MOVE ITEM-NAME TO ORDER-NAME
              SUBTRACT IN-STOCK FROM MINIMUM GIVING ORDER-COUNT
              WRITE ORDER-RECORD
              ADD 1 TO ORDERS
           END-IF.
           PERFORM READ-ITEM.
