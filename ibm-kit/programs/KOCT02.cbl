       IDENTIFICATION DIVISION.
       PROGRAM-ID. KOCT02.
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
       01 A-0 PIC 9(8) COMP-3 VALUE 78496641.
       01 G-0.
           05 F-0 PIC 9(1) COMP-5.
       01 A-1 PIC S9(10) VALUE 5108361018.
       01 G-1.
           05 F-1 PIC S9(1)V9(3) COMP.
       01 A-2 PIC 9(4) COMP VALUE 36.
       01 G-2.
           05 F-2 PIC S9(7)V9(2) .
       01 A-3 PIC S9(2)V9(2) COMP-3 VALUE 10.00.
       01 G-3.
           05 F-3 PIC 9(10) .
       01 A-4 PIC S9(3)V9(2) COMP VALUE 3.07.
       01 G-4.
           05 F-4 PIC S9(3) COMP-3.
       01 A-5 PIC S9(8)V9(2) COMP VALUE -51266583.77.
       01 G-5.
           05 F-5 PIC S9(6)V9(3) COMP-5.
       01 A-6 PIC S9(6)V9(3) COMP VALUE 237817.817.
       01 G-6.
           05 F-6 PIC S9(6) COMP-5.
       01 A-7 PIC 9(6) COMP VALUE 490729.
       01 G-7.
           05 F-7 PIC 9(3) COMP.
       01 A-8 PIC S9(2) COMP VALUE 0.
       01 G-8.
           05 F-8 PIC S9(3)V9(3) COMP.
       01 A-9 PIC S9(8)V9(2) VALUE 40901368.85.
       01 G-9.
           05 F-9 PIC S9(1)V9(2) COMP.
       01 A-10 PIC S9(4)V9(3) COMP-3 VALUE 3421.162.
       01 G-10.
           05 F-10 PIC S9(7)V9(3) COMP-3.
       01 A-11 PIC S9(10)V9(2) COMP-3 VALUE -0.11.
       01 G-11.
           05 F-11 PIC S9(10)V9(3) .
       01 A-12 PIC S9(6)V9(3) COMP-3 VALUE 100000.000.
       01 G-12.
           05 F-12 PIC S9(9) COMP-5.
       01 A-13 PIC S9(10) VALUE 2693788143.
       01 G-13.
           05 F-13 PIC S9(5)V9(3) COMP.
       01 A-14 PIC S9(10)V9(2) VALUE 2619989326.82.
       01 G-14.
           05 F-14 PIC S9(1)V9(2) COMP-5.
       01 A-15 PIC S9(2)V9(3) VALUE 0.072.
       01 G-15.
           05 F-15 PIC 9(9)V9(3) COMP-3.
       01 A-16 PIC 9(5) COMP-3 VALUE 31248.
       01 G-16.
           05 F-16 PIC S9(5) COMP-3.
       01 A-17 PIC 9(6)V9(2) COMP VALUE 243489.26.
       01 G-17.
           05 F-17 PIC S9(8)V9(2) COMP-3.
       01 A-18 PIC S9(1)V9(2) COMP-3 VALUE -0.77.
       01 G-18.
           05 F-18 PIC S9(8) COMP.
       01 A-19 PIC S9(9) VALUE 792218.
       01 G-19.
           05 F-19 PIC S9(7) COMP.
       01 A-20 PIC 9(8) COMP-3 VALUE 50.
       01 G-20.
           05 F-20 PIC S9(4) COMP-5.
       01 A-21 PIC S9(5) VALUE 10000.
       01 G-21.
           05 F-21 PIC S9(6) COMP-5.
       01 A-22 PIC 9(5) COMP VALUE 2.
       01 G-22.
           05 F-22 PIC S9(9) COMP-5.
       01 A-23 PIC S9(4) COMP-3 VALUE 6804.
       01 G-23.
           05 F-23 PIC S9(4) COMP.
       01 A-24 PIC 9(6) COMP VALUE 327920.
       01 G-24.
           05 F-24 PIC S9(4) COMP-3.
       01 A-25 PIC S9(8) COMP-3 VALUE -99999999.
       01 G-25.
           05 F-25 PIC S9(8)V9(2) COMP.
       01 A-26 PIC S9(10)V9(2) COMP VALUE -3822324.57.
       01 G-26.
           05 F-26 PIC 9(3) COMP.
       01 A-27 PIC S9(5)V9(2) VALUE -0.03.
       01 G-27.
           05 F-27 PIC 9(6) COMP.
       01 A-28 PIC S9(3)V9(3) VALUE 378.382.
       01 G-28.
           05 F-28 PIC S9(8)V9(3) COMP-3.
       01 A-29 PIC 9(3) COMP VALUE 43.
       01 G-29.
           05 F-29 PIC 9(1) COMP-3.
       01 A-30 PIC S9(1) COMP VALUE 0.
       01 G-30.
           05 F-30 PIC S9(8)V9(3) COMP-5.
       01 A-31 PIC S9(9)V9(2) COMP VALUE -0.03.
       01 G-31.
           05 F-31 PIC S9(3) COMP-5.
       01 A-32 PIC S9(2)V9(3) COMP-3 VALUE 99.999.
       01 G-32.
           05 F-32 PIC 9(8) COMP-3.
       01 A-33 PIC S9(2) VALUE -76.
       01 G-33.
           05 F-33 PIC S9(9) .
       01 A-34 PIC S9(9)V9(2) COMP VALUE 663245318.51.
       01 G-34.
           05 F-34 PIC S9(5) COMP-3.
       01 A-35 PIC 9(2)V9(2) VALUE 10.33.
       01 G-35.
           05 F-35 PIC 9(4)V9(3) .
       01 A-36 PIC S9(7)V9(3) COMP-3 VALUE -856980.891.
       01 G-36.
           05 F-36 PIC S9(9)V9(2) COMP.
       01 A-37 PIC S9(3)V9(2) COMP VALUE 0.01.
       01 G-37.
           05 F-37 PIC S9(5)V9(3) COMP-3.
       01 A-38 PIC 9(10) COMP VALUE 0.
       01 G-38.
           05 F-38 PIC S9(5)V9(3) COMP-3.
       01 A-39 PIC S9(10) COMP-3 VALUE 4592001088.
       01 G-39.
           05 F-39 PIC 9(5)V9(2) .
       01 A-40 PIC S9(8) VALUE 36380450.
       01 G-40.
           05 F-40 PIC 9(2) .
       01 A-41 PIC S9(2)V9(2) COMP-3 VALUE 38.11.
       01 G-41.
           05 F-41 PIC 9(1) .
       01 A-42 PIC S9(8)V9(2) VALUE -23400773.06.
       01 G-42.
           05 F-42 PIC S9(7) COMP-5.
       01 A-43 PIC S9(5) COMP VALUE -75129.
       01 G-43.
           05 F-43 PIC S9(3)V9(3) COMP-5.
       01 A-44 PIC 9(6) COMP VALUE 838968.
       01 G-44.
           05 F-44 PIC S9(3) COMP-5.
       01 A-45 PIC S9(6)V9(3) COMP-3 VALUE 0.008.
       01 G-45.
           05 F-45 PIC S9(4)V9(3) COMP.
       01 A-46 PIC S9(9) COMP-3 VALUE 7253.
       01 G-46.
           05 F-46 PIC S9(5)V9(3) .
       01 A-47 PIC S9(3) VALUE 243.
       01 G-47.
           05 F-47 PIC S9(10)V9(2) COMP.
       01 A-48 PIC S9(6)V9(3) COMP VALUE 52028.146.
       01 G-48.
           05 F-48 PIC S9(6)V9(3) COMP-3.
       01 A-49 PIC S9(6)V9(3) VALUE 336759.447.
       01 G-49.
           05 F-49 PIC 9(4) COMP.
       01 A-50 PIC S9(3)V9(2) VALUE -379.44.
       01 G-50.
           05 F-50 PIC S9(4)V9(3) .
       01 A-51 PIC S9(2)V9(3) VALUE -71.585.
       01 G-51.
           05 F-51 PIC S9(5) .
       01 A-52 PIC S9(1) COMP VALUE 4.
       01 G-52.
           05 F-52 PIC S9(1)V9(2) COMP-5.
       01 A-53 PIC 9(8) COMP VALUE 44438456.
       01 G-53.
           05 F-53 PIC S9(8)V9(3) COMP-3.
       01 A-54 PIC 9(8)V9(2) VALUE 1963.83.
       01 G-54.
           05 F-54 PIC S9(2) COMP-5.
       01 A-55 PIC S9(7) COMP VALUE -79.
       01 G-55.
           05 F-55 PIC 9(2)V9(2) COMP-3.
       01 A-56 PIC S9(6) VALUE -999999.
       01 G-56.
           05 F-56 PIC S9(6)V9(3) .
       01 A-57 PIC S9(2) COMP VALUE 9.
       01 G-57.
           05 F-57 PIC S9(2)V9(3) COMP-3.
       01 A-58 PIC S9(6)V9(3) COMP VALUE 0.000.
       01 G-58.
           05 F-58 PIC S9(1) .
       01 A-59 PIC S9(10) COMP VALUE 5189606971.
       01 G-59.
           05 F-59 PIC S9(10)V9(2) .
       01 A-60 PIC 9(5)V9(3) COMP-3 VALUE 57121.798.
       01 G-60.
           05 F-60 PIC S9(1) COMP-5.
       01 A-61 PIC S9(3)V9(3) COMP-3 VALUE 0.005.
       01 G-61.
           05 F-61 PIC S9(9) COMP.
       01 A-62 PIC S9(3) COMP-3 VALUE 209.
       01 G-62.
           05 F-62 PIC S9(10)V9(3) COMP.
       01 A-63 PIC S9(10) COMP VALUE 4921474414.
       01 G-63.
           05 F-63 PIC S9(8) .
       01 A-64 PIC S9(6)V9(2) VALUE -175516.70.
       01 G-64.
           05 F-64 PIC S9(1) COMP-3.
       01 A-65 PIC S9(7)V9(2) COMP-3 VALUE 6097330.38.
       01 G-65.
           05 F-65 PIC 9(2)V9(2) .
       01 A-66 PIC S9(1)V9(2) VALUE 0.90.
       01 G-66.
           05 F-66 PIC S9(9) COMP-5.
       01 A-67 PIC 9(3) VALUE 830.
       01 G-67.
           05 F-67 PIC 9(6) COMP-3.
       01 A-68 PIC 9(10)V9(3) COMP-3 VALUE 7921396305.988.
       01 G-68.
           05 F-68 PIC S9(5) COMP-5.
       01 A-69 PIC S9(8)V9(2) COMP-3 VALUE -4.64.
       01 G-69.
           05 F-69 PIC S9(1) COMP-3.
       01 A-70 PIC S9(7)V9(3) COMP-3 VALUE 4538882.963.
       01 G-70.
           05 F-70 PIC S9(8) COMP-3.
       01 A-71 PIC S9(5) VALUE -3485.
       01 G-71.
           05 F-71 PIC S9(9)V9(2) COMP.
       01 A-72 PIC S9(4)V9(2) COMP-3 VALUE 3950.35.
       01 G-72.
           05 F-72 PIC 9(1) COMP-5.
       01 A-73 PIC S9(10)V9(2) COMP VALUE 9349484329.72.
       01 G-73.
           05 F-73 PIC S9(2) COMP-3.
       01 A-74 PIC S9(9)V9(3) COMP VALUE -3197134.518.
       01 G-74.
           05 F-74 PIC S9(2) .
       01 A-75 PIC S9(2) COMP-3 VALUE 25.
       01 G-75.
           05 F-75 PIC S9(8) COMP-5.
       01 A-76 PIC S9(2)V9(3) COMP VALUE 13.639.
       01 G-76.
           05 F-76 PIC S9(3)V9(3) .
       01 A-77 PIC S9(2) COMP-3 VALUE 99.
       01 G-77.
           05 F-77 PIC 9(10)V9(2) COMP-3.
       01 A-78 PIC S9(3) COMP VALUE -84.
       01 G-78.
           05 F-78 PIC 9(8)V9(3) COMP.
       01 A-79 PIC S9(7) COMP-3 VALUE -9999999.
       01 G-79.
           05 F-79 PIC S9(1)V9(2) .
       01 A-80 PIC S9(5) VALUE 99999.
       01 G-80.
           05 F-80 PIC S9(9) COMP.
       01 A-81 PIC S9(9)V9(2) VALUE -9221.09.
       01 G-81.
           05 F-81 PIC S9(5)V9(2) COMP.
       01 A-82 PIC S9(5)V9(2) COMP-3 VALUE -10000.00.
       01 G-82.
           05 F-82 PIC 9(9)V9(3) COMP-5.
       01 A-83 PIC S9(4) COMP-3 VALUE 0.
       01 G-83.
           05 F-83 PIC S9(1) COMP.
       01 A-84 PIC 9(7)V9(3) COMP-3 VALUE 7856982.424.
       01 G-84.
           05 F-84 PIC S9(10)V9(3) COMP-5.
       01 A-85 PIC S9(8)V9(2) COMP-3 VALUE -69714478.06.
       01 G-85.
           05 F-85 PIC S9(7) COMP-5.
       01 A-86 PIC S9(2) COMP VALUE 78.
       01 G-86.
           05 F-86 PIC 9(1) .
       01 A-87 PIC S9(8)V9(3) COMP VALUE 82071190.987.
       01 G-87.
           05 F-87 PIC S9(5)V9(2) .
       01 A-88 PIC S9(3) COMP-3 VALUE 999.
       01 G-88.
           05 F-88 PIC 9(3) .
       01 A-89 PIC S9(3) COMP VALUE -43.
       01 G-89.
           05 F-89 PIC S9(6)V9(2) .
       01 A-90 PIC 9(1) COMP VALUE 1.
       01 G-90.
           05 F-90 PIC S9(1) .
       01 A-91 PIC S9(1)V9(2) VALUE 1.22.
       01 G-91.
           05 F-91 PIC 9(2)V9(2) COMP-5.
       01 A-92 PIC S9(5) COMP VALUE 93668.
       01 G-92.
           05 F-92 PIC S9(4) COMP-3.
       01 A-93 PIC S9(9) COMP VALUE -10.
       01 G-93.
           05 F-93 PIC 9(5)V9(2) COMP-3.
       01 A-94 PIC S9(4)V9(3) VALUE 7082.623.
       01 G-94.
           05 F-94 PIC S9(1) .
       01 A-95 PIC S9(2)V9(2) VALUE -10.00.
       01 G-95.
           05 F-95 PIC S9(5) COMP-3.
       01 A-96 PIC 9(5) VALUE 95163.
       01 G-96.
           05 F-96 PIC 9(6)V9(3) COMP-5.
       01 A-97 PIC 9(4) COMP VALUE 2466.
       01 G-97.
           05 F-97 PIC S9(3) .
       01 A-98 PIC S9(9) VALUE 100000000.
       01 G-98.
           05 F-98 PIC S9(8)V9(3) COMP-5.
       01 A-99 PIC S9(2) VALUE 30.
       01 G-99.
           05 F-99 PIC S9(8)V9(2) COMP-5.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KOCT02'.
      *TEST OCT0101
           MOVE A-0 TO F-0
           MOVE G-0 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0101' TO HXT
           PERFORM HEXA.
      *TEST OCT0102
           MOVE A-1 TO F-1
           MOVE G-1 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0102' TO HXT
           PERFORM HEXA.
      *TEST OCT0103
           MOVE A-2 TO F-2
           MOVE G-2 TO HXI
           MOVE 9 TO HXN
           MOVE 'OCT0103' TO HXT
           PERFORM HEXA.
      *TEST OCT0104
           MOVE A-3 TO F-3
           MOVE G-3 TO HXI
           MOVE 10 TO HXN
           MOVE 'OCT0104' TO HXT
           PERFORM HEXA.
      *TEST OCT0105
           MOVE A-4 TO F-4
           MOVE G-4 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0105' TO HXT
           PERFORM HEXA.
      *TEST OCT0106
           MOVE A-5 TO F-5
           MOVE G-5 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0106' TO HXT
           PERFORM HEXA.
      *TEST OCT0107
           MOVE A-6 TO F-6
           MOVE G-6 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0107' TO HXT
           PERFORM HEXA.
      *TEST OCT0108
           MOVE A-7 TO F-7
           MOVE G-7 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0108' TO HXT
           PERFORM HEXA.
      *TEST OCT0109
           MOVE A-8 TO F-8
           MOVE G-8 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0109' TO HXT
           PERFORM HEXA.
      *TEST OCT0110
           MOVE A-9 TO F-9
           MOVE G-9 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0110' TO HXT
           PERFORM HEXA.
      *TEST OCT0111
           MOVE A-10 TO F-10
           MOVE G-10 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0111' TO HXT
           PERFORM HEXA.
      *TEST OCT0112
           MOVE A-11 TO F-11
           MOVE G-11 TO HXI
           MOVE 13 TO HXN
           MOVE 'OCT0112' TO HXT
           PERFORM HEXA.
      *TEST OCT0113
           MOVE A-12 TO F-12
           MOVE G-12 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0113' TO HXT
           PERFORM HEXA.
      *TEST OCT0114
           MOVE A-13 TO F-13
           MOVE G-13 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0114' TO HXT
           PERFORM HEXA.
      *TEST OCT0115
           MOVE A-14 TO F-14
           MOVE G-14 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0115' TO HXT
           PERFORM HEXA.
      *TEST OCT0116
           MOVE A-15 TO F-15
           MOVE G-15 TO HXI
           MOVE 7 TO HXN
           MOVE 'OCT0116' TO HXT
           PERFORM HEXA.
      *TEST OCT0117
           MOVE A-16 TO F-16
           MOVE G-16 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0117' TO HXT
           PERFORM HEXA.
      *TEST OCT0118
           MOVE A-17 TO F-17
           MOVE G-17 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0118' TO HXT
           PERFORM HEXA.
      *TEST OCT0119
           MOVE A-18 TO F-18
           MOVE G-18 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0119' TO HXT
           PERFORM HEXA.
      *TEST OCT0120
           MOVE A-19 TO F-19
           MOVE G-19 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0120' TO HXT
           PERFORM HEXA.
      *TEST OCT0121
           MOVE A-20 TO F-20
           MOVE G-20 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0121' TO HXT
           PERFORM HEXA.
      *TEST OCT0122
           MOVE A-21 TO F-21
           MOVE G-21 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0122' TO HXT
           PERFORM HEXA.
      *TEST OCT0123
           MOVE A-22 TO F-22
           MOVE G-22 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0123' TO HXT
           PERFORM HEXA.
      *TEST OCT0124
           MOVE A-23 TO F-23
           MOVE G-23 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0124' TO HXT
           PERFORM HEXA.
      *TEST OCT0125
           MOVE A-24 TO F-24
           MOVE G-24 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0125' TO HXT
           PERFORM HEXA.
      *TEST OCT0126
           MOVE A-25 TO F-25
           MOVE G-25 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0126' TO HXT
           PERFORM HEXA.
      *TEST OCT0127
           MOVE A-26 TO F-26
           MOVE G-26 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0127' TO HXT
           PERFORM HEXA.
      *TEST OCT0128
           MOVE A-27 TO F-27
           MOVE G-27 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0128' TO HXT
           PERFORM HEXA.
      *TEST OCT0129
           MOVE A-28 TO F-28
           MOVE G-28 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0129' TO HXT
           PERFORM HEXA.
      *TEST OCT0130
           MOVE A-29 TO F-29
           MOVE G-29 TO HXI
           MOVE 1 TO HXN
           MOVE 'OCT0130' TO HXT
           PERFORM HEXA.
      *TEST OCT0131
           MOVE A-30 TO F-30
           MOVE G-30 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0131' TO HXT
           PERFORM HEXA.
      *TEST OCT0132
           MOVE A-31 TO F-31
           MOVE G-31 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0132' TO HXT
           PERFORM HEXA.
      *TEST OCT0133
           MOVE A-32 TO F-32
           MOVE G-32 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0133' TO HXT
           PERFORM HEXA.
      *TEST OCT0134
           MOVE A-33 TO F-33
           MOVE G-33 TO HXI
           MOVE 9 TO HXN
           MOVE 'OCT0134' TO HXT
           PERFORM HEXA.
      *TEST OCT0135
           MOVE A-34 TO F-34
           MOVE G-34 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0135' TO HXT
           PERFORM HEXA.
      *TEST OCT0136
           MOVE A-35 TO F-35
           MOVE G-35 TO HXI
           MOVE 7 TO HXN
           MOVE 'OCT0136' TO HXT
           PERFORM HEXA.
      *TEST OCT0137
           MOVE A-36 TO F-36
           MOVE G-36 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0137' TO HXT
           PERFORM HEXA.
      *TEST OCT0138
           MOVE A-37 TO F-37
           MOVE G-37 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0138' TO HXT
           PERFORM HEXA.
      *TEST OCT0139
           MOVE A-38 TO F-38
           MOVE G-38 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0139' TO HXT
           PERFORM HEXA.
      *TEST OCT0140
           MOVE A-39 TO F-39
           MOVE G-39 TO HXI
           MOVE 7 TO HXN
           MOVE 'OCT0140' TO HXT
           PERFORM HEXA.
      *TEST OCT0141
           MOVE A-40 TO F-40
           MOVE G-40 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0141' TO HXT
           PERFORM HEXA.
      *TEST OCT0142
           MOVE A-41 TO F-41
           MOVE G-41 TO HXI
           MOVE 1 TO HXN
           MOVE 'OCT0142' TO HXT
           PERFORM HEXA.
      *TEST OCT0143
           MOVE A-42 TO F-42
           MOVE G-42 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0143' TO HXT
           PERFORM HEXA.
      *TEST OCT0144
           MOVE A-43 TO F-43
           MOVE G-43 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0144' TO HXT
           PERFORM HEXA.
      *TEST OCT0145
           MOVE A-44 TO F-44
           MOVE G-44 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0145' TO HXT
           PERFORM HEXA.
      *TEST OCT0146
           MOVE A-45 TO F-45
           MOVE G-45 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0146' TO HXT
           PERFORM HEXA.
      *TEST OCT0147
           MOVE A-46 TO F-46
           MOVE G-46 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0147' TO HXT
           PERFORM HEXA.
      *TEST OCT0148
           MOVE A-47 TO F-47
           MOVE G-47 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0148' TO HXT
           PERFORM HEXA.
      *TEST OCT0149
           MOVE A-48 TO F-48
           MOVE G-48 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0149' TO HXT
           PERFORM HEXA.
      *TEST OCT0150
           MOVE A-49 TO F-49
           MOVE G-49 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0150' TO HXT
           PERFORM HEXA.
      *TEST OCT0151
           MOVE A-50 TO F-50
           MOVE G-50 TO HXI
           MOVE 7 TO HXN
           MOVE 'OCT0151' TO HXT
           PERFORM HEXA.
      *TEST OCT0152
           MOVE A-51 TO F-51
           MOVE G-51 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0152' TO HXT
           PERFORM HEXA.
      *TEST OCT0153
           MOVE A-52 TO F-52
           MOVE G-52 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0153' TO HXT
           PERFORM HEXA.
      *TEST OCT0154
           MOVE A-53 TO F-53
           MOVE G-53 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0154' TO HXT
           PERFORM HEXA.
      *TEST OCT0155
           MOVE A-54 TO F-54
           MOVE G-54 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0155' TO HXT
           PERFORM HEXA.
      *TEST OCT0156
           MOVE A-55 TO F-55
           MOVE G-55 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0156' TO HXT
           PERFORM HEXA.
      *TEST OCT0157
           MOVE A-56 TO F-56
           MOVE G-56 TO HXI
           MOVE 9 TO HXN
           MOVE 'OCT0157' TO HXT
           PERFORM HEXA.
      *TEST OCT0158
           MOVE A-57 TO F-57
           MOVE G-57 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0158' TO HXT
           PERFORM HEXA.
      *TEST OCT0159
           MOVE A-58 TO F-58
           MOVE G-58 TO HXI
           MOVE 1 TO HXN
           MOVE 'OCT0159' TO HXT
           PERFORM HEXA.
      *TEST OCT0160
           MOVE A-59 TO F-59
           MOVE G-59 TO HXI
           MOVE 12 TO HXN
           MOVE 'OCT0160' TO HXT
           PERFORM HEXA.
      *TEST OCT0161
           MOVE A-60 TO F-60
           MOVE G-60 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0161' TO HXT
           PERFORM HEXA.
      *TEST OCT0162
           MOVE A-61 TO F-61
           MOVE G-61 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0162' TO HXT
           PERFORM HEXA.
      *TEST OCT0163
           MOVE A-62 TO F-62
           MOVE G-62 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0163' TO HXT
           PERFORM HEXA.
      *TEST OCT0164
           MOVE A-63 TO F-63
           MOVE G-63 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0164' TO HXT
           PERFORM HEXA.
      *TEST OCT0165
           MOVE A-64 TO F-64
           MOVE G-64 TO HXI
           MOVE 1 TO HXN
           MOVE 'OCT0165' TO HXT
           PERFORM HEXA.
      *TEST OCT0166
           MOVE A-65 TO F-65
           MOVE G-65 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0166' TO HXT
           PERFORM HEXA.
      *TEST OCT0167
           MOVE A-66 TO F-66
           MOVE G-66 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0167' TO HXT
           PERFORM HEXA.
      *TEST OCT0168
           MOVE A-67 TO F-67
           MOVE G-67 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0168' TO HXT
           PERFORM HEXA.
      *TEST OCT0169
           MOVE A-68 TO F-68
           MOVE G-68 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0169' TO HXT
           PERFORM HEXA.
      *TEST OCT0170
           MOVE A-69 TO F-69
           MOVE G-69 TO HXI
           MOVE 1 TO HXN
           MOVE 'OCT0170' TO HXT
           PERFORM HEXA.
      *TEST OCT0171
           MOVE A-70 TO F-70
           MOVE G-70 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0171' TO HXT
           PERFORM HEXA.
      *TEST OCT0172
           MOVE A-71 TO F-71
           MOVE G-71 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0172' TO HXT
           PERFORM HEXA.
      *TEST OCT0173
           MOVE A-72 TO F-72
           MOVE G-72 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0173' TO HXT
           PERFORM HEXA.
      *TEST OCT0174
           MOVE A-73 TO F-73
           MOVE G-73 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0174' TO HXT
           PERFORM HEXA.
      *TEST OCT0175
           MOVE A-74 TO F-74
           MOVE G-74 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0175' TO HXT
           PERFORM HEXA.
      *TEST OCT0176
           MOVE A-75 TO F-75
           MOVE G-75 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0176' TO HXT
           PERFORM HEXA.
      *TEST OCT0177
           MOVE A-76 TO F-76
           MOVE G-76 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0177' TO HXT
           PERFORM HEXA.
      *TEST OCT0178
           MOVE A-77 TO F-77
           MOVE G-77 TO HXI
           MOVE 7 TO HXN
           MOVE 'OCT0178' TO HXT
           PERFORM HEXA.
      *TEST OCT0179
           MOVE A-78 TO F-78
           MOVE G-78 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0179' TO HXT
           PERFORM HEXA.
      *TEST OCT0180
           MOVE A-79 TO F-79
           MOVE G-79 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0180' TO HXT
           PERFORM HEXA.
      *TEST OCT0181
           MOVE A-80 TO F-80
           MOVE G-80 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0181' TO HXT
           PERFORM HEXA.
      *TEST OCT0182
           MOVE A-81 TO F-81
           MOVE G-81 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0182' TO HXT
           PERFORM HEXA.
      *TEST OCT0183
           MOVE A-82 TO F-82
           MOVE G-82 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0183' TO HXT
           PERFORM HEXA.
      *TEST OCT0184
           MOVE A-83 TO F-83
           MOVE G-83 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0184' TO HXT
           PERFORM HEXA.
      *TEST OCT0185
           MOVE A-84 TO F-84
           MOVE G-84 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0185' TO HXT
           PERFORM HEXA.
      *TEST OCT0186
           MOVE A-85 TO F-85
           MOVE G-85 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0186' TO HXT
           PERFORM HEXA.
      *TEST OCT0187
           MOVE A-86 TO F-86
           MOVE G-86 TO HXI
           MOVE 1 TO HXN
           MOVE 'OCT0187' TO HXT
           PERFORM HEXA.
      *TEST OCT0188
           MOVE A-87 TO F-87
           MOVE G-87 TO HXI
           MOVE 7 TO HXN
           MOVE 'OCT0188' TO HXT
           PERFORM HEXA.
      *TEST OCT0189
           MOVE A-88 TO F-88
           MOVE G-88 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0189' TO HXT
           PERFORM HEXA.
      *TEST OCT0190
           MOVE A-89 TO F-89
           MOVE G-89 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0190' TO HXT
           PERFORM HEXA.
      *TEST OCT0191
           MOVE A-90 TO F-90
           MOVE G-90 TO HXI
           MOVE 1 TO HXN
           MOVE 'OCT0191' TO HXT
           PERFORM HEXA.
      *TEST OCT0192
           MOVE A-91 TO F-91
           MOVE G-91 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0192' TO HXT
           PERFORM HEXA.
      *TEST OCT0193
           MOVE A-92 TO F-92
           MOVE G-92 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0193' TO HXT
           PERFORM HEXA.
      *TEST OCT0194
           MOVE A-93 TO F-93
           MOVE G-93 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0194' TO HXT
           PERFORM HEXA.
      *TEST OCT0195
           MOVE A-94 TO F-94
           MOVE G-94 TO HXI
           MOVE 1 TO HXN
           MOVE 'OCT0195' TO HXT
           PERFORM HEXA.
      *TEST OCT0196
           MOVE A-95 TO F-95
           MOVE G-95 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0196' TO HXT
           PERFORM HEXA.
      *TEST OCT0197
           MOVE A-96 TO F-96
           MOVE G-96 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0197' TO HXT
           PERFORM HEXA.
      *TEST OCT0198
           MOVE A-97 TO F-97
           MOVE G-97 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0198' TO HXT
           PERFORM HEXA.
      *TEST OCT0199
           MOVE A-98 TO F-98
           MOVE G-98 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0199' TO HXT
           PERFORM HEXA.
      *TEST OCT0200
           MOVE A-99 TO F-99
           MOVE G-99 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0200' TO HXT
           PERFORM HEXA.
      *ENDTESTS
           DISPLAY '*END KOCT02'
           STOP RUN.
       HEXA.
           MOVE SPACES TO HXS
           PERFORM VARYING HXK FROM 1 BY 1 UNTIL HXK > HXN
           MOVE FUNCTION ORD(HXI(HXK:1)) TO HXO
           SUBTRACT 1 FROM HXO
           DIVIDE HXO BY 16 GIVING HXQ REMAINDER HXR
           ADD 1 TO HXQ
           ADD 1 TO HXR
           COMPUTE HXO = HXK * 2
           MOVE HXD(HXR:1) TO HXS(HXO:1)
           SUBTRACT 1 FROM HXO
           MOVE HXD(HXQ:1) TO HXS(HXO:1)
           END-PERFORM
           DISPLAY HXT ' ' HXS.
