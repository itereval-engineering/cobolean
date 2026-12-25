       IDENTIFICATION DIVISION.
       PROGRAM-ID. KRIS13.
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
       01 E1-0 PIC -9.9.
       01 E2-0 PIC Z9.9CR.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KRIS13'.
      *TEST RIS0013
           MOVE A-0 TO E1-0
           MOVE A-0 TO E2-0
           DISPLAY 'RIS0013 <' E1-0 '><' E2-0 '>'.
      *ENDTESTS
           DISPLAY '*END KRIS13'
           STOP RUN.
