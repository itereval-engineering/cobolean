       IDENTIFICATION DIVISION.
       PROGRAM-ID. Phrases-Never.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT F ASSIGN TO "g.dat" ORGANIZATION INDEXED
             ACCESS RANDOM RECORD KEY K FILE STATUS S.
           SELECT G ASSIGN TO "h.dat" ORGANIZATION INDEXED
             ACCESS SEQUENTIAL RECORD KEY GK FILE STATUS S.
       DATA DIVISION.
       FILE SECTION.
       FD F.
       01 R.
          05 K PIC X(4).
          05 V PIC X(4).
       FD G.
       01 GR.
          05 GK PIC X(4).
       WORKING-STORAGE SECTION.
       01 S PIC XX.
       01 N PIC X(16).
       PROCEDURE DIVISION.
       MAIN-P.
           MOVE FUNCTION MODULE-ID TO N
           DISPLAY N "/" FUNCTION MODULE-ID "/"
           OPEN OUTPUT F
           MOVE "A" TO K
           MOVE "V" TO V
           WRITE R
           CLOSE F
           OPEN INPUT F
           READ F
             AT END DISPLAY "NO " S
             NOT AT END DISPLAY "YES " S
           END-READ
           MOVE "Z" TO K
           READ F
             AT END DISPLAY "NO " S
             NOT AT END DISPLAY "YES " S
           END-READ
           CLOSE F
           OPEN OUTPUT G
           MOVE "B" TO GK
           WRITE GR
           CLOSE G
           OPEN INPUT G
           PERFORM 2 TIMES
             READ G
               INVALID KEY DISPLAY "NO " S
               NOT INVALID KEY DISPLAY "YES " S
             END-READ
             DISPLAY "AFTER " S
           END-PERFORM
           CLOSE G
           STOP RUN.
