       IDENTIFICATION DIVISION.
       PROGRAM-ID. KCAL01.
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
           DISPLAY '*START KCAL01'.
           MOVE 0 TO PB.
           MOVE -674 TO PB.
           CALL 'SPCHN1' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0001 ' ZB.
           MOVE 824 TO PB.
           CALL 'SPCOD1' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0002 ' ZB.
           MOVE -914 TO PB.
           CALL 'SPCHN1' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0003 ' ZB.
           MOVE 'nSxJ;8.u' TO PT.
           CALL 'SPTXT1' USING PT.
           DISPLAY 'CAL0004 <' PT '>'.
           MOVE 0.69 TO PA.
           MOVE 9758 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0005 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 197 TO TN(1).
           MOVE 741 TO TN(2).
           MOVE 392 TO TN(3).
           CALL 'SPGRP1' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0006 ' ZB ' ' TM.
           CALL 'SPGAR1' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0007 ' ZB.
           MOVE -616.96 TO PA.
           MOVE 8771 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0008 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 'wNDX9hEM' TO PT.
           CALL 'SPTXT1' USING PT.
           DISPLAY 'CAL0009 <' PT '>'.
           MOVE 3.29 TO PA.
           MOVE 86 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0010 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -711 TO TN(1).
           MOVE -999 TO TN(2).
           MOVE 706 TO TN(3).
           CALL 'SPGRP1' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0011 ' ZB ' ' TM.
           MOVE -819 TO PB.
           CALL 'SPCHN1' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0012 ' ZB.
           MOVE -0.98 TO PA.
           MOVE 1000 TO PB.
           MOVE '-' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING BY CONTENT PA PB PO BY REFERENCE PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0013 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -854.78 TO PA.
           MOVE 23 TO PB.
           MOVE '-' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0014 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 957 TO PB.
           CALL 'SPCOD1' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0015 ' ZB.
           MOVE 'axn8Ez.k' TO PT.
           CALL 'SPTXT1' USING PT.
           DISPLAY 'CAL0016 <' PT '>'.
           CALL 'SPGAR1' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0017 ' ZB.
           MOVE 0.09 TO PA.
           MOVE 1000 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0018 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE ':cOVhB&c' TO PT.
           CALL 'SPTXT1' USING PT.
           DISPLAY 'CAL0019 <' PT '>'.
           MOVE '>31Ff32b' TO PT.
           CALL 'SPTXT1' USING PT.
           DISPLAY 'CAL0020 <' PT '>'.
           MOVE -334.32 TO PA.
           MOVE 3259 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0021 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -8.14 TO PA.
           MOVE -5447 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0022 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 'w3tL+/XM' TO PT.
           CALL 'SPTXT1' USING PT.
           DISPLAY 'CAL0023 <' PT '>'.
           MOVE 2713 TO PB.
           CALL 'SPCOD1' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0024 ' ZB.
           MOVE 614 TO PB.
           CALL 'SPCHN1' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0025 ' ZB.
           MOVE -18.47 TO PA.
           MOVE 0 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0026 ' ZA ' ' ZB ' ' PO ' ' PR.
           CALL 'SPGAR1' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0027 ' ZB.
           MOVE -512 TO TN(1).
           MOVE 120 TO TN(2).
           MOVE -998 TO TN(3).
           CALL 'SPGRP1' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0028 ' ZB ' ' TM.
           MOVE 999.99 TO PA.
           MOVE 5 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0029 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE -120.44 TO PA.
           MOVE -7763 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0030 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 430.13 TO PA.
           MOVE 2127 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0031 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 3806 TO PB.
           CALL 'SPCOD1' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0032 ' ZB.
           CALL 'SPGAR1' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0033 ' ZB.
           MOVE -958 TO PB.
           CALL 'SPCHN1' USING PB.
           MOVE PB TO ZB.
           DISPLAY 'CAL0034 ' ZB.
           MOVE 100 TO TN(1).
           MOVE 894 TO TN(2).
           MOVE 2 TO TN(3).
           CALL 'SPGRP1' USING TG.
           MOVE TS TO ZB.
           DISPLAY 'CAL0035 ' ZB ' ' TM.
           MOVE 8.94 TO PA.
           MOVE 0 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0036 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 2667 TO PB.
           CALL 'SPCOD1' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0037 ' ZB.
           MOVE 54.11 TO PA.
           MOVE -3630 TO PB.
           MOVE '+' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0038 ' ZA ' ' ZB ' ' PO ' ' PR.
           MOVE 1732 TO PB.
           CALL 'SPCOD1' USING PB.
           MOVE RETURN-CODE TO ZB.
           MOVE 0 TO RETURN-CODE.
           DISPLAY 'CAL0039 ' ZB.
           MOVE 154.32 TO PA.
           MOVE 3461 TO PB.
           MOVE '*' TO PO.
           MOVE 0 TO PR.
           CALL 'SPCAL1' USING PA PB PO PR.
           MOVE PA TO ZA.
           MOVE PB TO ZB.
           DISPLAY 'CAL0040 ' ZA ' ' ZB ' ' PO ' ' PR.
           DISPLAY '*END KCAL01'
           STOP RUN.
       END PROGRAM KCAL01.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCAL1.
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
       END PROGRAM SPCAL1.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPGAR1.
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
       END PROGRAM SPGAR1.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPGRP1.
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
       END PROGRAM SPGRP1.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPTXT1.
       DATA DIVISION.
       LINKAGE SECTION.
       01 T PIC X(8).
       PROCEDURE DIVISION USING T.
       MAIN.
           MOVE T(5:4) TO T(1:4).
           INSPECT T REPLACING ALL 'A' BY '*'.
           GOBACK.
       END PROGRAM SPTXT1.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCHN1.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           ADD 1 TO B.
           CALL 'SPDBL1' USING B.
           ADD 1 TO B.
           GOBACK.
       END PROGRAM SPCHN1.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPDBL1.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           COMPUTE B = B * 2.
           GOBACK.
       END PROGRAM SPDBL1.
       IDENTIFICATION DIVISION.
       PROGRAM-ID. SPCOD1.
       DATA DIVISION.
       LINKAGE SECTION.
       01 B PIC S9(4) COMP.
       PROCEDURE DIVISION USING B.
       MAIN.
           MOVE B TO RETURN-CODE.
           GOBACK.
       END PROGRAM SPCOD1.
