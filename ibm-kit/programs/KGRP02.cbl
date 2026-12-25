       IDENTIFICATION DIVISION.
       PROGRAM-ID. KGRP02.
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
           05 A-0 PIC X(2) VALUE 'xy'.
           05 B-0 PIC S9(4) COMP VALUE -9999.
           05 C-0 PIC 9(3) VALUE 778.
       01 H-0 PIC X(16).
       01 G-1.
           05 A-1 PIC X(4) VALUE 'Kn,x'.
           05 B-1 PIC S9(4) COMP VALUE -9148.
           05 C-1 PIC 9(3) VALUE 718.
       01 H-1 PIC X(16).
       01 G-2.
           05 A-2 PIC X(1) VALUE ';'.
           05 B-2 PIC S9(4) VALUE -107.
           05 C-2 PIC 9(3) VALUE 724.
       01 H-2 PIC X(16).
       01 G-3.
           05 A-3 PIC X(3) VALUE '6AV'.
           05 B-3 PIC S9(4) VALUE 1788.
           05 C-3 PIC 9(3) VALUE 843.
       01 H-3 PIC X(16).
       01 G-4.
           05 A-4 PIC X(1) VALUE 'R'.
           05 B-4 PIC S9(4) VALUE 2778.
           05 C-4 PIC 9(3) VALUE 499.
       01 H-4 PIC X(16).
       01 G-5.
           05 A-5 PIC X(3) VALUE '9PC'.
           05 B-5 PIC S9(4) COMP VALUE 8067.
           05 C-5 PIC 9(3) VALUE 222.
       01 H-5 PIC X(16).
       01 G-6.
           05 A-6 PIC X(3) VALUE 'wTq'.
           05 B-6 PIC S9(4) COMP VALUE -2697.
           05 C-6 PIC 9(3) VALUE 547.
       01 H-6 PIC X(16).
       01 G-7.
           05 A-7 PIC X(3) VALUE 'w_;'.
           05 B-7 PIC S9(4) COMP-3 VALUE 4.
           05 C-7 PIC 9(3) VALUE 988.
       01 H-7 PIC X(16).
       01 G-8.
           05 A-8 PIC X(1) VALUE '.'.
           05 B-8 PIC S9(4) COMP VALUE -2034.
           05 C-8 PIC 9(3) VALUE 792.
       01 H-8 PIC X(16).
       01 G-9.
           05 A-9 PIC X(4) VALUE '/%ZG'.
           05 B-9 PIC S9(4) COMP VALUE -3644.
           05 C-9 PIC 9(3) VALUE 523.
       01 H-9 PIC X(16).
       01 G-10.
           05 A-10 PIC X(1) VALUE ')'.
           05 B-10 PIC S9(4) COMP-3 VALUE 9015.
           05 C-10 PIC 9(3) VALUE 83.
       01 H-10 PIC X(16).
       01 G-11.
           05 A-11 PIC X(1) VALUE '0'.
           05 B-11 PIC S9(4) COMP-3 VALUE 863.
           05 C-11 PIC 9(3) VALUE 938.
       01 H-11 PIC X(16).
       01 G-12.
           05 A-12 PIC X(1) VALUE 'a'.
           05 B-12 PIC S9(4) VALUE -2.
           05 C-12 PIC 9(3) VALUE 907.
       01 H-12 PIC X(16).
       01 G-13.
           05 A-13 PIC X(4) VALUE 'Fl*r'.
           05 B-13 PIC S9(4) COMP-3 VALUE -3.
           05 C-13 PIC 9(3) VALUE 52.
       01 H-13 PIC X(16).
       01 G-14.
           05 A-14 PIC X(2) VALUE 'Z/'.
           05 B-14 PIC S9(4) COMP-3 VALUE 8558.
           05 C-14 PIC 9(3) VALUE 268.
       01 H-14 PIC X(16).
       01 G-15.
           05 A-15 PIC X(2) VALUE 'xa'.
           05 B-15 PIC S9(4) VALUE -9999.
           05 C-15 PIC 9(3) VALUE 190.
       01 H-15 PIC X(16).
       01 G-16.
           05 A-16 PIC X(3) VALUE 'nNT'.
           05 B-16 PIC S9(4) COMP VALUE -9631.
           05 C-16 PIC 9(3) VALUE 134.
       01 H-16 PIC X(16).
       01 G-17.
           05 A-17 PIC X(4) VALUE 'm<xl'.
           05 B-17 PIC S9(4) VALUE -2304.
           05 C-17 PIC 9(3) VALUE 744.
       01 H-17 PIC X(16).
       01 G-18.
           05 A-18 PIC X(1) VALUE ','.
           05 B-18 PIC S9(4) VALUE 5276.
           05 C-18 PIC 9(3) VALUE 921.
       01 H-18 PIC X(16).
       01 G-19.
           05 A-19 PIC X(3) VALUE 'jNz'.
           05 B-19 PIC S9(4) COMP VALUE -5196.
           05 C-19 PIC 9(3) VALUE 893.
       01 H-19 PIC X(16).
       01 G-20.
           05 A-20 PIC X(4) VALUE 'Y-b;'.
           05 B-20 PIC S9(4) VALUE -5999.
           05 C-20 PIC 9(3) VALUE 670.
       01 H-20 PIC X(16).
       01 G-21.
           05 A-21 PIC X(3) VALUE '&y6'.
           05 B-21 PIC S9(4) COMP VALUE 68.
           05 C-21 PIC 9(3) VALUE 532.
       01 H-21 PIC X(16).
       01 G-22.
           05 A-22 PIC X(3) VALUE '0OA'.
           05 B-22 PIC S9(4) COMP VALUE 2.
           05 C-22 PIC 9(3) VALUE 562.
       01 H-22 PIC X(16).
       01 G-23.
           05 A-23 PIC X(1) VALUE '2'.
           05 B-23 PIC S9(4) COMP-3 VALUE 3.
           05 C-23 PIC 9(3) VALUE 637.
       01 H-23 PIC X(16).
       01 G-24.
           05 A-24 PIC X(4) VALUE 'gc(j'.
           05 B-24 PIC S9(4) COMP VALUE -1380.
           05 C-24 PIC 9(3) VALUE 581.
       01 H-24 PIC X(16).
       01 G-25.
           05 A-25 PIC X(1) VALUE '<'.
           05 B-25 PIC S9(4) COMP VALUE 3730.
           05 C-25 PIC 9(3) VALUE 47.
       01 H-25 PIC X(16).
       01 G-26.
           05 A-26 PIC X(1) VALUE 'a'.
           05 B-26 PIC S9(4) COMP-3 VALUE -4871.
           05 C-26 PIC 9(3) VALUE 33.
       01 H-26 PIC X(16).
       01 G-27.
           05 A-27 PIC X(1) VALUE '<'.
           05 B-27 PIC S9(4) COMP VALUE 4009.
           05 C-27 PIC 9(3) VALUE 665.
       01 H-27 PIC X(16).
       01 G-28.
           05 A-28 PIC X(3) VALUE '5:O'.
           05 B-28 PIC S9(4) COMP VALUE 3209.
           05 C-28 PIC 9(3) VALUE 157.
       01 H-28 PIC X(16).
       01 G-29.
           05 A-29 PIC X(1) VALUE 'b'.
           05 B-29 PIC S9(4) COMP-3 VALUE 4561.
           05 C-29 PIC 9(3) VALUE 762.
       01 H-29 PIC X(16).
       01 G-30.
           05 A-30 PIC X(3) VALUE 'I:K'.
           05 B-30 PIC S9(4) VALUE -2058.
           05 C-30 PIC 9(3) VALUE 639.
       01 H-30 PIC X(16).
       01 G-31.
           05 A-31 PIC X(1) VALUE 'K'.
           05 B-31 PIC S9(4) COMP-3 VALUE -4707.
           05 C-31 PIC 9(3) VALUE 547.
       01 H-31 PIC X(16).
       01 G-32.
           05 A-32 PIC X(4) VALUE '/Z8V'.
           05 B-32 PIC S9(4) VALUE -4046.
           05 C-32 PIC 9(3) VALUE 827.
       01 H-32 PIC X(16).
       01 G-33.
           05 A-33 PIC X(1) VALUE 'q'.
           05 B-33 PIC S9(4) COMP-3 VALUE -8569.
           05 C-33 PIC 9(3) VALUE 209.
       01 H-33 PIC X(16).
       01 G-34.
           05 A-34 PIC X(3) VALUE 'FB;'.
           05 B-34 PIC S9(4) COMP-3 VALUE 6843.
           05 C-34 PIC 9(3) VALUE 841.
       01 H-34 PIC X(16).
       01 G-35.
           05 A-35 PIC X(2) VALUE 'C7'.
           05 B-35 PIC S9(4) COMP-3 VALUE 1000.
           05 C-35 PIC 9(3) VALUE 396.
       01 H-35 PIC X(16).
       01 G-36.
           05 A-36 PIC X(1) VALUE 'W'.
           05 B-36 PIC S9(4) COMP-3 VALUE -4.
           05 C-36 PIC 9(3) VALUE 935.
       01 H-36 PIC X(16).
       01 G-37.
           05 A-37 PIC X(3) VALUE '=WB'.
           05 B-37 PIC S9(4) VALUE 1000.
           05 C-37 PIC 9(3) VALUE 196.
       01 H-37 PIC X(16).
       01 G-38.
           05 A-38 PIC X(4) VALUE '4sQf'.
           05 B-38 PIC S9(4) COMP-3 VALUE -6991.
           05 C-38 PIC 9(3) VALUE 589.
       01 H-38 PIC X(16).
       01 G-39.
           05 A-39 PIC X(2) VALUE 'Y-'.
           05 B-39 PIC S9(4) COMP-3 VALUE 9999.
           05 C-39 PIC 9(3) VALUE 456.
       01 H-39 PIC X(16).
       01 G-40.
           05 A-40 PIC X(2) VALUE '20'.
           05 B-40 PIC S9(4) COMP VALUE -4.
           05 C-40 PIC 9(3) VALUE 646.
       01 H-40 PIC X(16).
       01 G-41.
           05 A-41 PIC X(1) VALUE 'F'.
           05 B-41 PIC S9(4) VALUE 406.
           05 C-41 PIC 9(3) VALUE 729.
       01 H-41 PIC X(16).
       01 G-42.
           05 A-42 PIC X(1) VALUE 'q'.
           05 B-42 PIC S9(4) COMP VALUE 4215.
           05 C-42 PIC 9(3) VALUE 793.
       01 H-42 PIC X(16).
       01 G-43.
           05 A-43 PIC X(2) VALUE '9w'.
           05 B-43 PIC S9(4) COMP-3 VALUE -3314.
           05 C-43 PIC 9(3) VALUE 478.
       01 H-43 PIC X(16).
       01 G-44.
           05 A-44 PIC X(1) VALUE 'G'.
           05 B-44 PIC S9(4) COMP-3 VALUE 8251.
           05 C-44 PIC 9(3) VALUE 764.
       01 H-44 PIC X(16).
       01 G-45.
           05 A-45 PIC X(1) VALUE '/'.
           05 B-45 PIC S9(4) VALUE -5405.
           05 C-45 PIC 9(3) VALUE 275.
       01 H-45 PIC X(16).
       01 G-46.
           05 A-46 PIC X(1) VALUE 'P'.
           05 B-46 PIC S9(4) VALUE 469.
           05 C-46 PIC 9(3) VALUE 252.
       01 H-46 PIC X(16).
       01 G-47.
           05 A-47 PIC X(4) VALUE ',<s;'.
           05 B-47 PIC S9(4) COMP-3 VALUE -8972.
           05 C-47 PIC 9(3) VALUE 802.
       01 H-47 PIC X(16).
       01 G-48.
           05 A-48 PIC X(1) VALUE ':'.
           05 B-48 PIC S9(4) COMP-3 VALUE -34.
           05 C-48 PIC 9(3) VALUE 302.
       01 H-48 PIC X(16).
       01 G-49.
           05 A-49 PIC X(1) VALUE 'Y'.
           05 B-49 PIC S9(4) COMP VALUE -7979.
           05 C-49 PIC 9(3) VALUE 712.
       01 H-49 PIC X(16).
       01 G-50.
           05 A-50 PIC X(3) VALUE '5>Q'.
           05 B-50 PIC S9(4) COMP-3 VALUE 4.
           05 C-50 PIC 9(3) VALUE 831.
       01 H-50 PIC X(16).
       01 G-51.
           05 A-51 PIC X(3) VALUE '*;h'.
           05 B-51 PIC S9(4) VALUE 94.
           05 C-51 PIC 9(3) VALUE 252.
       01 H-51 PIC X(16).
       01 G-52.
           05 A-52 PIC X(4) VALUE 'U7e+'.
           05 B-52 PIC S9(4) COMP-3 VALUE 2317.
           05 C-52 PIC 9(3) VALUE 717.
       01 H-52 PIC X(16).
       01 G-53.
           05 A-53 PIC X(2) VALUE 'nL'.
           05 B-53 PIC S9(4) VALUE 8063.
           05 C-53 PIC 9(3) VALUE 639.
       01 H-53 PIC X(16).
       01 G-54.
           05 A-54 PIC X(4) VALUE 'V,JT'.
           05 B-54 PIC S9(4) COMP VALUE -1000.
           05 C-54 PIC 9(3) VALUE 1.
       01 H-54 PIC X(16).
       01 G-55.
           05 A-55 PIC X(4) VALUE 'L8M6'.
           05 B-55 PIC S9(4) COMP-3 VALUE 7348.
           05 C-55 PIC 9(3) VALUE 816.
       01 H-55 PIC X(16).
       01 G-56.
           05 A-56 PIC X(3) VALUE 'Tzz'.
           05 B-56 PIC S9(4) COMP-3 VALUE 8641.
           05 C-56 PIC 9(3) VALUE 837.
       01 H-56 PIC X(16).
       01 G-57.
           05 A-57 PIC X(1) VALUE '_'.
           05 B-57 PIC S9(4) COMP VALUE 9999.
           05 C-57 PIC 9(3) VALUE 832.
       01 H-57 PIC X(16).
       01 G-58.
           05 A-58 PIC X(2) VALUE '&/'.
           05 B-58 PIC S9(4) VALUE -7423.
           05 C-58 PIC 9(3) VALUE 542.
       01 H-58 PIC X(16).
       01 G-59.
           05 A-59 PIC X(2) VALUE 'kT'.
           05 B-59 PIC S9(4) COMP-3 VALUE -739.
           05 C-59 PIC 9(3) VALUE 487.
       01 H-59 PIC X(16).
       01 G-60.
           05 A-60 PIC X(3) VALUE '/OF'.
           05 B-60 PIC S9(4) COMP VALUE 8591.
           05 C-60 PIC 9(3) VALUE 41.
       01 H-60 PIC X(16).
       01 G-61.
           05 A-61 PIC X(3) VALUE '8*V'.
           05 B-61 PIC S9(4) COMP-3 VALUE 4442.
           05 C-61 PIC 9(3) VALUE 280.
       01 H-61 PIC X(16).
       01 G-62.
           05 A-62 PIC X(4) VALUE 'g=&1'.
           05 B-62 PIC S9(4) COMP VALUE 2346.
           05 C-62 PIC 9(3) VALUE 548.
       01 H-62 PIC X(16).
       01 G-63.
           05 A-63 PIC X(3) VALUE 'MUt'.
           05 B-63 PIC S9(4) COMP-3 VALUE -1222.
           05 C-63 PIC 9(3) VALUE 478.
       01 H-63 PIC X(16).
       01 G-64.
           05 A-64 PIC X(3) VALUE '+33'.
           05 B-64 PIC S9(4) COMP VALUE 6829.
           05 C-64 PIC 9(3) VALUE 295.
       01 H-64 PIC X(16).
       01 G-65.
           05 A-65 PIC X(3) VALUE 'K5T'.
           05 B-65 PIC S9(4) VALUE -964.
           05 C-65 PIC 9(3) VALUE 163.
       01 H-65 PIC X(16).
       01 G-66.
           05 A-66 PIC X(3) VALUE 'GS&'.
           05 B-66 PIC S9(4) COMP VALUE 6680.
           05 C-66 PIC 9(3) VALUE 918.
       01 H-66 PIC X(16).
       01 G-67.
           05 A-67 PIC X(3) VALUE ':PJ'.
           05 B-67 PIC S9(4) VALUE -777.
           05 C-67 PIC 9(3) VALUE 272.
       01 H-67 PIC X(16).
       01 G-68.
           05 A-68 PIC X(3) VALUE 'eE/'.
           05 B-68 PIC S9(4) COMP-3 VALUE -5.
           05 C-68 PIC 9(3) VALUE 860.
       01 H-68 PIC X(16).
       01 G-69.
           05 A-69 PIC X(1) VALUE 'z'.
           05 B-69 PIC S9(4) VALUE -1000.
           05 C-69 PIC 9(3) VALUE 614.
       01 H-69 PIC X(16).
       01 G-70.
           05 A-70 PIC X(2) VALUE 'lM'.
           05 B-70 PIC S9(4) COMP VALUE 6791.
           05 C-70 PIC 9(3) VALUE 646.
       01 H-70 PIC X(16).
       01 G-71.
           05 A-71 PIC X(4) VALUE 'mE0Q'.
           05 B-71 PIC S9(4) VALUE -685.
           05 C-71 PIC 9(3) VALUE 259.
       01 H-71 PIC X(16).
       01 G-72.
           05 A-72 PIC X(1) VALUE 'U'.
           05 B-72 PIC S9(4) COMP VALUE 3746.
           05 C-72 PIC 9(3) VALUE 433.
       01 H-72 PIC X(16).
       01 G-73.
           05 A-73 PIC X(1) VALUE '0'.
           05 B-73 PIC S9(4) COMP VALUE -19.
           05 C-73 PIC 9(3) VALUE 111.
       01 H-73 PIC X(16).
       01 G-74.
           05 A-74 PIC X(4) VALUE '1:_V'.
           05 B-74 PIC S9(4) VALUE -129.
           05 C-74 PIC 9(3) VALUE 123.
       01 H-74 PIC X(16).
       01 G-75.
           05 A-75 PIC X(1) VALUE 'Z'.
           05 B-75 PIC S9(4) VALUE -4364.
           05 C-75 PIC 9(3) VALUE 257.
       01 H-75 PIC X(16).
       01 G-76.
           05 A-76 PIC X(2) VALUE 'xk'.
           05 B-76 PIC S9(4) VALUE -5682.
           05 C-76 PIC 9(3) VALUE 169.
       01 H-76 PIC X(16).
       01 G-77.
           05 A-77 PIC X(2) VALUE 'hF'.
           05 B-77 PIC S9(4) COMP VALUE 2559.
           05 C-77 PIC 9(3) VALUE 121.
       01 H-77 PIC X(16).
       01 G-78.
           05 A-78 PIC X(4) VALUE 'Y28R'.
           05 B-78 PIC S9(4) COMP VALUE -6.
           05 C-78 PIC 9(3) VALUE 361.
       01 H-78 PIC X(16).
       01 G-79.
           05 A-79 PIC X(2) VALUE 'J:'.
           05 B-79 PIC S9(4) COMP VALUE 596.
           05 C-79 PIC 9(3) VALUE 326.
       01 H-79 PIC X(16).
       01 G-80.
           05 A-80 PIC X(4) VALUE 'tzs*'.
           05 B-80 PIC S9(4) VALUE 5144.
           05 C-80 PIC 9(3) VALUE 324.
       01 H-80 PIC X(16).
       01 G-81.
           05 A-81 PIC X(3) VALUE 'n-<'.
           05 B-81 PIC S9(4) COMP VALUE -74.
           05 C-81 PIC 9(3) VALUE 303.
       01 H-81 PIC X(16).
       01 G-82.
           05 A-82 PIC X(3) VALUE '&s,'.
           05 B-82 PIC S9(4) VALUE 8098.
           05 C-82 PIC 9(3) VALUE 267.
       01 H-82 PIC X(16).
       01 G-83.
           05 A-83 PIC X(3) VALUE 'q%Q'.
           05 B-83 PIC S9(4) COMP-3 VALUE -8.
           05 C-83 PIC 9(3) VALUE 531.
       01 H-83 PIC X(16).
       01 G-84.
           05 A-84 PIC X(3) VALUE 'a,>'.
           05 B-84 PIC S9(4) COMP VALUE 1000.
           05 C-84 PIC 9(3) VALUE 37.
       01 H-84 PIC X(16).
       01 G-85.
           05 A-85 PIC X(3) VALUE 'BOD'.
           05 B-85 PIC S9(4) COMP-3 VALUE 9999.
           05 C-85 PIC 9(3) VALUE 736.
       01 H-85 PIC X(16).
       01 G-86.
           05 A-86 PIC X(1) VALUE '<'.
           05 B-86 PIC S9(4) VALUE -9999.
           05 C-86 PIC 9(3) VALUE 906.
       01 H-86 PIC X(16).
       01 G-87.
           05 A-87 PIC X(1) VALUE 'Q'.
           05 B-87 PIC S9(4) VALUE -7517.
           05 C-87 PIC 9(3) VALUE 285.
       01 H-87 PIC X(16).
       01 G-88.
           05 A-88 PIC X(2) VALUE '6v'.
           05 B-88 PIC S9(4) VALUE 4501.
           05 C-88 PIC 9(3) VALUE 473.
       01 H-88 PIC X(16).
       01 G-89.
           05 A-89 PIC X(1) VALUE 'X'.
           05 B-89 PIC S9(4) COMP-3 VALUE 4.
           05 C-89 PIC 9(3) VALUE 294.
       01 H-89 PIC X(16).
       01 G-90.
           05 A-90 PIC X(4) VALUE '<RUY'.
           05 B-90 PIC S9(4) COMP-3 VALUE 2864.
           05 C-90 PIC 9(3) VALUE 289.
       01 H-90 PIC X(16).
       01 G-91.
           05 A-91 PIC X(3) VALUE 'v9Z'.
           05 B-91 PIC S9(4) COMP-3 VALUE 8280.
           05 C-91 PIC 9(3) VALUE 595.
       01 H-91 PIC X(16).
       01 G-92.
           05 A-92 PIC X(4) VALUE 'fIhJ'.
           05 B-92 PIC S9(4) COMP-3 VALUE -5.
           05 C-92 PIC 9(3) VALUE 362.
       01 H-92 PIC X(16).
       01 G-93.
           05 A-93 PIC X(2) VALUE '6/'.
           05 B-93 PIC S9(4) VALUE -1936.
           05 C-93 PIC 9(3) VALUE 400.
       01 H-93 PIC X(16).
       01 G-94.
           05 A-94 PIC X(4) VALUE '=Yue'.
           05 B-94 PIC S9(4) COMP VALUE 4629.
           05 C-94 PIC 9(3) VALUE 45.
       01 H-94 PIC X(16).
       01 G-95.
           05 A-95 PIC X(4) VALUE '?5Fc'.
           05 B-95 PIC S9(4) COMP VALUE 94.
           05 C-95 PIC 9(3) VALUE 111.
       01 H-95 PIC X(16).
       01 G-96.
           05 A-96 PIC X(4) VALUE 'WTtZ'.
           05 B-96 PIC S9(4) COMP-3 VALUE -5834.
           05 C-96 PIC 9(3) VALUE 648.
       01 H-96 PIC X(16).
       01 G-97.
           05 A-97 PIC X(2) VALUE 'Bq'.
           05 B-97 PIC S9(4) VALUE 7.
           05 C-97 PIC 9(3) VALUE 381.
       01 H-97 PIC X(16).
       01 G-98.
           05 A-98 PIC X(3) VALUE '2?v'.
           05 B-98 PIC S9(4) COMP VALUE 9999.
           05 C-98 PIC 9(3) VALUE 917.
       01 H-98 PIC X(16).
       01 G-99.
           05 A-99 PIC X(3) VALUE 'DAq'.
           05 B-99 PIC S9(4) COMP-3 VALUE 1000.
           05 C-99 PIC 9(3) VALUE 89.
       01 H-99 PIC X(16).
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KGRP02'.
      *TEST GRP0101
           MOVE G-0 TO H-0
           MOVE G-0 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0101' TO HXT
           PERFORM HEXA.
      *TEST GRP0102
           INITIALIZE G-1 REPLACING NUMERIC DATA BY 7
           MOVE G-1 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0102' TO HXT
           PERFORM HEXA.
      *TEST GRP0103
           MOVE SPACES TO A-2
           MOVE G-2 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0103' TO HXT
           PERFORM HEXA.
      *TEST GRP0104
           INITIALIZE G-3 REPLACING NUMERIC DATA BY 7
           MOVE G-3 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0104' TO HXT
           PERFORM HEXA.
      *TEST GRP0105
           MOVE G-4 TO H-4
           MOVE G-4 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0105' TO HXT
           PERFORM HEXA.
      *TEST GRP0106
           INITIALIZE G-5 REPLACING NUMERIC DATA BY 7
           MOVE G-5 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0106' TO HXT
           PERFORM HEXA.
      *TEST GRP0107
           MOVE G-6 TO H-6
           MOVE G-6 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0107' TO HXT
           PERFORM HEXA.
      *TEST GRP0108
           INITIALIZE G-7
           MOVE G-7 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0108' TO HXT
           PERFORM HEXA.
      *TEST GRP0109
           MOVE G-8 TO H-8
           MOVE G-8 TO HXI
           MOVE 6 TO HXN
           MOVE 'GRP0109' TO HXT
           PERFORM HEXA.
      *TEST GRP0110
           MOVE SPACES TO A-9
           MOVE G-9 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0110' TO HXT
           PERFORM HEXA.
      *TEST GRP0111
           MOVE SPACES TO A-10
           MOVE G-10 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0111' TO HXT
           PERFORM HEXA.
      *TEST GRP0112
           INITIALIZE G-11 REPLACING NUMERIC DATA BY 7
           MOVE G-11 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0112' TO HXT
           PERFORM HEXA.
      *TEST GRP0113
           MOVE G-12 TO H-12
           MOVE G-12 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0113' TO HXT
           PERFORM HEXA.
      *TEST GRP0114
           INITIALIZE G-13 REPLACING NUMERIC DATA BY 7
           MOVE G-13 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0114' TO HXT
           PERFORM HEXA.
      *TEST GRP0115
           MOVE SPACES TO A-14
           MOVE G-14 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0115' TO HXT
           PERFORM HEXA.
      *TEST GRP0116
           INITIALIZE G-15
           MOVE G-15 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0116' TO HXT
           PERFORM HEXA.
      *TEST GRP0117
           INITIALIZE G-16
           MOVE G-16 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0117' TO HXT
           PERFORM HEXA.
      *TEST GRP0118
           MOVE G-17 TO H-17
           MOVE G-17 TO HXI
           MOVE 11 TO HXN
           MOVE 'GRP0118' TO HXT
           PERFORM HEXA.
      *TEST GRP0119
           MOVE G-18 TO H-18
           MOVE G-18 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0119' TO HXT
           PERFORM HEXA.
      *TEST GRP0120
           INITIALIZE G-19 REPLACING NUMERIC DATA BY 7
           MOVE G-19 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0120' TO HXT
           PERFORM HEXA.
      *TEST GRP0121
           MOVE SPACES TO A-20
           MOVE G-20 TO HXI
           MOVE 11 TO HXN
           MOVE 'GRP0121' TO HXT
           PERFORM HEXA.
      *TEST GRP0122
           MOVE SPACES TO A-21
           MOVE G-21 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0122' TO HXT
           PERFORM HEXA.
      *TEST GRP0123
           INITIALIZE G-22 REPLACING NUMERIC DATA BY 7
           MOVE G-22 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0123' TO HXT
           PERFORM HEXA.
      *TEST GRP0124
           MOVE G-23 TO H-23
           MOVE G-23 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0124' TO HXT
           PERFORM HEXA.
      *TEST GRP0125
           INITIALIZE G-24
           MOVE G-24 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0125' TO HXT
           PERFORM HEXA.
      *TEST GRP0126
           INITIALIZE G-25
           MOVE G-25 TO HXI
           MOVE 6 TO HXN
           MOVE 'GRP0126' TO HXT
           PERFORM HEXA.
      *TEST GRP0127
           MOVE SPACES TO A-26
           MOVE G-26 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0127' TO HXT
           PERFORM HEXA.
      *TEST GRP0128
           INITIALIZE G-27 REPLACING NUMERIC DATA BY 7
           MOVE G-27 TO HXI
           MOVE 6 TO HXN
           MOVE 'GRP0128' TO HXT
           PERFORM HEXA.
      *TEST GRP0129
           MOVE SPACES TO A-28
           MOVE G-28 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0129' TO HXT
           PERFORM HEXA.
      *TEST GRP0130
           INITIALIZE G-29 REPLACING NUMERIC DATA BY 7
           MOVE G-29 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0130' TO HXT
           PERFORM HEXA.
      *TEST GRP0131
           INITIALIZE G-30
           MOVE G-30 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0131' TO HXT
           PERFORM HEXA.
      *TEST GRP0132
           INITIALIZE G-31 REPLACING NUMERIC DATA BY 7
           MOVE G-31 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0132' TO HXT
           PERFORM HEXA.
      *TEST GRP0133
           INITIALIZE G-32 REPLACING NUMERIC DATA BY 7
           MOVE G-32 TO HXI
           MOVE 11 TO HXN
           MOVE 'GRP0133' TO HXT
           PERFORM HEXA.
      *TEST GRP0134
           INITIALIZE G-33 REPLACING NUMERIC DATA BY 7
           MOVE G-33 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0134' TO HXT
           PERFORM HEXA.
      *TEST GRP0135
           MOVE SPACES TO A-34
           MOVE G-34 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0135' TO HXT
           PERFORM HEXA.
      *TEST GRP0136
           MOVE G-35 TO H-35
           MOVE G-35 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0136' TO HXT
           PERFORM HEXA.
      *TEST GRP0137
           INITIALIZE G-36 REPLACING NUMERIC DATA BY 7
           MOVE G-36 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0137' TO HXT
           PERFORM HEXA.
      *TEST GRP0138
           INITIALIZE G-37 REPLACING NUMERIC DATA BY 7
           MOVE G-37 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0138' TO HXT
           PERFORM HEXA.
      *TEST GRP0139
           INITIALIZE G-38 REPLACING NUMERIC DATA BY 7
           MOVE G-38 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0139' TO HXT
           PERFORM HEXA.
      *TEST GRP0140
           INITIALIZE G-39 REPLACING NUMERIC DATA BY 7
           MOVE G-39 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0140' TO HXT
           PERFORM HEXA.
      *TEST GRP0141
           MOVE G-40 TO H-40
           MOVE G-40 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0141' TO HXT
           PERFORM HEXA.
      *TEST GRP0142
           MOVE G-41 TO H-41
           MOVE G-41 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0142' TO HXT
           PERFORM HEXA.
      *TEST GRP0143
           MOVE SPACES TO A-42
           MOVE G-42 TO HXI
           MOVE 6 TO HXN
           MOVE 'GRP0143' TO HXT
           PERFORM HEXA.
      *TEST GRP0144
           MOVE G-43 TO H-43
           MOVE G-43 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0144' TO HXT
           PERFORM HEXA.
      *TEST GRP0145
           MOVE G-44 TO H-44
           MOVE G-44 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0145' TO HXT
           PERFORM HEXA.
      *TEST GRP0146
           INITIALIZE G-45 REPLACING NUMERIC DATA BY 7
           MOVE G-45 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0146' TO HXT
           PERFORM HEXA.
      *TEST GRP0147
           MOVE SPACES TO A-46
           MOVE G-46 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0147' TO HXT
           PERFORM HEXA.
      *TEST GRP0148
           MOVE SPACES TO A-47
           MOVE G-47 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0148' TO HXT
           PERFORM HEXA.
      *TEST GRP0149
           MOVE SPACES TO A-48
           MOVE G-48 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0149' TO HXT
           PERFORM HEXA.
      *TEST GRP0150
           MOVE G-49 TO H-49
           MOVE G-49 TO HXI
           MOVE 6 TO HXN
           MOVE 'GRP0150' TO HXT
           PERFORM HEXA.
      *TEST GRP0151
           INITIALIZE G-50 REPLACING NUMERIC DATA BY 7
           MOVE G-50 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0151' TO HXT
           PERFORM HEXA.
      *TEST GRP0152
           MOVE SPACES TO A-51
           MOVE G-51 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0152' TO HXT
           PERFORM HEXA.
      *TEST GRP0153
           MOVE SPACES TO A-52
           MOVE G-52 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0153' TO HXT
           PERFORM HEXA.
      *TEST GRP0154
           INITIALIZE G-53
           MOVE G-53 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0154' TO HXT
           PERFORM HEXA.
      *TEST GRP0155
           MOVE G-54 TO H-54
           MOVE G-54 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0155' TO HXT
           PERFORM HEXA.
      *TEST GRP0156
           MOVE SPACES TO A-55
           MOVE G-55 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0156' TO HXT
           PERFORM HEXA.
      *TEST GRP0157
           MOVE SPACES TO A-56
           MOVE G-56 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0157' TO HXT
           PERFORM HEXA.
      *TEST GRP0158
           INITIALIZE G-57 REPLACING NUMERIC DATA BY 7
           MOVE G-57 TO HXI
           MOVE 6 TO HXN
           MOVE 'GRP0158' TO HXT
           PERFORM HEXA.
      *TEST GRP0159
           MOVE G-58 TO H-58
           MOVE G-58 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0159' TO HXT
           PERFORM HEXA.
      *TEST GRP0160
           MOVE SPACES TO A-59
           MOVE G-59 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0160' TO HXT
           PERFORM HEXA.
      *TEST GRP0161
           MOVE SPACES TO A-60
           MOVE G-60 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0161' TO HXT
           PERFORM HEXA.
      *TEST GRP0162
           MOVE SPACES TO A-61
           MOVE G-61 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0162' TO HXT
           PERFORM HEXA.
      *TEST GRP0163
           INITIALIZE G-62 REPLACING NUMERIC DATA BY 7
           MOVE G-62 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0163' TO HXT
           PERFORM HEXA.
      *TEST GRP0164
           MOVE SPACES TO A-63
           MOVE G-63 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0164' TO HXT
           PERFORM HEXA.
      *TEST GRP0165
           INITIALIZE G-64
           MOVE G-64 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0165' TO HXT
           PERFORM HEXA.
      *TEST GRP0166
           MOVE SPACES TO A-65
           MOVE G-65 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0166' TO HXT
           PERFORM HEXA.
      *TEST GRP0167
           INITIALIZE G-66
           MOVE G-66 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0167' TO HXT
           PERFORM HEXA.
      *TEST GRP0168
           MOVE SPACES TO A-67
           MOVE G-67 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0168' TO HXT
           PERFORM HEXA.
      *TEST GRP0169
           MOVE G-68 TO H-68
           MOVE G-68 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0169' TO HXT
           PERFORM HEXA.
      *TEST GRP0170
           INITIALIZE G-69 REPLACING NUMERIC DATA BY 7
           MOVE G-69 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0170' TO HXT
           PERFORM HEXA.
      *TEST GRP0171
           INITIALIZE G-70
           MOVE G-70 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0171' TO HXT
           PERFORM HEXA.
      *TEST GRP0172
           INITIALIZE G-71 REPLACING NUMERIC DATA BY 7
           MOVE G-71 TO HXI
           MOVE 11 TO HXN
           MOVE 'GRP0172' TO HXT
           PERFORM HEXA.
      *TEST GRP0173
           INITIALIZE G-72 REPLACING NUMERIC DATA BY 7
           MOVE G-72 TO HXI
           MOVE 6 TO HXN
           MOVE 'GRP0173' TO HXT
           PERFORM HEXA.
      *TEST GRP0174
           INITIALIZE G-73 REPLACING NUMERIC DATA BY 7
           MOVE G-73 TO HXI
           MOVE 6 TO HXN
           MOVE 'GRP0174' TO HXT
           PERFORM HEXA.
      *TEST GRP0175
           INITIALIZE G-74 REPLACING NUMERIC DATA BY 7
           MOVE G-74 TO HXI
           MOVE 11 TO HXN
           MOVE 'GRP0175' TO HXT
           PERFORM HEXA.
      *TEST GRP0176
           INITIALIZE G-75 REPLACING NUMERIC DATA BY 7
           MOVE G-75 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0176' TO HXT
           PERFORM HEXA.
      *TEST GRP0177
           INITIALIZE G-76
           MOVE G-76 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0177' TO HXT
           PERFORM HEXA.
      *TEST GRP0178
           MOVE SPACES TO A-77
           MOVE G-77 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0178' TO HXT
           PERFORM HEXA.
      *TEST GRP0179
           INITIALIZE G-78 REPLACING NUMERIC DATA BY 7
           MOVE G-78 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0179' TO HXT
           PERFORM HEXA.
      *TEST GRP0180
           INITIALIZE G-79 REPLACING NUMERIC DATA BY 7
           MOVE G-79 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0180' TO HXT
           PERFORM HEXA.
      *TEST GRP0181
           INITIALIZE G-80 REPLACING NUMERIC DATA BY 7
           MOVE G-80 TO HXI
           MOVE 11 TO HXN
           MOVE 'GRP0181' TO HXT
           PERFORM HEXA.
      *TEST GRP0182
           INITIALIZE G-81
           MOVE G-81 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0182' TO HXT
           PERFORM HEXA.
      *TEST GRP0183
           MOVE G-82 TO H-82
           MOVE G-82 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0183' TO HXT
           PERFORM HEXA.
      *TEST GRP0184
           MOVE SPACES TO A-83
           MOVE G-83 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0184' TO HXT
           PERFORM HEXA.
      *TEST GRP0185
           MOVE G-84 TO H-84
           MOVE G-84 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0185' TO HXT
           PERFORM HEXA.
      *TEST GRP0186
           MOVE G-85 TO H-85
           MOVE G-85 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0186' TO HXT
           PERFORM HEXA.
      *TEST GRP0187
           MOVE G-86 TO H-86
           MOVE G-86 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0187' TO HXT
           PERFORM HEXA.
      *TEST GRP0188
           MOVE G-87 TO H-87
           MOVE G-87 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0188' TO HXT
           PERFORM HEXA.
      *TEST GRP0189
           INITIALIZE G-88 REPLACING NUMERIC DATA BY 7
           MOVE G-88 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0189' TO HXT
           PERFORM HEXA.
      *TEST GRP0190
           MOVE G-89 TO H-89
           MOVE G-89 TO HXI
           MOVE 7 TO HXN
           MOVE 'GRP0190' TO HXT
           PERFORM HEXA.
      *TEST GRP0191
           MOVE SPACES TO A-90
           MOVE G-90 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0191' TO HXT
           PERFORM HEXA.
      *TEST GRP0192
           INITIALIZE G-91
           MOVE G-91 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0192' TO HXT
           PERFORM HEXA.
      *TEST GRP0193
           INITIALIZE G-92 REPLACING NUMERIC DATA BY 7
           MOVE G-92 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0193' TO HXT
           PERFORM HEXA.
      *TEST GRP0194
           INITIALIZE G-93 REPLACING NUMERIC DATA BY 7
           MOVE G-93 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0194' TO HXT
           PERFORM HEXA.
      *TEST GRP0195
           INITIALIZE G-94
           MOVE G-94 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0195' TO HXT
           PERFORM HEXA.
      *TEST GRP0196
           INITIALIZE G-95 REPLACING NUMERIC DATA BY 7
           MOVE G-95 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0196' TO HXT
           PERFORM HEXA.
      *TEST GRP0197
           INITIALIZE G-96
           MOVE G-96 TO HXI
           MOVE 10 TO HXN
           MOVE 'GRP0197' TO HXT
           PERFORM HEXA.
      *TEST GRP0198
           MOVE SPACES TO A-97
           MOVE G-97 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0198' TO HXT
           PERFORM HEXA.
      *TEST GRP0199
           INITIALIZE G-98 REPLACING NUMERIC DATA BY 7
           MOVE G-98 TO HXI
           MOVE 8 TO HXN
           MOVE 'GRP0199' TO HXT
           PERFORM HEXA.
      *TEST GRP0200
           INITIALIZE G-99 REPLACING NUMERIC DATA BY 7
           MOVE G-99 TO HXI
           MOVE 9 TO HXN
           MOVE 'GRP0200' TO HXT
           PERFORM HEXA.
      *ENDTESTS
           DISPLAY '*END KGRP02'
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
