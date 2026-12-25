       IDENTIFICATION DIVISION.
       PROGRAM-ID. KGRP01.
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
       01 G-0.
           05 A-0 PIC X(2) VALUE '2 '.
           05 B-0 PIC S9(4) VALUE 1000.
           05 C-0 PIC 9(3) VALUE 525.
       01 H-0 PIC X(16).
       01 G-1.
           05 A-1 PIC X(3) VALUE 'h&c'.
           05 B-1 PIC S9(4) COMP VALUE -1227.
           05 C-1 PIC 9(3) VALUE 740.
       01 H-1 PIC X(16).
       01 G-2.
           05 A-2 PIC X(4) VALUE 'Frr,'.
           05 B-2 PIC S9(4) VALUE 6296.
           05 C-2 PIC 9(3) VALUE 970.
       01 H-2 PIC X(16).
       01 G-3.
           05 A-3 PIC X(4) VALUE 'e(;/'.
           05 B-3 PIC S9(4) VALUE 3468.
           05 C-3 PIC 9(3) VALUE 640.
       01 H-3 PIC X(16).
       01 G-4.
           05 A-4 PIC X(4) VALUE '1exB'.
           05 B-4 PIC S9(4) COMP-3 VALUE 1762.
           05 C-4 PIC 9(3) VALUE 125.
       01 H-4 PIC X(16).
       01 G-5.
           05 A-5 PIC X(3) VALUE 'NPb'.
           05 B-5 PIC S9(4) VALUE -8165.
           05 C-5 PIC 9(3) VALUE 643.
       01 H-5 PIC X(16).
       01 G-6.
           05 A-6 PIC X(3) VALUE '-Q('.
           05 B-6 PIC S9(4) COMP VALUE 4.
           05 C-6 PIC 9(3) VALUE 973.
       01 H-6 PIC X(16).
       01 G-7.
           05 A-7 PIC X(4) VALUE 'k?-M'.
           05 B-7 PIC S9(4) COMP VALUE 63.
           05 C-7 PIC 9(3) VALUE 63.
       01 H-7 PIC X(16).
       01 G-8.
           05 A-8 PIC X(4) VALUE 'mK&V'.
           05 B-8 PIC S9(4) COMP VALUE 5968.
           05 C-8 PIC 9(3) VALUE 287.
       01 H-8 PIC X(16).
       01 G-9.
           05 A-9 PIC X(2) VALUE 'Q%'.
           05 B-9 PIC S9(4) COMP VALUE 1.
           05 C-9 PIC 9(3) VALUE 257.
       01 H-9 PIC X(16).
       01 G-10.
           05 A-10 PIC X(4) VALUE 'LU9_'.
           05 B-10 PIC S9(4) COMP-3 VALUE -1916.
           05 C-10 PIC 9(3) VALUE 458.
       01 H-10 PIC X(16).
       01 G-11.
           05 A-11 PIC X(2) VALUE 'OO'.
           05 B-11 PIC S9(4) COMP VALUE -6240.
           05 C-11 PIC 9(3) VALUE 776.
       01 H-11 PIC X(16).
       01 G-12.
           05 A-12 PIC X(3) VALUE 'Ewc'.
           05 B-12 PIC S9(4) VALUE 9999.
           05 C-12 PIC 9(3) VALUE 651.
       01 H-12 PIC X(16).
       01 G-13.
           05 A-13 PIC X(3) VALUE '76x'.
           05 B-13 PIC S9(4) COMP-3 VALUE -1447.
           05 C-13 PIC 9(3) VALUE 80.
       01 H-13 PIC X(16).
       01 G-14.
           05 A-14 PIC X(3) VALUE '(b1'.
           05 B-14 PIC S9(4) COMP VALUE -9998.
           05 C-14 PIC 9(3) VALUE 596.
       01 H-14 PIC X(16).
       01 G-15.
           05 A-15 PIC X(4) VALUE 'c8%3'.
           05 B-15 PIC S9(4) VALUE -5683.
           05 C-15 PIC 9(3) VALUE 342.
       01 H-15 PIC X(16).
       01 G-16.
           05 A-16 PIC X(2) VALUE '*t'.
           05 B-16 PIC S9(4) VALUE -747.
           05 C-16 PIC 9(3) VALUE 512.
       01 H-16 PIC X(16).
       01 G-17.
           05 A-17 PIC X(3) VALUE '3QP'.
           05 B-17 PIC S9(4) COMP VALUE 0.
           05 C-17 PIC 9(3) VALUE 952.
       01 H-17 PIC X(16).
       01 G-18.
           05 A-18 PIC X(1) VALUE '1'.
           05 B-18 PIC S9(4) COMP VALUE 3495.
           05 C-18 PIC 9(3) VALUE 825.
       01 H-18 PIC X(16).
       01 G-19.
           05 A-19 PIC X(1) VALUE 'S'.
           05 B-19 PIC S9(4) VALUE 9999.
           05 C-19 PIC 9(3) VALUE 765.
       01 H-19 PIC X(16).
       01 G-20.
           05 A-20 PIC X(4) VALUE 'zc.m'.
           05 B-20 PIC S9(4) VALUE -4237.
           05 C-20 PIC 9(3) VALUE 971.
       01 H-20 PIC X(16).
       01 G-21.
           05 A-21 PIC X(4) VALUE '_K B'.
           05 B-21 PIC S9(4) COMP-3 VALUE 6729.
           05 C-21 PIC 9(3) VALUE 232.
       01 H-21 PIC X(16).
       01 G-22.
           05 A-22 PIC X(3) VALUE '7/W'.
           05 B-22 PIC S9(4) COMP VALUE 9775.
           05 C-22 PIC 9(3) VALUE 637.
       01 H-22 PIC X(16).
       01 G-23.
           05 A-23 PIC X(1) VALUE 'p'.
           05 B-23 PIC S9(4) COMP-3 VALUE -1476.
           05 C-23 PIC 9(3) VALUE 225.
       01 H-23 PIC X(16).
       01 G-24.
           05 A-24 PIC X(1) VALUE 'm'.
           05 B-24 PIC S9(4) VALUE -9999.
           05 C-24 PIC 9(3) VALUE 981.
       01 H-24 PIC X(16).
       01 G-25.
           05 A-25 PIC X(1) VALUE 'o'.
           05 B-25 PIC S9(4) COMP VALUE 1000.
           05 C-25 PIC 9(3) VALUE 684.
       01 H-25 PIC X(16).
       01 G-26.
           05 A-26 PIC X(4) VALUE '7hhe'.
           05 B-26 PIC S9(4) VALUE 9999.
           05 C-26 PIC 9(3) VALUE 268.
       01 H-26 PIC X(16).
       01 G-27.
           05 A-27 PIC X(2) VALUE ')&'.
           05 B-27 PIC S9(4) COMP VALUE -7155.
           05 C-27 PIC 9(3) VALUE 899.
       01 H-27 PIC X(16).
       01 G-28.
           05 A-28 PIC X(1) VALUE ')'.
           05 B-28 PIC S9(4) VALUE 816.
           05 C-28 PIC 9(3) VALUE 102.
       01 H-28 PIC X(16).
       01 G-29.
           05 A-29 PIC X(1) VALUE 'e'.
           05 B-29 PIC S9(4) VALUE -5992.
           05 C-29 PIC 9(3) VALUE 304.
       01 H-29 PIC X(16).
       01 G-30.
           05 A-30 PIC X(4) VALUE '&g=3'.
           05 B-30 PIC S9(4) COMP-3 VALUE -5.
           05 C-30 PIC 9(3) VALUE 940.
       01 H-30 PIC X(16).
       01 G-31.
           05 A-31 PIC X(3) VALUE '%eQ'.
           05 B-31 PIC S9(4) COMP-3 VALUE 9124.
           05 C-31 PIC 9(3) VALUE 422.
       01 H-31 PIC X(16).
       01 G-32.
           05 A-32 PIC X(2) VALUE 'Dq'.
           05 B-32 PIC S9(4) COMP VALUE -6.
           05 C-32 PIC 9(3) VALUE 378.
       01 H-32 PIC X(16).
       01 G-33.
           05 A-33 PIC X(3) VALUE '4bp'.
           05 B-33 PIC S9(4) COMP-3 VALUE 6304.
           05 C-33 PIC 9(3) VALUE 73.
       01 H-33 PIC X(16).
       01 G-34.
           05 A-34 PIC X(3) VALUE 'MM>'.
           05 B-34 PIC S9(4) VALUE -2429.
           05 C-34 PIC 9(3) VALUE 648.
       01 H-34 PIC X(16).
       01 G-35.
           05 A-35 PIC X(4) VALUE 'g1m4'.
           05 B-35 PIC S9(4) COMP-3 VALUE 2.
           05 C-35 PIC 9(3) VALUE 278.
       01 H-35 PIC X(16).
       01 G-36.
           05 A-36 PIC X(1) VALUE ')'.
           05 B-36 PIC S9(4) COMP VALUE 2612.
           05 C-36 PIC 9(3) VALUE 789.
       01 H-36 PIC X(16).
       01 G-37.
           05 A-37 PIC X(3) VALUE 'ipU'.
           05 B-37 PIC S9(4) COMP VALUE 375.
           05 C-37 PIC 9(3) VALUE 87.
       01 H-37 PIC X(16).
       01 G-38.
           05 A-38 PIC X(1) VALUE 'h'.
           05 B-38 PIC S9(4) COMP-3 VALUE 1325.
           05 C-38 PIC 9(3) VALUE 527.
       01 H-38 PIC X(16).
       01 G-39.
           05 A-39 PIC X(3) VALUE 'h(='.
           05 B-39 PIC S9(4) COMP VALUE 2.
           05 C-39 PIC 9(3) VALUE 269.
       01 H-39 PIC X(16).
       01 G-40.
           05 A-40 PIC X(1) VALUE 'x'.
           05 B-40 PIC S9(4) COMP-3 VALUE 6246.
           05 C-40 PIC 9(3) VALUE 51.
       01 H-40 PIC X(16).
       01 G-41.
           05 A-41 PIC X(4) VALUE 'X/kA'.
           05 B-41 PIC S9(4) COMP-3 VALUE 222.
           05 C-41 PIC 9(3) VALUE 797.
       01 H-41 PIC X(16).
       01 G-42.
           05 A-42 PIC X(2) VALUE 'p*'.
           05 B-42 PIC S9(4) COMP VALUE -4.
           05 C-42 PIC 9(3) VALUE 136.
       01 H-42 PIC X(16).
       01 G-43.
           05 A-43 PIC X(1) VALUE '6'.
           05 B-43 PIC S9(4) COMP VALUE 945.
           05 C-43 PIC 9(3) VALUE 406.
       01 H-43 PIC X(16).
       01 G-44.
           05 A-44 PIC X(2) VALUE 'YW'.
           05 B-44 PIC S9(4) COMP-3 VALUE -3510.
           05 C-44 PIC 9(3) VALUE 300.
       01 H-44 PIC X(16).
       01 G-45.
           05 A-45 PIC X(3) VALUE '_Lg'.
           05 B-45 PIC S9(4) VALUE 500.
           05 C-45 PIC 9(3) VALUE 562.
       01 H-45 PIC X(16).
       01 G-46.
           05 A-46 PIC X(1) VALUE 'D'.
           05 B-46 PIC S9(4) COMP VALUE 6731.
           05 C-46 PIC 9(3) VALUE 898.
       01 H-46 PIC X(16).
       01 G-47.
           05 A-47 PIC X(4) VALUE 'q7:2'.
           05 B-47 PIC S9(4) COMP-3 VALUE 2890.
           05 C-47 PIC 9(3) VALUE 69.
       01 H-47 PIC X(16).
       01 G-48.
           05 A-48 PIC X(1) VALUE '6'.
           05 B-48 PIC S9(4) VALUE -2762.
           05 C-48 PIC 9(3) VALUE 309.
       01 H-48 PIC X(16).
       01 G-49.
           05 A-49 PIC X(1) VALUE 'F'.
           05 B-49 PIC S9(4) COMP VALUE 3.
           05 C-49 PIC 9(3) VALUE 903.
       01 H-49 PIC X(16).
       01 G-50.
           05 A-50 PIC X(3) VALUE 'ebm'.
           05 B-50 PIC S9(4) COMP VALUE 2578.
           05 C-50 PIC 9(3) VALUE 457.
       01 H-50 PIC X(16).
       01 G-51.
           05 A-51 PIC X(4) VALUE 'XF=='.
           05 B-51 PIC S9(4) VALUE 9051.
           05 C-51 PIC 9(3) VALUE 56.
       01 H-51 PIC X(16).
       01 G-52.
           05 A-52 PIC X(1) VALUE 'w'.
           05 B-52 PIC S9(4) VALUE -295.
           05 C-52 PIC 9(3) VALUE 806.
       01 H-52 PIC X(16).
       01 G-53.
           05 A-53 PIC X(3) VALUE '_lo'.
           05 B-53 PIC S9(4) VALUE -6.
           05 C-53 PIC 9(3) VALUE 659.
       01 H-53 PIC X(16).
       01 G-54.
           05 A-54 PIC X(2) VALUE 'pD'.
           05 B-54 PIC S9(4) COMP VALUE 2469.
           05 C-54 PIC 9(3) VALUE 556.
       01 H-54 PIC X(16).
       01 G-55.
           05 A-55 PIC X(2) VALUE 'bF'.
           05 B-55 PIC S9(4) COMP VALUE 8104.
           05 C-55 PIC 9(3) VALUE 148.
       01 H-55 PIC X(16).
       01 G-56.
           05 A-56 PIC X(2) VALUE 'o3'.
           05 B-56 PIC S9(4) COMP-3 VALUE -206.
           05 C-56 PIC 9(3) VALUE 220.
       01 H-56 PIC X(16).
       01 G-57.
           05 A-57 PIC X(1) VALUE 't'.
           05 B-57 PIC S9(4) COMP VALUE 6234.
           05 C-57 PIC 9(3) VALUE 67.
       01 H-57 PIC X(16).
       01 G-58.
           05 A-58 PIC X(4) VALUE '3;.n'.
           05 B-58 PIC S9(4) COMP VALUE 355.
           05 C-58 PIC 9(3) VALUE 282.
       01 H-58 PIC X(16).
       01 G-59.
           05 A-59 PIC X(4) VALUE '&U;u'.
           05 B-59 PIC S9(4) COMP VALUE 59.
           05 C-59 PIC 9(3) VALUE 91.
       01 H-59 PIC X(16).
       01 G-60.
           05 A-60 PIC X(4) VALUE '&Yik'.
           05 B-60 PIC S9(4) VALUE -3508.
           05 C-60 PIC 9(3) VALUE 632.
       01 H-60 PIC X(16).
       01 G-61.
           05 A-61 PIC X(2) VALUE 'oH'.
           05 B-61 PIC S9(4) COMP VALUE -1509.
           05 C-61 PIC 9(3) VALUE 657.
       01 H-61 PIC X(16).
       01 G-62.
           05 A-62 PIC X(1) VALUE '3'.
           05 B-62 PIC S9(4) VALUE 753.
           05 C-62 PIC 9(3) VALUE 71.
       01 H-62 PIC X(16).
       01 G-63.
           05 A-63 PIC X(2) VALUE '6Z'.
           05 B-63 PIC S9(4) COMP VALUE 2634.
           05 C-63 PIC 9(3) VALUE 37.
       01 H-63 PIC X(16).
       01 G-64.
           05 A-64 PIC X(4) VALUE 'NhND'.
           05 B-64 PIC S9(4) COMP-3 VALUE -6102.
           05 C-64 PIC 9(3) VALUE 306.
       01 H-64 PIC X(16).
       01 G-65.
           05 A-65 PIC X(4) VALUE '5wV '.
           05 B-65 PIC S9(4) COMP VALUE -1901.
           05 C-65 PIC 9(3) VALUE 130.
       01 H-65 PIC X(16).
       01 G-66.
           05 A-66 PIC X(2) VALUE 'Sj'.
           05 B-66 PIC S9(4) COMP VALUE 5080.
           05 C-66 PIC 9(3) VALUE 900.
       01 H-66 PIC X(16).
       01 G-67.
           05 A-67 PIC X(2) VALUE '.9'.
           05 B-67 PIC S9(4) VALUE 5998.
           05 C-67 PIC 9(3) VALUE 391.
       01 H-67 PIC X(16).
       01 G-68.
           05 A-68 PIC X(3) VALUE '2bq'.
           05 B-68 PIC S9(4) COMP-3 VALUE -6066.
           05 C-68 PIC 9(3) VALUE 264.
       01 H-68 PIC X(16).
       01 G-69.
           05 A-69 PIC X(1) VALUE 'd'.
           05 B-69 PIC S9(4) VALUE 4.
           05 C-69 PIC 9(3) VALUE 70.
       01 H-69 PIC X(16).
       01 G-70.
           05 A-70 PIC X(4) VALUE ')/WD'.
           05 B-70 PIC S9(4) VALUE 4810.
           05 C-70 PIC 9(3) VALUE 678.
       01 H-70 PIC X(16).
       01 G-71.
           05 A-71 PIC X(4) VALUE 'u*Av'.
           05 B-71 PIC S9(4) COMP VALUE 7450.
           05 C-71 PIC 9(3) VALUE 125.
       01 H-71 PIC X(16).
       01 G-72.
           05 A-72 PIC X(1) VALUE 'u'.
           05 B-72 PIC S9(4) COMP VALUE -2786.
           05 C-72 PIC 9(3) VALUE 252.
       01 H-72 PIC X(16).
       01 G-73.
           05 A-73 PIC X(4) VALUE 'I&YR'.
           05 B-73 PIC S9(4) COMP VALUE -1000.
           05 C-73 PIC 9(3) VALUE 412.
       01 H-73 PIC X(16).
       01 G-74.
           05 A-74 PIC X(3) VALUE 'e:8'.
           05 B-74 PIC S9(4) COMP-3 VALUE -8905.
           05 C-74 PIC 9(3) VALUE 254.
       01 H-74 PIC X(16).
       01 G-75.
           05 A-75 PIC X(3) VALUE 'DMB'.
           05 B-75 PIC S9(4) VALUE -21.
           05 C-75 PIC 9(3) VALUE 955.
       01 H-75 PIC X(16).
       01 G-76.
           05 A-76 PIC X(4) VALUE 'IG>S'.
           05 B-76 PIC S9(4) VALUE 7601.
           05 C-76 PIC 9(3) VALUE 146.
       01 H-76 PIC X(16).
       01 G-77.
           05 A-77 PIC X(4) VALUE 'Wm2e'.
           05 B-77 PIC S9(4) VALUE 6891.
           05 C-77 PIC 9(3) VALUE 734.
       01 H-77 PIC X(16).
       01 G-78.
           05 A-78 PIC X(1) VALUE 'e'.
           05 B-78 PIC S9(4) VALUE 1000.
           05 C-78 PIC 9(3) VALUE 805.
       01 H-78 PIC X(16).
       01 G-79.
           05 A-79 PIC X(2) VALUE 'V('.
           05 B-79 PIC S9(4) VALUE 14.
           05 C-79 PIC 9(3) VALUE 882.
       01 H-79 PIC X(16).
       01 G-80.
           05 A-80 PIC X(2) VALUE 'S-'.
           05 B-80 PIC S9(4) COMP VALUE 9189.
           05 C-80 PIC 9(3) VALUE 661.
       01 H-80 PIC X(16).
       01 G-81.
           05 A-81 PIC X(4) VALUE 'LKVW'.
           05 B-81 PIC S9(4) COMP-3 VALUE -9999.
           05 C-81 PIC 9(3) VALUE 96.
       01 H-81 PIC X(16).
       01 G-82.
           05 A-82 PIC X(4) VALUE 'b,=b'.
           05 B-82 PIC S9(4) VALUE 200.
           05 C-82 PIC 9(3) VALUE 61.
       01 H-82 PIC X(16).
       01 G-83.
           05 A-83 PIC X(3) VALUE '4=L'.
           05 B-83 PIC S9(4) COMP VALUE -67.
           05 C-83 PIC 9(3) VALUE 127.
       01 H-83 PIC X(16).
       01 G-84.
           05 A-84 PIC X(3) VALUE '*A5'.
           05 B-84 PIC S9(4) COMP-3 VALUE -2774.
           05 C-84 PIC 9(3) VALUE 915.
       01 H-84 PIC X(16).
       01 G-85.
           05 A-85 PIC X(4) VALUE 'kec_'.
           05 B-85 PIC S9(4) VALUE 9306.
           05 C-85 PIC 9(3) VALUE 127.
       01 H-85 PIC X(16).
       01 G-86.
           05 A-86 PIC X(3) VALUE 'x.g'.
           05 B-86 PIC S9(4) COMP VALUE 1923.
           05 C-86 PIC 9(3) VALUE 571.
       01 H-86 PIC X(16).
       01 G-87.
           05 A-87 PIC X(2) VALUE '2p'.
           05 B-87 PIC S9(4) COMP VALUE -2192.
           05 C-87 PIC 9(3) VALUE 580.
       01 H-87 PIC X(16).
       01 G-88.
           05 A-88 PIC X(4) VALUE 'fr_O'.
           05 B-88 PIC S9(4) COMP-3 VALUE 9999.
           05 C-88 PIC 9(3) VALUE 574.
       01 H-88 PIC X(16).
       01 G-89.
           05 A-89 PIC X(2) VALUE 'gX'.
           05 B-89 PIC S9(4) COMP-3 VALUE 1000.
           05 C-89 PIC 9(3) VALUE 682.
       01 H-89 PIC X(16).
       01 G-90.
           05 A-90 PIC X(2) VALUE '7D'.
           05 B-90 PIC S9(4) COMP VALUE 2981.
           05 C-90 PIC 9(3) VALUE 947.
       01 H-90 PIC X(16).
       01 G-91.
           05 A-91 PIC X(4) VALUE 'FO*/'.
           05 B-91 PIC S9(4) COMP VALUE -3672.
           05 C-91 PIC 9(3) VALUE 441.
       01 H-91 PIC X(16).
       01 G-92.
           05 A-92 PIC X(2) VALUE 'cg'.
           05 B-92 PIC S9(4) VALUE -3789.
           05 C-92 PIC 9(3) VALUE 35.
       01 H-92 PIC X(16).
       01 G-93.
           05 A-93 PIC X(4) VALUE 'Acg)'.
           05 B-93 PIC S9(4) COMP-3 VALUE 7339.
           05 C-93 PIC 9(3) VALUE 976.
       01 H-93 PIC X(16).
       01 G-94.
           05 A-94 PIC X(4) VALUE 'JH:H'.
           05 B-94 PIC S9(4) COMP VALUE -21.
           05 C-94 PIC 9(3) VALUE 523.
       01 H-94 PIC X(16).
       01 G-95.
           05 A-95 PIC X(1) VALUE '*'.
           05 B-95 PIC S9(4) COMP VALUE -3837.
           05 C-95 PIC 9(3) VALUE 164.
       01 H-95 PIC X(16).
       01 G-96.
           05 A-96 PIC X(1) VALUE '4'.
           05 B-96 PIC S9(4) COMP VALUE 0.
           05 C-96 PIC 9(3) VALUE 401.
       01 H-96 PIC X(16).
       01 G-97.
           05 A-97 PIC X(3) VALUE 'A7g'.
           05 B-97 PIC S9(4) VALUE -9568.
           05 C-97 PIC 9(3) VALUE 894.
       01 H-97 PIC X(16).
       01 G-98.
           05 A-98 PIC X(1) VALUE 'p'.
           05 B-98 PIC S9(4) VALUE -8903.
           05 C-98 PIC 9(3) VALUE 803.
       01 H-98 PIC X(16).
       01 G-99.
           05 A-99 PIC X(1) VALUE 'a'.
           05 B-99 PIC S9(4) VALUE -3981.
           05 C-99 PIC 9(3) VALUE 973.
       01 H-99 PIC X(16).
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KGRP01'.
      *TEST GRP0001
           INITIALIZE G-0 REPLACING NUMERIC DATA BY 7
           MOVE G-0 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0001' TO HXT
           PERFORM HEXA.
      *TEST GRP0002
           INITIALIZE G-1
           MOVE G-1 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0002' TO HXT
           PERFORM HEXA.
      *TEST GRP0003
           INITIALIZE G-2
           MOVE G-2 TO HXI
           MOVE 11 TO HXN
           MOVE 'GRP0003' TO HXT
           PERFORM HEXA.
      *TEST GRP0004
           MOVE SPACES TO A-3
           MOVE G-3 TO HXI
           MOVE 11 TO HXN
           MOVE 'GRP0004' TO HXT
           PERFORM HEXA.
      *TEST GRP0005
           MOVE G-4 TO H-4
           MOVE G-4 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0005' TO HXT
           PERFORM HEXA.
      *TEST GRP0006
           MOVE G-5 TO H-5
           MOVE G-5 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0006' TO HXT
           PERFORM HEXA.
      *TEST GRP0007
           INITIALIZE G-6
           MOVE G-6 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0007' TO HXT
           PERFORM HEXA.
      *TEST GRP0008
           MOVE SPACES TO A-7
           MOVE G-7 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0008' TO HXT
           PERFORM HEXA.
      *TEST GRP0009
           INITIALIZE G-8 REPLACING NUMERIC DATA BY 7
           MOVE G-8 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0009' TO HXT
           PERFORM HEXA.
      *TEST GRP0010
           MOVE SPACES TO A-9
           MOVE G-9 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0010' TO HXT
           PERFORM HEXA.
      *TEST GRP0011
           INITIALIZE G-10
           MOVE G-10 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0011' TO HXT
           PERFORM HEXA.
      *TEST GRP0012
           INITIALIZE G-11
           MOVE G-11 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0012' TO HXT
           PERFORM HEXA.
      *TEST GRP0013
           MOVE G-12 TO H-12
           MOVE G-12 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0013' TO HXT
           PERFORM HEXA.
      *TEST GRP0014
           MOVE SPACES TO A-13
           MOVE G-13 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0014' TO HXT
           PERFORM HEXA.
      *TEST GRP0015
           INITIALIZE G-14
           MOVE G-14 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0015' TO HXT
           PERFORM HEXA.
      *TEST GRP0016
           MOVE SPACES TO A-15
           MOVE G-15 TO HXI
           MOVE 11 TO HXN
           MOVE 'GRP0016' TO HXT
           PERFORM HEXA.
      *TEST GRP0017
           MOVE SPACES TO A-16
           MOVE G-16 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0017' TO HXT
           PERFORM HEXA.
      *TEST GRP0018
           MOVE SPACES TO A-17
           MOVE G-17 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0018' TO HXT
           PERFORM HEXA.
      *TEST GRP0019
           MOVE G-18 TO H-18
           MOVE G-18 TO HXI
           MOVE 6 TO HXN
           MOVE 'GRP0019' TO HXT
           PERFORM HEXA.
      *TEST GRP0020
           INITIALIZE G-19
           MOVE G-19 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0020' TO HXT
           PERFORM HEXA.
      *TEST GRP0021
           INITIALIZE G-20 REPLACING NUMERIC DATA BY 7
           MOVE G-20 TO HXI
           MOVE 11 TO HXN
           MOVE 'GRP0021' TO HXT
           PERFORM HEXA.
      *TEST GRP0022
           MOVE G-21 TO H-21
           MOVE G-21 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0022' TO HXT
           PERFORM HEXA.
      *TEST GRP0023
           MOVE G-22 TO H-22
           MOVE G-22 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0023' TO HXT
           PERFORM HEXA.
      *TEST GRP0024
           INITIALIZE G-23 REPLACING NUMERIC DATA BY 7
           MOVE G-23 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0024' TO HXT
           PERFORM HEXA.
      *TEST GRP0025
           MOVE SPACES TO A-24
           MOVE G-24 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0025' TO HXT
           PERFORM HEXA.
      *TEST GRP0026
           MOVE SPACES TO A-25
           MOVE G-25 TO HXI
           MOVE 6 TO HXN
           MOVE 'GRP0026' TO HXT
           PERFORM HEXA.
      *TEST GRP0027
           MOVE G-26 TO H-26
           MOVE G-26 TO HXI
           MOVE 11 TO HXN
           MOVE 'GRP0027' TO HXT
           PERFORM HEXA.
      *TEST GRP0028
           INITIALIZE G-27 REPLACING NUMERIC DATA BY 7
           MOVE G-27 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0028' TO HXT
           PERFORM HEXA.
      *TEST GRP0029
           MOVE SPACES TO A-28
           MOVE G-28 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0029' TO HXT
           PERFORM HEXA.
      *TEST GRP0030
           INITIALIZE G-29 REPLACING NUMERIC DATA BY 7
           MOVE G-29 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0030' TO HXT
           PERFORM HEXA.
      *TEST GRP0031
           MOVE SPACES TO A-30
           MOVE G-30 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0031' TO HXT
           PERFORM HEXA.
      *TEST GRP0032
           MOVE SPACES TO A-31
           MOVE G-31 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0032' TO HXT
           PERFORM HEXA.
      *TEST GRP0033
           MOVE SPACES TO A-32
           MOVE G-32 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0033' TO HXT
           PERFORM HEXA.
      *TEST GRP0034
           MOVE SPACES TO A-33
           MOVE G-33 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0034' TO HXT
           PERFORM HEXA.
      *TEST GRP0035
           MOVE G-34 TO H-34
           MOVE G-34 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0035' TO HXT
           PERFORM HEXA.
      *TEST GRP0036
           MOVE SPACES TO A-35
           MOVE G-35 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0036' TO HXT
           PERFORM HEXA.
      *TEST GRP0037
           INITIALIZE G-36 REPLACING NUMERIC DATA BY 7
           MOVE G-36 TO HXI
           MOVE 6 TO HXN
           MOVE 'GRP0037' TO HXT
           PERFORM HEXA.
      *TEST GRP0038
           INITIALIZE G-37
           MOVE G-37 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0038' TO HXT
           PERFORM HEXA.
      *TEST GRP0039
           INITIALIZE G-38
           MOVE G-38 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0039' TO HXT
           PERFORM HEXA.
      *TEST GRP0040
           MOVE G-39 TO H-39
           MOVE G-39 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0040' TO HXT
           PERFORM HEXA.
      *TEST GRP0041
           MOVE SPACES TO A-40
           MOVE G-40 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0041' TO HXT
           PERFORM HEXA.
      *TEST GRP0042
           MOVE SPACES TO A-41
           MOVE G-41 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0042' TO HXT
           PERFORM HEXA.
      *TEST GRP0043
           INITIALIZE G-42 REPLACING NUMERIC DATA BY 7
           MOVE G-42 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0043' TO HXT
           PERFORM HEXA.
      *TEST GRP0044
           MOVE SPACES TO A-43
           MOVE G-43 TO HXI
           MOVE 6 TO HXN
           MOVE 'GRP0044' TO HXT
           PERFORM HEXA.
      *TEST GRP0045
           MOVE G-44 TO H-44
           MOVE G-44 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0045' TO HXT
           PERFORM HEXA.
      *TEST GRP0046
           INITIALIZE G-45 REPLACING NUMERIC DATA BY 7
           MOVE G-45 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0046' TO HXT
           PERFORM HEXA.
      *TEST GRP0047
           MOVE SPACES TO A-46
           MOVE G-46 TO HXI
           MOVE 6 TO HXN
           MOVE 'GRP0047' TO HXT
           PERFORM HEXA.
      *TEST GRP0048
           INITIALIZE G-47 REPLACING NUMERIC DATA BY 7
           MOVE G-47 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0048' TO HXT
           PERFORM HEXA.
      *TEST GRP0049
           INITIALIZE G-48 REPLACING NUMERIC DATA BY 7
           MOVE G-48 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0049' TO HXT
           PERFORM HEXA.
      *TEST GRP0050
           INITIALIZE G-49 REPLACING NUMERIC DATA BY 7
           MOVE G-49 TO HXI
           MOVE 6 TO HXN
           MOVE 'GRP0050' TO HXT
           PERFORM HEXA.
      *TEST GRP0051
           MOVE SPACES TO A-50
           MOVE G-50 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0051' TO HXT
           PERFORM HEXA.
      *TEST GRP0052
           MOVE SPACES TO A-51
           MOVE G-51 TO HXI
           MOVE 11 TO HXN
           MOVE 'GRP0052' TO HXT
           PERFORM HEXA.
      *TEST GRP0053
           MOVE SPACES TO A-52
           MOVE G-52 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0053' TO HXT
           PERFORM HEXA.
      *TEST GRP0054
           MOVE SPACES TO A-53
           MOVE G-53 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0054' TO HXT
           PERFORM HEXA.
      *TEST GRP0055
           MOVE SPACES TO A-54
           MOVE G-54 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0055' TO HXT
           PERFORM HEXA.
      *TEST GRP0056
           MOVE SPACES TO A-55
           MOVE G-55 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0056' TO HXT
           PERFORM HEXA.
      *TEST GRP0057
           MOVE SPACES TO A-56
           MOVE G-56 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0057' TO HXT
           PERFORM HEXA.
      *TEST GRP0058
           MOVE SPACES TO A-57
           MOVE G-57 TO HXI
           MOVE 6 TO HXN
           MOVE 'GRP0058' TO HXT
           PERFORM HEXA.
      *TEST GRP0059
           INITIALIZE G-58
           MOVE G-58 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0059' TO HXT
           PERFORM HEXA.
      *TEST GRP0060
           INITIALIZE G-59
           MOVE G-59 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0060' TO HXT
           PERFORM HEXA.
      *TEST GRP0061
           MOVE SPACES TO A-60
           MOVE G-60 TO HXI
           MOVE 11 TO HXN
           MOVE 'GRP0061' TO HXT
           PERFORM HEXA.
      *TEST GRP0062
           INITIALIZE G-61 REPLACING NUMERIC DATA BY 7
           MOVE G-61 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0062' TO HXT
           PERFORM HEXA.
      *TEST GRP0063
           MOVE SPACES TO A-62
           MOVE G-62 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0063' TO HXT
           PERFORM HEXA.
      *TEST GRP0064
           INITIALIZE G-63 REPLACING NUMERIC DATA BY 7
           MOVE G-63 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0064' TO HXT
           PERFORM HEXA.
      *TEST GRP0065
           INITIALIZE G-64
           MOVE G-64 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0065' TO HXT
           PERFORM HEXA.
      *TEST GRP0066
           MOVE SPACES TO A-65
           MOVE G-65 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0066' TO HXT
           PERFORM HEXA.
      *TEST GRP0067
           MOVE G-66 TO H-66
           MOVE G-66 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0067' TO HXT
           PERFORM HEXA.
      *TEST GRP0068
           INITIALIZE G-67 REPLACING NUMERIC DATA BY 7
           MOVE G-67 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0068' TO HXT
           PERFORM HEXA.
      *TEST GRP0069
           MOVE SPACES TO A-68
           MOVE G-68 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0069' TO HXT
           PERFORM HEXA.
      *TEST GRP0070
           INITIALIZE G-69 REPLACING NUMERIC DATA BY 7
           MOVE G-69 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0070' TO HXT
           PERFORM HEXA.
      *TEST GRP0071
           INITIALIZE G-70 REPLACING NUMERIC DATA BY 7
           MOVE G-70 TO HXI
           MOVE 11 TO HXN
           MOVE 'GRP0071' TO HXT
           PERFORM HEXA.
      *TEST GRP0072
           MOVE SPACES TO A-71
           MOVE G-71 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0072' TO HXT
           PERFORM HEXA.
      *TEST GRP0073
           INITIALIZE G-72
           MOVE G-72 TO HXI
           MOVE 6 TO HXN
           MOVE 'GRP0073' TO HXT
           PERFORM HEXA.
      *TEST GRP0074
           INITIALIZE G-73
           MOVE G-73 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0074' TO HXT
           PERFORM HEXA.
      *TEST GRP0075
           INITIALIZE G-74
           MOVE G-74 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0075' TO HXT
           PERFORM HEXA.
      *TEST GRP0076
           MOVE SPACES TO A-75
           MOVE G-75 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0076' TO HXT
           PERFORM HEXA.
      *TEST GRP0077
           INITIALIZE G-76
           MOVE G-76 TO HXI
           MOVE 11 TO HXN
           MOVE 'GRP0077' TO HXT
           PERFORM HEXA.
      *TEST GRP0078
           INITIALIZE G-77 REPLACING NUMERIC DATA BY 7
           MOVE G-77 TO HXI
           MOVE 11 TO HXN
           MOVE 'GRP0078' TO HXT
           PERFORM HEXA.
      *TEST GRP0079
           INITIALIZE G-78 REPLACING NUMERIC DATA BY 7
           MOVE G-78 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0079' TO HXT
           PERFORM HEXA.
      *TEST GRP0080
           INITIALIZE G-79 REPLACING NUMERIC DATA BY 7
           MOVE G-79 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0080' TO HXT
           PERFORM HEXA.
      *TEST GRP0081
           INITIALIZE G-80
           MOVE G-80 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0081' TO HXT
           PERFORM HEXA.
      *TEST GRP0082
           MOVE G-81 TO H-81
           MOVE G-81 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0082' TO HXT
           PERFORM HEXA.
      *TEST GRP0083
           MOVE G-82 TO H-82
           MOVE G-82 TO HXI
           MOVE 11 TO HXN
           MOVE 'GRP0083' TO HXT
           PERFORM HEXA.
      *TEST GRP0084
           MOVE SPACES TO A-83
           MOVE G-83 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0084' TO HXT
           PERFORM HEXA.
      *TEST GRP0085
           MOVE G-84 TO H-84
           MOVE G-84 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0085' TO HXT
           PERFORM HEXA.
      *TEST GRP0086
           INITIALIZE G-85
           MOVE G-85 TO HXI
           MOVE 11 TO HXN
           MOVE 'GRP0086' TO HXT
           PERFORM HEXA.
      *TEST GRP0087
           MOVE SPACES TO A-86
           MOVE G-86 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0087' TO HXT
           PERFORM HEXA.
      *TEST GRP0088
           MOVE SPACES TO A-87
           MOVE G-87 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0088' TO HXT
           PERFORM HEXA.
      *TEST GRP0089
           MOVE SPACES TO A-88
           MOVE G-88 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0089' TO HXT
           PERFORM HEXA.
      *TEST GRP0090
           MOVE G-89 TO H-89
           MOVE G-89 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0090' TO HXT
           PERFORM HEXA.
      *TEST GRP0091
           INITIALIZE G-90
           MOVE G-90 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0091' TO HXT
           PERFORM HEXA.
      *TEST GRP0092
           INITIALIZE G-91
           MOVE G-91 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0092' TO HXT
           PERFORM HEXA.
      *TEST GRP0093
           MOVE SPACES TO A-92
           MOVE G-92 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0093' TO HXT
           PERFORM HEXA.
      *TEST GRP0094
           INITIALIZE G-93 REPLACING NUMERIC DATA BY 7
           MOVE G-93 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0094' TO HXT
           PERFORM HEXA.
      *TEST GRP0095
           INITIALIZE G-94 REPLACING NUMERIC DATA BY 7
           MOVE G-94 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0095' TO HXT
           PERFORM HEXA.
      *TEST GRP0096
           INITIALIZE G-95 REPLACING NUMERIC DATA BY 7
           MOVE G-95 TO HXI
           MOVE 6 TO HXN
           MOVE 'GRP0096' TO HXT
           PERFORM HEXA.
      *TEST GRP0097
           INITIALIZE G-96 REPLACING NUMERIC DATA BY 7
           MOVE G-96 TO HXI
           MOVE 6 TO HXN
           MOVE 'GRP0097' TO HXT
           PERFORM HEXA.
      *TEST GRP0098
           MOVE SPACES TO A-97
           MOVE G-97 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0098' TO HXT
           PERFORM HEXA.
      *TEST GRP0099
           INITIALIZE G-98 REPLACING NUMERIC DATA BY 7
           MOVE G-98 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0099' TO HXT
           PERFORM HEXA.
      *TEST GRP0100
           INITIALIZE G-99 REPLACING NUMERIC DATA BY 7
           MOVE G-99 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0100' TO HXT
           PERFORM HEXA.
      *ENDTESTS
           DISPLAY '*END KGRP01'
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
