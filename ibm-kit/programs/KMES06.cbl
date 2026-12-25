       IDENTIFICATION DIVISION.
       PROGRAM-ID. KMES06.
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
       01 A-0 PIC S9(5)V9(2) COMP-3 VALUE 12345.67.
       01 B-0 PIC S9(3)V9(2) COMP-3 VALUE -7.03.
       01 N-0 PIC S9(3) COMP-3 VALUE 3.
       01 H-0 PIC S9(9) COMP VALUE 1000.
       01 T-0 PIC X(12) VALUE ' 1234.5678  '.
       01 R-0 PIC S9(12)V9(6) SIGN LEADING SEPARATE.
       01 A-1 PIC S9(5)V9(2) COMP-3 VALUE 12345.67.
       01 B-1 PIC S9(3)V9(2) COMP-3 VALUE -7.03.
       01 N-1 PIC S9(3) COMP-3 VALUE 3.
       01 H-1 PIC S9(9) COMP VALUE 1000.
       01 T-1 PIC X(12) VALUE ' 1234.5678  '.
       01 R-1 PIC S9(12)V9(6) SIGN LEADING SEPARATE.
       01 A-2 PIC S9(5)V9(2) COMP-3 VALUE 12345.67.
       01 B-2 PIC S9(3)V9(2) COMP-3 VALUE -7.03.
       01 N-2 PIC S9(3) COMP-3 VALUE 3.
       01 H-2 PIC S9(9) COMP VALUE 1000.
       01 T-2 PIC X(12) VALUE ' 1234.5678  '.
       01 R-2 PIC S9(12)V9(6) SIGN LEADING SEPARATE.
       01 A-3 PIC S9(5)V9(2) COMP-3 VALUE 12345.67.
       01 B-3 PIC S9(3)V9(2) COMP-3 VALUE -7.03.
       01 N-3 PIC S9(3) COMP-3 VALUE 3.
       01 H-3 PIC S9(9) COMP VALUE 1000.
       01 T-3 PIC X(12) VALUE ' 1234.5678  '.
       01 R-3 PIC S9(12)V9(6) SIGN LEADING SEPARATE.
       01 G-4 PIC X(2).
       01 P-4 REDEFINES G-4 PIC 99PPP.
       01 R-4 PIC S9(9)V9(6) SIGN LEADING SEPARATE.
       01 W-4 PIC S9(4) COMP.
       01 G-5 PIC X(2).
       01 P-5 REDEFINES G-5 PIC 99PPP COMP-3.
       01 R-5 PIC S9(9)V9(6) SIGN LEADING SEPARATE.
       01 W-5 PIC S9(4) COMP.
       01 G-6 PIC X(2).
       01 P-6 REDEFINES G-6 PIC 99PPP COMP.
       01 R-6 PIC S9(9)V9(6) SIGN LEADING SEPARATE.
       01 W-6 PIC S9(4) COMP.
       01 G-7 PIC X(2).
       01 P-7 REDEFINES G-7 PIC PPP99.
       01 R-7 PIC S9(9)V9(6) SIGN LEADING SEPARATE.
       01 W-7 PIC S9(4) COMP.
       01 G-8 PIC X(2).
       01 P-8 REDEFINES G-8 PIC PPP99 COMP-3.
       01 R-8 PIC S9(9)V9(6) SIGN LEADING SEPARATE.
       01 W-8 PIC S9(4) COMP.
       01 G-9 PIC X(2).
       01 P-9 REDEFINES G-9 PIC PPP99 COMP.
       01 R-9 PIC S9(9)V9(6) SIGN LEADING SEPARATE.
       01 W-9 PIC S9(4) COMP.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KMES06'.
      *TEST MES0051
           IF FUNCTION NUMVAL(T-0) = 1234.5678 DISPLAY 'MES0051 V' ELSE
               DISPLAY 'MES0051 F' END-IF.
      *TEST MES0052
           IF FUNCTION NUMVAL(T-1) > 1234.5677 DISPLAY 'MES0052 V' ELSE
               DISPLAY 'MES0052 F' END-IF.
      *TEST MES0053
           IF FUNCTION NUMVAL('0.1') * 3 = 0.3 DISPLAY 'MES0053 V' ELSE
               DISPLAY 'MES0053 F' END-IF.
      *TEST MES0054
           IF FUNCTION MOD(H-3, 7) / N-3 > 1.99 DISPLAY 'MES0054 V' ELSE
               DISPLAY 'MES0054 F' END-IF.
      *TEST MES0055
           MOVE 12345 TO P-4
           DISPLAY 'MES0055 <' P-4 '>'
           MOVE P-4 TO R-4
           DISPLAY 'MES0055 ' R-4
           COMPUTE R-4 = P-4 * 2
           DISPLAY 'MES0055 ' R-4
           COMPUTE R-4 = P-4 / 3
           DISPLAY 'MES0055 ' R-4
           MOVE G-4 TO HXI
           MOVE 2 TO HXN
           MOVE 'MES0055' TO HXT
           PERFORM HEXA.
      *TEST MES0056
           MOVE 12345 TO P-5
           DISPLAY 'MES0056 <' P-5 '>'
           MOVE P-5 TO R-5
           DISPLAY 'MES0056 ' R-5
           COMPUTE R-5 = P-5 * 2
           DISPLAY 'MES0056 ' R-5
           COMPUTE R-5 = P-5 / 3
           DISPLAY 'MES0056 ' R-5
           MOVE G-5 TO HXI
           MOVE 2 TO HXN
           MOVE 'MES0056' TO HXT
           PERFORM HEXA.
      *TEST MES0057
           MOVE 12345 TO P-6
           DISPLAY 'MES0057 <' P-6 '>'
           MOVE P-6 TO R-6
           DISPLAY 'MES0057 ' R-6
           COMPUTE R-6 = P-6 * 2
           DISPLAY 'MES0057 ' R-6
           COMPUTE R-6 = P-6 / 3
           DISPLAY 'MES0057 ' R-6
           MOVE G-6 TO HXI
           MOVE 2 TO HXN
           MOVE 'MES0057' TO HXT
           PERFORM HEXA.
      *TEST MES0058
           MOVE 0.00012 TO P-7
           DISPLAY 'MES0058 <' P-7 '>'
           MOVE P-7 TO R-7
           DISPLAY 'MES0058 ' R-7
           COMPUTE R-7 = P-7 * 2
           DISPLAY 'MES0058 ' R-7
           COMPUTE R-7 = P-7 / 3
           DISPLAY 'MES0058 ' R-7
           MOVE G-7 TO HXI
           MOVE 2 TO HXN
           MOVE 'MES0058' TO HXT
           PERFORM HEXA.
      *TEST MES0059
           MOVE 0.00012 TO P-8
           DISPLAY 'MES0059 <' P-8 '>'
           MOVE P-8 TO R-8
           DISPLAY 'MES0059 ' R-8
           COMPUTE R-8 = P-8 * 2
           DISPLAY 'MES0059 ' R-8
           COMPUTE R-8 = P-8 / 3
           DISPLAY 'MES0059 ' R-8
           MOVE G-8 TO HXI
           MOVE 2 TO HXN
           MOVE 'MES0059' TO HXT
           PERFORM HEXA.
      *TEST MES0060
           MOVE 0.00012 TO P-9
           DISPLAY 'MES0060 <' P-9 '>'
           MOVE P-9 TO R-9
           DISPLAY 'MES0060 ' R-9
           COMPUTE R-9 = P-9 * 2
           DISPLAY 'MES0060 ' R-9
           COMPUTE R-9 = P-9 / 3
           DISPLAY 'MES0060 ' R-9
           MOVE G-9 TO HXI
           MOVE 2 TO HXN
           MOVE 'MES0060' TO HXT
           PERFORM HEXA.
      *ENDTESTS
           DISPLAY '*END KMES06'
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
