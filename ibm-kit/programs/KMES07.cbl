       IDENTIFICATION DIVISION.
       PROGRAM-ID. KMES07.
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
       01 G-0 PIC X(2).
       01 P-0 REDEFINES G-0 PIC VPP99.
       01 R-0 PIC S9(9)V9(6) SIGN LEADING SEPARATE.
       01 W-0 PIC S9(4) COMP.
       01 G-1 PIC X(2).
       01 P-1 REDEFINES G-1 PIC VPP99 COMP-3.
       01 R-1 PIC S9(9)V9(6) SIGN LEADING SEPARATE.
       01 W-1 PIC S9(4) COMP.
       01 G-2 PIC X(2).
       01 P-2 REDEFINES G-2 PIC VPP99 COMP.
       01 R-2 PIC S9(9)V9(6) SIGN LEADING SEPARATE.
       01 W-2 PIC S9(4) COMP.
       01 G-3 PIC X(1).
       01 P-3 REDEFINES G-3 PIC S9PP.
       01 R-3 PIC S9(9)V9(6) SIGN LEADING SEPARATE.
       01 W-3 PIC S9(4) COMP.
       01 G-4 PIC X(1).
       01 P-4 REDEFINES G-4 PIC S9PP COMP-3.
       01 R-4 PIC S9(9)V9(6) SIGN LEADING SEPARATE.
       01 W-4 PIC S9(4) COMP.
       01 G-5 PIC X(2).
       01 P-5 REDEFINES G-5 PIC S9PP COMP.
       01 R-5 PIC S9(9)V9(6) SIGN LEADING SEPARATE.
       01 W-5 PIC S9(4) COMP.
       01 G-6 PIC X(3).
       01 P-6 REDEFINES G-6 PIC 9(3)P(4).
       01 R-6 PIC S9(9)V9(6) SIGN LEADING SEPARATE.
       01 W-6 PIC S9(4) COMP.
       01 G-7 PIC X(2).
       01 P-7 REDEFINES G-7 PIC 9(3)P(4) COMP-3.
       01 R-7 PIC S9(9)V9(6) SIGN LEADING SEPARATE.
       01 W-7 PIC S9(4) COMP.
       01 G-8 PIC X(2).
       01 P-8 REDEFINES G-8 PIC 9(3)P(4) COMP.
       01 R-8 PIC S9(9)V9(6) SIGN LEADING SEPARATE.
       01 W-8 PIC S9(4) COMP.
       01 G-9 PIC X(1).
       01 P-9 REDEFINES G-9 PIC 9P.
       01 R-9 PIC S9(9)V9(6) SIGN LEADING SEPARATE.
       01 W-9 PIC S9(4) COMP.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KMES07'.
      *TEST MES0061
           MOVE 0.0012 TO P-0
           DISPLAY 'MES0061 <' P-0 '>'
           MOVE P-0 TO R-0
           DISPLAY 'MES0061 ' R-0
           COMPUTE R-0 = P-0 * 2
           DISPLAY 'MES0061 ' R-0
           COMPUTE R-0 = P-0 / 3
           DISPLAY 'MES0061 ' R-0
           MOVE G-0 TO HXI
           MOVE 2 TO HXN
           MOVE 'MES0061' TO HXT
           PERFORM HEXA.
      *TEST MES0062
           MOVE 0.0012 TO P-1
           DISPLAY 'MES0062 <' P-1 '>'
           MOVE P-1 TO R-1
           DISPLAY 'MES0062 ' R-1
           COMPUTE R-1 = P-1 * 2
           DISPLAY 'MES0062 ' R-1
           COMPUTE R-1 = P-1 / 3
           DISPLAY 'MES0062 ' R-1
           MOVE G-1 TO HXI
           MOVE 2 TO HXN
           MOVE 'MES0062' TO HXT
           PERFORM HEXA.
      *TEST MES0063
           MOVE 0.0012 TO P-2
           DISPLAY 'MES0063 <' P-2 '>'
           MOVE P-2 TO R-2
           DISPLAY 'MES0063 ' R-2
           COMPUTE R-2 = P-2 * 2
           DISPLAY 'MES0063 ' R-2
           COMPUTE R-2 = P-2 / 3
           DISPLAY 'MES0063 ' R-2
           MOVE G-2 TO HXI
           MOVE 2 TO HXN
           MOVE 'MES0063' TO HXT
           PERFORM HEXA.
      *TEST MES0064
           MOVE -700 TO P-3
           DISPLAY 'MES0064 <' P-3 '>'
           MOVE P-3 TO R-3
           DISPLAY 'MES0064 ' R-3
           COMPUTE R-3 = P-3 * 2
           DISPLAY 'MES0064 ' R-3
           COMPUTE R-3 = P-3 / 3
           DISPLAY 'MES0064 ' R-3
           MOVE G-3 TO HXI
           MOVE 1 TO HXN
           MOVE 'MES0064' TO HXT
           PERFORM HEXA.
      *TEST MES0065
           MOVE -700 TO P-4
           DISPLAY 'MES0065 <' P-4 '>'
           MOVE P-4 TO R-4
           DISPLAY 'MES0065 ' R-4
           COMPUTE R-4 = P-4 * 2
           DISPLAY 'MES0065 ' R-4
           COMPUTE R-4 = P-4 / 3
           DISPLAY 'MES0065 ' R-4
           MOVE G-4 TO HXI
           MOVE 1 TO HXN
           MOVE 'MES0065' TO HXT
           PERFORM HEXA.
      *TEST MES0066
           MOVE -700 TO P-5
           DISPLAY 'MES0066 <' P-5 '>'
           MOVE P-5 TO R-5
           DISPLAY 'MES0066 ' R-5
           COMPUTE R-5 = P-5 * 2
           DISPLAY 'MES0066 ' R-5
           COMPUTE R-5 = P-5 / 3
           DISPLAY 'MES0066 ' R-5
           MOVE G-5 TO HXI
           MOVE 2 TO HXN
           MOVE 'MES0066' TO HXT
           PERFORM HEXA.
      *TEST MES0067
           MOVE 1234567 TO P-6
           DISPLAY 'MES0067 <' P-6 '>'
           MOVE P-6 TO R-6
           DISPLAY 'MES0067 ' R-6
           COMPUTE R-6 = P-6 * 2
           DISPLAY 'MES0067 ' R-6
           COMPUTE R-6 = P-6 / 3
           DISPLAY 'MES0067 ' R-6
           MOVE G-6 TO HXI
           MOVE 3 TO HXN
           MOVE 'MES0067' TO HXT
           PERFORM HEXA.
      *TEST MES0068
           MOVE 1234567 TO P-7
           DISPLAY 'MES0068 <' P-7 '>'
           MOVE P-7 TO R-7
           DISPLAY 'MES0068 ' R-7
           COMPUTE R-7 = P-7 * 2
           DISPLAY 'MES0068 ' R-7
           COMPUTE R-7 = P-7 / 3
           DISPLAY 'MES0068 ' R-7
           MOVE G-7 TO HXI
           MOVE 2 TO HXN
           MOVE 'MES0068' TO HXT
           PERFORM HEXA.
      *TEST MES0069
           MOVE 1234567 TO P-8
           DISPLAY 'MES0069 <' P-8 '>'
           MOVE P-8 TO R-8
           DISPLAY 'MES0069 ' R-8
           COMPUTE R-8 = P-8 * 2
           DISPLAY 'MES0069 ' R-8
           COMPUTE R-8 = P-8 / 3
           DISPLAY 'MES0069 ' R-8
           MOVE G-8 TO HXI
           MOVE 2 TO HXN
           MOVE 'MES0069' TO HXT
           PERFORM HEXA.
      *TEST MES0070
           MOVE 95 TO P-9
           DISPLAY 'MES0070 <' P-9 '>'
           MOVE P-9 TO R-9
           DISPLAY 'MES0070 ' R-9
           COMPUTE R-9 = P-9 * 2
           DISPLAY 'MES0070 ' R-9
           COMPUTE R-9 = P-9 / 3
           DISPLAY 'MES0070 ' R-9
           MOVE G-9 TO HXI
           MOVE 1 TO HXN
           MOVE 'MES0070' TO HXT
           PERFORM HEXA.
      *ENDTESTS
           DISPLAY '*END KMES07'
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
