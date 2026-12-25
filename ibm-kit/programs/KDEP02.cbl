       IDENTIFICATION DIVISION.
       PROGRAM-ID. KDEP02.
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
       01 A-0 PIC S9(9)V9(2) COMP VALUE 999999999.99.
       01 G-0.
           05 F-0 PIC S9(1)V9(3) COMP-3.
       01 R-0 PIC S9(1)V9(3) SIGN LEADING SEPARATE.
       01 A-1 PIC S9(4) COMP VALUE -7650.
       01 G-1.
           05 F-1 PIC S9(3)V9(1) .
       01 R-1 PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       01 A-2 PIC S9(7)V9(2) COMP-3 VALUE -2591457.40.
       01 G-2.
           05 F-2 PIC S9(2)V9(4) COMP-3.
       01 R-2 PIC S9(2)V9(4) SIGN LEADING SEPARATE.
       01 A-3 PIC S9(8) COMP-3 VALUE 8.
       01 G-3.
           05 F-3 PIC S9(2)V9(3) COMP-3.
       01 R-3 PIC S9(2)V9(3) SIGN LEADING SEPARATE.
       01 A-4 PIC S9(6)V9(2) VALUE 100000.00.
       01 G-4.
           05 F-4 PIC S9(5)V9(4) .
       01 R-4 PIC S9(5)V9(4) SIGN LEADING SEPARATE.
       01 A-5 PIC S9(3)V9(2) VALUE 415.45.
       01 G-5.
           05 F-5 PIC S9(2)V9(4) COMP-3.
       01 R-5 PIC S9(2)V9(4) SIGN LEADING SEPARATE.
       01 A-6 PIC S9(4)V9(1) VALUE 3963.8.
       01 G-6.
           05 F-6 PIC S9(2)V9(2) COMP.
       01 R-6 PIC S9(2)V9(2) SIGN LEADING SEPARATE.
       01 A-7 PIC S9(6) VALUE 352678.
       01 G-7.
           05 F-7 PIC S9(5)V9(2) COMP-3.
       01 R-7 PIC S9(5)V9(2) SIGN LEADING SEPARATE.
       01 A-8 PIC S9(6) COMP VALUE -168812.
       01 G-8.
           05 F-8 PIC S9(3)V9(2) COMP-3.
       01 R-8 PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       01 A-9 PIC S9(9)V9(2) VALUE -262559147.20.
       01 G-9.
           05 F-9 PIC S9(7)V9(3) COMP-3.
       01 R-9 PIC S9(7)V9(3) SIGN LEADING SEPARATE.
       01 A-10 PIC S9(9) COMP VALUE 9390732.
       01 G-10.
           05 F-10 PIC S9(3)V9(1) COMP-3.
       01 R-10 PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       01 A-11 PIC S9(9) COMP-3 VALUE -554927776.
       01 G-11.
           05 F-11 PIC S9(8)V9(1) .
       01 R-11 PIC S9(8)V9(1) SIGN LEADING SEPARATE.
       01 A-12 PIC S9(4) COMP VALUE 0.
       01 G-12.
           05 F-12 PIC S9(3)V9(3) .
       01 R-12 PIC S9(3)V9(3) SIGN LEADING SEPARATE.
       01 A-13 PIC S9(7) COMP-3 VALUE 7506063.
       01 G-13.
           05 F-13 PIC S9(4)V9(2) COMP-3.
       01 R-13 PIC S9(4)V9(2) SIGN LEADING SEPARATE.
       01 A-14 PIC S9(7) COMP-3 VALUE -5431454.
       01 G-14.
           05 F-14 PIC S9(5)V9(1) COMP-3.
       01 R-14 PIC S9(5)V9(1) SIGN LEADING SEPARATE.
       01 A-15 PIC S9(7) COMP-3 VALUE 7505839.
       01 G-15.
           05 F-15 PIC S9(4)V9(2) .
       01 R-15 PIC S9(4)V9(2) SIGN LEADING SEPARATE.
       01 A-16 PIC S9(6) COMP-3 VALUE -335150.
       01 G-16.
           05 F-16 PIC S9(3)V9(2) COMP-3.
       01 R-16 PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       01 A-17 PIC S9(3) COMP-3 VALUE -5.
       01 G-17.
           05 F-17 PIC S9(1)V9(2) .
       01 R-17 PIC S9(1)V9(2) SIGN LEADING SEPARATE.
       01 A-18 PIC S9(7) COMP VALUE 3373156.
       01 G-18.
           05 F-18 PIC S9(5)V9(3) COMP.
       01 R-18 PIC S9(5)V9(3) SIGN LEADING SEPARATE.
       01 A-19 PIC S9(8) COMP-3 VALUE 6604.
       01 G-19.
           05 F-19 PIC S9(4)V9(2) COMP-3.
       01 R-19 PIC S9(4)V9(2) SIGN LEADING SEPARATE.
       01 A-20 PIC S9(6) COMP-3 VALUE 0.
       01 G-20.
           05 F-20 PIC S9(5)V9(1) .
       01 R-20 PIC S9(5)V9(1) SIGN LEADING SEPARATE.
       01 A-21 PIC S9(7) VALUE -8616161.
       01 G-21.
           05 F-21 PIC S9(5)V9(3) .
       01 R-21 PIC S9(5)V9(3) SIGN LEADING SEPARATE.
       01 A-22 PIC S9(9) COMP-3 VALUE 0.
       01 G-22.
           05 F-22 PIC S9(2)V9(2) .
       01 R-22 PIC S9(2)V9(2) SIGN LEADING SEPARATE.
       01 A-23 PIC S9(3)V9(1) VALUE -898.2.
       01 G-23.
           05 F-23 PIC S9(2)V9(2) .
       01 R-23 PIC S9(2)V9(2) SIGN LEADING SEPARATE.
       01 A-24 PIC S9(3) COMP-3 VALUE -845.
       01 G-24.
           05 F-24 PIC S9(2)V9(3) COMP.
       01 R-24 PIC S9(2)V9(3) SIGN LEADING SEPARATE.
       01 A-25 PIC S9(5) COMP-3 VALUE 28120.
       01 G-25.
           05 F-25 PIC S9(1)V9(1) COMP.
       01 R-25 PIC S9(1)V9(1) SIGN LEADING SEPARATE.
       01 A-26 PIC S9(6) VALUE 7115.
       01 G-26.
           05 F-26 PIC S9(4)V9(3) COMP.
       01 R-26 PIC S9(4)V9(3) SIGN LEADING SEPARATE.
       01 A-27 PIC S9(4)V9(1) COMP VALUE -9555.5.
       01 G-27.
           05 F-27 PIC S9(2)V9(3) COMP-3.
       01 R-27 PIC S9(2)V9(3) SIGN LEADING SEPARATE.
       01 A-28 PIC S9(4)V9(1) COMP-3 VALUE 5391.9.
       01 G-28.
           05 F-28 PIC S9(1)V9(4) COMP-3.
       01 R-28 PIC S9(1)V9(4) SIGN LEADING SEPARATE.
       01 A-29 PIC S9(7)V9(2) COMP VALUE 5623176.04.
       01 G-29.
           05 F-29 PIC S9(3)V9(4) .
       01 R-29 PIC S9(3)V9(4) SIGN LEADING SEPARATE.
       01 A-30 PIC S9(4) COMP VALUE 1000.
       01 G-30.
           05 F-30 PIC S9(1)V9(1) COMP.
       01 R-30 PIC S9(1)V9(1) SIGN LEADING SEPARATE.
       01 A-31 PIC S9(7)V9(2) VALUE 5050955.92.
       01 G-31.
           05 F-31 PIC S9(3)V9(3) COMP-3.
       01 R-31 PIC S9(3)V9(3) SIGN LEADING SEPARATE.
       01 A-32 PIC S9(7) COMP-3 VALUE 5139276.
       01 G-32.
           05 F-32 PIC S9(1)V9(1) COMP-3.
       01 R-32 PIC S9(1)V9(1) SIGN LEADING SEPARATE.
       01 A-33 PIC S9(3)V9(2) COMP VALUE 1.23.
       01 G-33.
           05 F-33 PIC S9(2)V9(4) .
       01 R-33 PIC S9(2)V9(4) SIGN LEADING SEPARATE.
       01 A-34 PIC S9(3)V9(1) COMP-3 VALUE -569.6.
       01 G-34.
           05 F-34 PIC S9(1)V9(2) COMP.
       01 R-34 PIC S9(1)V9(2) SIGN LEADING SEPARATE.
       01 A-35 PIC S9(8) COMP VALUE -76913114.
       01 G-35.
           05 F-35 PIC S9(2)V9(1) COMP.
       01 R-35 PIC S9(2)V9(1) SIGN LEADING SEPARATE.
       01 A-36 PIC S9(5) COMP VALUE 37152.
       01 G-36.
           05 F-36 PIC S9(2)V9(2) .
       01 R-36 PIC S9(2)V9(2) SIGN LEADING SEPARATE.
       01 A-37 PIC S9(3)V9(1) COMP VALUE 309.1.
       01 G-37.
           05 F-37 PIC S9(2)V9(3) COMP.
       01 R-37 PIC S9(2)V9(3) SIGN LEADING SEPARATE.
       01 A-38 PIC S9(9) COMP VALUE -1.
       01 G-38.
           05 F-38 PIC S9(2)V9(3) COMP.
       01 R-38 PIC S9(2)V9(3) SIGN LEADING SEPARATE.
       01 A-39 PIC S9(3) VALUE 774.
       01 G-39.
           05 F-39 PIC S9(2)V9(2) COMP.
       01 R-39 PIC S9(2)V9(2) SIGN LEADING SEPARATE.
       01 A-40 PIC S9(8)V9(2) COMP-3 VALUE 10000000.00.
       01 G-40.
           05 F-40 PIC S9(6)V9(4) COMP-3.
       01 R-40 PIC S9(6)V9(4) SIGN LEADING SEPARATE.
       01 A-41 PIC S9(8)V9(2) COMP VALUE -16728739.39.
       01 G-41.
           05 F-41 PIC S9(7)V9(3) COMP.
       01 R-41 PIC S9(7)V9(3) SIGN LEADING SEPARATE.
       01 A-42 PIC S9(8) VALUE -76903403.
       01 G-42.
           05 F-42 PIC S9(4)V9(2) COMP-3.
       01 R-42 PIC S9(4)V9(2) SIGN LEADING SEPARATE.
       01 A-43 PIC S9(7) COMP-3 VALUE -9999999.
       01 G-43.
           05 F-43 PIC S9(5)V9(3) COMP-3.
       01 R-43 PIC S9(5)V9(3) SIGN LEADING SEPARATE.
       01 A-44 PIC S9(7)V9(1) COMP VALUE 0.0.
       01 G-44.
           05 F-44 PIC S9(6)V9(3) COMP-3.
       01 R-44 PIC S9(6)V9(3) SIGN LEADING SEPARATE.
       01 A-45 PIC S9(9) VALUE 660494706.
       01 G-45.
           05 F-45 PIC S9(6)V9(3) .
       01 R-45 PIC S9(6)V9(3) SIGN LEADING SEPARATE.
       01 A-46 PIC S9(5)V9(2) COMP VALUE 0.00.
       01 G-46.
           05 F-46 PIC S9(3)V9(4) COMP.
       01 R-46 PIC S9(3)V9(4) SIGN LEADING SEPARATE.
       01 A-47 PIC S9(6)V9(1) COMP VALUE 907562.5.
       01 G-47.
           05 F-47 PIC S9(5)V9(3) COMP-3.
       01 R-47 PIC S9(5)V9(3) SIGN LEADING SEPARATE.
       01 A-48 PIC S9(8) COMP-3 VALUE 50718.
       01 G-48.
           05 F-48 PIC S9(2)V9(1) COMP.
       01 R-48 PIC S9(2)V9(1) SIGN LEADING SEPARATE.
       01 A-49 PIC S9(3) COMP-3 VALUE 0.
       01 G-49.
           05 F-49 PIC S9(1)V9(1) COMP.
       01 R-49 PIC S9(1)V9(1) SIGN LEADING SEPARATE.
       01 A-50 PIC S9(4)V9(1) VALUE 8223.5.
       01 G-50.
           05 F-50 PIC S9(2)V9(3) .
       01 R-50 PIC S9(2)V9(3) SIGN LEADING SEPARATE.
       01 A-51 PIC S9(6) VALUE -8051.
       01 G-51.
           05 F-51 PIC S9(1)V9(2) .
       01 R-51 PIC S9(1)V9(2) SIGN LEADING SEPARATE.
       01 A-52 PIC S9(6)V9(1) COMP-3 VALUE -792847.3.
       01 G-52.
           05 F-52 PIC S9(1)V9(2) .
       01 R-52 PIC S9(1)V9(2) SIGN LEADING SEPARATE.
       01 A-53 PIC S9(4)V9(1) COMP VALUE 4231.0.
       01 G-53.
           05 F-53 PIC S9(3)V9(2) COMP.
       01 R-53 PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       01 A-54 PIC S9(5) COMP VALUE 30200.
       01 G-54.
           05 F-54 PIC S9(4)V9(1) COMP.
       01 R-54 PIC S9(4)V9(1) SIGN LEADING SEPARATE.
       01 A-55 PIC S9(6)V9(2) VALUE 546830.41.
       01 G-55.
           05 F-55 PIC S9(5)V9(5) COMP-3.
       01 R-55 PIC S9(5)V9(5) SIGN LEADING SEPARATE.
       01 A-56 PIC S9(5) COMP-3 VALUE -67715.
       01 G-56.
           05 F-56 PIC S9(4)V9(3) .
       01 R-56 PIC S9(4)V9(3) SIGN LEADING SEPARATE.
       01 A-57 PIC S9(6)V9(2) COMP-3 VALUE -980105.36.
       01 G-57.
           05 F-57 PIC S9(1)V9(4) COMP-3.
       01 R-57 PIC S9(1)V9(4) SIGN LEADING SEPARATE.
       01 A-58 PIC S9(5) COMP-3 VALUE -16314.
       01 G-58.
           05 F-58 PIC S9(1)V9(3) COMP-3.
       01 R-58 PIC S9(1)V9(3) SIGN LEADING SEPARATE.
       01 A-59 PIC S9(7) COMP VALUE 730.
       01 G-59.
           05 F-59 PIC S9(5)V9(2) .
       01 R-59 PIC S9(5)V9(2) SIGN LEADING SEPARATE.
       01 A-60 PIC S9(3) VALUE 101.
       01 G-60.
           05 F-60 PIC S9(1)V9(2) .
       01 R-60 PIC S9(1)V9(2) SIGN LEADING SEPARATE.
       01 A-61 PIC S9(9) VALUE 854162942.
       01 G-61.
           05 F-61 PIC S9(1)V9(2) COMP-3.
       01 R-61 PIC S9(1)V9(2) SIGN LEADING SEPARATE.
       01 A-62 PIC S9(5) COMP-3 VALUE 99999.
       01 G-62.
           05 F-62 PIC S9(1)V9(1) COMP.
       01 R-62 PIC S9(1)V9(1) SIGN LEADING SEPARATE.
       01 A-63 PIC S9(4) VALUE 97.
       01 G-63.
           05 F-63 PIC S9(1)V9(1) COMP-3.
       01 R-63 PIC S9(1)V9(1) SIGN LEADING SEPARATE.
       01 A-64 PIC S9(8) COMP-3 VALUE -6.
       01 G-64.
           05 F-64 PIC S9(6)V9(2) COMP-3.
       01 R-64 PIC S9(6)V9(2) SIGN LEADING SEPARATE.
       01 A-65 PIC S9(8)V9(2) COMP VALUE -29942314.32.
       01 G-65.
           05 F-65 PIC S9(7)V9(3) COMP-3.
       01 R-65 PIC S9(7)V9(3) SIGN LEADING SEPARATE.
       01 A-66 PIC S9(8) COMP VALUE 406416.
       01 G-66.
           05 F-66 PIC S9(7)V9(3) COMP-3.
       01 R-66 PIC S9(7)V9(3) SIGN LEADING SEPARATE.
       01 A-67 PIC S9(8) COMP VALUE 53.
       01 G-67.
           05 F-67 PIC S9(5)V9(3) COMP-3.
       01 R-67 PIC S9(5)V9(3) SIGN LEADING SEPARATE.
       01 A-68 PIC S9(6) COMP-3 VALUE -453741.
       01 G-68.
           05 F-68 PIC S9(2)V9(3) COMP.
       01 R-68 PIC S9(2)V9(3) SIGN LEADING SEPARATE.
       01 A-69 PIC S9(8) VALUE -62101164.
       01 G-69.
           05 F-69 PIC S9(7)V9(1) .
       01 R-69 PIC S9(7)V9(1) SIGN LEADING SEPARATE.
       01 A-70 PIC S9(6)V9(1) COMP VALUE 346293.1.
       01 G-70.
           05 F-70 PIC S9(4)V9(4) .
       01 R-70 PIC S9(4)V9(4) SIGN LEADING SEPARATE.
       01 A-71 PIC S9(5) VALUE -20706.
       01 G-71.
           05 F-71 PIC S9(1)V9(2) COMP-3.
       01 R-71 PIC S9(1)V9(2) SIGN LEADING SEPARATE.
       01 A-72 PIC S9(9)V9(1) VALUE 986298470.1.
       01 G-72.
           05 F-72 PIC S9(4)V9(4) .
       01 R-72 PIC S9(4)V9(4) SIGN LEADING SEPARATE.
       01 A-73 PIC S9(9) COMP-3 VALUE -154152086.
       01 G-73.
           05 F-73 PIC S9(7)V9(3) .
       01 R-73 PIC S9(7)V9(3) SIGN LEADING SEPARATE.
       01 A-74 PIC S9(8)V9(2) COMP-3 VALUE 84809770.56.
       01 G-74.
           05 F-74 PIC S9(3)V9(5) COMP.
       01 R-74 PIC S9(3)V9(5) SIGN LEADING SEPARATE.
       01 A-75 PIC S9(8)V9(1) COMP-3 VALUE -457676.0.
       01 G-75.
           05 F-75 PIC S9(1)V9(2) COMP.
       01 R-75 PIC S9(1)V9(2) SIGN LEADING SEPARATE.
       01 A-76 PIC S9(6) COMP-3 VALUE 320954.
       01 G-76.
           05 F-76 PIC S9(2)V9(2) COMP-3.
       01 R-76 PIC S9(2)V9(2) SIGN LEADING SEPARATE.
       01 A-77 PIC S9(5) COMP VALUE -45146.
       01 G-77.
           05 F-77 PIC S9(2)V9(1) .
       01 R-77 PIC S9(2)V9(1) SIGN LEADING SEPARATE.
       01 A-78 PIC S9(5) COMP-3 VALUE -89.
       01 G-78.
           05 F-78 PIC S9(3)V9(2) COMP-3.
       01 R-78 PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       01 A-79 PIC S9(6)V9(1) COMP-3 VALUE 12954.4.
       01 G-79.
           05 F-79 PIC S9(1)V9(3) .
       01 R-79 PIC S9(1)V9(3) SIGN LEADING SEPARATE.
       01 A-80 PIC S9(6)V9(1) VALUE -2.0.
       01 G-80.
           05 F-80 PIC S9(3)V9(4) COMP.
       01 R-80 PIC S9(3)V9(4) SIGN LEADING SEPARATE.
       01 A-81 PIC S9(4) VALUE 1777.
       01 G-81.
           05 F-81 PIC S9(1)V9(2) .
       01 R-81 PIC S9(1)V9(2) SIGN LEADING SEPARATE.
       01 A-82 PIC S9(3)V9(2) COMP-3 VALUE 238.21.
       01 G-82.
           05 F-82 PIC S9(1)V9(3) COMP.
       01 R-82 PIC S9(1)V9(3) SIGN LEADING SEPARATE.
       01 A-83 PIC S9(5)V9(2) VALUE 99999.99.
       01 G-83.
           05 F-83 PIC S9(1)V9(3) COMP.
       01 R-83 PIC S9(1)V9(3) SIGN LEADING SEPARATE.
       01 A-84 PIC S9(5) VALUE 12495.
       01 G-84.
           05 F-84 PIC S9(4)V9(1) COMP.
       01 R-84 PIC S9(4)V9(1) SIGN LEADING SEPARATE.
       01 A-85 PIC S9(5)V9(1) COMP VALUE -5223.4.
       01 G-85.
           05 F-85 PIC S9(1)V9(2) COMP.
       01 R-85 PIC S9(1)V9(2) SIGN LEADING SEPARATE.
       01 A-86 PIC S9(6)V9(1) COMP-3 VALUE 843232.3.
       01 G-86.
           05 F-86 PIC S9(3)V9(2) COMP.
       01 R-86 PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       01 A-87 PIC S9(7) VALUE -2687163.
       01 G-87.
           05 F-87 PIC S9(5)V9(2) COMP-3.
       01 R-87 PIC S9(5)V9(2) SIGN LEADING SEPARATE.
       01 A-88 PIC S9(7)V9(2) COMP-3 VALUE 9999999.99.
       01 G-88.
           05 F-88 PIC S9(5)V9(3) .
       01 R-88 PIC S9(5)V9(3) SIGN LEADING SEPARATE.
       01 A-89 PIC S9(5)V9(1) COMP VALUE -99999.9.
       01 G-89.
           05 F-89 PIC S9(2)V9(4) COMP-3.
       01 R-89 PIC S9(2)V9(4) SIGN LEADING SEPARATE.
       01 A-90 PIC S9(4)V9(2) COMP-3 VALUE -5436.07.
       01 G-90.
           05 F-90 PIC S9(2)V9(3) .
       01 R-90 PIC S9(2)V9(3) SIGN LEADING SEPARATE.
       01 A-91 PIC S9(9) VALUE 53741.
       01 G-91.
           05 F-91 PIC S9(3)V9(3) COMP.
       01 R-91 PIC S9(3)V9(3) SIGN LEADING SEPARATE.
       01 A-92 PIC S9(9)V9(1) COMP VALUE -919648472.1.
       01 G-92.
           05 F-92 PIC S9(3)V9(2) COMP.
       01 R-92 PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       01 A-93 PIC S9(8)V9(1) COMP VALUE 5118.4.
       01 G-93.
           05 F-93 PIC S9(4)V9(4) .
       01 R-93 PIC S9(4)V9(4) SIGN LEADING SEPARATE.
       01 A-94 PIC S9(8) COMP VALUE -8571.
       01 G-94.
           05 F-94 PIC S9(3)V9(1) COMP.
       01 R-94 PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       01 A-95 PIC S9(9)V9(2) COMP-3 VALUE 735848122.25.
       01 G-95.
           05 F-95 PIC S9(4)V9(5) COMP.
       01 R-95 PIC S9(4)V9(5) SIGN LEADING SEPARATE.
       01 A-96 PIC S9(9) COMP VALUE 67925908.
       01 G-96.
           05 F-96 PIC S9(5)V9(1) COMP.
       01 R-96 PIC S9(5)V9(1) SIGN LEADING SEPARATE.
       01 A-97 PIC S9(6) VALUE 5.
       01 G-97.
           05 F-97 PIC S9(4)V9(1) .
       01 R-97 PIC S9(4)V9(1) SIGN LEADING SEPARATE.
       01 A-98 PIC S9(7) COMP VALUE -3831926.
       01 G-98.
           05 F-98 PIC S9(6)V9(2) .
       01 R-98 PIC S9(6)V9(2) SIGN LEADING SEPARATE.
       01 A-99 PIC S9(5) COMP-3 VALUE 18561.
       01 G-99.
           05 F-99 PIC S9(3)V9(3) COMP-3.
       01 R-99 PIC S9(3)V9(3) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KDEP02'.
      *TEST DEP0103
           MOVE A-0 TO F-0
           MOVE F-0 TO R-0
           DISPLAY 'DEP0103 ' R-0.
      *TEST DEP0104
           MOVE A-1 TO F-1
           MOVE F-1 TO R-1
           DISPLAY 'DEP0104 ' R-1.
      *TEST DEP0105
           MOVE A-2 TO F-2
           MOVE F-2 TO R-2
           DISPLAY 'DEP0105 ' R-2.
      *TEST DEP0106
           MOVE A-3 TO F-3
           MOVE F-3 TO R-3
           DISPLAY 'DEP0106 ' R-3.
      *TEST DEP0107
           MOVE A-4 TO F-4
           MOVE F-4 TO R-4
           DISPLAY 'DEP0107 ' R-4.
      *TEST DEP0108
           MOVE A-5 TO F-5
           MOVE F-5 TO R-5
           DISPLAY 'DEP0108 ' R-5.
      *TEST DEP0109
           MOVE A-6 TO F-6
           MOVE F-6 TO R-6
           DISPLAY 'DEP0109 ' R-6.
      *TEST DEP0110
           MOVE A-7 TO F-7
           MOVE F-7 TO R-7
           DISPLAY 'DEP0110 ' R-7.
      *TEST DEP0111
           MOVE A-8 TO F-8
           MOVE F-8 TO R-8
           DISPLAY 'DEP0111 ' R-8.
      *TEST DEP0112
           MOVE A-9 TO F-9
           MOVE F-9 TO R-9
           DISPLAY 'DEP0112 ' R-9.
      *TEST DEP0113
           MOVE A-10 TO F-10
           MOVE F-10 TO R-10
           DISPLAY 'DEP0113 ' R-10.
      *TEST DEP0114
           MOVE A-11 TO F-11
           MOVE F-11 TO R-11
           DISPLAY 'DEP0114 ' R-11.
      *TEST DEP0115
           MOVE A-12 TO F-12
           MOVE F-12 TO R-12
           DISPLAY 'DEP0115 ' R-12.
      *TEST DEP0116
           MOVE A-13 TO F-13
           MOVE F-13 TO R-13
           DISPLAY 'DEP0116 ' R-13.
      *TEST DEP0117
           MOVE A-14 TO F-14
           MOVE F-14 TO R-14
           DISPLAY 'DEP0117 ' R-14.
      *TEST DEP0118
           MOVE A-15 TO F-15
           MOVE F-15 TO R-15
           DISPLAY 'DEP0118 ' R-15.
      *TEST DEP0119
           MOVE A-16 TO F-16
           MOVE F-16 TO R-16
           DISPLAY 'DEP0119 ' R-16.
      *TEST DEP0120
           MOVE A-17 TO F-17
           MOVE F-17 TO R-17
           DISPLAY 'DEP0120 ' R-17.
      *TEST DEP0121
           MOVE A-18 TO F-18
           MOVE F-18 TO R-18
           DISPLAY 'DEP0121 ' R-18.
      *TEST DEP0122
           MOVE A-19 TO F-19
           MOVE F-19 TO R-19
           DISPLAY 'DEP0122 ' R-19.
      *TEST DEP0123
           MOVE A-20 TO F-20
           MOVE F-20 TO R-20
           DISPLAY 'DEP0123 ' R-20.
      *TEST DEP0124
           MOVE A-21 TO F-21
           MOVE F-21 TO R-21
           DISPLAY 'DEP0124 ' R-21.
      *TEST DEP0125
           MOVE A-22 TO F-22
           MOVE F-22 TO R-22
           DISPLAY 'DEP0125 ' R-22.
      *TEST DEP0126
           MOVE A-23 TO F-23
           MOVE F-23 TO R-23
           DISPLAY 'DEP0126 ' R-23.
      *TEST DEP0127
           MOVE A-24 TO F-24
           MOVE F-24 TO R-24
           DISPLAY 'DEP0127 ' R-24.
      *TEST DEP0128
           MOVE A-25 TO F-25
           MOVE F-25 TO R-25
           DISPLAY 'DEP0128 ' R-25.
      *TEST DEP0129
           MOVE A-26 TO F-26
           MOVE F-26 TO R-26
           DISPLAY 'DEP0129 ' R-26.
      *TEST DEP0130
           MOVE A-27 TO F-27
           MOVE F-27 TO R-27
           DISPLAY 'DEP0130 ' R-27.
      *TEST DEP0131
           MOVE A-28 TO F-28
           MOVE F-28 TO R-28
           DISPLAY 'DEP0131 ' R-28.
      *TEST DEP0132
           MOVE A-29 TO F-29
           MOVE F-29 TO R-29
           DISPLAY 'DEP0132 ' R-29.
      *TEST DEP0133
           MOVE A-30 TO F-30
           MOVE F-30 TO R-30
           DISPLAY 'DEP0133 ' R-30.
      *TEST DEP0134
           MOVE A-31 TO F-31
           MOVE F-31 TO R-31
           DISPLAY 'DEP0134 ' R-31.
      *TEST DEP0135
           MOVE A-32 TO F-32
           MOVE F-32 TO R-32
           DISPLAY 'DEP0135 ' R-32.
      *TEST DEP0136
           MOVE A-33 TO F-33
           MOVE F-33 TO R-33
           DISPLAY 'DEP0136 ' R-33.
      *TEST DEP0137
           MOVE A-34 TO F-34
           MOVE F-34 TO R-34
           DISPLAY 'DEP0137 ' R-34.
      *TEST DEP0138
           MOVE A-35 TO F-35
           MOVE F-35 TO R-35
           DISPLAY 'DEP0138 ' R-35.
      *TEST DEP0139
           MOVE A-36 TO F-36
           MOVE F-36 TO R-36
           DISPLAY 'DEP0139 ' R-36.
      *TEST DEP0140
           MOVE A-37 TO F-37
           MOVE F-37 TO R-37
           DISPLAY 'DEP0140 ' R-37.
      *TEST DEP0141
           MOVE A-38 TO F-38
           MOVE F-38 TO R-38
           DISPLAY 'DEP0141 ' R-38.
      *TEST DEP0142
           MOVE A-39 TO F-39
           MOVE F-39 TO R-39
           DISPLAY 'DEP0142 ' R-39.
      *TEST DEP0143
           MOVE A-40 TO F-40
           MOVE F-40 TO R-40
           DISPLAY 'DEP0143 ' R-40.
      *TEST DEP0144
           MOVE A-41 TO F-41
           MOVE F-41 TO R-41
           DISPLAY 'DEP0144 ' R-41.
      *TEST DEP0145
           MOVE A-42 TO F-42
           MOVE F-42 TO R-42
           DISPLAY 'DEP0145 ' R-42.
      *TEST DEP0146
           MOVE A-43 TO F-43
           MOVE F-43 TO R-43
           DISPLAY 'DEP0146 ' R-43.
      *TEST DEP0147
           MOVE A-44 TO F-44
           MOVE F-44 TO R-44
           DISPLAY 'DEP0147 ' R-44.
      *TEST DEP0148
           MOVE A-45 TO F-45
           MOVE F-45 TO R-45
           DISPLAY 'DEP0148 ' R-45.
      *TEST DEP0149
           MOVE A-46 TO F-46
           MOVE F-46 TO R-46
           DISPLAY 'DEP0149 ' R-46.
      *TEST DEP0150
           MOVE A-47 TO F-47
           MOVE F-47 TO R-47
           DISPLAY 'DEP0150 ' R-47.
      *TEST DEP0151
           MOVE A-48 TO F-48
           MOVE F-48 TO R-48
           DISPLAY 'DEP0151 ' R-48.
      *TEST DEP0152
           MOVE A-49 TO F-49
           MOVE F-49 TO R-49
           DISPLAY 'DEP0152 ' R-49.
      *TEST DEP0153
           MOVE A-50 TO F-50
           MOVE F-50 TO R-50
           DISPLAY 'DEP0153 ' R-50.
      *TEST DEP0154
           MOVE A-51 TO F-51
           MOVE F-51 TO R-51
           DISPLAY 'DEP0154 ' R-51.
      *TEST DEP0155
           MOVE A-52 TO F-52
           MOVE F-52 TO R-52
           DISPLAY 'DEP0155 ' R-52.
      *TEST DEP0156
           MOVE A-53 TO F-53
           MOVE F-53 TO R-53
           DISPLAY 'DEP0156 ' R-53.
      *TEST DEP0157
           MOVE A-54 TO F-54
           MOVE F-54 TO R-54
           DISPLAY 'DEP0157 ' R-54.
      *TEST DEP0158
           MOVE A-55 TO F-55
           MOVE F-55 TO R-55
           DISPLAY 'DEP0158 ' R-55.
      *TEST DEP0159
           MOVE A-56 TO F-56
           MOVE F-56 TO R-56
           DISPLAY 'DEP0159 ' R-56.
      *TEST DEP0160
           MOVE A-57 TO F-57
           MOVE F-57 TO R-57
           DISPLAY 'DEP0160 ' R-57.
      *TEST DEP0161
           MOVE A-58 TO F-58
           MOVE F-58 TO R-58
           DISPLAY 'DEP0161 ' R-58.
      *TEST DEP0162
           MOVE A-59 TO F-59
           MOVE F-59 TO R-59
           DISPLAY 'DEP0162 ' R-59.
      *TEST DEP0163
           MOVE A-60 TO F-60
           MOVE F-60 TO R-60
           DISPLAY 'DEP0163 ' R-60.
      *TEST DEP0164
           MOVE A-61 TO F-61
           MOVE F-61 TO R-61
           DISPLAY 'DEP0164 ' R-61.
      *TEST DEP0165
           MOVE A-62 TO F-62
           MOVE F-62 TO R-62
           DISPLAY 'DEP0165 ' R-62.
      *TEST DEP0166
           MOVE A-63 TO F-63
           MOVE F-63 TO R-63
           DISPLAY 'DEP0166 ' R-63.
      *TEST DEP0167
           MOVE A-64 TO F-64
           MOVE F-64 TO R-64
           DISPLAY 'DEP0167 ' R-64.
      *TEST DEP0168
           MOVE A-65 TO F-65
           MOVE F-65 TO R-65
           DISPLAY 'DEP0168 ' R-65.
      *TEST DEP0169
           MOVE A-66 TO F-66
           MOVE F-66 TO R-66
           DISPLAY 'DEP0169 ' R-66.
      *TEST DEP0170
           MOVE A-67 TO F-67
           MOVE F-67 TO R-67
           DISPLAY 'DEP0170 ' R-67.
      *TEST DEP0171
           MOVE A-68 TO F-68
           MOVE F-68 TO R-68
           DISPLAY 'DEP0171 ' R-68.
      *TEST DEP0172
           MOVE A-69 TO F-69
           MOVE F-69 TO R-69
           DISPLAY 'DEP0172 ' R-69.
      *TEST DEP0173
           MOVE A-70 TO F-70
           MOVE F-70 TO R-70
           DISPLAY 'DEP0173 ' R-70.
      *TEST DEP0174
           MOVE A-71 TO F-71
           MOVE F-71 TO R-71
           DISPLAY 'DEP0174 ' R-71.
      *TEST DEP0175
           MOVE A-72 TO F-72
           MOVE F-72 TO R-72
           DISPLAY 'DEP0175 ' R-72.
      *TEST DEP0176
           MOVE A-73 TO F-73
           MOVE F-73 TO R-73
           DISPLAY 'DEP0176 ' R-73.
      *TEST DEP0177
           MOVE A-74 TO F-74
           MOVE F-74 TO R-74
           DISPLAY 'DEP0177 ' R-74.
      *TEST DEP0178
           MOVE A-75 TO F-75
           MOVE F-75 TO R-75
           DISPLAY 'DEP0178 ' R-75.
      *TEST DEP0179
           MOVE A-76 TO F-76
           MOVE F-76 TO R-76
           DISPLAY 'DEP0179 ' R-76.
      *TEST DEP0180
           MOVE A-77 TO F-77
           MOVE F-77 TO R-77
           DISPLAY 'DEP0180 ' R-77.
      *TEST DEP0181
           MOVE A-78 TO F-78
           MOVE F-78 TO R-78
           DISPLAY 'DEP0181 ' R-78.
      *TEST DEP0182
           MOVE A-79 TO F-79
           MOVE F-79 TO R-79
           DISPLAY 'DEP0182 ' R-79.
      *TEST DEP0183
           MOVE A-80 TO F-80
           MOVE F-80 TO R-80
           DISPLAY 'DEP0183 ' R-80.
      *TEST DEP0184
           MOVE A-81 TO F-81
           MOVE F-81 TO R-81
           DISPLAY 'DEP0184 ' R-81.
      *TEST DEP0185
           MOVE A-82 TO F-82
           MOVE F-82 TO R-82
           DISPLAY 'DEP0185 ' R-82.
      *TEST DEP0186
           MOVE A-83 TO F-83
           MOVE F-83 TO R-83
           DISPLAY 'DEP0186 ' R-83.
      *TEST DEP0187
           MOVE A-84 TO F-84
           MOVE F-84 TO R-84
           DISPLAY 'DEP0187 ' R-84.
      *TEST DEP0188
           MOVE A-85 TO F-85
           MOVE F-85 TO R-85
           DISPLAY 'DEP0188 ' R-85.
      *TEST DEP0189
           MOVE A-86 TO F-86
           MOVE F-86 TO R-86
           DISPLAY 'DEP0189 ' R-86.
      *TEST DEP0190
           MOVE A-87 TO F-87
           MOVE F-87 TO R-87
           DISPLAY 'DEP0190 ' R-87.
      *TEST DEP0191
           MOVE A-88 TO F-88
           MOVE F-88 TO R-88
           DISPLAY 'DEP0191 ' R-88.
      *TEST DEP0192
           MOVE A-89 TO F-89
           MOVE F-89 TO R-89
           DISPLAY 'DEP0192 ' R-89.
      *TEST DEP0193
           MOVE A-90 TO F-90
           MOVE F-90 TO R-90
           DISPLAY 'DEP0193 ' R-90.
      *TEST DEP0194
           MOVE A-91 TO F-91
           MOVE F-91 TO R-91
           DISPLAY 'DEP0194 ' R-91.
      *TEST DEP0195
           MOVE A-92 TO F-92
           MOVE F-92 TO R-92
           DISPLAY 'DEP0195 ' R-92.
      *TEST DEP0196
           MOVE A-93 TO F-93
           MOVE F-93 TO R-93
           DISPLAY 'DEP0196 ' R-93.
      *TEST DEP0197
           MOVE A-94 TO F-94
           MOVE F-94 TO R-94
           DISPLAY 'DEP0197 ' R-94.
      *TEST DEP0198
           MOVE A-95 TO F-95
           MOVE F-95 TO R-95
           DISPLAY 'DEP0198 ' R-95.
      *TEST DEP0199
           MOVE A-96 TO F-96
           MOVE F-96 TO R-96
           DISPLAY 'DEP0199 ' R-96.
      *TEST DEP0200
           MOVE A-97 TO F-97
           MOVE F-97 TO R-97
           DISPLAY 'DEP0200 ' R-97.
      *TEST DEP0201
           MOVE A-98 TO F-98
           MOVE F-98 TO R-98
           DISPLAY 'DEP0201 ' R-98.
      *TEST DEP0202
           MOVE A-99 TO F-99
           MOVE F-99 TO R-99
           DISPLAY 'DEP0202 ' R-99.
      *ENDTESTS
           DISPLAY '*END KDEP02'
           STOP RUN.
