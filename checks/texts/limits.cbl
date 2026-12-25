       IDENTIFICATION DIVISION.
       PROGRAM-ID. LIMITS.
      * Cases that the random tests of the texts reach too rarely:
      * LEADING with a repeated pattern of several characters, dates at
      * both ends of the calendar, MOVE to alphanumeric-edited fields,
      * and the first and last letters for IS ALPHABETIC.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 N  PIC 9(8).
       01 D  PIC 9(8).
       01 T  PIC X(12).
       01 S  PIC X(6) VALUE "ABCDEF".
       01 L  PIC X(2) VALUE "XY".
       01 E1 PIC XXBXX/XX.
       01 E2 PIC X0X0X0X.
       01 E3 PIC BXXB.
       01 E4 PIC AABBAA.
       PROCEDURE DIVISION.
       MAIN-P.
           MOVE "ababab ab" TO T. PERFORM LEAD-P.
           MOVE "abaabab" TO T. PERFORM LEAD-P.
           MOVE "ababababab" TO T. PERFORM LEAD-P.
           MOVE "xabab" TO T. PERFORM LEAD-P.
           MOVE "aaaaaaa" TO T.
           MOVE 0 TO N.
           INSPECT T TALLYING N FOR LEADING "aaa".
           DISPLAY "AAA " N.
           INSPECT T REPLACING LEADING "aa" BY "bc".
           DISPLAY "<" T ">".
           MOVE "ab,ababab" TO T.
           MOVE 0 TO N.
           INSPECT T TALLYING N FOR LEADING "ab" AFTER INITIAL ",".
           DISPLAY "AFTER " N.
           INSPECT T REPLACING LEADING "ab" BY "zz" AFTER ",".
           DISPLAY "<" T ">".
           PERFORM VARYING N FROM 0 BY 1 UNTIL N > 3
             COMPUTE D = FUNCTION DATE-OF-INTEGER(N)
             DISPLAY "DATE " N " " D
           END-PERFORM.
           PERFORM VARYING N FROM 3067669 BY 1 UNTIL N > 3067673
             COMPUTE D = FUNCTION DATE-OF-INTEGER(N)
             DISPLAY "DATE " N " " D
           END-PERFORM.
           COMPUTE N = FUNCTION INTEGER-OF-DATE(16010101).
           DISPLAY "INT " N.
           COMPUTE N = FUNCTION INTEGER-OF-DATE(99991231).
           DISPLAY "INT " N.
           COMPUTE N = FUNCTION INTEGER-OF-DAY(1601001).
           DISPLAY "INT " N.
           COMPUTE N = FUNCTION INTEGER-OF-DAY(9999365).
           DISPLAY "INT " N.
           MOVE S TO E1 E2 E3 E4. PERFORM SHOW-P.
           MOVE L TO E1 E2 E3 E4. PERFORM SHOW-P.
           MOVE SPACES TO E1 E2 E3 E4. PERFORM SHOW-P.
           MOVE ALL "PQ" TO E1 E2 E3 E4. PERFORM SHOW-P.
           MOVE QUOTES TO E1 E2 E3 E4. PERFORM SHOW-P.
           MOVE "AZ" TO L. PERFORM ALPHA-P.
           MOVE "az" TO L. PERFORM ALPHA-P.
           MOVE "@A" TO L. PERFORM ALPHA-P.
           MOVE "z{" TO L. PERFORM ALPHA-P.
           STOP RUN.
       LEAD-P.
           MOVE 0 TO N.
           INSPECT T TALLYING N FOR LEADING "ab".
           DISPLAY "LEAD " N.
           INSPECT T REPLACING LEADING "ab" BY "cd".
           DISPLAY "<" T ">".
       SHOW-P.
           DISPLAY "<" E1 "><" E2 "><" E3 "><" E4 ">".
       ALPHA-P.
           IF L IS ALPHABETIC DISPLAY L " ALPHABETIC".
           IF L IS ALPHABETIC-UPPER DISPLAY L " UPPER".
           IF L IS ALPHABETIC-LOWER DISPLAY L " LOWER".
