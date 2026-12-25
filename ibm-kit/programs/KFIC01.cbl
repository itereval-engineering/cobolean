       IDENTIFICATION DIVISION.
       PROGRAM-ID. KFIC01.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FA ASSIGN TO FICA ORGANIZATION IS SEQUENTIAL FILE
               STATUS IS SA.
           SELECT FB ASSIGN TO FICB ORGANIZATION IS SEQUENTIAL FILE
               STATUS IS SB.
       DATA DIVISION.
       FILE SECTION.
       FD FA.
       01 EA PIC X(20).
       FD FB.
       01 EB PIC X(20).
       WORKING-STORAGE SECTION.
       01 SA PIC XX.
       01 SB PIC XX.
       01 N PIC 9 VALUE 0.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KFIC01'.
           OPEN OUTPUT FA.
           DISPLAY 'FIC0001 ' SA.
           MOVE 'FIRST' TO EA.
           WRITE EA.
           DISPLAY 'FIC0001 ' SA.
           MOVE 'SECOND' TO EA.
           WRITE EA.
           CLOSE FA.
           DISPLAY 'FIC0001 ' SA.
           OPEN INPUT FA.
           DISPLAY 'FIC0002 ' SA.
           PERFORM UNTIL SA NOT = '00'
           READ FA NOT AT END ADD 1 TO N DISPLAY 'FIC0002 <' EA '>'
           END-READ
           END-PERFORM.
           DISPLAY 'FIC0003 ' SA ' ' N.
           CLOSE FA.
           OPEN INPUT FB.
           DISPLAY 'FIC0004 ' SB.
           OPEN INPUT FB FA.
           DISPLAY 'FIC0005 ' SB ' ' SA.
           CLOSE FA.
           READ FA END-READ.
           DISPLAY 'FIC0006 ' SA.
           DISPLAY '*END KFIC01'
           STOP RUN.
