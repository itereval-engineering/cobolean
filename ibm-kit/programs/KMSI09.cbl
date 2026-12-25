       IDENTIFICATION DIVISION.
       PROGRAM-ID. KMSI09.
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
           05 T-0 PIC X(3).
           05 U-0 REDEFINES T-0 PIC X(2) OCCURS 3.
       01 L-0 PIC 9(4).
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KMSI09'.
      *TEST MES0509
           MOVE ALL '.' TO G-0
           MOVE FUNCTION LENGTH(G-0) TO L-0
           DISPLAY 'MES0509 ' L-0 ' <' G-0 '>'.
      *ENDTESTS
           DISPLAY '*END KMSI09'
           STOP RUN.
