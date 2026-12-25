       IDENTIFICATION DIVISION.
       PROGRAM-ID. KRIS15.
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
       01 G-0.
           05 A-0 PIC X(2).
           05 B-0 PIC 9(2).
           05 C-0 PIC S9(3) COMP-3.
           05 D-0 PIC S9(4) COMP.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KRIS15'.
      *TEST RIS0015
           MOVE G-0 TO HXI
           MOVE 8 TO HXN
           MOVE 'RIS0015' TO HXT
           PERFORM HEXA.
      *ENDTESTS
           DISPLAY '*END KRIS15'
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
