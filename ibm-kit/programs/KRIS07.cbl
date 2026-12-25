       IDENTIFICATION DIVISION.
       PROGRAM-ID. KRIS07.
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
       01 T-0.
           05 X-0 PIC X OCCURS 3 VALUE 'A'.
       01 I-0 PIC 9 VALUE 5.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KRIS07'.
      *TEST RIS0007
           DISPLAY 'RIS0007 <' X-0(I-0) '>'.
      *ENDTESTS
           DISPLAY '*END KRIS07'
           STOP RUN.
