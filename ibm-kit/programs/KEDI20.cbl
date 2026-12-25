       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDI20.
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
       01 A-0 PIC S9(4) COMP-3 VALUE 9.
       01 E-0 PIC ZZ,ZZZ.ZZCR.
       01 A-1 PIC S9(4)V9(2) COMP-3 VALUE 0.17.
       01 E-1 PIC $(2).
       01 A-2 PIC S9(5) COMP-3 VALUE 52.
       01 E-2 PIC $(4) BLANK WHEN ZERO.
       01 A-3 PIC S9(7)V9(3) COMP-3 VALUE 6385360.835.
       01 E-3 PIC Z(2)ZZ.ZZ.
       01 A-4 PIC S9(3)V9(2) COMP-3 VALUE 845.54.
       01 E-4 PIC Z(6)9.99+.
       01 A-5 PIC S9(1)V9(2) COMP-3 VALUE 3.24.
       01 E-5 PIC -9(4).
       01 A-6 PIC S9(6)V9(2) COMP-3 VALUE 0.16.
       01 E-6 PIC *(4)**.**.
       01 A-7 PIC S9(7)V9(2) COMP-3 VALUE -1000000.00.
       01 E-7 PIC ZZZ,ZZZ,ZZ9.
       01 A-8 PIC S9(5)V9(1) COMP-3 VALUE 41635.3.
       01 E-8 PIC --,--9.99.
       01 A-9 PIC S9(1)V9(3) COMP-3 VALUE 0.008.
       01 E-9 PIC ZZB9/9.
       01 A-10 PIC S9(7)V9(3) COMP-3 VALUE 9513848.861.
       01 E-10 PIC --,--9.99.
       01 A-11 PIC S9(2)V9(2) COMP-3 VALUE 0.02.
       01 E-11 PIC $ZZ,ZZ9.99.
       01 A-12 PIC S9(4)V9(2) COMP-3 VALUE -23.57.
       01 E-12 PIC 0Z(3)9.
       01 A-13 PIC S9(4)V9(3) COMP-3 VALUE -0.003.
       01 E-13 PIC Z,ZZZ.
       01 A-14 PIC S9(5) COMP-3 VALUE 0.
       01 E-14 PIC $$$,$$$.$$.
       01 A-15 PIC S9(4)V9(1) COMP-3 VALUE 0.5.
       01 E-15 PIC *,***.99.
       01 A-16 PIC S9(5)V9(2) COMP-3 VALUE 17846.79.
       01 E-16 PIC Z(6)9.99+.
       01 A-17 PIC S9(4)V9(2) COMP-3 VALUE 0.06.
       01 E-17 PIC --,---.--.
       01 A-18 PIC S9(7)V9(2) COMP-3 VALUE -9.99.
       01 E-18 PIC $(3)9.99.
       01 A-19 PIC S9(2) COMP-3 VALUE 10.
       01 E-19 PIC Z(3)9B-.
       01 A-20 PIC S9(4)V9(2) COMP-3 VALUE 4.01.
       01 E-20 PIC $$$,$$$.$$.
       01 A-21 PIC S9(1)V9(1) COMP-3 VALUE -9.9.
       01 E-21 PIC Z(2)9.99.
       01 A-22 PIC S9(6)V9(2) COMP-3 VALUE 518222.02.
       01 E-22 PIC -(6)9.99.
       01 A-23 PIC S9(3)V9(3) COMP-3 VALUE -999.999.
       01 E-23 PIC ****.
       01 A-24 PIC S9(4) COMP-3 VALUE -8952.
       01 E-24 PIC $*,**9.99CR.
       01 A-25 PIC S9(2)V9(2) COMP-3 VALUE -0.06.
       01 E-25 PIC Z,ZZZ.
       01 A-26 PIC S9(1)V9(1) COMP-3 VALUE 0.9.
       01 E-26 PIC ZZ,ZZZ.ZZCR.
       01 A-27 PIC S9(2)V9(2) COMP-3 VALUE 0.74.
       01 E-27 PIC $(6).
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDI20'.
      *TEST EDI0972
           MOVE A-0 TO E-0
           DISPLAY 'EDI0972 <' E-0 '>'.
      *TEST EDI0973
           MOVE A-1 TO E-1
           DISPLAY 'EDI0973 <' E-1 '>'.
      *TEST EDI0974
           MOVE A-2 TO E-2
           DISPLAY 'EDI0974 <' E-2 '>'.
      *TEST EDI0975
           MOVE A-3 TO E-3
           DISPLAY 'EDI0975 <' E-3 '>'.
      *TEST EDI0976
           MOVE A-4 TO E-4
           DISPLAY 'EDI0976 <' E-4 '>'.
      *TEST EDI0977
           MOVE A-5 TO E-5
           DISPLAY 'EDI0977 <' E-5 '>'.
      *TEST EDI0978
           MOVE A-6 TO E-6
           DISPLAY 'EDI0978 <' E-6 '>'.
      *TEST EDI0979
           MOVE A-7 TO E-7
           DISPLAY 'EDI0979 <' E-7 '>'.
      *TEST EDI0980
           MOVE A-8 TO E-8
           DISPLAY 'EDI0980 <' E-8 '>'.
      *TEST EDI0981
           MOVE A-9 TO E-9
           DISPLAY 'EDI0981 <' E-9 '>'.
      *TEST EDI0982
           MOVE A-10 TO E-10
           DISPLAY 'EDI0982 <' E-10 '>'.
      *TEST EDI0983
           MOVE A-11 TO E-11
           DISPLAY 'EDI0983 <' E-11 '>'.
      *TEST EDI0984
           MOVE A-12 TO E-12
           DISPLAY 'EDI0984 <' E-12 '>'.
      *TEST EDI0986
           MOVE A-13 TO E-13
           DISPLAY 'EDI0986 <' E-13 '>'.
      *TEST EDI0987
           MOVE A-14 TO E-14
           DISPLAY 'EDI0987 <' E-14 '>'.
      *TEST EDI0988
           MOVE A-15 TO E-15
           DISPLAY 'EDI0988 <' E-15 '>'.
      *TEST EDI0989
           MOVE A-16 TO E-16
           DISPLAY 'EDI0989 <' E-16 '>'.
      *TEST EDI0990
           MOVE A-17 TO E-17
           DISPLAY 'EDI0990 <' E-17 '>'.
      *TEST EDI0991
           MOVE A-18 TO E-18
           DISPLAY 'EDI0991 <' E-18 '>'.
      *TEST EDI0992
           MOVE A-19 TO E-19
           DISPLAY 'EDI0992 <' E-19 '>'.
      *TEST EDI0993
           MOVE A-20 TO E-20
           DISPLAY 'EDI0993 <' E-20 '>'.
      *TEST EDI0994
           MOVE A-21 TO E-21
           DISPLAY 'EDI0994 <' E-21 '>'.
      *TEST EDI0995
           MOVE A-22 TO E-22
           DISPLAY 'EDI0995 <' E-22 '>'.
      *TEST EDI0996
           MOVE A-23 TO E-23
           DISPLAY 'EDI0996 <' E-23 '>'.
      *TEST EDI0997
           MOVE A-24 TO E-24
           DISPLAY 'EDI0997 <' E-24 '>'.
      *TEST EDI0998
           MOVE A-25 TO E-25
           DISPLAY 'EDI0998 <' E-25 '>'.
      *TEST EDI0999
           MOVE A-26 TO E-26
           DISPLAY 'EDI0999 <' E-26 '>'.
      *TEST EDI1000
           MOVE A-27 TO E-27
           DISPLAY 'EDI1000 <' E-27 '>'.
      *ENDTESTS
           DISPLAY '*END KEDI20'
           STOP RUN.
