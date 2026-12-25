       IDENTIFICATION DIVISION.
       PROGRAM-ID. KDEQ02.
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
       01 A-0 PIC S9(8)V9(1) COMP VALUE 92064317.5.
       01 G-0.
           05 F-0 PIC S9(7)V9(2) COMP-3.
       01 R-0 PIC S9(7)V9(2) SIGN LEADING SEPARATE.
       01 A-1 PIC S9(3)V9(1) COMP VALUE 607.2.
       01 G-1.
           05 F-1 PIC S9(1)V9(2) COMP-3.
       01 R-1 PIC S9(1)V9(2) SIGN LEADING SEPARATE.
       01 A-2 PIC S9(9) COMP-3 VALUE -419250241.
       01 G-2.
           05 F-2 PIC S9(3)V9(2) COMP-3.
       01 R-2 PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       01 A-3 PIC S9(8) COMP-3 VALUE 69256486.
       01 G-3.
           05 F-3 PIC S9(7)V9(1) .
       01 R-3 PIC S9(7)V9(1) SIGN LEADING SEPARATE.
       01 A-4 PIC S9(5)V9(2) COMP VALUE -96205.68.
       01 G-4.
           05 F-4 PIC S9(1)V9(3) .
       01 R-4 PIC S9(1)V9(3) SIGN LEADING SEPARATE.
       01 A-5 PIC S9(9) COMP VALUE -757605476.
       01 G-5.
           05 F-5 PIC S9(2)V9(2) COMP-3.
       01 R-5 PIC S9(2)V9(2) SIGN LEADING SEPARATE.
       01 A-6 PIC S9(4) VALUE 0.
       01 G-6.
           05 F-6 PIC S9(2)V9(1) .
       01 R-6 PIC S9(2)V9(1) SIGN LEADING SEPARATE.
       01 A-7 PIC S9(4)V9(1) COMP-3 VALUE -9999.9.
       01 G-7.
           05 F-7 PIC S9(1)V9(3) COMP-3.
       01 R-7 PIC S9(1)V9(3) SIGN LEADING SEPARATE.
       01 A-8 PIC S9(6) COMP-3 VALUE 173290.
       01 G-8.
           05 F-8 PIC S9(1)V9(1) .
       01 R-8 PIC S9(1)V9(1) SIGN LEADING SEPARATE.
       01 A-9 PIC S9(4) VALUE -5030.
       01 G-9.
           05 F-9 PIC S9(2)V9(3) .
       01 R-9 PIC S9(2)V9(3) SIGN LEADING SEPARATE.
       01 A-10 PIC S9(3)V9(2) VALUE -292.77.
       01 G-10.
           05 F-10 PIC S9(1)V9(3) .
       01 R-10 PIC S9(1)V9(3) SIGN LEADING SEPARATE.
       01 A-11 PIC S9(4)V9(2) COMP-3 VALUE 7660.62.
       01 G-11.
           05 F-11 PIC S9(1)V9(4) .
       01 R-11 PIC S9(1)V9(4) SIGN LEADING SEPARATE.
       01 A-12 PIC S9(7)V9(2) VALUE -9999999.99.
       01 G-12.
           05 F-12 PIC S9(3)V9(3) COMP.
       01 R-12 PIC S9(3)V9(3) SIGN LEADING SEPARATE.
       01 A-13 PIC S9(3)V9(2) COMP-3 VALUE -410.12.
       01 G-13.
           05 F-13 PIC S9(1)V9(3) COMP.
       01 R-13 PIC S9(1)V9(3) SIGN LEADING SEPARATE.
       01 A-14 PIC S9(6)V9(2) COMP-3 VALUE 569465.81.
       01 G-14.
           05 F-14 PIC S9(4)V9(3) .
       01 R-14 PIC S9(4)V9(3) SIGN LEADING SEPARATE.
       01 A-15 PIC S9(5) COMP-3 VALUE 0.
       01 G-15.
           05 F-15 PIC S9(3)V9(3) COMP-3.
       01 R-15 PIC S9(3)V9(3) SIGN LEADING SEPARATE.
       01 A-16 PIC S9(7) COMP VALUE -647197.
       01 G-16.
           05 F-16 PIC S9(3)V9(1) .
       01 R-16 PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       01 A-17 PIC S9(4)V9(1) COMP-3 VALUE -6517.5.
       01 G-17.
           05 F-17 PIC S9(2)V9(2) .
       01 R-17 PIC S9(2)V9(2) SIGN LEADING SEPARATE.
       01 A-18 PIC S9(7)V9(2) COMP VALUE 6686412.78.
       01 G-18.
           05 F-18 PIC S9(6)V9(3) COMP.
       01 R-18 PIC S9(6)V9(3) SIGN LEADING SEPARATE.
       01 A-19 PIC S9(5) VALUE -63710.
       01 G-19.
           05 F-19 PIC S9(4)V9(1) .
       01 R-19 PIC S9(4)V9(1) SIGN LEADING SEPARATE.
       01 A-20 PIC S9(7) COMP VALUE -6877991.
       01 G-20.
           05 F-20 PIC S9(6)V9(3) .
       01 R-20 PIC S9(6)V9(3) SIGN LEADING SEPARATE.
       01 A-21 PIC S9(3)V9(2) COMP-3 VALUE 837.03.
       01 G-21.
           05 F-21 PIC S9(1)V9(4) COMP.
       01 R-21 PIC S9(1)V9(4) SIGN LEADING SEPARATE.
       01 A-22 PIC S9(6)V9(1) COMP-3 VALUE 9.2.
       01 G-22.
           05 F-22 PIC S9(1)V9(4) COMP-3.
       01 R-22 PIC S9(1)V9(4) SIGN LEADING SEPARATE.
       01 A-23 PIC S9(8)V9(2) COMP-3 VALUE -66885589.84.
       01 G-23.
           05 F-23 PIC S9(7)V9(5) .
       01 R-23 PIC S9(7)V9(5) SIGN LEADING SEPARATE.
       01 A-24 PIC S9(8)V9(2) COMP VALUE 0.00.
       01 G-24.
           05 F-24 PIC S9(4)V9(3) COMP.
       01 R-24 PIC S9(4)V9(3) SIGN LEADING SEPARATE.
       01 A-25 PIC S9(3)V9(1) COMP-3 VALUE 708.0.
       01 G-25.
           05 F-25 PIC S9(2)V9(4) .
       01 R-25 PIC S9(2)V9(4) SIGN LEADING SEPARATE.
       01 A-26 PIC S9(4)V9(1) COMP VALUE 2046.9.
       01 G-26.
           05 F-26 PIC S9(3)V9(4) COMP-3.
       01 R-26 PIC S9(3)V9(4) SIGN LEADING SEPARATE.
       01 A-27 PIC S9(4)V9(2) COMP-3 VALUE -5.24.
       01 G-27.
           05 F-27 PIC S9(2)V9(5) COMP.
       01 R-27 PIC S9(2)V9(5) SIGN LEADING SEPARATE.
       01 A-28 PIC S9(9) VALUE 831245712.
       01 G-28.
           05 F-28 PIC S9(6)V9(1) COMP-3.
       01 R-28 PIC S9(6)V9(1) SIGN LEADING SEPARATE.
       01 A-29 PIC S9(5)V9(1) COMP-3 VALUE 19791.0.
       01 G-29.
           05 F-29 PIC S9(3)V9(2) COMP-3.
       01 R-29 PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       01 A-30 PIC S9(3)V9(2) COMP-3 VALUE -415.51.
       01 G-30.
           05 F-30 PIC S9(2)V9(3) COMP.
       01 R-30 PIC S9(2)V9(3) SIGN LEADING SEPARATE.
       01 A-31 PIC S9(5) VALUE 24769.
       01 G-31.
           05 F-31 PIC S9(2)V9(1) COMP-3.
       01 R-31 PIC S9(2)V9(1) SIGN LEADING SEPARATE.
       01 A-32 PIC S9(3) COMP-3 VALUE 20.
       01 G-32.
           05 F-32 PIC S9(2)V9(3) COMP-3.
       01 R-32 PIC S9(2)V9(3) SIGN LEADING SEPARATE.
       01 A-33 PIC S9(5) COMP-3 VALUE 45572.
       01 G-33.
           05 F-33 PIC S9(3)V9(2) .
       01 R-33 PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       01 A-34 PIC S9(6)V9(2) COMP-3 VALUE 85584.05.
       01 G-34.
           05 F-34 PIC S9(5)V9(4) COMP.
       01 R-34 PIC S9(5)V9(4) SIGN LEADING SEPARATE.
       01 A-35 PIC S9(8)V9(2) COMP-3 VALUE -43856870.08.
       01 G-35.
           05 F-35 PIC S9(2)V9(5) COMP.
       01 R-35 PIC S9(2)V9(5) SIGN LEADING SEPARATE.
       01 A-36 PIC S9(9)V9(1) VALUE 471876449.8.
       01 G-36.
           05 F-36 PIC S9(4)V9(3) COMP-3.
       01 R-36 PIC S9(4)V9(3) SIGN LEADING SEPARATE.
       01 A-37 PIC S9(5)V9(1) COMP VALUE 83.7.
       01 G-37.
           05 F-37 PIC S9(2)V9(2) COMP.
       01 R-37 PIC S9(2)V9(2) SIGN LEADING SEPARATE.
       01 A-38 PIC S9(4)V9(1) COMP-3 VALUE 1718.2.
       01 G-38.
           05 F-38 PIC S9(1)V9(3) COMP.
       01 R-38 PIC S9(1)V9(3) SIGN LEADING SEPARATE.
       01 A-39 PIC S9(8) COMP VALUE 12292282.
       01 G-39.
           05 F-39 PIC S9(4)V9(1) COMP-3.
       01 R-39 PIC S9(4)V9(1) SIGN LEADING SEPARATE.
       01 A-40 PIC S9(8) VALUE 80307405.
       01 G-40.
           05 F-40 PIC S9(6)V9(2) .
       01 R-40 PIC S9(6)V9(2) SIGN LEADING SEPARATE.
       01 A-41 PIC S9(6)V9(1) COMP VALUE 7537.9.
       01 G-41.
           05 F-41 PIC S9(3)V9(4) COMP-3.
       01 R-41 PIC S9(3)V9(4) SIGN LEADING SEPARATE.
       01 A-42 PIC S9(6)V9(1) COMP-3 VALUE -122489.5.
       01 G-42.
           05 F-42 PIC S9(3)V9(3) COMP.
       01 R-42 PIC S9(3)V9(3) SIGN LEADING SEPARATE.
       01 A-43 PIC S9(3)V9(2) COMP VALUE -582.75.
       01 G-43.
           05 F-43 PIC S9(1)V9(4) COMP-3.
       01 R-43 PIC S9(1)V9(4) SIGN LEADING SEPARATE.
       01 A-44 PIC S9(5) COMP-3 VALUE 52874.
       01 G-44.
           05 F-44 PIC S9(3)V9(3) .
       01 R-44 PIC S9(3)V9(3) SIGN LEADING SEPARATE.
       01 A-45 PIC S9(4)V9(1) COMP-3 VALUE 94.6.
       01 G-45.
           05 F-45 PIC S9(1)V9(4) COMP-3.
       01 R-45 PIC S9(1)V9(4) SIGN LEADING SEPARATE.
       01 A-46 PIC S9(6) COMP VALUE -26.
       01 G-46.
           05 F-46 PIC S9(3)V9(2) .
       01 R-46 PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       01 A-47 PIC S9(6)V9(2) COMP VALUE 0.00.
       01 G-47.
           05 F-47 PIC S9(4)V9(3) COMP-3.
       01 R-47 PIC S9(4)V9(3) SIGN LEADING SEPARATE.
       01 A-48 PIC S9(4) VALUE 8979.
       01 G-48.
           05 F-48 PIC S9(3)V9(1) .
       01 R-48 PIC S9(3)V9(1) SIGN LEADING SEPARATE.
       01 A-49 PIC S9(3)V9(2) COMP-3 VALUE 180.79.
       01 G-49.
           05 F-49 PIC S9(2)V9(4) .
       01 R-49 PIC S9(2)V9(4) SIGN LEADING SEPARATE.
       01 A-50 PIC S9(4)V9(2) COMP VALUE -5301.34.
       01 G-50.
           05 F-50 PIC S9(2)V9(3) COMP-3.
       01 R-50 PIC S9(2)V9(3) SIGN LEADING SEPARATE.
       01 A-51 PIC S9(5)V9(1) VALUE -38558.5.
       01 G-51.
           05 F-51 PIC S9(3)V9(4) COMP-3.
       01 R-51 PIC S9(3)V9(4) SIGN LEADING SEPARATE.
       01 A-52 PIC S9(3) VALUE 660.
       01 G-52.
           05 F-52 PIC S9(2)V9(3) .
       01 R-52 PIC S9(2)V9(3) SIGN LEADING SEPARATE.
       01 A-53 PIC S9(8)V9(2) COMP-3 VALUE 5203540.80.
       01 G-53.
           05 F-53 PIC S9(1)V9(4) COMP-3.
       01 R-53 PIC S9(1)V9(4) SIGN LEADING SEPARATE.
       01 A-54 PIC S9(9) VALUE 628278935.
       01 G-54.
           05 F-54 PIC S9(7)V9(1) COMP.
       01 R-54 PIC S9(7)V9(1) SIGN LEADING SEPARATE.
       01 A-55 PIC S9(4)V9(2) COMP-3 VALUE -605.05.
       01 G-55.
           05 F-55 PIC S9(1)V9(3) .
       01 R-55 PIC S9(1)V9(3) SIGN LEADING SEPARATE.
       01 A-56 PIC S9(3) COMP-3 VALUE -54.
       01 G-56.
           05 F-56 PIC S9(1)V9(3) COMP.
       01 R-56 PIC S9(1)V9(3) SIGN LEADING SEPARATE.
       01 A-57 PIC S9(7) COMP-3 VALUE 5346493.
       01 G-57.
           05 F-57 PIC S9(1)V9(3) COMP.
       01 R-57 PIC S9(1)V9(3) SIGN LEADING SEPARATE.
       01 A-58 PIC S9(6)V9(1) COMP VALUE 864.5.
       01 G-58.
           05 F-58 PIC S9(5)V9(3) COMP.
       01 R-58 PIC S9(5)V9(3) SIGN LEADING SEPARATE.
       01 A-59 PIC S9(5) COMP VALUE 81960.
       01 G-59.
           05 F-59 PIC S9(3)V9(2) .
       01 R-59 PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       01 A-60 PIC S9(8) COMP VALUE -66960494.
       01 G-60.
           05 F-60 PIC S9(3)V9(2) COMP.
       01 R-60 PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       01 A-61 PIC S9(7) VALUE 6947053.
       01 G-61.
           05 F-61 PIC S9(1)V9(2) COMP-3.
       01 R-61 PIC S9(1)V9(2) SIGN LEADING SEPARATE.
       01 A-62 PIC S9(6) VALUE 0.
       01 G-62.
           05 F-62 PIC S9(2)V9(2) .
       01 R-62 PIC S9(2)V9(2) SIGN LEADING SEPARATE.
       01 A-63 PIC S9(7) COMP-3 VALUE -723246.
       01 G-63.
           05 F-63 PIC S9(6)V9(1) .
       01 R-63 PIC S9(6)V9(1) SIGN LEADING SEPARATE.
       01 A-64 PIC S9(3) COMP-3 VALUE 0.
       01 G-64.
           05 F-64 PIC S9(2)V9(1) COMP-3.
       01 R-64 PIC S9(2)V9(1) SIGN LEADING SEPARATE.
       01 A-65 PIC S9(7) COMP-3 VALUE 7246973.
       01 G-65.
           05 F-65 PIC S9(5)V9(2) COMP.
       01 R-65 PIC S9(5)V9(2) SIGN LEADING SEPARATE.
       01 A-66 PIC S9(4) COMP VALUE -2206.
       01 G-66.
           05 F-66 PIC S9(1)V9(3) .
       01 R-66 PIC S9(1)V9(3) SIGN LEADING SEPARATE.
       01 A-67 PIC S9(3)V9(2) VALUE -940.90.
       01 G-67.
           05 F-67 PIC S9(2)V9(3) .
       01 R-67 PIC S9(2)V9(3) SIGN LEADING SEPARATE.
       01 A-68 PIC S9(6)V9(1) COMP-3 VALUE 999999.9.
       01 G-68.
           05 F-68 PIC S9(2)V9(4) COMP-3.
       01 R-68 PIC S9(2)V9(4) SIGN LEADING SEPARATE.
       01 A-69 PIC S9(3) VALUE 999.
       01 G-69.
           05 F-69 PIC S9(1)V9(2) COMP.
       01 R-69 PIC S9(1)V9(2) SIGN LEADING SEPARATE.
       01 A-70 PIC S9(8)V9(1) VALUE 64361204.0.
       01 G-70.
           05 F-70 PIC S9(6)V9(4) COMP-3.
       01 R-70 PIC S9(6)V9(4) SIGN LEADING SEPARATE.
       01 A-71 PIC S9(9)V9(1) COMP-3 VALUE 8019.4.
       01 G-71.
           05 F-71 PIC S9(2)V9(2) COMP.
       01 R-71 PIC S9(2)V9(2) SIGN LEADING SEPARATE.
       01 A-72 PIC S9(3)V9(1) COMP VALUE 886.0.
       01 G-72.
           05 F-72 PIC S9(1)V9(4) COMP-3.
       01 R-72 PIC S9(1)V9(4) SIGN LEADING SEPARATE.
       01 A-73 PIC S9(4) COMP-3 VALUE 1389.
       01 G-73.
           05 F-73 PIC S9(2)V9(1) COMP.
       01 R-73 PIC S9(2)V9(1) SIGN LEADING SEPARATE.
       01 A-74 PIC S9(9)V9(2) COMP VALUE 5481.42.
       01 G-74.
           05 F-74 PIC S9(6)V9(3) COMP.
       01 R-74 PIC S9(6)V9(3) SIGN LEADING SEPARATE.
       01 A-75 PIC S9(7) COMP-3 VALUE 50756.
       01 G-75.
           05 F-75 PIC S9(4)V9(2) COMP.
       01 R-75 PIC S9(4)V9(2) SIGN LEADING SEPARATE.
       01 A-76 PIC S9(5)V9(2) COMP-3 VALUE -953.89.
       01 G-76.
           05 F-76 PIC S9(4)V9(5) .
       01 R-76 PIC S9(4)V9(5) SIGN LEADING SEPARATE.
       01 A-77 PIC S9(9)V9(1) COMP-3 VALUE 513111251.9.
       01 G-77.
           05 F-77 PIC S9(2)V9(3) COMP.
       01 R-77 PIC S9(2)V9(3) SIGN LEADING SEPARATE.
       01 A-78 PIC S9(6) VALUE 728.
       01 G-78.
           05 F-78 PIC S9(1)V9(2) COMP-3.
       01 R-78 PIC S9(1)V9(2) SIGN LEADING SEPARATE.
       01 A-79 PIC S9(5)V9(1) VALUE 0.8.
       01 G-79.
           05 F-79 PIC S9(1)V9(3) COMP-3.
       01 R-79 PIC S9(1)V9(3) SIGN LEADING SEPARATE.
       01 A-80 PIC S9(3)V9(1) COMP VALUE -999.9.
       01 G-80.
           05 F-80 PIC S9(2)V9(2) .
       01 R-80 PIC S9(2)V9(2) SIGN LEADING SEPARATE.
       01 A-81 PIC S9(4) COMP VALUE 8148.
       01 G-81.
           05 F-81 PIC S9(2)V9(3) COMP-3.
       01 R-81 PIC S9(2)V9(3) SIGN LEADING SEPARATE.
       01 A-82 PIC S9(3)V9(1) COMP-3 VALUE 853.1.
       01 G-82.
           05 F-82 PIC S9(2)V9(4) COMP.
       01 R-82 PIC S9(2)V9(4) SIGN LEADING SEPARATE.
       01 A-83 PIC S9(4)V9(2) COMP VALUE 8202.88.
       01 G-83.
           05 F-83 PIC S9(3)V9(4) COMP-3.
       01 R-83 PIC S9(3)V9(4) SIGN LEADING SEPARATE.
       01 A-84 PIC S9(6)V9(1) COMP-3 VALUE 105.2.
       01 G-84.
           05 F-84 PIC S9(2)V9(2) COMP.
       01 R-84 PIC S9(2)V9(2) SIGN LEADING SEPARATE.
       01 A-85 PIC S9(9)V9(1) COMP-3 VALUE 767887197.5.
       01 G-85.
           05 F-85 PIC S9(6)V9(2) COMP.
       01 R-85 PIC S9(6)V9(2) SIGN LEADING SEPARATE.
       01 A-86 PIC S9(5) COMP VALUE -69150.
       01 G-86.
           05 F-86 PIC S9(2)V9(3) COMP-3.
       01 R-86 PIC S9(2)V9(3) SIGN LEADING SEPARATE.
       01 A-87 PIC S9(3) COMP-3 VALUE -365.
       01 G-87.
           05 F-87 PIC S9(2)V9(2) COMP-3.
       01 R-87 PIC S9(2)V9(2) SIGN LEADING SEPARATE.
       01 A-88 PIC S9(7)V9(1) COMP VALUE -90.2.
       01 G-88.
           05 F-88 PIC S9(4)V9(2) COMP-3.
       01 R-88 PIC S9(4)V9(2) SIGN LEADING SEPARATE.
       01 A-89 PIC S9(4)V9(2) VALUE -5921.16.
       01 G-89.
           05 F-89 PIC S9(3)V9(3) COMP.
       01 R-89 PIC S9(3)V9(3) SIGN LEADING SEPARATE.
       01 A-90 PIC S9(3) COMP-3 VALUE 59.
       01 G-90.
           05 F-90 PIC S9(2)V9(1) COMP-3.
       01 R-90 PIC S9(2)V9(1) SIGN LEADING SEPARATE.
       01 A-91 PIC S9(5)V9(2) VALUE 853.08.
       01 G-91.
           05 F-91 PIC S9(1)V9(4) .
       01 R-91 PIC S9(1)V9(4) SIGN LEADING SEPARATE.
       01 A-92 PIC S9(3)V9(2) COMP-3 VALUE 999.99.
       01 G-92.
           05 F-92 PIC S9(1)V9(5) COMP.
       01 R-92 PIC S9(1)V9(5) SIGN LEADING SEPARATE.
       01 A-93 PIC S9(8)V9(2) COMP VALUE -47511518.35.
       01 G-93.
           05 F-93 PIC S9(1)V9(4) COMP-3.
       01 R-93 PIC S9(1)V9(4) SIGN LEADING SEPARATE.
       01 A-94 PIC S9(3) COMP-3 VALUE 31.
       01 G-94.
           05 F-94 PIC S9(2)V9(1) COMP-3.
       01 R-94 PIC S9(2)V9(1) SIGN LEADING SEPARATE.
       01 A-95 PIC S9(5)V9(2) COMP-3 VALUE 34.13.
       01 G-95.
           05 F-95 PIC S9(1)V9(4) COMP-3.
       01 R-95 PIC S9(1)V9(4) SIGN LEADING SEPARATE.
       01 A-96 PIC S9(3)V9(2) COMP VALUE 0.37.
       01 G-96.
           05 F-96 PIC S9(2)V9(5) COMP.
       01 R-96 PIC S9(2)V9(5) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KDEQ02'.
      *TEST DEQ0102
           MOVE A-0 TO F-0
           MOVE F-0 TO R-0
           DISPLAY 'DEQ0102 ' R-0.
      *TEST DEQ0103
           MOVE A-1 TO F-1
           MOVE F-1 TO R-1
           DISPLAY 'DEQ0103 ' R-1.
      *TEST DEQ0104
           MOVE A-2 TO F-2
           MOVE F-2 TO R-2
           DISPLAY 'DEQ0104 ' R-2.
      *TEST DEQ0105
           MOVE A-3 TO F-3
           MOVE F-3 TO R-3
           DISPLAY 'DEQ0105 ' R-3.
      *TEST DEQ0106
           MOVE A-4 TO F-4
           MOVE F-4 TO R-4
           DISPLAY 'DEQ0106 ' R-4.
      *TEST DEQ0107
           MOVE A-5 TO F-5
           MOVE F-5 TO R-5
           DISPLAY 'DEQ0107 ' R-5.
      *TEST DEQ0108
           MOVE A-6 TO F-6
           MOVE F-6 TO R-6
           DISPLAY 'DEQ0108 ' R-6.
      *TEST DEQ0109
           MOVE A-7 TO F-7
           MOVE F-7 TO R-7
           DISPLAY 'DEQ0109 ' R-7.
      *TEST DEQ0110
           MOVE A-8 TO F-8
           MOVE F-8 TO R-8
           DISPLAY 'DEQ0110 ' R-8.
      *TEST DEQ0111
           MOVE A-9 TO F-9
           MOVE F-9 TO R-9
           DISPLAY 'DEQ0111 ' R-9.
      *TEST DEQ0112
           MOVE A-10 TO F-10
           MOVE F-10 TO R-10
           DISPLAY 'DEQ0112 ' R-10.
      *TEST DEQ0113
           MOVE A-11 TO F-11
           MOVE F-11 TO R-11
           DISPLAY 'DEQ0113 ' R-11.
      *TEST DEQ0114
           MOVE A-12 TO F-12
           MOVE F-12 TO R-12
           DISPLAY 'DEQ0114 ' R-12.
      *TEST DEQ0115
           MOVE A-13 TO F-13
           MOVE F-13 TO R-13
           DISPLAY 'DEQ0115 ' R-13.
      *TEST DEQ0116
           MOVE A-14 TO F-14
           MOVE F-14 TO R-14
           DISPLAY 'DEQ0116 ' R-14.
      *TEST DEQ0117
           MOVE A-15 TO F-15
           MOVE F-15 TO R-15
           DISPLAY 'DEQ0117 ' R-15.
      *TEST DEQ0118
           MOVE A-16 TO F-16
           MOVE F-16 TO R-16
           DISPLAY 'DEQ0118 ' R-16.
      *TEST DEQ0119
           MOVE A-17 TO F-17
           MOVE F-17 TO R-17
           DISPLAY 'DEQ0119 ' R-17.
      *TEST DEQ0120
           MOVE A-18 TO F-18
           MOVE F-18 TO R-18
           DISPLAY 'DEQ0120 ' R-18.
      *TEST DEQ0121
           MOVE A-19 TO F-19
           MOVE F-19 TO R-19
           DISPLAY 'DEQ0121 ' R-19.
      *TEST DEQ0122
           MOVE A-20 TO F-20
           MOVE F-20 TO R-20
           DISPLAY 'DEQ0122 ' R-20.
      *TEST DEQ0123
           MOVE A-21 TO F-21
           MOVE F-21 TO R-21
           DISPLAY 'DEQ0123 ' R-21.
      *TEST DEQ0124
           MOVE A-22 TO F-22
           MOVE F-22 TO R-22
           DISPLAY 'DEQ0124 ' R-22.
      *TEST DEQ0125
           MOVE A-23 TO F-23
           MOVE F-23 TO R-23
           DISPLAY 'DEQ0125 ' R-23.
      *TEST DEQ0126
           MOVE A-24 TO F-24
           MOVE F-24 TO R-24
           DISPLAY 'DEQ0126 ' R-24.
      *TEST DEQ0127
           MOVE A-25 TO F-25
           MOVE F-25 TO R-25
           DISPLAY 'DEQ0127 ' R-25.
      *TEST DEQ0128
           MOVE A-26 TO F-26
           MOVE F-26 TO R-26
           DISPLAY 'DEQ0128 ' R-26.
      *TEST DEQ0129
           MOVE A-27 TO F-27
           MOVE F-27 TO R-27
           DISPLAY 'DEQ0129 ' R-27.
      *TEST DEQ0130
           MOVE A-28 TO F-28
           MOVE F-28 TO R-28
           DISPLAY 'DEQ0130 ' R-28.
      *TEST DEQ0131
           MOVE A-29 TO F-29
           MOVE F-29 TO R-29
           DISPLAY 'DEQ0131 ' R-29.
      *TEST DEQ0132
           MOVE A-30 TO F-30
           MOVE F-30 TO R-30
           DISPLAY 'DEQ0132 ' R-30.
      *TEST DEQ0133
           MOVE A-31 TO F-31
           MOVE F-31 TO R-31
           DISPLAY 'DEQ0133 ' R-31.
      *TEST DEQ0134
           MOVE A-32 TO F-32
           MOVE F-32 TO R-32
           DISPLAY 'DEQ0134 ' R-32.
      *TEST DEQ0135
           MOVE A-33 TO F-33
           MOVE F-33 TO R-33
           DISPLAY 'DEQ0135 ' R-33.
      *TEST DEQ0136
           MOVE A-34 TO F-34
           MOVE F-34 TO R-34
           DISPLAY 'DEQ0136 ' R-34.
      *TEST DEQ0137
           MOVE A-35 TO F-35
           MOVE F-35 TO R-35
           DISPLAY 'DEQ0137 ' R-35.
      *TEST DEQ0138
           MOVE A-36 TO F-36
           MOVE F-36 TO R-36
           DISPLAY 'DEQ0138 ' R-36.
      *TEST DEQ0139
           MOVE A-37 TO F-37
           MOVE F-37 TO R-37
           DISPLAY 'DEQ0139 ' R-37.
      *TEST DEQ0140
           MOVE A-38 TO F-38
           MOVE F-38 TO R-38
           DISPLAY 'DEQ0140 ' R-38.
      *TEST DEQ0141
           MOVE A-39 TO F-39
           MOVE F-39 TO R-39
           DISPLAY 'DEQ0141 ' R-39.
      *TEST DEQ0142
           MOVE A-40 TO F-40
           MOVE F-40 TO R-40
           DISPLAY 'DEQ0142 ' R-40.
      *TEST DEQ0143
           MOVE A-41 TO F-41
           MOVE F-41 TO R-41
           DISPLAY 'DEQ0143 ' R-41.
      *TEST DEQ0144
           MOVE A-42 TO F-42
           MOVE F-42 TO R-42
           DISPLAY 'DEQ0144 ' R-42.
      *TEST DEQ0145
           MOVE A-43 TO F-43
           MOVE F-43 TO R-43
           DISPLAY 'DEQ0145 ' R-43.
      *TEST DEQ0146
           MOVE A-44 TO F-44
           MOVE F-44 TO R-44
           DISPLAY 'DEQ0146 ' R-44.
      *TEST DEQ0147
           MOVE A-45 TO F-45
           MOVE F-45 TO R-45
           DISPLAY 'DEQ0147 ' R-45.
      *TEST DEQ0148
           MOVE A-46 TO F-46
           MOVE F-46 TO R-46
           DISPLAY 'DEQ0148 ' R-46.
      *TEST DEQ0149
           MOVE A-47 TO F-47
           MOVE F-47 TO R-47
           DISPLAY 'DEQ0149 ' R-47.
      *TEST DEQ0150
           MOVE A-48 TO F-48
           MOVE F-48 TO R-48
           DISPLAY 'DEQ0150 ' R-48.
      *TEST DEQ0151
           MOVE A-49 TO F-49
           MOVE F-49 TO R-49
           DISPLAY 'DEQ0151 ' R-49.
      *TEST DEQ0152
           MOVE A-50 TO F-50
           MOVE F-50 TO R-50
           DISPLAY 'DEQ0152 ' R-50.
      *TEST DEQ0153
           MOVE A-51 TO F-51
           MOVE F-51 TO R-51
           DISPLAY 'DEQ0153 ' R-51.
      *TEST DEQ0154
           MOVE A-52 TO F-52
           MOVE F-52 TO R-52
           DISPLAY 'DEQ0154 ' R-52.
      *TEST DEQ0155
           MOVE A-53 TO F-53
           MOVE F-53 TO R-53
           DISPLAY 'DEQ0155 ' R-53.
      *TEST DEQ0156
           MOVE A-54 TO F-54
           MOVE F-54 TO R-54
           DISPLAY 'DEQ0156 ' R-54.
      *TEST DEQ0157
           MOVE A-55 TO F-55
           MOVE F-55 TO R-55
           DISPLAY 'DEQ0157 ' R-55.
      *TEST DEQ0158
           MOVE A-56 TO F-56
           MOVE F-56 TO R-56
           DISPLAY 'DEQ0158 ' R-56.
      *TEST DEQ0159
           MOVE A-57 TO F-57
           MOVE F-57 TO R-57
           DISPLAY 'DEQ0159 ' R-57.
      *TEST DEQ0160
           MOVE A-58 TO F-58
           MOVE F-58 TO R-58
           DISPLAY 'DEQ0160 ' R-58.
      *TEST DEQ0161
           MOVE A-59 TO F-59
           MOVE F-59 TO R-59
           DISPLAY 'DEQ0161 ' R-59.
      *TEST DEQ0162
           MOVE A-60 TO F-60
           MOVE F-60 TO R-60
           DISPLAY 'DEQ0162 ' R-60.
      *TEST DEQ0163
           MOVE A-61 TO F-61
           MOVE F-61 TO R-61
           DISPLAY 'DEQ0163 ' R-61.
      *TEST DEQ0164
           MOVE A-62 TO F-62
           MOVE F-62 TO R-62
           DISPLAY 'DEQ0164 ' R-62.
      *TEST DEQ0165
           MOVE A-63 TO F-63
           MOVE F-63 TO R-63
           DISPLAY 'DEQ0165 ' R-63.
      *TEST DEQ0166
           MOVE A-64 TO F-64
           MOVE F-64 TO R-64
           DISPLAY 'DEQ0166 ' R-64.
      *TEST DEQ0167
           MOVE A-65 TO F-65
           MOVE F-65 TO R-65
           DISPLAY 'DEQ0167 ' R-65.
      *TEST DEQ0168
           MOVE A-66 TO F-66
           MOVE F-66 TO R-66
           DISPLAY 'DEQ0168 ' R-66.
      *TEST DEQ0169
           MOVE A-67 TO F-67
           MOVE F-67 TO R-67
           DISPLAY 'DEQ0169 ' R-67.
      *TEST DEQ0170
           MOVE A-68 TO F-68
           MOVE F-68 TO R-68
           DISPLAY 'DEQ0170 ' R-68.
      *TEST DEQ0171
           MOVE A-69 TO F-69
           MOVE F-69 TO R-69
           DISPLAY 'DEQ0171 ' R-69.
      *TEST DEQ0172
           MOVE A-70 TO F-70
           MOVE F-70 TO R-70
           DISPLAY 'DEQ0172 ' R-70.
      *TEST DEQ0173
           MOVE A-71 TO F-71
           MOVE F-71 TO R-71
           DISPLAY 'DEQ0173 ' R-71.
      *TEST DEQ0174
           MOVE A-72 TO F-72
           MOVE F-72 TO R-72
           DISPLAY 'DEQ0174 ' R-72.
      *TEST DEQ0175
           MOVE A-73 TO F-73
           MOVE F-73 TO R-73
           DISPLAY 'DEQ0175 ' R-73.
      *TEST DEQ0176
           MOVE A-74 TO F-74
           MOVE F-74 TO R-74
           DISPLAY 'DEQ0176 ' R-74.
      *TEST DEQ0177
           MOVE A-75 TO F-75
           MOVE F-75 TO R-75
           DISPLAY 'DEQ0177 ' R-75.
      *TEST DEQ0178
           MOVE A-76 TO F-76
           MOVE F-76 TO R-76
           DISPLAY 'DEQ0178 ' R-76.
      *TEST DEQ0179
           MOVE A-77 TO F-77
           MOVE F-77 TO R-77
           DISPLAY 'DEQ0179 ' R-77.
      *TEST DEQ0180
           MOVE A-78 TO F-78
           MOVE F-78 TO R-78
           DISPLAY 'DEQ0180 ' R-78.
      *TEST DEQ0181
           MOVE A-79 TO F-79
           MOVE F-79 TO R-79
           DISPLAY 'DEQ0181 ' R-79.
      *TEST DEQ0182
           MOVE A-80 TO F-80
           MOVE F-80 TO R-80
           DISPLAY 'DEQ0182 ' R-80.
      *TEST DEQ0183
           MOVE A-81 TO F-81
           MOVE F-81 TO R-81
           DISPLAY 'DEQ0183 ' R-81.
      *TEST DEQ0184
           MOVE A-82 TO F-82
           MOVE F-82 TO R-82
           DISPLAY 'DEQ0184 ' R-82.
      *TEST DEQ0185
           MOVE A-83 TO F-83
           MOVE F-83 TO R-83
           DISPLAY 'DEQ0185 ' R-83.
      *TEST DEQ0186
           MOVE A-84 TO F-84
           MOVE F-84 TO R-84
           DISPLAY 'DEQ0186 ' R-84.
      *TEST DEQ0187
           MOVE A-85 TO F-85
           MOVE F-85 TO R-85
           DISPLAY 'DEQ0187 ' R-85.
      *TEST DEQ0188
           MOVE A-86 TO F-86
           MOVE F-86 TO R-86
           DISPLAY 'DEQ0188 ' R-86.
      *TEST DEQ0189
           MOVE A-87 TO F-87
           MOVE F-87 TO R-87
           DISPLAY 'DEQ0189 ' R-87.
      *TEST DEQ0190
           MOVE A-88 TO F-88
           MOVE F-88 TO R-88
           DISPLAY 'DEQ0190 ' R-88.
      *TEST DEQ0191
           MOVE A-89 TO F-89
           MOVE F-89 TO R-89
           DISPLAY 'DEQ0191 ' R-89.
      *TEST DEQ0192
           MOVE A-90 TO F-90
           MOVE F-90 TO R-90
           DISPLAY 'DEQ0192 ' R-90.
      *TEST DEQ0194
           MOVE A-91 TO F-91
           MOVE F-91 TO R-91
           DISPLAY 'DEQ0194 ' R-91.
      *TEST DEQ0195
           MOVE A-92 TO F-92
           MOVE F-92 TO R-92
           DISPLAY 'DEQ0195 ' R-92.
      *TEST DEQ0196
           MOVE A-93 TO F-93
           MOVE F-93 TO R-93
           DISPLAY 'DEQ0196 ' R-93.
      *TEST DEQ0197
           MOVE A-94 TO F-94
           MOVE F-94 TO R-94
           DISPLAY 'DEQ0197 ' R-94.
      *TEST DEQ0199
           MOVE A-95 TO F-95
           MOVE F-95 TO R-95
           DISPLAY 'DEQ0199 ' R-95.
      *TEST DEQ0200
           MOVE A-96 TO F-96
           MOVE F-96 TO R-96
           DISPLAY 'DEQ0200 ' R-96.
      *ENDTESTS
           DISPLAY '*END KDEQ02'
           STOP RUN.
