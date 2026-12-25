       IDENTIFICATION DIVISION.
       PROGRAM-ID. KSON01.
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
       01 A1-0 PIC X VALUE '0'.
       01 G2-0.
           05 F2-0 PIC S9(4) COMP VALUE 1.
       01 G3-0.
           05 F3-0 PIC S9(4) COMP-5 VALUE 1.
       01 G4-0.
           05 F4-0 PIC 9(3) COMP-3 VALUE 1.
       01 A-1 PIC S9 COMP-3 VALUE 1.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KSON01'.
      *TEST SON0001
           MOVE A1-0 TO HXI
           MOVE 1 TO HXN
           MOVE 'SON0001' TO HXT
           PERFORM HEXA
           MOVE G2-0 TO HXI
           MOVE 2 TO HXN
           MOVE 'SON0001' TO HXT
           PERFORM HEXA
           MOVE G3-0 TO HXI
           MOVE 2 TO HXN
           MOVE 'SON0001' TO HXT
           PERFORM HEXA
           MOVE G4-0 TO HXI
           MOVE 2 TO HXN
           MOVE 'SON0001' TO HXT
           PERFORM HEXA
           IF 'a' < A1-0 DISPLAY 'SON0001 SEQ E' ELSE DISPLAY
               'SON0001 SEQ A' END-IF.
      *TEST SON0002
           DISPLAY 'SON0002 <' A-1 '>'.
      *ENDTESTS
           DISPLAY '*END KSON01'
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
