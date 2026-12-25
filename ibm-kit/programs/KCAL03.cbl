       IDENTIFICATION DIVISION.
       PROGRAM-ID. KCAL03.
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
           DISPLAY '*START KCAL03'.
           MOVE 0 TO PB.
           MOVE 880 TO PB.
           CALL 'SPCOD3' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0081 ' ZB.
           MOVE -0.80 TO PA.
           MOVE 4280 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0082 ' ZA ' ' ZB ' ' PO ' ' PR.
           CALL 'SPGAR3' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0083 ' ZB.
           MOVE -999 TO TN(1).
           MOVE 109 TO TN(2).
           MOVE 988 TO TN(3).
           CALL 'SPGRP3' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0084 ' ZB ' ' TM.
           MOVE 810.79 TO PA.
           MOVE -9176 TO PB.
           MOVE '-' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0085 ' ZA ' ' ZB ' ' PO ' ' PR.
           CALL 'SPGAR3' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0086 ' ZB.
           MOVE 435.29 TO PA.
           MOVE -2 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0087 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -1.30 TO PA.
           MOVE -236 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0088 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 100 TO PB.
           CALL 'SPCHN3' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0089 ' ZB.
           MOVE 'AdRNm(:b' TO PT.
           CALL 'SPTXT3' USING PT.
           DISPLAY 'CAL0090 <' PT '>'.
           MOVE -6.64 TO PA.
           MOVE 3203 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0091 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 1021 TO PB.
           CALL 'SPCOD3' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0092 ' ZB.
           MOVE 'dr(M1YwP' TO PT.
           CALL 'SPTXT3' USING PT.
           DISPLAY 'CAL0093 <' PT '>'.
           CALL 'SPGAR3' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0094 ' ZB.
           MOVE -183.17 TO PA.
           MOVE 6907 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0095 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -999 TO PB.
           CALL 'SPCHN3' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0096 ' ZB.
           MOVE 467 TO TN(1).
           MOVE 173 TO TN(2).
           MOVE -999 TO TN(3).
           CALL 'SPGRP3' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0097 ' ZB ' ' TM.
           MOVE 544.34 TO PA.
           MOVE 9065 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0098 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -0.58 TO PA.
           MOVE -9270 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0099 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 'VD7OjXg%' TO PT.
           CALL 'SPTXT3' USING PT.
           DISPLAY 'CAL0100 <' PT '>'.
           MOVE 'Sr>GRnx/' TO PT.
           CALL 'SPTXT3' USING PT.
           DISPLAY 'CAL0101 <' PT '>'.
           MOVE 610.01 TO PA.
           MOVE 3544 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0102 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 566 TO TN(1).
           MOVE 245 TO TN(2).
           MOVE 274 TO TN(3).
           CALL 'SPGRP3' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0103 ' ZB ' ' TM.
           MOVE -813.44 TO PA.
           MOVE 5280 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0104 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 782.86 TO PA.
           MOVE 0 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0105 ' ZA ' ' ZB ' ' PO ' ' PR.
           CALL 'SPGAR3' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0106 ' ZB.
           MOVE -194.34 TO PA.
           MOVE 9999 TO PB.
           MOVE '-' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0107 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 'H8U=Vpq*' TO PT.
           CALL 'SPTXT3' USING PT.
           DISPLAY 'CAL0108 <' PT '>'.
           CALL 'SPGAR3' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0109 ' ZB.
           MOVE 'SNVY(AP_' TO PT.
           CALL 'SPTXT3' USING PT.
           DISPLAY 'CAL0110 <' PT '>'.
           MOVE 449.91 TO PA.
           MOVE 3703 TO PB.
           MOVE '-' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0111 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 811.50 TO PA.
           MOVE -4 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0112 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -945.85 TO PA.
           MOVE 9647 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0113 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 'os7.& *f' TO PT.
           CALL 'SPTXT3' USING PT.
           DISPLAY 'CAL0114 <' PT '>'.
           MOVE 'QRQgIs5,' TO PT.
           CALL 'SPTXT3' USING PT.
           DISPLAY 'CAL0115 <' PT '>'.
           MOVE 467.23 TO PA.
           MOVE -5521 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0116 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 723 TO TN(1).
           MOVE 0 TO TN(2).
           MOVE 579 TO TN(3).
           CALL 'SPGRP3' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0117 ' ZB ' ' TM.
           MOVE 2359 TO PB.
           CALL 'SPCOD3' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0118 ' ZB.
           MOVE -888.91 TO PA.
           MOVE -3 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL3' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0119 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 'Z=72VfF=' TO PT.
           CALL 'SPTXT3' USING PT.
           DISPLAY 'CAL0120 <' PT '>'.
           DISPLAY '*END KCAL03'
           STOP RUN.
       END PROGRAM KCAL03.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCAL3.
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
       END PROGRAM SPCAL3.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPGAR3.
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
       END PROGRAM SPGAR3.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPGRP3.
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
       END PROGRAM SPGRP3.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPTXT3.
       DATA DIVISION.
       LINKAGE SECTION.
       01 T PIC X(8).
       PROCEDURE DIVISION USING T.
       MAIN.
           MOVE T(5:4) TO T(1:4).
           INSPECT T REPLACING ALL 'A' BY '*'.
           GOBACK.
       END PROGRAM SPTXT3.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCHN3.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           ADD 1 TO B.
           CALL 'SPDBL3' USING B.
           ADD 1 TO B.
           GOBACK.
       END PROGRAM SPCHN3.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPDBL3.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           COMPUTE B = B * 2.
           GOBACK.
       END PROGRAM SPDBL3.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCOD3.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           MOVE B TO RETURN-CODE.
           GOBACK.
       END PROGRAM SPCOD3.
