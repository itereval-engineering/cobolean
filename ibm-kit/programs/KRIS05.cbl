       IDENTIFICATION DIVISION.
       PROGRAM-ID. KRIS05.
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
       01 Z-0 PIC 9 VALUE 0.
       01 R-0 PIC S9(9) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KRIS05'.
      *TEST RIS0005
           MOVE 5 TO R-0
           COMPUTE R-0 = 7 / Z-0
           DISPLAY 'RIS0005 ' R-0.
      *ENDTESTS
           DISPLAY '*END KRIS05'
           STOP RUN.
