       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDS02.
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
       01 A-0 PIC S9(2)V9(2) COMP-3 VALUE 8.71.
       01 E-0 PIC -$ZZ9.99.
       01 A-1 PIC S9(2)V9(3) COMP-3 VALUE 0.000.
       01 E-1 PIC -$9(6).9.
       01 A-2 PIC S9(5)V9(2) COMP-3 VALUE 0.06.
       01 E-2 PIC $**9.99CR.
       01 A-3 PIC S9(3)V9(2) COMP-3 VALUE 0.96.
       01 E-3 PIC $**9.99CR.
       01 A-4 PIC S9(4)V9(2) COMP-3 VALUE 6539.09.
       01 E-4 PIC +$(4)9.99 BLANK WHEN ZERO.
       01 A-5 PIC S9(4)V9(1) COMP-3 VALUE -9999.9.
       01 E-5 PIC $ZZ9.99+.
       01 A-6 PIC S9(1) COMP-3 VALUE 8.
       01 E-6 PIC +$**,**9.99.
       01 A-7 PIC S9(6)V9(2) COMP-3 VALUE 7.79.
       01 E-7 PIC +$(6)9.99.
       01 A-8 PIC S9(1)V9(1) COMP-3 VALUE 0.5.
       01 E-8 PIC +$ZZ9.99.
       01 A-9 PIC S9(4)V9(3) COMP-3 VALUE 5471.545.
       01 E-9 PIC -$9(2).9.
       01 A-10 PIC S9(1)V9(3) COMP-3 VALUE 9.766.
       01 E-10 PIC $(3)9.99-.
       01 A-11 PIC S9(4)V9(3) COMP-3 VALUE 0.165.
       01 E-11 PIC +$(4)9.99.
       01 A-12 PIC S9(3)V9(2) COMP-3 VALUE 0.87.
       01 E-12 PIC -$9(6).9 BLANK WHEN ZERO.
       01 A-13 PIC S9(5)V9(2) COMP-3 VALUE -64585.17.
       01 E-13 PIC +$ZZ9.99.
       01 A-14 PIC S9(7) COMP-3 VALUE -9240531.
       01 E-14 PIC -$9(3).9.
       01 A-15 PIC S9(3)V9(2) COMP-3 VALUE -0.03.
       01 E-15 PIC $ZZ9.99+ BLANK WHEN ZERO.
       01 A-16 PIC S9(4)V9(2) COMP-3 VALUE -6504.40.
       01 E-16 PIC +$**,**9.99.
       01 A-17 PIC S9(2)V9(2) COMP-3 VALUE 0.89.
       01 E-17 PIC -$ZZ9.99.
       01 A-18 PIC S9(2)V9(2) COMP-3 VALUE 0.00.
       01 E-18 PIC +$(6)9.99 BLANK WHEN ZERO.
       01 A-19 PIC S9(5)V9(3) COMP-3 VALUE 0.012.
       01 E-19 PIC $ZZ9.99+.
       01 A-20 PIC S9(7)V9(3) COMP-3 VALUE 1353.658.
       01 E-20 PIC +$(5)9.99.
       01 A-21 PIC S9(5) COMP-3 VALUE -2.
       01 E-21 PIC +$ZZ9.99.
       01 A-22 PIC S9(5)V9(2) COMP-3 VALUE -0.99.
       01 E-22 PIC -$9(4).9.
       01 A-23 PIC S9(1) COMP-3 VALUE 1.
       01 E-23 PIC +$ZZ9.99.
       01 A-24 PIC S9(4)V9(3) COMP-3 VALUE 0.006.
       01 E-24 PIC +$ZZ9.99.
       01 A-25 PIC S9(4)V9(1) COMP-3 VALUE -6141.6.
       01 E-25 PIC $ZZ9.99+.
       01 A-26 PIC S9(5)V9(2) COMP-3 VALUE -99999.99.
       01 E-26 PIC -$ZZ9.99.
       01 A-27 PIC S9(5)V9(2) COMP-3 VALUE -64.01.
       01 E-27 PIC +$**,**9.99.
       01 A-28 PIC S9(7)V9(3) COMP-3 VALUE 0.009.
       01 E-28 PIC -$ZZ9.99.
       01 A-29 PIC S9(1)V9(1) COMP-3 VALUE 0.5.
       01 E-29 PIC $**9.99CR.
       01 A-30 PIC S9(3)V9(3) COMP-3 VALUE 0.001.
       01 E-30 PIC +$ZZ9.99.
       01 A-31 PIC S9(3)V9(2) COMP-3 VALUE 0.03.
       01 E-31 PIC +$ZZ9.99.
       01 A-32 PIC S9(6)V9(1) COMP-3 VALUE -0.3.
       01 E-32 PIC $**9.99CR.
       01 A-33 PIC S9(3) COMP-3 VALUE 0.
       01 E-33 PIC +$(5)9.99 BLANK WHEN ZERO.
       01 A-34 PIC S9(7)V9(2) COMP-3 VALUE 0.00.
       01 E-34 PIC +$(5)9.99 BLANK WHEN ZERO.
       01 A-35 PIC S9(3)V9(3) COMP-3 VALUE 985.937.
       01 E-35 PIC -$ZZ9.99.
       01 A-36 PIC S9(4)V9(1) COMP-3 VALUE -9999.9.
       01 E-36 PIC -$9(3).9.
       01 A-37 PIC S9(2) COMP-3 VALUE 18.
       01 E-37 PIC $ZZ9.99+.
       01 A-38 PIC S9(4)V9(3) COMP-3 VALUE -0.282.
       01 E-38 PIC -$9(6).9.
       01 A-39 PIC S9(7)V9(2) COMP-3 VALUE 0.30.
       01 E-39 PIC -$9(6).9.
       01 A-40 PIC S9(2)V9(3) COMP-3 VALUE 0.001.
       01 E-40 PIC +$**,**9.99.
       01 A-41 PIC S9(7)V9(3) COMP-3 VALUE 0.006.
       01 E-41 PIC $ZZ9.99+.
       01 A-42 PIC S9(5) COMP-3 VALUE 10663.
       01 E-42 PIC +$(5)9.99.
       01 A-43 PIC S9(5)V9(2) COMP-3 VALUE 0.23.
       01 E-43 PIC $ZZ9.99+.
       01 A-44 PIC S9(6)V9(3) COMP-3 VALUE 0.004.
       01 E-44 PIC -$9(6).9.
       01 A-45 PIC S9(1)V9(3) COMP-3 VALUE 0.257.
       01 E-45 PIC $ZZ9.99+.
       01 A-46 PIC S9(5)V9(2) COMP-3 VALUE 0.00.
       01 E-46 PIC +$ZZ9.99.
       01 A-47 PIC S9(6)V9(2) COMP-3 VALUE 0.38.
       01 E-47 PIC $(5)9.99-.
       01 A-48 PIC S9(1)V9(3) COMP-3 VALUE 9.999.
       01 E-48 PIC $(6)9.99-.
       01 A-49 PIC S9(5)V9(2) COMP-3 VALUE 956.33.
       01 E-49 PIC +$**,**9.99.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDS02'.
      *TEST EDS0051
           MOVE A-0 TO E-0
           DISPLAY 'EDS0051 <' E-0 '>'.
      *TEST EDS0052
           MOVE A-1 TO E-1
           DISPLAY 'EDS0052 <' E-1 '>'.
      *TEST EDS0053
           MOVE A-2 TO E-2
           DISPLAY 'EDS0053 <' E-2 '>'.
      *TEST EDS0054
           MOVE A-3 TO E-3
           DISPLAY 'EDS0054 <' E-3 '>'.
      *TEST EDS0055
           MOVE A-4 TO E-4
           DISPLAY 'EDS0055 <' E-4 '>'.
      *TEST EDS0056
           MOVE A-5 TO E-5
           DISPLAY 'EDS0056 <' E-5 '>'.
      *TEST EDS0057
           MOVE A-6 TO E-6
           DISPLAY 'EDS0057 <' E-6 '>'.
      *TEST EDS0058
           MOVE A-7 TO E-7
           DISPLAY 'EDS0058 <' E-7 '>'.
      *TEST EDS0059
           MOVE A-8 TO E-8
           DISPLAY 'EDS0059 <' E-8 '>'.
      *TEST EDS0060
           MOVE A-9 TO E-9
           DISPLAY 'EDS0060 <' E-9 '>'.
      *TEST EDS0061
           MOVE A-10 TO E-10
           DISPLAY 'EDS0061 <' E-10 '>'.
      *TEST EDS0062
           MOVE A-11 TO E-11
           DISPLAY 'EDS0062 <' E-11 '>'.
      *TEST EDS0063
           MOVE A-12 TO E-12
           DISPLAY 'EDS0063 <' E-12 '>'.
      *TEST EDS0064
           MOVE A-13 TO E-13
           DISPLAY 'EDS0064 <' E-13 '>'.
      *TEST EDS0065
           MOVE A-14 TO E-14
           DISPLAY 'EDS0065 <' E-14 '>'.
      *TEST EDS0066
           MOVE A-15 TO E-15
           DISPLAY 'EDS0066 <' E-15 '>'.
      *TEST EDS0067
           MOVE A-16 TO E-16
           DISPLAY 'EDS0067 <' E-16 '>'.
      *TEST EDS0068
           MOVE A-17 TO E-17
           DISPLAY 'EDS0068 <' E-17 '>'.
      *TEST EDS0069
           MOVE A-18 TO E-18
           DISPLAY 'EDS0069 <' E-18 '>'.
      *TEST EDS0070
           MOVE A-19 TO E-19
           DISPLAY 'EDS0070 <' E-19 '>'.
      *TEST EDS0071
           MOVE A-20 TO E-20
           DISPLAY 'EDS0071 <' E-20 '>'.
      *TEST EDS0072
           MOVE A-21 TO E-21
           DISPLAY 'EDS0072 <' E-21 '>'.
      *TEST EDS0073
           MOVE A-22 TO E-22
           DISPLAY 'EDS0073 <' E-22 '>'.
      *TEST EDS0074
           MOVE A-23 TO E-23
           DISPLAY 'EDS0074 <' E-23 '>'.
      *TEST EDS0075
           MOVE A-24 TO E-24
           DISPLAY 'EDS0075 <' E-24 '>'.
      *TEST EDS0076
           MOVE A-25 TO E-25
           DISPLAY 'EDS0076 <' E-25 '>'.
      *TEST EDS0077
           MOVE A-26 TO E-26
           DISPLAY 'EDS0077 <' E-26 '>'.
      *TEST EDS0078
           MOVE A-27 TO E-27
           DISPLAY 'EDS0078 <' E-27 '>'.
      *TEST EDS0079
           MOVE A-28 TO E-28
           DISPLAY 'EDS0079 <' E-28 '>'.
      *TEST EDS0080
           MOVE A-29 TO E-29
           DISPLAY 'EDS0080 <' E-29 '>'.
      *TEST EDS0081
           MOVE A-30 TO E-30
           DISPLAY 'EDS0081 <' E-30 '>'.
      *TEST EDS0082
           MOVE A-31 TO E-31
           DISPLAY 'EDS0082 <' E-31 '>'.
      *TEST EDS0083
           MOVE A-32 TO E-32
           DISPLAY 'EDS0083 <' E-32 '>'.
      *TEST EDS0084
           MOVE A-33 TO E-33
           DISPLAY 'EDS0084 <' E-33 '>'.
      *TEST EDS0085
           MOVE A-34 TO E-34
           DISPLAY 'EDS0085 <' E-34 '>'.
      *TEST EDS0086
           MOVE A-35 TO E-35
           DISPLAY 'EDS0086 <' E-35 '>'.
      *TEST EDS0087
           MOVE A-36 TO E-36
           DISPLAY 'EDS0087 <' E-36 '>'.
      *TEST EDS0088
           MOVE A-37 TO E-37
           DISPLAY 'EDS0088 <' E-37 '>'.
      *TEST EDS0089
           MOVE A-38 TO E-38
           DISPLAY 'EDS0089 <' E-38 '>'.
      *TEST EDS0090
           MOVE A-39 TO E-39
           DISPLAY 'EDS0090 <' E-39 '>'.
      *TEST EDS0091
           MOVE A-40 TO E-40
           DISPLAY 'EDS0091 <' E-40 '>'.
      *TEST EDS0092
           MOVE A-41 TO E-41
           DISPLAY 'EDS0092 <' E-41 '>'.
      *TEST EDS0093
           MOVE A-42 TO E-42
           DISPLAY 'EDS0093 <' E-42 '>'.
      *TEST EDS0094
           MOVE A-43 TO E-43
           DISPLAY 'EDS0094 <' E-43 '>'.
      *TEST EDS0095
           MOVE A-44 TO E-44
           DISPLAY 'EDS0095 <' E-44 '>'.
      *TEST EDS0096
           MOVE A-45 TO E-45
           DISPLAY 'EDS0096 <' E-45 '>'.
      *TEST EDS0098
           MOVE A-46 TO E-46
           DISPLAY 'EDS0098 <' E-46 '>'.
      *TEST EDS0099
           MOVE A-47 TO E-47
           DISPLAY 'EDS0099 <' E-47 '>'.
      *TEST EDS0100
           MOVE A-48 TO E-48
           DISPLAY 'EDS0100 <' E-48 '>'.
      *TEST EDS0101
           MOVE A-49 TO E-49
           DISPLAY 'EDS0101 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDS02'
           STOP RUN.
