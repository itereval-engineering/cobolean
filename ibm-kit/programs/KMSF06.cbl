       IDENTIFICATION DIVISION.
       PROGRAM-ID. KMSF06.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT F1 ASSIGN TO MESF6 FILE STATUS IS S1.
           SELECT F2 ASSIGN TO MESF6 FILE STATUS IS S2.
           SELECT F3 ASSIGN TO MESF6 FILE STATUS IS S3.
       DATA DIVISION.
       FILE SECTION.
       FD F1
           BLOCK CONTAINS 0 RECORDS
           RECORD CONTAINS 30.
       01 R1 PIC X(20).
       FD F2.
       01 R2 PIC X(20).
       FD F3.
       01 R3 PIC X(30).
       WORKING-STORAGE SECTION.
       01 S1 PIC XX.
       01 S2 PIC XX.
       01 S3 PIC XX.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KMSF06'.
           OPEN OUTPUT F1.
           DISPLAY 'MES0906 OPEN ' S1.
           MOVE ALL 'A' TO R1.
           WRITE R1.
           DISPLAY 'MES0906 WRITE ' S1.
           MOVE ALL 'B' TO R1.
           WRITE R1.
           CLOSE F1.
           DISPLAY 'MES0906 CLOSE ' S1.
           OPEN INPUT F2.
           DISPLAY 'MES0906 READING 20 : ' S2.
           IF S2 = '00'
           MOVE SPACES TO R2
           READ F2 AT END CONTINUE END-READ
           READ F2 AT END CONTINUE END-READ
           DISPLAY 'MES0906 ' S2 ' <' R2 '>'
           CLOSE F2
           END-IF.
           OPEN INPUT F3.
           DISPLAY 'MES0906 READING 30 : ' S3.
           IF S3 = '00'
           MOVE SPACES TO R3
           READ F3 AT END CONTINUE END-READ
           READ F3 AT END CONTINUE END-READ
           DISPLAY 'MES0906 ' S3 ' <' R3 '>'
           CLOSE F3
           END-IF.
           DISPLAY '*END KMSF06'.
           STOP RUN.
