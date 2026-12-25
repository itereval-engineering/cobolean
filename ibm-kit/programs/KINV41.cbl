       IDENTIFICATION DIVISION.
       PROGRAM-ID. KINV41.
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
       01 G-0 PIC X(3) VALUE '1.5'.
       01 F-0 REDEFINES G-0 PIC 9(3).
       01 R-0 PIC S9(9) SIGN LEADING SEPARATE.
       01 E-0 PIC ZZ9.
       01 K-0 PIC X(3).
       01 H-0 REDEFINES K-0 PIC 9(3).
       01 Q-0 PIC X(2).
       01 P-0 REDEFINES Q-0 PIC S9(3) COMP-3.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KINV41'.
      *TEST INV0041
           MOVE F-0 TO E-0
           DISPLAY 'INV0041 <' E-0 '>'.
      *ENDTESTS
           DISPLAY '*END KINV41'
           STOP RUN.
