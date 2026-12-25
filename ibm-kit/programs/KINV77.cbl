       IDENTIFICATION DIVISION.
       PROGRAM-ID. KINV77.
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
       01 G-0 PIC X(2) VALUE X'C1C2'.
       01 F-0 REDEFINES G-0 PIC S9(3) COMP-3.
       01 R-0 PIC S9(9) SIGN LEADING SEPARATE.
       01 E-0 PIC ZZ9.
       01 K-0 PIC X(3).
       01 H-0 REDEFINES K-0 PIC S9(3).
       01 Q-0 PIC X(2).
       01 P-0 REDEFINES Q-0 PIC S9(3) COMP-3.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KINV77'.
      *TEST INV0077
           MOVE F-0 TO P-0
           MOVE Q-0 TO HXI
           MOVE 2 TO HXN
           MOVE 'INV0077' TO HXT
           PERFORM HEXA.
      *ENDTESTS
           DISPLAY '*END KINV77'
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
