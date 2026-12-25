       IDENTIFICATION DIVISION.
       PROGRAM-ID. KMSI13.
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
           05 E-0 OCCURS 2.
           10 A-0 PIC X(2).
           10 T-0 PIC X(3).
           10 U-0 REDEFINES T-0 PIC X(5).
       01 L-0 PIC 9(4).
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KMSI13'.
      *TEST MES0513
           MOVE ALL '.' TO G-0
           MOVE 'Z' TO A-0(2)
           MOVE FUNCTION LENGTH(G-0) TO L-0
           DISPLAY 'MES0513 ' L-0 ' <' G-0 '>'.
      *ENDTESTS
           DISPLAY '*END KMSI13'
           STOP RUN.
