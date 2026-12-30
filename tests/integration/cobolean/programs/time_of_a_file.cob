       IDENTIFICATION DIVISION.
       PROGRAM-ID. TIME-OF-A-FILE.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 N PIC X(20).
       01 I.
          05 S PIC X(8) COMP-X.
          05 J PIC X COMP-X.
          05 M PIC X COMP-X.
          05 Y PIC X(2) COMP-X.
          05 T PIC X(4).
       PROCEDURE DIVISION.
           CALL 'SYSTEM' USING
               'echo four > f1.txt; touch -t 202103040506.07 f1.txt'.
           MOVE 'f1.txt' TO N.
           CALL 'CBL_CHECK_FILE_EXIST' USING N I.
           DISPLAY RETURN-CODE ' ' S ' ' J ' ' M ' ' Y.
           DISPLAY FUNCTION ORD(T(1:1)) ' ' FUNCTION ORD(T(2:1)) ' '
               FUNCTION ORD(T(3:1)) ' ' FUNCTION ORD(T(4:1)).
           CALL 'SYSTEM' USING 'rm f1.txt'.
           STOP RUN.
