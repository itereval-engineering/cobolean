       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDI02.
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
       01 A-0 PIC S9(4)V9(1) COMP-3 VALUE -0.9.
       01 E-0 PIC Z,ZZZ.
       01 A-1 PIC S9(2)V9(2) COMP-3 VALUE 0.01.
       01 E-1 PIC Z(4)9.99-.
       01 A-2 PIC S9(2)V9(2) COMP-3 VALUE 3.83.
       01 E-2 PIC 9(5)CR.
       01 A-3 PIC S9(4)V9(2) COMP-3 VALUE 4754.80.
       01 E-3 PIC Z(6)9.99-.
       01 A-4 PIC S9(2)V9(3) COMP-3 VALUE -99.999.
       01 E-4 PIC 9(5)CR.
       01 A-5 PIC S9(3)V9(3) COMP-3 VALUE 0.036.
       01 E-5 PIC *(4)9.99.
       01 A-6 PIC S9(5)V9(1) COMP-3 VALUE -62667.6.
       01 E-6 PIC ZZB9/9.
       01 A-7 PIC S9(6)V9(3) COMP-3 VALUE 86.042.
       01 E-7 PIC ZZ,ZZ9.99DB.
       01 A-8 PIC S9(6)V9(3) COMP-3 VALUE -0.090.
       01 E-8 PIC ZZ,ZZZ.ZZCR.
       01 A-9 PIC S9(4)V9(2) COMP-3 VALUE -9966.02.
       01 E-9 PIC $$,$$9.99.
       01 A-10 PIC S9(6)V9(3) COMP-3 VALUE 0.009.
       01 E-10 PIC Z(2)9.99-.
       01 A-11 PIC S9(3)V9(2) COMP-3 VALUE -0.34.
       01 E-11 PIC **,***,**9.99-.
       01 A-12 PIC S9(1)V9(3) COMP-3 VALUE 9.468.
       01 E-12 PIC ZZZ,ZZZ,ZZ9.
       01 A-13 PIC S9(2)V9(2) COMP-3 VALUE 0.00.
       01 E-13 PIC +ZZ,ZZ9.9.
       01 A-14 PIC S9(7)V9(2) COMP-3 VALUE -826163.92.
       01 E-14 PIC ZZZ,ZZZ,ZZ9.
       01 A-15 PIC S9(1)V9(3) COMP-3 VALUE -5.780.
       01 E-15 PIC $ZZ,ZZ9.99.
       01 A-16 PIC S9(6) COMP-3 VALUE -94.
       01 E-16 PIC 0Z(4)9.
       01 A-17 PIC S9(2)V9(1) COMP-3 VALUE 0.3.
       01 E-17 PIC +ZZ,ZZ9.9.
       01 A-18 PIC S9(2)V9(1) COMP-3 VALUE -40.4.
       01 E-18 PIC +(4)9.99.
       01 A-19 PIC S9(4)V9(1) COMP-3 VALUE -283.1.
       01 E-19 PIC ZZ0ZZ9.
       01 A-20 PIC S9(6) COMP-3 VALUE 56.
       01 E-20 PIC +ZZ,ZZ9.9 BLANK WHEN ZERO.
       01 A-21 PIC S9(1)V9(3) COMP-3 VALUE 0.007.
       01 E-21 PIC ++,++9.
       01 A-22 PIC S9(1)V9(2) COMP-3 VALUE 0.35.
       01 E-22 PIC 9(2).99.
       01 A-23 PIC S9(3)V9(3) COMP-3 VALUE -0.003.
       01 E-23 PIC ZZ0ZZ9.
       01 A-24 PIC S9(3) COMP-3 VALUE 9.
       01 E-24 PIC 9B99B99.
       01 A-25 PIC S9(5) COMP-3 VALUE 2.
       01 E-25 PIC ZZ,ZZ9.99DB.
       01 A-26 PIC S9(2)V9(1) COMP-3 VALUE -93.9.
       01 E-26 PIC 0Z(5)9.
       01 A-27 PIC S9(2)V9(1) COMP-3 VALUE 41.7.
       01 E-27 PIC Z(2)9.99+.
       01 A-28 PIC S9(5)V9(3) COMP-3 VALUE -56808.815.
       01 E-28 PIC +(4)9.99.
       01 A-29 PIC S9(2)V9(1) COMP-3 VALUE 0.0.
       01 E-29 PIC --,--9.99 BLANK WHEN ZERO.
       01 A-30 PIC S9(3)V9(1) COMP-3 VALUE -15.5.
       01 E-30 PIC $$$,$$$.$$.
       01 A-31 PIC S9(5)V9(2) COMP-3 VALUE -99999.99.
       01 E-31 PIC $ZZ,ZZ9.99.
       01 A-32 PIC S9(6) COMP-3 VALUE 2.
       01 E-32 PIC Z(2)9.99+.
       01 A-33 PIC S9(5)V9(2) COMP-3 VALUE 0.07.
       01 E-33 PIC $*,**9.99CR.
       01 A-34 PIC S9(7) COMP-3 VALUE 12.
       01 E-34 PIC $$,$$9.99.
       01 A-35 PIC S9(1)V9(1) COMP-3 VALUE 0.0.
       01 E-35 PIC BZZ9.9.
       01 A-36 PIC S9(5)V9(2) COMP-3 VALUE -22999.57.
       01 E-36 PIC +9(3).9 BLANK WHEN ZERO.
       01 A-37 PIC S9(7) COMP-3 VALUE 689.
       01 E-37 PIC +(5).
       01 A-38 PIC S9(7)V9(3) COMP-3 VALUE -7738665.992.
       01 E-38 PIC Z,ZZZ.
       01 A-39 PIC S9(2)V9(1) COMP-3 VALUE 26.4.
       01 E-39 PIC Z(4)9.99CR.
       01 A-40 PIC S9(3)V9(1) COMP-3 VALUE -1.7.
       01 E-40 PIC ****.
       01 A-41 PIC S9(4)V9(1) COMP-3 VALUE 1000.0.
       01 E-41 PIC +ZZ,ZZ9.9.
       01 A-42 PIC S9(2)V9(3) COMP-3 VALUE 82.509.
       01 E-42 PIC +9(2).9.
       01 A-43 PIC S9(5) COMP-3 VALUE -8.
       01 E-43 PIC *,***.99.
       01 A-44 PIC S9(2)V9(2) COMP-3 VALUE 0.23.
       01 E-44 PIC --,--9.99.
       01 A-45 PIC S9(7)V9(1) COMP-3 VALUE -2665.1.
       01 E-45 PIC $(2)9.99.
       01 A-46 PIC S9(3)V9(3) COMP-3 VALUE 0.010.
       01 E-46 PIC 99/99/99.
       01 A-47 PIC S9(1)V9(2) COMP-3 VALUE 0.98.
       01 E-47 PIC Z(3)9.99-.
       01 A-48 PIC S9(6)V9(2) COMP-3 VALUE 108216.24.
       01 E-48 PIC Z(2)9.99.
       01 A-49 PIC S9(5)V9(1) COMP-3 VALUE 0.5.
       01 E-49 PIC $(2)9.99.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDI02'.
      *TEST EDI0053
           MOVE A-0 TO E-0
           DISPLAY 'EDI0053 <' E-0 '>'.
      *TEST EDI0054
           MOVE A-1 TO E-1
           DISPLAY 'EDI0054 <' E-1 '>'.
      *TEST EDI0055
           MOVE A-2 TO E-2
           DISPLAY 'EDI0055 <' E-2 '>'.
      *TEST EDI0056
           MOVE A-3 TO E-3
           DISPLAY 'EDI0056 <' E-3 '>'.
      *TEST EDI0057
           MOVE A-4 TO E-4
           DISPLAY 'EDI0057 <' E-4 '>'.
      *TEST EDI0059
           MOVE A-5 TO E-5
           DISPLAY 'EDI0059 <' E-5 '>'.
      *TEST EDI0060
           MOVE A-6 TO E-6
           DISPLAY 'EDI0060 <' E-6 '>'.
      *TEST EDI0061
           MOVE A-7 TO E-7
           DISPLAY 'EDI0061 <' E-7 '>'.
      *TEST EDI0062
           MOVE A-8 TO E-8
           DISPLAY 'EDI0062 <' E-8 '>'.
      *TEST EDI0063
           MOVE A-9 TO E-9
           DISPLAY 'EDI0063 <' E-9 '>'.
      *TEST EDI0064
           MOVE A-10 TO E-10
           DISPLAY 'EDI0064 <' E-10 '>'.
      *TEST EDI0065
           MOVE A-11 TO E-11
           DISPLAY 'EDI0065 <' E-11 '>'.
      *TEST EDI0066
           MOVE A-12 TO E-12
           DISPLAY 'EDI0066 <' E-12 '>'.
      *TEST EDI0067
           MOVE A-13 TO E-13
           DISPLAY 'EDI0067 <' E-13 '>'.
      *TEST EDI0068
           MOVE A-14 TO E-14
           DISPLAY 'EDI0068 <' E-14 '>'.
      *TEST EDI0069
           MOVE A-15 TO E-15
           DISPLAY 'EDI0069 <' E-15 '>'.
      *TEST EDI0070
           MOVE A-16 TO E-16
           DISPLAY 'EDI0070 <' E-16 '>'.
      *TEST EDI0071
           MOVE A-17 TO E-17
           DISPLAY 'EDI0071 <' E-17 '>'.
      *TEST EDI0073
           MOVE A-18 TO E-18
           DISPLAY 'EDI0073 <' E-18 '>'.
      *TEST EDI0074
           MOVE A-19 TO E-19
           DISPLAY 'EDI0074 <' E-19 '>'.
      *TEST EDI0075
           MOVE A-20 TO E-20
           DISPLAY 'EDI0075 <' E-20 '>'.
      *TEST EDI0076
           MOVE A-21 TO E-21
           DISPLAY 'EDI0076 <' E-21 '>'.
      *TEST EDI0077
           MOVE A-22 TO E-22
           DISPLAY 'EDI0077 <' E-22 '>'.
      *TEST EDI0078
           MOVE A-23 TO E-23
           DISPLAY 'EDI0078 <' E-23 '>'.
      *TEST EDI0079
           MOVE A-24 TO E-24
           DISPLAY 'EDI0079 <' E-24 '>'.
      *TEST EDI0080
           MOVE A-25 TO E-25
           DISPLAY 'EDI0080 <' E-25 '>'.
      *TEST EDI0081
           MOVE A-26 TO E-26
           DISPLAY 'EDI0081 <' E-26 '>'.
      *TEST EDI0082
           MOVE A-27 TO E-27
           DISPLAY 'EDI0082 <' E-27 '>'.
      *TEST EDI0083
           MOVE A-28 TO E-28
           DISPLAY 'EDI0083 <' E-28 '>'.
      *TEST EDI0084
           MOVE A-29 TO E-29
           DISPLAY 'EDI0084 <' E-29 '>'.
      *TEST EDI0085
           MOVE A-30 TO E-30
           DISPLAY 'EDI0085 <' E-30 '>'.
      *TEST EDI0086
           MOVE A-31 TO E-31
           DISPLAY 'EDI0086 <' E-31 '>'.
      *TEST EDI0087
           MOVE A-32 TO E-32
           DISPLAY 'EDI0087 <' E-32 '>'.
      *TEST EDI0088
           MOVE A-33 TO E-33
           DISPLAY 'EDI0088 <' E-33 '>'.
      *TEST EDI0089
           MOVE A-34 TO E-34
           DISPLAY 'EDI0089 <' E-34 '>'.
      *TEST EDI0090
           MOVE A-35 TO E-35
           DISPLAY 'EDI0090 <' E-35 '>'.
      *TEST EDI0091
           MOVE A-36 TO E-36
           DISPLAY 'EDI0091 <' E-36 '>'.
      *TEST EDI0092
           MOVE A-37 TO E-37
           DISPLAY 'EDI0092 <' E-37 '>'.
      *TEST EDI0093
           MOVE A-38 TO E-38
           DISPLAY 'EDI0093 <' E-38 '>'.
      *TEST EDI0094
           MOVE A-39 TO E-39
           DISPLAY 'EDI0094 <' E-39 '>'.
      *TEST EDI0096
           MOVE A-40 TO E-40
           DISPLAY 'EDI0096 <' E-40 '>'.
      *TEST EDI0097
           MOVE A-41 TO E-41
           DISPLAY 'EDI0097 <' E-41 '>'.
      *TEST EDI0098
           MOVE A-42 TO E-42
           DISPLAY 'EDI0098 <' E-42 '>'.
      *TEST EDI0099
           MOVE A-43 TO E-43
           DISPLAY 'EDI0099 <' E-43 '>'.
      *TEST EDI0100
           MOVE A-44 TO E-44
           DISPLAY 'EDI0100 <' E-44 '>'.
      *TEST EDI0101
           MOVE A-45 TO E-45
           DISPLAY 'EDI0101 <' E-45 '>'.
      *TEST EDI0102
           MOVE A-46 TO E-46
           DISPLAY 'EDI0102 <' E-46 '>'.
      *TEST EDI0103
           MOVE A-47 TO E-47
           DISPLAY 'EDI0103 <' E-47 '>'.
      *TEST EDI0104
           MOVE A-48 TO E-48
           DISPLAY 'EDI0104 <' E-48 '>'.
      *TEST EDI0105
           MOVE A-49 TO E-49
           DISPLAY 'EDI0105 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDI02'
           STOP RUN.
