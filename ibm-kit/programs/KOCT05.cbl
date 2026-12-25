       IDENTIFICATION DIVISION.
       PROGRAM-ID. KOCT05.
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
       01 A-0 PIC S9(2) VALUE -63.
       01 G-0.
           05 F-0 PIC S9(1) COMP.
       01 A-1 PIC 9(7)V9(2) COMP-3 VALUE 134896.13.
       01 G-1.
           05 F-1 PIC S9(2)V9(2) COMP-3.
       01 A-2 PIC S9(4)V9(2) COMP VALUE -40.00.
       01 G-2.
           05 F-2 PIC S9(8)V9(2) COMP-3.
       01 A-3 PIC S9(6)V9(3) COMP-3 VALUE 100000.000.
       01 G-3.
           05 F-3 PIC S9(5)V9(2) .
       01 A-4 PIC S9(3)V9(2) VALUE 5.39.
       01 G-4.
           05 F-4 PIC S9(6)V9(2) COMP-3.
       01 A-5 PIC S9(10) COMP-3 VALUE 1845370782.
       01 G-5.
           05 F-5 PIC S9(10)V9(2) COMP-5.
       01 A-6 PIC S9(1) COMP-3 VALUE 4.
       01 G-6.
           05 F-6 PIC S9(3) COMP-5.
       01 A-7 PIC S9(5) COMP VALUE 5.
       01 G-7.
           05 F-7 PIC S9(10)V9(2) COMP-5.
       01 A-8 PIC S9(10) COMP-3 VALUE 0.
       01 G-8.
           05 F-8 PIC 9(9) COMP.
       01 A-9 PIC S9(4) VALUE -7683.
       01 G-9.
           05 F-9 PIC 9(8)V9(3) COMP-5.
       01 A-10 PIC S9(7)V9(3) COMP-3 VALUE 7633417.919.
       01 G-10.
           05 F-10 PIC S9(7)V9(2) COMP-3.
       01 A-11 PIC S9(9)V9(2) COMP-3 VALUE -926680612.77.
       01 G-11.
           05 F-11 PIC S9(7) COMP-3.
       01 A-12 PIC 9(9) COMP-3 VALUE 619900961.
       01 G-12.
           05 F-12 PIC 9(1)V9(2) COMP-5.
       01 A-13 PIC 9(9)V9(3) COMP VALUE 0.002.
       01 G-13.
           05 F-13 PIC S9(10)V9(2) COMP-5.
       01 A-14 PIC S9(10) COMP-3 VALUE 0.
       01 G-14.
           05 F-14 PIC S9(3)V9(2) .
       01 A-15 PIC S9(10) COMP VALUE -6994171333.
       01 G-15.
           05 F-15 PIC S9(9) COMP-3.
       01 A-16 PIC S9(3)V9(3) COMP VALUE 660.805.
       01 G-16.
           05 F-16 PIC S9(7) COMP-3.
       01 A-17 PIC S9(2)V9(3) COMP-3 VALUE -94.132.
       01 G-17.
           05 F-17 PIC S9(6) COMP-3.
       01 A-18 PIC S9(5)V9(3) COMP VALUE -62018.378.
       01 G-18.
           05 F-18 PIC S9(4) COMP-5.
       01 A-19 PIC S9(3)V9(2) VALUE -422.72.
       01 G-19.
           05 F-19 PIC S9(4)V9(3) COMP.
       01 A-20 PIC S9(2)V9(3) VALUE 29.459.
       01 G-20.
           05 F-20 PIC S9(10) COMP-5.
       01 A-21 PIC 9(3) VALUE 100.
       01 G-21.
           05 F-21 PIC S9(1)V9(3) COMP-5.
       01 A-22 PIC S9(6) COMP VALUE -8956.
       01 G-22.
           05 F-22 PIC 9(4) COMP-3.
       01 A-23 PIC S9(10)V9(3) COMP-3 VALUE 4442161945.544.
       01 G-23.
           05 F-23 PIC S9(3) COMP-5.
       01 A-24 PIC S9(10) COMP-3 VALUE 1557220880.
       01 G-24.
           05 F-24 PIC S9(8)V9(3) .
       01 A-25 PIC S9(2)V9(3) COMP-3 VALUE -10.909.
       01 G-25.
           05 F-25 PIC S9(2) COMP-3.
       01 A-26 PIC S9(7) COMP-3 VALUE -199393.
       01 G-26.
           05 F-26 PIC S9(1) COMP.
       01 A-27 PIC S9(2) COMP VALUE 40.
       01 G-27.
           05 F-27 PIC S9(4)V9(2) COMP-3.
       01 A-28 PIC S9(6)V9(3) COMP VALUE -999999.999.
       01 G-28.
           05 F-28 PIC 9(5) COMP-3.
       01 A-29 PIC S9(7)V9(2) VALUE 9738380.51.
       01 G-29.
           05 F-29 PIC S9(2) COMP-5.
       01 A-30 PIC S9(10) COMP VALUE 1954512833.
       01 G-30.
           05 F-30 PIC S9(3) COMP-3.
       01 A-31 PIC S9(3) VALUE -713.
       01 G-31.
           05 F-31 PIC S9(9)V9(3) COMP-3.
       01 A-32 PIC S9(3) COMP VALUE 7.
       01 G-32.
           05 F-32 PIC S9(8) COMP-5.
       01 A-33 PIC S9(7)V9(2) COMP VALUE 46.47.
       01 G-33.
           05 F-33 PIC S9(3)V9(2) .
       01 A-34 PIC S9(4) COMP VALUE -2295.
       01 G-34.
           05 F-34 PIC S9(8)V9(3) COMP.
       01 A-35 PIC S9(6) VALUE -372.
       01 G-35.
           05 F-35 PIC S9(8)V9(2) COMP-3.
       01 A-36 PIC S9(1) COMP VALUE -1.
       01 G-36.
           05 F-36 PIC S9(9) COMP-5.
       01 A-37 PIC S9(10)V9(3) COMP VALUE 9281233700.543.
       01 G-37.
           05 F-37 PIC S9(6) COMP-5.
       01 A-38 PIC 9(3) VALUE 252.
       01 G-38.
           05 F-38 PIC 9(8)V9(2) COMP.
       01 A-39 PIC S9(9) VALUE 161.
       01 G-39.
           05 F-39 PIC S9(2)V9(3) .
       01 A-40 PIC S9(6)V9(3) COMP-3 VALUE 609656.970.
       01 G-40.
           05 F-40 PIC S9(8)V9(2) .
       01 A-41 PIC S9(4) COMP VALUE 9999.
       01 G-41.
           05 F-41 PIC S9(2) COMP-3.
       01 A-42 PIC 9(1) COMP VALUE 6.
       01 G-42.
           05 F-42 PIC S9(4)V9(2) .
       01 A-43 PIC S9(9) VALUE -716430927.
       01 G-43.
           05 F-43 PIC S9(10) COMP-5.
       01 A-44 PIC S9(9) COMP VALUE 43255.
       01 G-44.
           05 F-44 PIC 9(1) COMP.
       01 A-45 PIC S9(5) VALUE 634.
       01 G-45.
           05 F-45 PIC S9(5)V9(3) .
       01 A-46 PIC 9(8) COMP VALUE 99999999.
       01 G-46.
           05 F-46 PIC S9(10)V9(3) COMP-5.
       01 A-47 PIC S9(3) VALUE 12.
       01 G-47.
           05 F-47 PIC S9(8) .
       01 A-48 PIC S9(10) COMP-3 VALUE 7352211334.
       01 G-48.
           05 F-48 PIC 9(6) COMP-3.
       01 A-49 PIC S9(4)V9(3) COMP-3 VALUE 2995.081.
       01 G-49.
           05 F-49 PIC S9(10) COMP-3.
       01 A-50 PIC S9(3) VALUE -999.
       01 G-50.
           05 F-50 PIC S9(10)V9(3) COMP-3.
       01 A-51 PIC S9(3)V9(2) VALUE 892.49.
       01 G-51.
           05 F-51 PIC 9(4) .
       01 A-52 PIC S9(3)V9(3) COMP-3 VALUE 7.715.
       01 G-52.
           05 F-52 PIC S9(4) .
       01 A-53 PIC S9(1) VALUE -9.
       01 G-53.
           05 F-53 PIC 9(3)V9(2) COMP-5.
       01 A-54 PIC S9(5)V9(3) COMP VALUE -0.005.
       01 G-54.
           05 F-54 PIC S9(7) COMP.
       01 A-55 PIC S9(10)V9(2) COMP-3 VALUE 5230101574.92.
       01 G-55.
           05 F-55 PIC 9(1)V9(2) COMP.
       01 A-56 PIC 9(5) COMP VALUE 99999.
       01 G-56.
           05 F-56 PIC S9(9) COMP.
       01 A-57 PIC 9(9)V9(2) COMP-3 VALUE 100000000.00.
       01 G-57.
           05 F-57 PIC S9(7)V9(2) COMP.
       01 A-58 PIC S9(3) VALUE 433.
       01 G-58.
           05 F-58 PIC S9(5)V9(3) COMP-3.
       01 A-59 PIC S9(6)V9(3) VALUE -0.840.
       01 G-59.
           05 F-59 PIC S9(4)V9(3) .
       01 A-60 PIC 9(10) VALUE 923233442.
       01 G-60.
           05 F-60 PIC 9(9) COMP-5.
       01 A-61 PIC S9(2)V9(3) VALUE -94.049.
       01 G-61.
           05 F-61 PIC S9(2) COMP.
       01 A-62 PIC S9(2) COMP-3 VALUE 83.
       01 G-62.
           05 F-62 PIC 9(10) COMP-5.
       01 A-63 PIC S9(3) COMP VALUE -154.
       01 G-63.
           05 F-63 PIC S9(6)V9(3) .
       01 A-64 PIC S9(3) VALUE 42.
       01 G-64.
           05 F-64 PIC S9(8)V9(2) COMP-3.
       01 A-65 PIC 9(9)V9(3) COMP-3 VALUE 255371636.980.
       01 G-65.
           05 F-65 PIC 9(2)V9(3) COMP.
       01 A-66 PIC S9(3) VALUE -4.
       01 G-66.
           05 F-66 PIC 9(2) COMP.
       01 A-67 PIC S9(4)V9(2) COMP VALUE 0.00.
       01 G-67.
           05 F-67 PIC 9(10) COMP-5.
       01 A-68 PIC S9(2) COMP-3 VALUE -88.
       01 G-68.
           05 F-68 PIC 9(9) COMP-3.
       01 A-69 PIC S9(9) VALUE -192776930.
       01 G-69.
           05 F-69 PIC 9(2) COMP-3.
       01 A-70 PIC S9(1)V9(3) VALUE -0.667.
       01 G-70.
           05 F-70 PIC S9(4)V9(2) COMP-3.
       01 A-71 PIC 9(4)V9(3) VALUE 6290.615.
       01 G-71.
           05 F-71 PIC S9(5) COMP-3.
       01 A-72 PIC 9(8)V9(3) COMP-3 VALUE 99999999.999.
       01 G-72.
           05 F-72 PIC 9(1)V9(3) COMP-5.
       01 A-73 PIC S9(4) COMP VALUE 3647.
       01 G-73.
           05 F-73 PIC S9(4)V9(3) COMP-3.
       01 A-74 PIC S9(4)V9(2) COMP-3 VALUE 4164.05.
       01 G-74.
           05 F-74 PIC S9(3)V9(2) .
       01 A-75 PIC S9(6) COMP-3 VALUE 445514.
       01 G-75.
           05 F-75 PIC S9(9) COMP-5.
       01 A-76 PIC S9(8)V9(2) COMP-3 VALUE 74843797.29.
       01 G-76.
           05 F-76 PIC S9(4) COMP-3.
       01 A-77 PIC S9(1) VALUE 2.
       01 G-77.
           05 F-77 PIC S9(6) COMP-3.
       01 A-78 PIC 9(10)V9(2) COMP VALUE 6786462114.07.
       01 G-78.
           05 F-78 PIC S9(8)V9(2) COMP-3.
       01 A-79 PIC S9(3) COMP VALUE 575.
       01 G-79.
           05 F-79 PIC 9(7) COMP-3.
       01 A-80 PIC S9(1) COMP VALUE -9.
       01 G-80.
           05 F-80 PIC S9(10)V9(3) COMP.
       01 A-81 PIC 9(4)V9(3) COMP-3 VALUE 9999.999.
       01 G-81.
           05 F-81 PIC 9(6)V9(2) COMP-3.
       01 A-82 PIC S9(5) VALUE 17297.
       01 G-82.
           05 F-82 PIC S9(5) COMP-3.
       01 A-83 PIC 9(2) COMP VALUE 3.
       01 G-83.
           05 F-83 PIC S9(3)V9(3) .
       01 A-84 PIC S9(10)V9(3) COMP VALUE 9999999999.999.
       01 G-84.
           05 F-84 PIC S9(6) .
       01 A-85 PIC S9(10) VALUE -5648475896.
       01 G-85.
           05 F-85 PIC S9(1)V9(2) COMP.
       01 A-86 PIC S9(6) VALUE 565448.
       01 G-86.
           05 F-86 PIC S9(1)V9(2) .
       01 A-87 PIC S9(4) COMP-3 VALUE 0.
       01 G-87.
           05 F-87 PIC S9(4) COMP-5.
       01 A-88 PIC S9(9) COMP VALUE 551619714.
       01 G-88.
           05 F-88 PIC S9(4)V9(3) COMP-5.
       01 A-89 PIC 9(10) VALUE 3.
       01 G-89.
           05 F-89 PIC 9(10) COMP-3.
       01 A-90 PIC S9(5) VALUE -5.
       01 G-90.
           05 F-90 PIC S9(7) COMP.
       01 A-91 PIC 9(1) COMP-3 VALUE 8.
       01 G-91.
           05 F-91 PIC S9(6) COMP-5.
       01 A-92 PIC S9(6)V9(2) VALUE 0.00.
       01 G-92.
           05 F-92 PIC S9(8)V9(3) .
       01 A-93 PIC S9(7)V9(3) COMP-3 VALUE 3045372.064.
       01 G-93.
           05 F-93 PIC S9(3) .
       01 A-94 PIC S9(1)V9(2) VALUE 9.99.
       01 G-94.
           05 F-94 PIC S9(7) COMP.
       01 A-95 PIC S9(2) COMP-3 VALUE 51.
       01 G-95.
           05 F-95 PIC S9(8) COMP-3.
       01 A-96 PIC S9(1) COMP-3 VALUE 6.
       01 G-96.
           05 F-96 PIC S9(4)V9(3) COMP-5.
       01 A-97 PIC S9(8) COMP-3 VALUE -9779.
       01 G-97.
           05 F-97 PIC S9(1)V9(2) COMP-3.
       01 A-98 PIC S9(6) VALUE 556003.
       01 G-98.
           05 F-98 PIC S9(6) .
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KOCT05'.
      *TEST OCT0401
           MOVE A-0 TO F-0
           MOVE G-0 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0401' TO HXT
           PERFORM HEXA.
      *TEST OCT0402
           MOVE A-1 TO F-1
           MOVE G-1 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0402' TO HXT
           PERFORM HEXA.
      *TEST OCT0403
           MOVE A-2 TO F-2
           MOVE G-2 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0403' TO HXT
           PERFORM HEXA.
      *TEST OCT0404
           MOVE A-3 TO F-3
           MOVE G-3 TO HXI
           MOVE 7 TO HXN
           MOVE 'OCT0404' TO HXT
           PERFORM HEXA.
      *TEST OCT0405
           MOVE A-4 TO F-4
           MOVE G-4 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0405' TO HXT
           PERFORM HEXA.
      *TEST OCT0406
           MOVE A-5 TO F-5
           MOVE G-5 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0406' TO HXT
           PERFORM HEXA.
      *TEST OCT0407
           MOVE A-6 TO F-6
           MOVE G-6 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0407' TO HXT
           PERFORM HEXA.
      *TEST OCT0408
           MOVE A-7 TO F-7
           MOVE G-7 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0408' TO HXT
           PERFORM HEXA.
      *TEST OCT0409
           MOVE A-8 TO F-8
           MOVE G-8 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0409' TO HXT
           PERFORM HEXA.
      *TEST OCT0410
           MOVE A-9 TO F-9
           MOVE G-9 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0410' TO HXT
           PERFORM HEXA.
      *TEST OCT0411
           MOVE A-10 TO F-10
           MOVE G-10 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0411' TO HXT
           PERFORM HEXA.
      *TEST OCT0412
           MOVE A-11 TO F-11
           MOVE G-11 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0412' TO HXT
           PERFORM HEXA.
      *TEST OCT0413
           MOVE A-12 TO F-12
           MOVE G-12 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0413' TO HXT
           PERFORM HEXA.
      *TEST OCT0414
           MOVE A-13 TO F-13
           MOVE G-13 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0414' TO HXT
           PERFORM HEXA.
      *TEST OCT0415
           MOVE A-14 TO F-14
           MOVE G-14 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0415' TO HXT
           PERFORM HEXA.
      *TEST OCT0416
           MOVE A-15 TO F-15
           MOVE G-15 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0416' TO HXT
           PERFORM HEXA.
      *TEST OCT0417
           MOVE A-16 TO F-16
           MOVE G-16 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0417' TO HXT
           PERFORM HEXA.
      *TEST OCT0418
           MOVE A-17 TO F-17
           MOVE G-17 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0418' TO HXT
           PERFORM HEXA.
      *TEST OCT0419
           MOVE A-18 TO F-18
           MOVE G-18 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0419' TO HXT
           PERFORM HEXA.
      *TEST OCT0420
           MOVE A-19 TO F-19
           MOVE G-19 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0420' TO HXT
           PERFORM HEXA.
      *TEST OCT0421
           MOVE A-20 TO F-20
           MOVE G-20 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0421' TO HXT
           PERFORM HEXA.
      *TEST OCT0422
           MOVE A-21 TO F-21
           MOVE G-21 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0422' TO HXT
           PERFORM HEXA.
      *TEST OCT0423
           MOVE A-22 TO F-22
           MOVE G-22 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0423' TO HXT
           PERFORM HEXA.
      *TEST OCT0425
           MOVE A-23 TO F-23
           MOVE G-23 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0425' TO HXT
           PERFORM HEXA.
      *TEST OCT0426
           MOVE A-24 TO F-24
           MOVE G-24 TO HXI
           MOVE 11 TO HXN
           MOVE 'OCT0426' TO HXT
           PERFORM HEXA.
      *TEST OCT0427
           MOVE A-25 TO F-25
           MOVE G-25 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0427' TO HXT
           PERFORM HEXA.
      *TEST OCT0428
           MOVE A-26 TO F-26
           MOVE G-26 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0428' TO HXT
           PERFORM HEXA.
      *TEST OCT0429
           MOVE A-27 TO F-27
           MOVE G-27 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0429' TO HXT
           PERFORM HEXA.
      *TEST OCT0430
           MOVE A-28 TO F-28
           MOVE G-28 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0430' TO HXT
           PERFORM HEXA.
      *TEST OCT0431
           MOVE A-29 TO F-29
           MOVE G-29 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0431' TO HXT
           PERFORM HEXA.
      *TEST OCT0432
           MOVE A-30 TO F-30
           MOVE G-30 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0432' TO HXT
           PERFORM HEXA.
      *TEST OCT0433
           MOVE A-31 TO F-31
           MOVE G-31 TO HXI
           MOVE 7 TO HXN
           MOVE 'OCT0433' TO HXT
           PERFORM HEXA.
      *TEST OCT0434
           MOVE A-32 TO F-32
           MOVE G-32 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0434' TO HXT
           PERFORM HEXA.
      *TEST OCT0435
           MOVE A-33 TO F-33
           MOVE G-33 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0435' TO HXT
           PERFORM HEXA.
      *TEST OCT0436
           MOVE A-34 TO F-34
           MOVE G-34 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0436' TO HXT
           PERFORM HEXA.
      *TEST OCT0437
           MOVE A-35 TO F-35
           MOVE G-35 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0437' TO HXT
           PERFORM HEXA.
      *TEST OCT0438
           MOVE A-36 TO F-36
           MOVE G-36 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0438' TO HXT
           PERFORM HEXA.
      *TEST OCT0439
           MOVE A-37 TO F-37
           MOVE G-37 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0439' TO HXT
           PERFORM HEXA.
      *TEST OCT0440
           MOVE A-38 TO F-38
           MOVE G-38 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0440' TO HXT
           PERFORM HEXA.
      *TEST OCT0441
           MOVE A-39 TO F-39
           MOVE G-39 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0441' TO HXT
           PERFORM HEXA.
      *TEST OCT0442
           MOVE A-40 TO F-40
           MOVE G-40 TO HXI
           MOVE 10 TO HXN
           MOVE 'OCT0442' TO HXT
           PERFORM HEXA.
      *TEST OCT0443
           MOVE A-41 TO F-41
           MOVE G-41 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0443' TO HXT
           PERFORM HEXA.
      *TEST OCT0444
           MOVE A-42 TO F-42
           MOVE G-42 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0444' TO HXT
           PERFORM HEXA.
      *TEST OCT0445
           MOVE A-43 TO F-43
           MOVE G-43 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0445' TO HXT
           PERFORM HEXA.
      *TEST OCT0446
           MOVE A-44 TO F-44
           MOVE G-44 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0446' TO HXT
           PERFORM HEXA.
      *TEST OCT0447
           MOVE A-45 TO F-45
           MOVE G-45 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0447' TO HXT
           PERFORM HEXA.
      *TEST OCT0448
           MOVE A-46 TO F-46
           MOVE G-46 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0448' TO HXT
           PERFORM HEXA.
      *TEST OCT0449
           MOVE A-47 TO F-47
           MOVE G-47 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0449' TO HXT
           PERFORM HEXA.
      *TEST OCT0450
           MOVE A-48 TO F-48
           MOVE G-48 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0450' TO HXT
           PERFORM HEXA.
      *TEST OCT0451
           MOVE A-49 TO F-49
           MOVE G-49 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0451' TO HXT
           PERFORM HEXA.
      *TEST OCT0452
           MOVE A-50 TO F-50
           MOVE G-50 TO HXI
           MOVE 7 TO HXN
           MOVE 'OCT0452' TO HXT
           PERFORM HEXA.
      *TEST OCT0453
           MOVE A-51 TO F-51
           MOVE G-51 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0453' TO HXT
           PERFORM HEXA.
      *TEST OCT0454
           MOVE A-52 TO F-52
           MOVE G-52 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0454' TO HXT
           PERFORM HEXA.
      *TEST OCT0455
           MOVE A-53 TO F-53
           MOVE G-53 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0455' TO HXT
           PERFORM HEXA.
      *TEST OCT0456
           MOVE A-54 TO F-54
           MOVE G-54 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0456' TO HXT
           PERFORM HEXA.
      *TEST OCT0457
           MOVE A-55 TO F-55
           MOVE G-55 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0457' TO HXT
           PERFORM HEXA.
      *TEST OCT0458
           MOVE A-56 TO F-56
           MOVE G-56 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0458' TO HXT
           PERFORM HEXA.
      *TEST OCT0459
           MOVE A-57 TO F-57
           MOVE G-57 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0459' TO HXT
           PERFORM HEXA.
      *TEST OCT0460
           MOVE A-58 TO F-58
           MOVE G-58 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0460' TO HXT
           PERFORM HEXA.
      *TEST OCT0461
           MOVE A-59 TO F-59
           MOVE G-59 TO HXI
           MOVE 7 TO HXN
           MOVE 'OCT0461' TO HXT
           PERFORM HEXA.
      *TEST OCT0462
           MOVE A-60 TO F-60
           MOVE G-60 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0462' TO HXT
           PERFORM HEXA.
      *TEST OCT0463
           MOVE A-61 TO F-61
           MOVE G-61 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0463' TO HXT
           PERFORM HEXA.
      *TEST OCT0464
           MOVE A-62 TO F-62
           MOVE G-62 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0464' TO HXT
           PERFORM HEXA.
      *TEST OCT0465
           MOVE A-63 TO F-63
           MOVE G-63 TO HXI
           MOVE 9 TO HXN
           MOVE 'OCT0465' TO HXT
           PERFORM HEXA.
      *TEST OCT0466
           MOVE A-64 TO F-64
           MOVE G-64 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0466' TO HXT
           PERFORM HEXA.
      *TEST OCT0467
           MOVE A-65 TO F-65
           MOVE G-65 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0467' TO HXT
           PERFORM HEXA.
      *TEST OCT0468
           MOVE A-66 TO F-66
           MOVE G-66 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0468' TO HXT
           PERFORM HEXA.
      *TEST OCT0469
           MOVE A-67 TO F-67
           MOVE G-67 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0469' TO HXT
           PERFORM HEXA.
      *TEST OCT0470
           MOVE A-68 TO F-68
           MOVE G-68 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0470' TO HXT
           PERFORM HEXA.
      *TEST OCT0471
           MOVE A-69 TO F-69
           MOVE G-69 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0471' TO HXT
           PERFORM HEXA.
      *TEST OCT0472
           MOVE A-70 TO F-70
           MOVE G-70 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0472' TO HXT
           PERFORM HEXA.
      *TEST OCT0473
           MOVE A-71 TO F-71
           MOVE G-71 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0473' TO HXT
           PERFORM HEXA.
      *TEST OCT0474
           MOVE A-72 TO F-72
           MOVE G-72 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0474' TO HXT
           PERFORM HEXA.
      *TEST OCT0475
           MOVE A-73 TO F-73
           MOVE G-73 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0475' TO HXT
           PERFORM HEXA.
      *TEST OCT0476
           MOVE A-74 TO F-74
           MOVE G-74 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0476' TO HXT
           PERFORM HEXA.
      *TEST OCT0477
           MOVE A-75 TO F-75
           MOVE G-75 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0477' TO HXT
           PERFORM HEXA.
      *TEST OCT0478
           MOVE A-76 TO F-76
           MOVE G-76 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0478' TO HXT
           PERFORM HEXA.
      *TEST OCT0479
           MOVE A-77 TO F-77
           MOVE G-77 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0479' TO HXT
           PERFORM HEXA.
      *TEST OCT0480
           MOVE A-78 TO F-78
           MOVE G-78 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0480' TO HXT
           PERFORM HEXA.
      *TEST OCT0481
           MOVE A-79 TO F-79
           MOVE G-79 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0481' TO HXT
           PERFORM HEXA.
      *TEST OCT0482
           MOVE A-80 TO F-80
           MOVE G-80 TO HXI
           MOVE 8 TO HXN
           MOVE 'OCT0482' TO HXT
           PERFORM HEXA.
      *TEST OCT0483
           MOVE A-81 TO F-81
           MOVE G-81 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0483' TO HXT
           PERFORM HEXA.
      *TEST OCT0484
           MOVE A-82 TO F-82
           MOVE G-82 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0484' TO HXT
           PERFORM HEXA.
      *TEST OCT0485
           MOVE A-83 TO F-83
           MOVE G-83 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0485' TO HXT
           PERFORM HEXA.
      *TEST OCT0486
           MOVE A-84 TO F-84
           MOVE G-84 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0486' TO HXT
           PERFORM HEXA.
      *TEST OCT0487
           MOVE A-85 TO F-85
           MOVE G-85 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0487' TO HXT
           PERFORM HEXA.
      *TEST OCT0488
           MOVE A-86 TO F-86
           MOVE G-86 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0488' TO HXT
           PERFORM HEXA.
      *TEST OCT0489
           MOVE A-87 TO F-87
           MOVE G-87 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0489' TO HXT
           PERFORM HEXA.
      *TEST OCT0490
           MOVE A-88 TO F-88
           MOVE G-88 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0490' TO HXT
           PERFORM HEXA.
      *TEST OCT0491
           MOVE A-89 TO F-89
           MOVE G-89 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0491' TO HXT
           PERFORM HEXA.
      *TEST OCT0492
           MOVE A-90 TO F-90
           MOVE G-90 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0492' TO HXT
           PERFORM HEXA.
      *TEST OCT0493
           MOVE A-91 TO F-91
           MOVE G-91 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0493' TO HXT
           PERFORM HEXA.
      *TEST OCT0494
           MOVE A-92 TO F-92
           MOVE G-92 TO HXI
           MOVE 11 TO HXN
           MOVE 'OCT0494' TO HXT
           PERFORM HEXA.
      *TEST OCT0495
           MOVE A-93 TO F-93
           MOVE G-93 TO HXI
           MOVE 3 TO HXN
           MOVE 'OCT0495' TO HXT
           PERFORM HEXA.
      *TEST OCT0496
           MOVE A-94 TO F-94
           MOVE G-94 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0496' TO HXT
           PERFORM HEXA.
      *TEST OCT0497
           MOVE A-95 TO F-95
           MOVE G-95 TO HXI
           MOVE 5 TO HXN
           MOVE 'OCT0497' TO HXT
           PERFORM HEXA.
      *TEST OCT0498
           MOVE A-96 TO F-96
           MOVE G-96 TO HXI
           MOVE 4 TO HXN
           MOVE 'OCT0498' TO HXT
           PERFORM HEXA.
      *TEST OCT0499
           MOVE A-97 TO F-97
           MOVE G-97 TO HXI
           MOVE 2 TO HXN
           MOVE 'OCT0499' TO HXT
           PERFORM HEXA.
      *TEST OCT0500
           MOVE A-98 TO F-98
           MOVE G-98 TO HXI
           MOVE 6 TO HXN
           MOVE 'OCT0500' TO HXT
           PERFORM HEXA.
      *ENDTESTS
           DISPLAY '*END KOCT05'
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
