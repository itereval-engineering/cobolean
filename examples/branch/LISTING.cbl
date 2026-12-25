       IDENTIFICATION DIVISION.
       PROGRAM-ID. LISTING.
      * Db2 batch: lists the accounts and their total, with a cursor.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
           EXEC SQL INCLUDE SQLCA END-EXEC.
       01  WS-MINIMUM          PIC S9(9)V99 COMP-3 VALUE 0.
       01  WS-NUMBER           PIC S9(9) COMP.
       01  WS-NAME              PIC X(20).
       01  WS-BALANCE            PIC S9(9)V99 COMP-3.
       01  WS-CITY            PIC X(12).
       01  WS-CITY-NULL        PIC S9(4) COMP.
       01  WS-TOTAL            PIC S9(11)V99 COMP-3 VALUE 0.
       01  WS-LINE.
           05 L-NUMBER         PIC 9(6).
           05 FILLER           PIC X VALUE SPACE.
           05 L-NAME            PIC X(20).
           05 L-CITY          PIC X(12).
           05 L-BALANCE          PIC -(9)9.99.
           EXEC SQL
              DECLARE C1 CURSOR FOR
              SELECT NUMBER, NAME, CITY, BALANCE FROM ACCOUNT
               WHERE BALANCE >= :WS-MINIMUM ORDER BY NUMBER
           END-EXEC.
       PROCEDURE DIVISION.
       MAIN-PARA.
           EXEC SQL OPEN C1 END-EXEC.
           PERFORM UNTIL SQLCODE NOT = 0
              EXEC SQL
                 FETCH C1 INTO :WS-NUMBER, :WS-NAME,
                               :WS-CITY :WS-CITY-NULL, :WS-BALANCE
              END-EXEC
              IF SQLCODE = 0
                 IF WS-CITY-NULL < 0
                    MOVE '(UNKNOWN)' TO WS-CITY
                 END-IF
                 MOVE WS-NUMBER TO L-NUMBER
                 MOVE WS-NAME TO L-NAME
                 MOVE WS-CITY TO L-CITY
                 MOVE WS-BALANCE TO L-BALANCE
                 ADD WS-BALANCE TO WS-TOTAL
                 DISPLAY WS-LINE
              END-IF
           END-PERFORM.
           IF SQLCODE NOT = 100
              DISPLAY 'SQL ERROR'
              MOVE 8 TO RETURN-CODE
           ELSE
              MOVE WS-TOTAL TO L-BALANCE
              DISPLAY 'TOTAL ' L-BALANCE
           END-IF.
           EXEC SQL CLOSE C1 END-EXEC.
           STOP RUN.
