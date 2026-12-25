       IDENTIFICATION DIVISION.
       PROGRAM-ID. KMSI06.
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
           05 T-0.
           10 V-0 PIC X(1).
           10 W-0 PIC X(2).
           05 U-0 REDEFINES T-0 PIC X(5).
           05 S-0 PIC X(2).
       01 L-0 PIC 9(4).
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KMSI06'.
      *TEST MES0506
           MOVE ALL '.' TO G-0
           MOVE 'ZZ' TO S-0
           MOVE FUNCTION LENGTH(G-0) TO L-0
           DISPLAY 'MES0506 ' L-0 ' <' G-0 '>'.
      *ENDTESTS
           DISPLAY '*END KMSI06'
           STOP RUN.
