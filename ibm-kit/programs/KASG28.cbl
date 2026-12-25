       IDENTIFICATION DIVISION.
       PROGRAM-ID. KASG28.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT F1 ASSIGN TO PAPERB28 FILE STATUS IS S1.
           SELECT F2 ASSIGN TO PAPERB28 FILE STATUS IS S2.
       DATA DIVISION.
       FILE SECTION.
       FD F1.
       01 R1 PIC X(10).
       FD F2.
       01 R2 PIC X(11).
       WORKING-STORAGE SECTION.
       01 S1 PIC XX.
       01 S2 PIC XX.
       01 I PIC 9(2).
       01 G2 PIC X(12).
       01 J PIC 9(2).
       01 O PIC 9(3).
       01 Q PIC 9(3).
       01 H PIC X(24).
       01 D PIC X(16) VALUE '0123456789ABCDEF'.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KASG28'.
           OPEN OUTPUT F1.
           MOVE 'PRINT 1' TO R1.
           WRITE R1 AFTER ADVANCING 1 LINES.
           MOVE 'PRINT 2' TO R1.
           WRITE R1 AFTER ADVANCING 2 LINES.
           MOVE 'PRINT 3' TO R1.
           WRITE R1 AFTER ADVANCING 3 LINES.
           MOVE 'PRINT 4' TO R1.
           WRITE R1 AFTER ADVANCING 5 LINES.
           CLOSE F1.
           DISPLAY 'ASG0028 CLOSE ' S1.
           OPEN INPUT F2.
           DISPLAY 'ASG0028 OPEN ' S2.
           PERFORM VARYING I FROM 1 BY 1 UNTIL I > 12 OR S2 NOT = '00'
           MOVE SPACES TO R2
           READ F2 AT END CONTINUE END-READ
           IF S2 = '00' OR '04'
           MOVE R2 TO G2
           MOVE SPACES TO H
           PERFORM VARYING J FROM 1 BY 1 UNTIL J > 11
           COMPUTE O = FUNCTION ORD(G2(J:1)) - 1
           DIVIDE O BY 16 GIVING Q REMAINDER O
           MOVE D(Q + 1:1) TO H(J * 2 - 1:1)
           MOVE D(O + 1:1) TO H(J * 2:1)
           END-PERFORM
           DISPLAY 'ASG0028 ' I ' ' H
           END-IF
           END-PERFORM.
           CLOSE F2.
           DISPLAY '*END KASG28'.
           STOP RUN.
