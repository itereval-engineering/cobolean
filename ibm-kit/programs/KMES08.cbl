       IDENTIFICATION DIVISION.
       PROGRAM-ID. KMES08.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 HXI PIC X(16).
       01 HXT PIC X(7).
       01 HXN PIC 9(4).
       01 HXK PIC 9(4).
       01 HXO PIC 9(4).
       01 HXQ PIC 9(4).
       01 HXR PIC 9(4).
       01 HXD PIC X(16) VALUE '0123456789ABCDEF'.
       01 HXS PIC X(32).
       01 G-0 PIC X(1).
       01 P-0 REDEFINES G-0 PIC 9P COMP-3.
       01 R-0 PIC S9(9)V9(6) SIGN LEADING SEPARATE.
       01 W-0 PIC S9(4) COMP.
       01 G-1 PIC X(2).
       01 P-1 REDEFINES G-1 PIC 9P COMP.
       01 R-1 PIC S9(9)V9(6) SIGN LEADING SEPARATE.
       01 W-1 PIC S9(4) COMP.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KMES08'.
      *TEST MES0071
           MOVE 95 TO P-0
           DISPLAY 'MES0071 <' P-0 '>'
           MOVE P-0 TO R-0
           DISPLAY 'MES0071 ' R-0
           COMPUTE R-0 = P-0 * 2
           DISPLAY 'MES0071 ' R-0
           COMPUTE R-0 = P-0 / 3
           DISPLAY 'MES0071 ' R-0
           MOVE G-0 TO HXI
           MOVE 1 TO HXN
           MOVE 'MES0071' TO HXT
           PERFORM HEXA.
      *TEST MES0072
           MOVE 95 TO P-1
           DISPLAY 'MES0072 <' P-1 '>'
           MOVE P-1 TO R-1
           DISPLAY 'MES0072 ' R-1
           COMPUTE R-1 = P-1 * 2
           DISPLAY 'MES0072 ' R-1
           COMPUTE R-1 = P-1 / 3
           DISPLAY 'MES0072 ' R-1
           MOVE G-1 TO HXI
           MOVE 2 TO HXN
           MOVE 'MES0072' TO HXT
           PERFORM HEXA.
      *ENDTESTS
           DISPLAY '*END KMES08'
           STOP RUN.
       HEXA.
           MOVE SPACES TO HXS
           PERFORM VARYING HXK FROM 1 BY 1 UNTIL HXK > HXN
           MOVE FUNCTION ORD(HXI(HXK:1)) TO HXO
           SUBTRACT 1 FROM HXO
           DIVIDE HXO BY 16 GIVING HXQ REMAINDER HXR
           ADD 1 TO HXQ
           ADD 1 TO HXR
           COMPUTE HXO = HXK * 2
           MOVE HXD(HXR:1) TO HXS(HXO:1)
           SUBTRACT 1 FROM HXO
           MOVE HXD(HXQ:1) TO HXS(HXO:1)
           END-PERFORM
           DISPLAY HXT ' ' HXS.
