       IDENTIFICATION DIVISION.
       PROGRAM-ID. KRIS14.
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
       01 A-0 PIC S9(3)V9(2) COMP-3 VALUE -0.04.
       01 G-0.
           05 F-0 PIC S9(3) COMP-3.
       01 H-0.
           05 K-0 PIC S9(3).
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KRIS14'.
      *TEST RIS0014
           MOVE A-0 TO F-0
           MOVE A-0 TO K-0
           MOVE G-0 TO HXI
           MOVE 2 TO HXN
           MOVE 'RIS0014' TO HXT
           PERFORM HEXA
           MOVE H-0 TO HXI
           MOVE 3 TO HXN
           MOVE 'RIS0014' TO HXT
           PERFORM HEXA.
      *ENDTESTS
           DISPLAY '*END KRIS14'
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
