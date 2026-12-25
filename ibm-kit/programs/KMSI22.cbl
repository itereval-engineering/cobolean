       IDENTIFICATION DIVISION.
       PROGRAM-ID. KMSI22.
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
       01 P-0 PIC S9(16)PPP.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KMSI22'.
      *TEST MES0522
           MOVE 0 TO P-0
           DISPLAY 'MES0522 <' P-0 '>'.
      *ENDTESTS
           DISPLAY '*END KMSI22'
           STOP RUN.
