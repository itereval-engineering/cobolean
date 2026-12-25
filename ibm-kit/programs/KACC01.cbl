       IDENTIFICATION DIVISION.
       PROGRAM-ID. KACC01.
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
       01 A-0 PIC X(5).
       01 A-1 PIC X(12).
       01 A-2 PIC 9(3).
       01 A-3 PIC 9(3)V99.
       01 R-3 PIC S9(6)V9(2) SIGN LEADING SEPARATE.
       01 A-4.
           05 B-4 PIC X(2).
           05 C-4 PIC 9(2).
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KACC01'.
      *TEST ACC0001
           ACCEPT A-0
           DISPLAY 'ACC0001 <' A-0 '>'.
      *TEST ACC0002
           ACCEPT A-1
           DISPLAY 'ACC0002 <' A-1 '>'.
      *TEST ACC0003
           ACCEPT A-2
           DISPLAY 'ACC0003 <' A-2 '>'.
      *TEST ACC0004
           ACCEPT A-3
           MOVE A-3 TO R-3
           DISPLAY 'ACC0004 ' R-3.
      *TEST ACC0005
           ACCEPT A-4
           DISPLAY 'ACC0005 <' B-4 '><' C-4 '>'.
      *ENDTESTS
           DISPLAY '*END KACC01'
           STOP RUN.
