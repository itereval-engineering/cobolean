       IDENTIFICATION DIVISION.
       PROGRAM-ID. DETAILS-OF-A-FILE.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT F ASSIGN TO 'f1.txt' ORGANIZATION SEQUENTIAL.
       DATA DIVISION.
       FILE SECTION.
       FD F.
       01 L PIC X(5).
       WORKING-STORAGE SECTION.
       01 N PIC X(20) VALUE 'nofile'.
       01 I.
          05 S PIC X(8) COMP-X.
          05 J PIC X COMP-X.
          05 M PIC X COMP-X.
          05 Y PIC X(2) COMP-X.
          05 T PIC X(4) VALUE 'ZZZZ'.
       01 R PIC S9(9) COMP-5.
       PROCEDURE DIVISION.
           CALL 'CBL_CHECK_FILE_EXIST' USING N I.
           DISPLAY RETURN-CODE ' ' S ' ' T.
           OPEN OUTPUT F. MOVE 'four' TO L. WRITE L. WRITE L. CLOSE F.
           MOVE 'f1.txt' TO N.
           CALL 'CBL_CHECK_FILE_EXIST' USING N I.
           DISPLAY RETURN-CODE ' ' S.
           IF Y > 2025 AND J > 0 AND J < 32 AND M > 0 AND M < 13
               DISPLAY 'DATE' END-IF.
           CALL 'CBL_CHECK_FILE_EXIST' USING 'nofile' I RETURNING R.
           DISPLAY R ' ' RETURN-CODE.
           MOVE SPACES TO N.
           CALL 'CBL_CHECK_FILE_EXIST' USING N I RETURNING R.
           DISPLAY R.
           MOVE LOW-VALUES TO N.
           CALL 'CBL_CHECK_FILE_EXIST' USING N I RETURNING R.
           DISPLAY R.
           STOP RUN.
