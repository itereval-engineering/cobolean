       IDENTIFICATION DIVISION.
       PROGRAM-ID. KOCT03.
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
       01 A-0 PIC 9(1)V9(3) COMP-3 VALUE 5.554.
       01 G-0.
           05 F-0 PIC S9(7) COMP-3.
       01 A-1 PIC S9(10)V9(3) COMP VALUE 8.376.
       01 G-1.
           05 F-1 PIC 9(9) COMP-5.
       01 A-2 PIC S9(7) COMP-3 VALUE -2817446.
       01 G-2.
           05 F-2 PIC S9(1)V9(2) COMP-3.
       01 A-3 PIC S9(3)V9(3) VALUE 999.999.
       01 G-3.
           05 F-3 PIC S9(6) COMP.
       01 A-4 PIC S9(8) VALUE -98.
       01 G-4.
           05 F-4 PIC S9(6)V9(2) COMP-5.
       01 A-5 PIC S9(7) COMP VALUE 2102170.
       01 G-5.
           05 F-5 PIC S9(10) COMP.
       01 A-6 PIC S9(5)V9(2) VALUE 86845.47.
       01 G-6.
           05 F-6 PIC S9(8) COMP-5.
       01 A-7 PIC 9(7) COMP VALUE 7.
       01 G-7.
           05 F-7 PIC 9(1)V9(2) .
       01 A-8 PIC S9(2) COMP-3 VALUE -71.
       01 G-8.
           05 F-8 PIC S9(8)V9(2) COMP-3.
       01 A-9 PIC S9(10)V9(2) VALUE 6718376259.98.
       01 G-9.
           05 F-9 PIC S9(2)V9(3) COMP-5.
       01 A-10 PIC S9(5)V9(3) COMP VALUE 47246.725.
       01 G-10.
           05 F-10 PIC 9(10) COMP-3.
       01 A-11 PIC S9(7)V9(3) COMP VALUE 3810.850.
       01 G-11.
           05 F-11 PIC S9(10) .
       01 A-12 PIC S9(10)V9(3) COMP-3 VALUE -9.260.
       01 G-12.
           05 F-12 PIC S9(8)V9(2) COMP.
       01 A-13 PIC S9(10)V9(3) COMP VALUE -1000000000.000.
       01 G-13.
           05 F-13 PIC S9(8)V9(2) COMP.
       01 A-14 PIC S9(2)V9(2) COMP VALUE -0.14.
       01 G-14.
           05 F-14 PIC S9(9)V9(2) COMP-3.
       01 A-15 PIC S9(1) VALUE 8.
       01 G-15.
           05 F-15 PIC S9(7)V9(3) .
       01 A-16 PIC S9(10) COMP-3 VALUE 6134726270.
       01 G-16.
           05 F-16 PIC S9(4) COMP-3.
       01 A-17 PIC S9(5)V9(2) VALUE -47218.53.
       01 G-17.
           05 F-17 PIC S9(9)V9(3) COMP-3.
       01 A-18 PIC S9(5) COMP VALUE -51537.
       01 G-18.
           05 F-18 PIC 9(2) COMP.
       01 A-19 PIC 9(5) COMP VALUE 89668.
       01 G-19.
           05 F-19 PIC S9(6) COMP.
       01 A-20 PIC S9(9) COMP-3 VALUE -9738598.
       01 G-20.
           05 F-20 PIC S9(2)V9(2) COMP.
       01 A-21 PIC S9(5) VALUE 76961.
       01 G-21.
           05 F-21 PIC S9(5)V9(3) COMP-3.
       01 A-22 PIC 9(10) VALUE 0.
       01 G-22.
           05 F-22 PIC S9(3)V9(3) COMP-3.
       01 A-23 PIC S9(1) COMP VALUE -4.
       01 G-23.
           05 F-23 PIC S9(3)V9(3) COMP-3.
       01 A-24 PIC S9(4)V9(3) COMP-3 VALUE -7762.482.
       01 G-24.
           05 F-24 PIC 9(7) COMP-3.
       01 A-25 PIC 9(10) COMP-3 VALUE 52298.
       01 G-25.
           05 F-25 PIC S9(6) COMP-3.
       01 A-26 PIC S9(4) COMP-3 VALUE -9999.
       01 G-26.
           05 F-26 PIC 9(1)V9(2) COMP.
       01 A-27 PIC 9(5) COMP VALUE 7.
       01 G-27.
           05 F-27 PIC S9(9)V9(2) COMP-3.
       01 A-28 PIC S9(4)V9(3) COMP VALUE 7.827.
       01 G-28.
           05 F-28 PIC S9(4) COMP-3.
       01 A-29 PIC S9(6)V9(3) COMP-3 VALUE 0.000.
       01 G-29.
           05 F-29 PIC S9(1) COMP-5.
       01 A-30 PIC S9(6) COMP VALUE 712482.
       01 G-30.
           05 F-30 PIC S9(9)V9(3) COMP.
       01 A-31 PIC S9(5) VALUE 85405.
       01 G-31.
           05 F-31 PIC 9(6)V9(2) .
       01 A-32 PIC 9(10)V9(2) COMP VALUE 0.06.
       01 G-32.
           05 F-32 PIC S9(9)V9(3) COMP-5.
       01 A-33 PIC S9(1) COMP VALUE -1.
       01 G-33.
           05 F-33 PIC S9(10) COMP-3.
       01 A-34 PIC 9(7)V9(3) VALUE 437.133.
       01 G-34.
           05 F-34 PIC 9(4)V9(2) COMP.
       01 A-35 PIC S9(1)V9(2) COMP-3 VALUE -0.92.
       01 G-35.
           05 F-35 PIC S9(5) COMP.
       01 A-36 PIC S9(4)V9(3) COMP VALUE 8687.926.
       01 G-36.
           05 F-36 PIC S9(10) COMP.
       01 A-37 PIC 9(8)V9(3) COMP-3 VALUE 0.006.
       01 G-37.
           05 F-37 PIC S9(8) COMP-3.
       01 A-38 PIC S9(9) COMP-3 VALUE 999999999.
       01 G-38.
           05 F-38 PIC S9(9) .
       01 A-39 PIC S9(9) VALUE 322649147.
       01 G-39.
           05 F-39 PIC S9(9) COMP-3.
       01 A-40 PIC S9(2)V9(2) VALUE 75.40.
       01 G-40.
           05 F-40 PIC S9(9)V9(2) COMP.
       01 A-41 PIC S9(10) COMP-3 VALUE -9999999999.
       01 G-41.
           05 F-41 PIC S9(7)V9(2) COMP-3.
       01 A-42 PIC 9(8) COMP-3 VALUE 823714.
       01 G-42.
           05 F-42 PIC 9(9) COMP-5.
       01 A-43 PIC S9(6)V9(3) COMP-3 VALUE 218107.360.
       01 G-43.
           05 F-43 PIC S9(9)V9(3) .
       01 A-44 PIC S9(4)V9(2) COMP VALUE 7503.43.
       01 G-44.
           05 F-44 PIC S9(8) COMP-3.
       01 A-45 PIC 9(1) COMP-3 VALUE 1.
       01 G-45.
           05 F-45 PIC S9(3)V9(3) COMP-3.
       01 A-46 PIC S9(1)V9(2) COMP-3 VALUE -3.10.
       01 G-46.
           05 F-46 PIC 9(7) COMP.
       01 A-47 PIC S9(5) COMP VALUE 50073.
       01 G-47.
           05 F-47 PIC 9(9)V9(2) COMP-5.
       01 A-48 PIC 9(2)V9(2) COMP VALUE 35.29.
       01 G-48.
           05 F-48 PIC S9(6)V9(3) COMP.
       01 A-49 PIC S9(5)V9(2) COMP-3 VALUE -57410.40.
       01 G-49.
           05 F-49 PIC S9(5)V9(3) COMP-3.
       01 A-50 PIC 9(8)V9(3) COMP-3 VALUE 3.460.
       01 G-50.
           05 F-50 PIC S9(2) .
       01 A-51 PIC 9(10) COMP-3 VALUE 286181299.
       01 G-51.
           05 F-51 PIC S9(6) COMP-3.
       01 A-52 PIC S9(8) COMP VALUE 31.
       01 G-52.
           05 F-52 PIC S9(9)V9(3) COMP.
       01 A-53 PIC S9(3)V9(3) VALUE 644.776.
       01 G-53.
           05 F-53 PIC S9(4) .
       01 A-54 PIC S9(9) VALUE -34915838.
       01 G-54.
           05 F-54 PIC S9(4)V9(3) COMP-3.
       01 A-55 PIC S9(8) COMP VALUE 51.
       01 G-55.
           05 F-55 PIC S9(9)V9(2) .
       01 A-56 PIC S9(10) VALUE 9999999999.
       01 G-56.
           05 F-56 PIC 9(4)V9(3) .
       01 A-57 PIC S9(6) COMP-3 VALUE -999999.
       01 G-57.
           05 F-57 PIC S9(5)V9(2) COMP-3.
       01 A-58 PIC S9(2) COMP VALUE -34.
       01 G-58.
           05 F-58 PIC 9(2) COMP.
       01 A-59 PIC S9(10)V9(3) COMP VALUE 9999999999.999.
       01 G-59.
           05 F-59 PIC S9(6) COMP-5.
       01 A-60 PIC 9(6) VALUE 785.
       01 G-60.
           05 F-60 PIC S9(1) COMP-3.
       01 A-61 PIC S9(8)V9(3) COMP-3 VALUE 4295.341.
       01 G-61.
           05 F-61 PIC S9(6) COMP.
       01 A-62 PIC 9(1)V9(2) VALUE 7.82.
       01 G-62.
           05 F-62 PIC S9(7) .
       01 A-63 PIC S9(7)V9(2) VALUE 0.33.
       01 G-63.
           05 F-63 PIC 9(5) COMP-3.
       01 A-64 PIC S9(3) COMP VALUE 0.
       01 G-64.
           05 F-64 PIC S9(8) COMP-3.
       01 A-65 PIC 9(2)V9(2) VALUE 0.03.
       01 G-65.
           05 F-65 PIC S9(1) .
       01 A-66 PIC S9(5)V9(2) COMP VALUE -8.26.
       01 G-66.
           05 F-66 PIC S9(4)V9(3) COMP-3.
       01 A-67 PIC 9(9) COMP-3 VALUE 429803308.
       01 G-67.
           05 F-67 PIC 9(6) .
       01 A-68 PIC S9(9) VALUE 999999999.
       01 G-68.
           05 F-68 PIC S9(5)V9(2) COMP-5.
       01 A-69 PIC 9(1) COMP-3 VALUE 0.
       01 G-69.
           05 F-69 PIC S9(7) COMP-3.
       01 A-70 PIC 9(2)V9(2) VALUE 99.99.
       01 G-70.
           05 F-70 PIC S9(5)V9(3) COMP.
       01 A-71 PIC S9(3)V9(3) VALUE -0.201.
       01 G-71.
           05 F-71 PIC S9(3) COMP.
       01 A-72 PIC S9(7) COMP-3 VALUE -9858670.
       01 G-72.
           05 F-72 PIC S9(3)V9(2) COMP.
       01 A-73 PIC 9(2)V9(3) VALUE 79.973.
       01 G-73.
           05 F-73 PIC S9(5) COMP-3.
       01 A-74 PIC S9(8) COMP-3 VALUE 0.
       01 G-74.
           05 F-74 PIC S9(7)V9(2) .
       01 A-75 PIC S9(4)V9(3) COMP-3 VALUE 358.087.
       01 G-75.
           05 F-75 PIC 9(1) .
       01 A-76 PIC 9(10) COMP VALUE 1000000000.
       01 G-76.
           05 F-76 PIC S9(6) COMP.
       01 A-77 PIC S9(8) COMP-3 VALUE 10000000.
       01 G-77.
           05 F-77 PIC S9(9)V9(3) COMP.
       01 A-78 PIC S9(6)V9(2) COMP VALUE 0.00.
       01 G-78.
           05 F-78 PIC S9(5)V9(3) .
       01 A-79 PIC S9(5)V9(2) COMP-3 VALUE 3092.64.
       01 G-79.
           05 F-79 PIC S9(6) COMP.
       01 A-80 PIC S9(7) COMP VALUE 985.
       01 G-80.
           05 F-80 PIC 9(2) COMP.
       01 A-81 PIC 9(10) COMP VALUE 7421667829.
       01 G-81.
           05 F-81 PIC S9(7)V9(2) COMP-3.
       01 A-82 PIC S9(2)V9(3) COMP VALUE 61.608.
       01 G-82.
           05 F-82 PIC S9(3)V9(2) .
       01 A-83 PIC S9(3) VALUE 9.
       01 G-83.
           05 F-83 PIC S9(2)V9(3) COMP-3.
       01 A-84 PIC S9(2)V9(3) COMP VALUE -0.069.
       01 G-84.
           05 F-84 PIC S9(9) COMP.
       01 A-85 PIC 9(3) COMP-3 VALUE 100.
       01 G-85.
           05 F-85 PIC S9(5) COMP-3.
       01 A-86 PIC S9(10) COMP VALUE -425590777.
       01 G-86.
           05 F-86 PIC 9(3) .
       01 A-87 PIC S9(5)V9(3) VALUE 98930.539.
       01 G-87.
           05 F-87 PIC S9(8) .
       01 A-88 PIC 9(5) COMP VALUE 21397.
       01 G-88.
           05 F-88 PIC S9(7)V9(3) .
       01 A-89 PIC S9(5) COMP-3 VALUE 46439.
       01 G-89.
           05 F-89 PIC S9(4)V9(3) COMP-3.
       01 A-90 PIC 9(3)V9(2) COMP VALUE 532.21.
       01 G-90.
           05 F-90 PIC 9(10) COMP-5.
       01 A-91 PIC S9(4)V9(2) VALUE -1000.00.
       01 G-91.
           05 F-91 PIC S9(1)V9(2) COMP-5.
       01 A-92 PIC 9(8) VALUE 75847006.
       01 G-92.
           05 F-92 PIC S9(10)V9(2) COMP-5.
       01 A-93 PIC S9(9) COMP VALUE -367116214.
       01 G-93.
           05 F-93 PIC S9(3)V9(2) COMP-5.
       01 A-94 PIC 9(8)V9(3) VALUE 877.650.
       01 G-94.
           05 F-94 PIC S9(7) COMP.
       01 A-95 PIC S9(6)V9(2) VALUE -417457.34.
       01 G-95.
           05 F-95 PIC S9(5) COMP-3.
       01 A-96 PIC 9(8) COMP VALUE 31818970.
       01 G-96.
           05 F-96 PIC S9(3) .
       01 A-97 PIC 9(9)V9(3) COMP-3 VALUE 100000000.000.
       01 G-97.
           05 F-97 PIC S9(9)V9(2) COMP-3.
       01 A-98 PIC S9(1) VALUE -4.
       01 G-98.
           05 F-98 PIC S9(3) COMP-3.
       01 A-99 PIC S9(7)V9(2) COMP-3 VALUE 1279855.36.
       01 G-99.
           05 F-99 PIC S9(3)V9(3) COMP-3.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KOCT03'.
      *TEST OCT0201
           MOVE A-0 TO F-0
           MOVE G-0 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0201' TO HXT
           PERFORM HEXA.
      *TEST OCT0202
           MOVE A-1 TO F-1
           MOVE G-1 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0202' TO HXT
           PERFORM HEXA.
      *TEST OCT0203
           MOVE A-2 TO F-2
           MOVE G-2 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0203' TO HXT
           PERFORM HEXA.
      *TEST OCT0204
           MOVE A-3 TO F-3
           MOVE G-3 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0204' TO HXT
           PERFORM HEXA.
      *TEST OCT0205
           MOVE A-4 TO F-4
           MOVE G-4 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0205' TO HXT
           PERFORM HEXA.
      *TEST OCT0206
           MOVE A-5 TO F-5
           MOVE G-5 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0206' TO HXT
           PERFORM HEXA.
      *TEST OCT0207
           MOVE A-6 TO F-6
           MOVE G-6 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0207' TO HXT
           PERFORM HEXA.
      *TEST OCT0208
           MOVE A-7 TO F-7
           MOVE G-7 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0208' TO HXT
           PERFORM HEXA.
      *TEST OCT0209
           MOVE A-8 TO F-8
           MOVE G-8 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0209' TO HXT
           PERFORM HEXA.
      *TEST OCT0210
           MOVE A-9 TO F-9
           MOVE G-9 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0210' TO HXT
           PERFORM HEXA.
      *TEST OCT0211
           MOVE A-10 TO F-10
           MOVE G-10 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0211' TO HXT
           PERFORM HEXA.
      *TEST OCT0212
           MOVE A-11 TO F-11
           MOVE G-11 TO HXI
           MOVE 10 TO HXN
           MOVE 'OCT0212' TO HXT
           PERFORM HEXA.
      *TEST OCT0213
           MOVE A-12 TO F-12
           MOVE G-12 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0213' TO HXT
           PERFORM HEXA.
      *TEST OCT0214
           MOVE A-13 TO F-13
           MOVE G-13 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0214' TO HXT
           PERFORM HEXA.
      *TEST OCT0215
           MOVE A-14 TO F-14
           MOVE G-14 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0215' TO HXT
           PERFORM HEXA.
      *TEST OCT0216
           MOVE A-15 TO F-15
           MOVE G-15 TO HXI
           MOVE 10 TO HXN
           MOVE 'OCT0216' TO HXT
           PERFORM HEXA.
      *TEST OCT0217
           MOVE A-16 TO F-16
           MOVE G-16 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0217' TO HXT
           PERFORM HEXA.
      *TEST OCT0218
           MOVE A-17 TO F-17
           MOVE G-17 TO HXI
           MOVE 7 TO HXN
           MOVE 'OCT0218' TO HXT
           PERFORM HEXA.
      *TEST OCT0219
           MOVE A-18 TO F-18
           MOVE G-18 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0219' TO HXT
           PERFORM HEXA.
      *TEST OCT0220
           MOVE A-19 TO F-19
           MOVE G-19 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0220' TO HXT
           PERFORM HEXA.
      *TEST OCT0221
           MOVE A-20 TO F-20
           MOVE G-20 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0221' TO HXT
           PERFORM HEXA.
      *TEST OCT0222
           MOVE A-21 TO F-21
           MOVE G-21 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0222' TO HXT
           PERFORM HEXA.
      *TEST OCT0223
           MOVE A-22 TO F-22
           MOVE G-22 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0223' TO HXT
           PERFORM HEXA.
      *TEST OCT0224
           MOVE A-23 TO F-23
           MOVE G-23 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0224' TO HXT
           PERFORM HEXA.
      *TEST OCT0225
           MOVE A-24 TO F-24
           MOVE G-24 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0225' TO HXT
           PERFORM HEXA.
      *TEST OCT0226
           MOVE A-25 TO F-25
           MOVE G-25 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0226' TO HXT
           PERFORM HEXA.
      *TEST OCT0227
           MOVE A-26 TO F-26
           MOVE G-26 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0227' TO HXT
           PERFORM HEXA.
      *TEST OCT0228
           MOVE A-27 TO F-27
           MOVE G-27 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0228' TO HXT
           PERFORM HEXA.
      *TEST OCT0229
           MOVE A-28 TO F-28
           MOVE G-28 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0229' TO HXT
           PERFORM HEXA.
      *TEST OCT0230
           MOVE A-29 TO F-29
           MOVE G-29 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0230' TO HXT
           PERFORM HEXA.
      *TEST OCT0231
           MOVE A-30 TO F-30
           MOVE G-30 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0231' TO HXT
           PERFORM HEXA.
      *TEST OCT0232
           MOVE A-31 TO F-31
           MOVE G-31 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0232' TO HXT
           PERFORM HEXA.
      *TEST OCT0233
           MOVE A-32 TO F-32
           MOVE G-32 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0233' TO HXT
           PERFORM HEXA.
      *TEST OCT0234
           MOVE A-33 TO F-33
           MOVE G-33 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0234' TO HXT
           PERFORM HEXA.
      *TEST OCT0235
           MOVE A-34 TO F-34
           MOVE G-34 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0235' TO HXT
           PERFORM HEXA.
      *TEST OCT0236
           MOVE A-35 TO F-35
           MOVE G-35 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0236' TO HXT
           PERFORM HEXA.
      *TEST OCT0237
           MOVE A-36 TO F-36
           MOVE G-36 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0237' TO HXT
           PERFORM HEXA.
      *TEST OCT0238
           MOVE A-37 TO F-37
           MOVE G-37 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0238' TO HXT
           PERFORM HEXA.
      *TEST OCT0239
           MOVE A-38 TO F-38
           MOVE G-38 TO HXI
           MOVE 9 TO HXN
           MOVE 'OCT0239' TO HXT
           PERFORM HEXA.
      *TEST OCT0240
           MOVE A-39 TO F-39
           MOVE G-39 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0240' TO HXT
           PERFORM HEXA.
      *TEST OCT0241
           MOVE A-40 TO F-40
           MOVE G-40 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0241' TO HXT
           PERFORM HEXA.
      *TEST OCT0242
           MOVE A-41 TO F-41
           MOVE G-41 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0242' TO HXT
           PERFORM HEXA.
      *TEST OCT0243
           MOVE A-42 TO F-42
           MOVE G-42 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0243' TO HXT
           PERFORM HEXA.
      *TEST OCT0244
           MOVE A-43 TO F-43
           MOVE G-43 TO HXI
           MOVE 12 TO HXN
           MOVE 'OCT0244' TO HXT
           PERFORM HEXA.
      *TEST OCT0245
           MOVE A-44 TO F-44
           MOVE G-44 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0245' TO HXT
           PERFORM HEXA.
      *TEST OCT0246
           MOVE A-45 TO F-45
           MOVE G-45 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0246' TO HXT
           PERFORM HEXA.
      *TEST OCT0247
           MOVE A-46 TO F-46
           MOVE G-46 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0247' TO HXT
           PERFORM HEXA.
      *TEST OCT0248
           MOVE A-47 TO F-47
           MOVE G-47 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0248' TO HXT
           PERFORM HEXA.
      *TEST OCT0249
           MOVE A-48 TO F-48
           MOVE G-48 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0249' TO HXT
           PERFORM HEXA.
      *TEST OCT0250
           MOVE A-49 TO F-49
           MOVE G-49 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0250' TO HXT
           PERFORM HEXA.
      *TEST OCT0251
           MOVE A-50 TO F-50
           MOVE G-50 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0251' TO HXT
           PERFORM HEXA.
      *TEST OCT0252
           MOVE A-51 TO F-51
           MOVE G-51 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0252' TO HXT
           PERFORM HEXA.
      *TEST OCT0253
           MOVE A-52 TO F-52
           MOVE G-52 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0253' TO HXT
           PERFORM HEXA.
      *TEST OCT0254
           MOVE A-53 TO F-53
           MOVE G-53 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0254' TO HXT
           PERFORM HEXA.
      *TEST OCT0255
           MOVE A-54 TO F-54
           MOVE G-54 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0255' TO HXT
           PERFORM HEXA.
      *TEST OCT0256
           MOVE A-55 TO F-55
           MOVE G-55 TO HXI
           MOVE 11 TO HXN
           MOVE 'OCT0256' TO HXT
           PERFORM HEXA.
      *TEST OCT0257
           MOVE A-56 TO F-56
           MOVE G-56 TO HXI
           MOVE 7 TO HXN
           MOVE 'OCT0257' TO HXT
           PERFORM HEXA.
      *TEST OCT0258
           MOVE A-57 TO F-57
           MOVE G-57 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0258' TO HXT
           PERFORM HEXA.
      *TEST OCT0259
           MOVE A-58 TO F-58
           MOVE G-58 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0259' TO HXT
           PERFORM HEXA.
      *TEST OCT0260
           MOVE A-59 TO F-59
           MOVE G-59 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0260' TO HXT
           PERFORM HEXA.
      *TEST OCT0261
           MOVE A-60 TO F-60
           MOVE G-60 TO HXI
           MOVE 1 TO HXN
           MOVE 'OCT0261' TO HXT
           PERFORM HEXA.
      *TEST OCT0262
           MOVE A-61 TO F-61
           MOVE G-61 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0262' TO HXT
           PERFORM HEXA.
      *TEST OCT0263
           MOVE A-62 TO F-62
           MOVE G-62 TO HXI
           MOVE 7 TO HXN
           MOVE 'OCT0263' TO HXT
           PERFORM HEXA.
      *TEST OCT0264
           MOVE A-63 TO F-63
           MOVE G-63 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0264' TO HXT
           PERFORM HEXA.
      *TEST OCT0265
           MOVE A-64 TO F-64
           MOVE G-64 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0265' TO HXT
           PERFORM HEXA.
      *TEST OCT0266
           MOVE A-65 TO F-65
           MOVE G-65 TO HXI
           MOVE 1 TO HXN
           MOVE 'OCT0266' TO HXT
           PERFORM HEXA.
      *TEST OCT0267
           MOVE A-66 TO F-66
           MOVE G-66 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0267' TO HXT
           PERFORM HEXA.
      *TEST OCT0268
           MOVE A-67 TO F-67
           MOVE G-67 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0268' TO HXT
           PERFORM HEXA.
      *TEST OCT0269
           MOVE A-68 TO F-68
           MOVE G-68 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0269' TO HXT
           PERFORM HEXA.
      *TEST OCT0270
           MOVE A-69 TO F-69
           MOVE G-69 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0270' TO HXT
           PERFORM HEXA.
      *TEST OCT0271
           MOVE A-70 TO F-70
           MOVE G-70 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0271' TO HXT
           PERFORM HEXA.
      *TEST OCT0272
           MOVE A-71 TO F-71
           MOVE G-71 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0272' TO HXT
           PERFORM HEXA.
      *TEST OCT0273
           MOVE A-72 TO F-72
           MOVE G-72 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0273' TO HXT
           PERFORM HEXA.
      *TEST OCT0274
           MOVE A-73 TO F-73
           MOVE G-73 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0274' TO HXT
           PERFORM HEXA.
      *TEST OCT0275
           MOVE A-74 TO F-74
           MOVE G-74 TO HXI
           MOVE 9 TO HXN
           MOVE 'OCT0275' TO HXT
           PERFORM HEXA.
      *TEST OCT0276
           MOVE A-75 TO F-75
           MOVE G-75 TO HXI
           MOVE 1 TO HXN
           MOVE 'OCT0276' TO HXT
           PERFORM HEXA.
      *TEST OCT0277
           MOVE A-76 TO F-76
           MOVE G-76 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0277' TO HXT
           PERFORM HEXA.
      *TEST OCT0278
           MOVE A-77 TO F-77
           MOVE G-77 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0278' TO HXT
           PERFORM HEXA.
      *TEST OCT0279
           MOVE A-78 TO F-78
           MOVE G-78 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0279' TO HXT
           PERFORM HEXA.
      *TEST OCT0280
           MOVE A-79 TO F-79
           MOVE G-79 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0280' TO HXT
           PERFORM HEXA.
      *TEST OCT0281
           MOVE A-80 TO F-80
           MOVE G-80 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0281' TO HXT
           PERFORM HEXA.
      *TEST OCT0282
           MOVE A-81 TO F-81
           MOVE G-81 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0282' TO HXT
           PERFORM HEXA.
      *TEST OCT0283
           MOVE A-82 TO F-82
           MOVE G-82 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0283' TO HXT
           PERFORM HEXA.
      *TEST OCT0284
           MOVE A-83 TO F-83
           MOVE G-83 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0284' TO HXT
           PERFORM HEXA.
      *TEST OCT0285
           MOVE A-84 TO F-84
           MOVE G-84 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0285' TO HXT
           PERFORM HEXA.
      *TEST OCT0286
           MOVE A-85 TO F-85
           MOVE G-85 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0286' TO HXT
           PERFORM HEXA.
      *TEST OCT0287
           MOVE A-86 TO F-86
           MOVE G-86 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0287' TO HXT
           PERFORM HEXA.
      *TEST OCT0288
           MOVE A-87 TO F-87
           MOVE G-87 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0288' TO HXT
           PERFORM HEXA.
      *TEST OCT0289
           MOVE A-88 TO F-88
           MOVE G-88 TO HXI
           MOVE 10 TO HXN
           MOVE 'OCT0289' TO HXT
           PERFORM HEXA.
      *TEST OCT0290
           MOVE A-89 TO F-89
           MOVE G-89 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0290' TO HXT
           PERFORM HEXA.
      *TEST OCT0291
           MOVE A-90 TO F-90
           MOVE G-90 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0291' TO HXT
           PERFORM HEXA.
      *TEST OCT0292
           MOVE A-91 TO F-91
           MOVE G-91 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0292' TO HXT
           PERFORM HEXA.
      *TEST OCT0293
           MOVE A-92 TO F-92
           MOVE G-92 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0293' TO HXT
           PERFORM HEXA.
      *TEST OCT0294
           MOVE A-93 TO F-93
           MOVE G-93 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0294' TO HXT
           PERFORM HEXA.
      *TEST OCT0295
           MOVE A-94 TO F-94
           MOVE G-94 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0295' TO HXT
           PERFORM HEXA.
      *TEST OCT0296
           MOVE A-95 TO F-95
           MOVE G-95 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0296' TO HXT
           PERFORM HEXA.
      *TEST OCT0297
           MOVE A-96 TO F-96
           MOVE G-96 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0297' TO HXT
           PERFORM HEXA.
      *TEST OCT0298
           MOVE A-97 TO F-97
           MOVE G-97 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0298' TO HXT
           PERFORM HEXA.
      *TEST OCT0299
           MOVE A-98 TO F-98
           MOVE G-98 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0299' TO HXT
           PERFORM HEXA.
      *TEST OCT0300
           MOVE A-99 TO F-99
           MOVE G-99 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0300' TO HXT
           PERFORM HEXA.
      *ENDTESTS
           DISPLAY '*END KOCT03'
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
