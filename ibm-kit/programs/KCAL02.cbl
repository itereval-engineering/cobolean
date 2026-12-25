       IDENTIFICATION DIVISION.
       PROGRAM-ID. KCAL02.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 PA PIC S9(3)V9(2) COMP-3.
       01 PB PIC S9(4) COMP.
       01 PO PIC X.
       01 PR PIC S9(9)V9(2) SIGN LEADING SEPARATE.
       01 PT PIC X(8).
       01 TG.
           05 TN PIC S9(3) COMP-3 OCCURS 3.
           05 TS PIC S9(4) COMP.
           05 TM PIC X(3).
       01 ZA PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       01 ZB PIC S9(4) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KCAL02'.
           MOVE 0 TO PB.
           MOVE -12 TO TN(1).
           MOVE 999 TO TN(2).
           MOVE 400 TO TN(3).
           CALL 'SPGRP2' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0041 ' ZB ' ' TM.
           MOVE 1807 TO PB.
           CALL 'SPCOD2' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0042 ' ZB.
           MOVE -995 TO TN(1).
           MOVE 0 TO TN(2).
           MOVE -2 TO TN(3).
           CALL 'SPGRP2' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0043 ' ZB ' ' TM.
           MOVE 'liTOQUqA' TO PT.
           CALL 'SPTXT2' USING PT.
           DISPLAY 'CAL0044 <' PT '>'.
           MOVE -77.28 TO PA.
           MOVE 9808 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0045 ' ZA ' ' ZB ' ' PO ' ' PR.
           CALL 'SPGAR2' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0046 ' ZB.
           MOVE 148 TO PB.
           CALL 'SPCOD2' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0047 ' ZB.
           MOVE 1420 TO PB.
           CALL 'SPCOD2' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0048 ' ZB.
           CALL 'SPGAR2' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0049 ' ZB.
           MOVE '6VtJu;TF' TO PT.
           CALL 'SPTXT2' USING PT.
           DISPLAY 'CAL0050 <' PT '>'.
           MOVE -803.24 TO PA.
           MOVE -8415 TO PB.
           MOVE '-' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0051 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 4 TO PB.
           CALL 'SPCHN2' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0052 ' ZB.
           MOVE -973.51 TO PA.
           MOVE 6598 TO PB.
           MOVE '-' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0053 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -891.27 TO PA.
           MOVE 1 TO PB.
           MOVE '-' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0054 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -562.73 TO PA.
           MOVE 5892 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0055 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 1267 TO PB.
           CALL 'SPCOD2' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0056 ' ZB.
           MOVE 945.49 TO PA.
           MOVE 5009 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0057 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -3.41 TO PA.
           MOVE 9 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0058 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 'L-JTx&d7' TO PT.
           CALL 'SPTXT2' USING PT.
           DISPLAY 'CAL0059 <' PT '>'.
           MOVE 323.86 TO PA.
           MOVE 0 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0060 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 743 TO TN(1).
           MOVE -196 TO TN(2).
           MOVE -56 TO TN(3).
           CALL 'SPGRP2' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0061 ' ZB ' ' TM.
           MOVE -14 TO TN(1).
           MOVE -597 TO TN(2).
           MOVE 449 TO TN(3).
           CALL 'SPGRP2' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0062 ' ZB ' ' TM.
           MOVE 752.14 TO PA.
           MOVE -2 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0063 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 497.16 TO PA.
           MOVE 1206 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0064 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 100 TO TN(1).
           MOVE 632 TO TN(2).
           MOVE -999 TO TN(3).
           CALL 'SPGRP2' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0065 ' ZB ' ' TM.
           MOVE 'C<PvkGZF' TO PT.
           CALL 'SPTXT2' USING PT.
           DISPLAY 'CAL0066 <' PT '>'.
           MOVE -372 TO TN(1).
           MOVE 65 TO TN(2).
           MOVE 0 TO TN(3).
           CALL 'SPGRP2' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0067 ' ZB ' ' TM.
           MOVE 648 TO PB.
           CALL 'SPCHN2' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0068 ' ZB.
           MOVE 1910 TO PB.
           CALL 'SPCOD2' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0069 ' ZB.
           MOVE -999.99 TO PA.
           MOVE 9999 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0070 ' ZA ' ' ZB ' ' PO ' ' PR.
           CALL 'SPGAR2' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0071 ' ZB.
           CALL 'SPGAR2' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0072 ' ZB.
           MOVE 3440 TO PB.
           CALL 'SPCOD2' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0073 ' ZB.
           MOVE 133.20 TO PA.
           MOVE 7877 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0074 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 0.04 TO PA.
           MOVE 1014 TO PB.
           MOVE '-' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0075 ' ZA ' ' ZB ' ' PO ' ' PR.
           CALL 'SPGAR2' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0076 ' ZB.
           MOVE 3252 TO PB.
           CALL 'SPCOD2' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0077 ' ZB.
           MOVE 'J-EZ5xfJ' TO PT.
           CALL 'SPTXT2' USING PT.
           DISPLAY 'CAL0078 <' PT '>'.
           MOVE -999 TO PB.
           CALL 'SPCHN2' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0079 ' ZB.
           MOVE 0.19 TO PA.
           MOVE 58 TO PB.
           MOVE '-' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL2' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0080 ' ZA ' ' ZB ' ' PO ' ' PR.
           DISPLAY '*END KCAL02'
           STOP RUN.
       END PROGRAM KCAL02.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCAL2.
       DATA DIVISION.
       LINKAGE SECTION.
       01 A PIC S9(3)V9(2) COMP-3.
       01 B PIC S9(4) COMP.
       01 O PIC X.
       01 R PIC S9(9)V9(2) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION USING A B O R.
       MAIN.
           EVALUATE O
           WHEN '+' COMPUTE R = A + B
           WHEN '-' COMPUTE R = A - B
           WHEN OTHER COMPUTE R = A * B
           END-EVALUATE.
           MOVE 1 TO A.
           MOVE 2 TO B.
           GOBACK.
       END PROGRAM SPCAL2.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPGAR2.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 N PIC S9(4) COMP VALUE 10.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           ADD 3 TO N.
           MOVE N TO B.
           EXIT PROGRAM.
       END PROGRAM SPGAR2.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPGRP2.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 I PIC S9(4) COMP VALUE 0.
       LINKAGE SECTION.
       01 G.
           05 N PIC S9(3) COMP-3 OCCURS 3.
           05 S PIC S9(4) COMP.
           05 M PIC X(3).
       PROCEDURE DIVISION USING G.
       MAIN.
           MOVE 0 TO S.
           PERFORM VARYING I FROM 1 BY 1 UNTIL I > 3
           ADD N(I) TO S
           END-PERFORM.
           IF S < 0 MOVE 'NEG' TO M ELSE MOVE 'POS' TO M END-IF.
           GOBACK.
       END PROGRAM SPGRP2.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPTXT2.
       DATA DIVISION.
       LINKAGE SECTION.
       01 T PIC X(8).
       PROCEDURE DIVISION USING T.
       MAIN.
           MOVE T(5:4) TO T(1:4).
           INSPECT T REPLACING ALL 'A' BY '*'.
           GOBACK.
       END PROGRAM SPTXT2.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCHN2.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           ADD 1 TO B.
           CALL 'SPDBL2' USING B.
           ADD 1 TO B.
           GOBACK.
       END PROGRAM SPCHN2.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPDBL2.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           COMPUTE B = B * 2.
           GOBACK.
       END PROGRAM SPDBL2.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCOD2.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           MOVE B TO RETURN-CODE.
           GOBACK.
       END PROGRAM SPCOD2.
