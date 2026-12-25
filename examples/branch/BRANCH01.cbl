       IDENTIFICATION DIVISION.
       PROGRAM-ID. BRANCH01.
      * CICS transaction: shows an account of Db2, credits it,
      * and records the operation in the file JOURNAL.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
           EXEC SQL INCLUDE SQLCA END-EXEC.
           COPY DFHAID.
           COPY BRMAP.
       01  WS-ACCOUNT.
           05 WS-NUMBER        PIC S9(9) COMP.
           05 WS-NAME           PIC X(20).
           05 WS-BALANCE         PIC S9(9)V99 COMP-3.
       01  WS-ENTRY.
           05 WS-CENTS      PIC 9(9).
       01  WS-AMOUNT          PIC S9(7)V99 COMP-3.
       01  WS-OPERATION.
           05 OP-KEY.
              10 OP-NUMBER     PIC 9(6).
              10 OP-RANK       PIC 9(4).
           05 OP-AMOUNT       PIC S9(7)V99 COMP-3.
           05 OP-TERMINAL      PIC X(4).
       01  WS-RESPONSE           PIC S9(8) COMP.
       01  WS-NEXT.
           05 NEXT-NUMBER     PIC 9(6).
           05 NEXT-RANK       PIC 9(4).
       LINKAGE SECTION.
       01  DFHCOMMAREA         PIC X(10).
       PROCEDURE DIVISION.
       MAIN-PARA.
           MOVE LOW-VALUES TO BRMAP1O.
           IF EIBCALEN = 0
              MOVE ZEROS TO WS-NEXT
              MOVE 'ACCOUNT NUMBER ?' TO MESSO
           ELSE
              MOVE DFHCOMMAREA TO WS-NEXT
              EVALUATE EIBAID
                 WHEN DFHENTER PERFORM SHOW-ACCOUNT
                 WHEN DFHPF5   PERFORM CREDIT-ACCOUNT
                 WHEN DFHPF3
                    EXEC CICS SEND TEXT FROM('GOODBYE') ERASE
                    END-EXEC
                    EXEC CICS RETURN END-EXEC
                 WHEN OTHER    MOVE 'UNKNOWN KEY' TO MESSO
              END-EVALUATE
           END-IF.
           EXEC CICS SEND MAP('BRMAP1') MAPSET('BRMAP')
                FROM(BRMAP1O) ERASE END-EXEC.
           EXEC CICS RETURN TRANSID('BR01') COMMAREA(WS-NEXT)
                LENGTH(LENGTH OF WS-NEXT) END-EXEC.

       SHOW-ACCOUNT.
           EXEC CICS RECEIVE MAP('BRMAP1') MAPSET('BRMAP')
                INTO(BRMAP1I) RESP(WS-RESPONSE) END-EXEC.
           IF WS-RESPONSE NOT = DFHRESP(NORMAL)
              OR NUMI NOT NUMERIC
              MOVE LOW-VALUES TO BRMAP1O
              MOVE 'INVALID NUMBER' TO MESSO
           ELSE
              MOVE NUMI TO NEXT-NUMBER
              PERFORM READ-ACCOUNT
           END-IF.

       READ-ACCOUNT.
           MOVE NEXT-NUMBER TO WS-NUMBER.
           EXEC SQL
              SELECT NAME, BALANCE INTO :WS-NAME, :WS-BALANCE
                FROM ACCOUNT WHERE NUMBER = :WS-NUMBER
           END-EXEC.
           EVALUATE SQLCODE
              WHEN 0
                 MOVE NEXT-NUMBER TO NUMO
                 MOVE WS-NAME TO NAMEO
                 MOVE WS-BALANCE TO BALO
              WHEN 100
                 MOVE ZEROS TO NEXT-NUMBER
                 MOVE 'UNKNOWN ACCOUNT' TO MESSO
              WHEN OTHER
                 EXEC CICS ABEND ABCODE('BRSQ') END-EXEC
           END-EVALUATE.

       CREDIT-ACCOUNT.
           EXEC CICS RECEIVE MAP('BRMAP1') MAPSET('BRMAP')
                INTO(BRMAP1I) RESP(WS-RESPONSE) END-EXEC.
           IF WS-RESPONSE NOT = DFHRESP(NORMAL)
              OR AMTI NOT NUMERIC OR NEXT-NUMBER = 0
              MOVE LOW-VALUES TO BRMAP1O
              MOVE 'INVALID AMOUNT' TO MESSO
           ELSE
              MOVE AMTI TO WS-ENTRY
              COMPUTE WS-AMOUNT = WS-CENTS / 100
              MOVE NEXT-NUMBER TO WS-NUMBER
              EXEC SQL
                 UPDATE ACCOUNT SET BALANCE = BALANCE + :WS-AMOUNT
                  WHERE NUMBER = :WS-NUMBER
              END-EXEC
              IF SQLCODE NOT = 0
                 EXEC CICS ABEND ABCODE('BRSQ') END-EXEC
              END-IF
              ADD 1 TO NEXT-RANK
              MOVE NEXT-NUMBER TO OP-NUMBER
              MOVE NEXT-RANK TO OP-RANK
              MOVE WS-AMOUNT TO OP-AMOUNT
              MOVE EIBTRMID TO OP-TERMINAL
              EXEC CICS WRITE FILE('JOURNAL') FROM(WS-OPERATION)
                   RIDFLD(OP-KEY) RESP(WS-RESPONSE) END-EXEC
              IF WS-RESPONSE NOT = DFHRESP(NORMAL)
                 EXEC CICS SYNCPOINT ROLLBACK END-EXEC
                 MOVE LOW-VALUES TO BRMAP1O
                 MOVE 'JOURNAL REFUSED, NOTHING IS DONE' TO MESSO
              ELSE
                 MOVE LOW-VALUES TO BRMAP1O
                 PERFORM READ-ACCOUNT
                 MOVE 'ACCOUNT CREDITED' TO MESSO
              END-IF
           END-IF.
