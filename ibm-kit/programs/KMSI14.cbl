       IDENTIFICATION DIVISION.
       PROGRAM-ID. KMSI14.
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
       01 T-0 PIC X(3).
       01 U-0 REDEFINES T-0 PIC X(5).
       01 S-0 PIC X(2) VALUE 'ZZ'.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KMSI14'.
      *TEST MES0514
           MOVE 'ABCDE' TO U-0
           DISPLAY 'MES0514 <' T-0 '><' U-0 '><' S-0 '>'.
      *ENDTESTS
           DISPLAY '*END KMSI14'
           STOP RUN.
