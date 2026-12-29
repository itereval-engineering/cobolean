       IDENTIFICATION DIVISION.
       PROGRAM-ID. DETAILS-OF-A-FILE.
       DATA DIVISION.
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
           CALL 'SYSTEM' USING
               'echo four > f1.txt; touch -t 202103040506.07 f1.txt'.
           MOVE 'f1.txt' TO N.
           CALL 'CBL_CHECK_FILE_EXIST' USING N I.
           DISPLAY RETURN-CODE ' ' S ' ' J ' ' M ' ' Y.
           DISPLAY FUNCTION ORD(T(1:1)) ' ' FUNCTION ORD(T(2:1)) ' '
               FUNCTION ORD(T(3:1)) ' ' FUNCTION ORD(T(4:1)).
           CALL 'CBL_CHECK_FILE_EXIST' USING 'nofile' I RETURNING R.
           DISPLAY R ' ' RETURN-CODE.
           CALL 'SYSTEM' USING 'rm f1.txt'.
           MOVE SPACES TO N.
           CALL 'CBL_CHECK_FILE_EXIST' USING N I RETURNING R.
           DISPLAY R.
           MOVE LOW-VALUES TO N.
           CALL 'CBL_CHECK_FILE_EXIST' USING N I RETURNING R.
           DISPLAY R.
           STOP RUN.
