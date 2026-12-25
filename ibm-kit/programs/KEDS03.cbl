       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDS03.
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
       01 A-0 PIC S9(2)V9(1) COMP-3 VALUE 0.0.
       01 E-0 PIC -$ZZ9.99 BLANK WHEN ZERO.
       01 A-1 PIC S9(2)V9(2) COMP-3 VALUE 0.00.
       01 E-1 PIC +$ZZ9.99.
       01 A-2 PIC S9(5)V9(2) COMP-3 VALUE 0.05.
       01 E-2 PIC +$**,**9.99.
       01 A-3 PIC S9(1)V9(2) COMP-3 VALUE -1.82.
       01 E-3 PIC +$(5)9.99.
       01 A-4 PIC S9(4)V9(2) COMP-3 VALUE -0.55.
       01 E-4 PIC +$(3)9.99 BLANK WHEN ZERO.
       01 A-5 PIC S9(7)V9(2) COMP-3 VALUE -6676584.70.
       01 E-5 PIC +$(5)9.99 BLANK WHEN ZERO.
       01 A-6 PIC S9(2)V9(1) COMP-3 VALUE -0.1.
       01 E-6 PIC $**9.99CR.
       01 A-7 PIC S9(7)V9(1) COMP-3 VALUE 4.6.
       01 E-7 PIC +$ZZ9.99.
       01 A-8 PIC S9(1)V9(1) COMP-3 VALUE 7.2.
       01 E-8 PIC +$(5)9.99.
       01 A-9 PIC S9(4)V9(1) COMP-3 VALUE 0.0.
       01 E-9 PIC +$ZZ9.99.
       01 A-10 PIC S9(2)V9(1) COMP-3 VALUE 9.2.
       01 E-10 PIC -$9(6).9.
       01 A-11 PIC S9(5)V9(3) COMP-3 VALUE 0.071.
       01 E-11 PIC $**9.99CR.
       01 A-12 PIC S9(5)V9(3) COMP-3 VALUE -0.024.
       01 E-12 PIC $**9.99CR.
       01 A-13 PIC S9(1)V9(2) COMP-3 VALUE 0.00.
       01 E-13 PIC +$ZZ9.99 BLANK WHEN ZERO.
       01 A-14 PIC S9(1)V9(2) COMP-3 VALUE -0.09.
       01 E-14 PIC +$**,**9.99.
       01 A-15 PIC S9(6)V9(2) COMP-3 VALUE 0.04.
       01 E-15 PIC +$ZZ9.99.
       01 A-16 PIC S9(3)V9(1) COMP-3 VALUE -263.8.
       01 E-16 PIC $**9.99CR.
       01 A-17 PIC S9(4) COMP-3 VALUE -6.
       01 E-17 PIC +$**,**9.99.
       01 A-18 PIC S9(6)V9(1) COMP-3 VALUE 493358.2.
       01 E-18 PIC +$(3)9.99.
       01 A-19 PIC S9(6)V9(1) COMP-3 VALUE 46.2.
       01 E-19 PIC $ZZ9.99+.
       01 A-20 PIC S9(1)V9(2) COMP-3 VALUE 0.60.
       01 E-20 PIC -$9(3).9.
       01 A-21 PIC S9(7)V9(2) COMP-3 VALUE 5619483.67.
       01 E-21 PIC $**9.99CR.
       01 A-22 PIC S9(3)V9(3) COMP-3 VALUE 0.058.
       01 E-22 PIC -$ZZ9.99.
       01 A-23 PIC S9(7) COMP-3 VALUE 0.
       01 E-23 PIC $ZZ9.99+ BLANK WHEN ZERO.
       01 A-24 PIC S9(3)V9(1) COMP-3 VALUE 0.3.
       01 E-24 PIC +$**,**9.99.
       01 A-25 PIC S9(2)V9(2) COMP-3 VALUE 0.89.
       01 E-25 PIC -$9(5).9.
       01 A-26 PIC S9(7)V9(2) COMP-3 VALUE 2374234.22.
       01 E-26 PIC -$ZZ9.99.
       01 A-27 PIC S9(3)V9(2) COMP-3 VALUE -0.04.
       01 E-27 PIC +$ZZ9.99.
       01 A-28 PIC S9(1)V9(2) COMP-3 VALUE 0.00.
       01 E-28 PIC +$(5)9.99 BLANK WHEN ZERO.
       01 A-29 PIC S9(3) COMP-3 VALUE 6.
       01 E-29 PIC +$ZZ9.99.
       01 A-30 PIC S9(5)V9(3) COMP-3 VALUE -5325.419.
       01 E-30 PIC $ZZ9.99+ BLANK WHEN ZERO.
       01 A-31 PIC S9(7) COMP-3 VALUE -592579.
       01 E-31 PIC -$9(3).9.
       01 A-32 PIC S9(7)V9(3) COMP-3 VALUE 3126714.013.
       01 E-32 PIC $ZZ9.99+.
       01 A-33 PIC S9(7)V9(3) COMP-3 VALUE 8535782.016.
       01 E-33 PIC $**9.99CR.
       01 A-34 PIC S9(4) COMP-3 VALUE 44.
       01 E-34 PIC $**9.99CR.
       01 A-35 PIC S9(2)V9(1) COMP-3 VALUE 43.3.
       01 E-35 PIC $(3)9.99-.
       01 A-36 PIC S9(5)V9(2) COMP-3 VALUE 74200.40.
       01 E-36 PIC -$ZZ9.99.
       01 A-37 PIC S9(3)V9(2) COMP-3 VALUE -5.36.
       01 E-37 PIC +$ZZ9.99.
       01 A-38 PIC S9(1)V9(1) COMP-3 VALUE 0.9.
       01 E-38 PIC +$**,**9.99.
       01 A-39 PIC S9(1)V9(3) COMP-3 VALUE 0.000.
       01 E-39 PIC $**9.99CR.
       01 A-40 PIC S9(2)V9(2) COMP-3 VALUE 0.06.
       01 E-40 PIC +$ZZ9.99.
       01 A-41 PIC S9(7) COMP-3 VALUE 4892263.
       01 E-41 PIC +$**,**9.99.
       01 A-42 PIC S9(4)V9(2) COMP-3 VALUE 4372.54.
       01 E-42 PIC $**9.99CR.
       01 A-43 PIC S9(3)V9(3) COMP-3 VALUE 728.229.
       01 E-43 PIC +$(3)9.99.
       01 A-44 PIC S9(3) COMP-3 VALUE -1.
       01 E-44 PIC $**9.99CR.
       01 A-45 PIC S9(6)V9(1) COMP-3 VALUE -0.3.
       01 E-45 PIC $(4)9.99-.
       01 A-46 PIC S9(7)V9(1) COMP-3 VALUE 7043657.9.
       01 E-46 PIC $**9.99CR.
       01 A-47 PIC S9(4)V9(2) COMP-3 VALUE 4535.01.
       01 E-47 PIC $ZZ9.99+.
       01 A-48 PIC S9(7)V9(2) COMP-3 VALUE -4190794.48.
       01 E-48 PIC +$(5)9.99.
       01 A-49 PIC S9(5) COMP-3 VALUE -74018.
       01 E-49 PIC $ZZ9.99+.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDS03'.
      *TEST EDS0102
           MOVE A-0 TO E-0
           DISPLAY 'EDS0102 <' E-0 '>'.
      *TEST EDS0103
           MOVE A-1 TO E-1
           DISPLAY 'EDS0103 <' E-1 '>'.
      *TEST EDS0104
           MOVE A-2 TO E-2
           DISPLAY 'EDS0104 <' E-2 '>'.
      *TEST EDS0105
           MOVE A-3 TO E-3
           DISPLAY 'EDS0105 <' E-3 '>'.
      *TEST EDS0106
           MOVE A-4 TO E-4
           DISPLAY 'EDS0106 <' E-4 '>'.
      *TEST EDS0107
           MOVE A-5 TO E-5
           DISPLAY 'EDS0107 <' E-5 '>'.
      *TEST EDS0108
           MOVE A-6 TO E-6
           DISPLAY 'EDS0108 <' E-6 '>'.
      *TEST EDS0109
           MOVE A-7 TO E-7
           DISPLAY 'EDS0109 <' E-7 '>'.
      *TEST EDS0110
           MOVE A-8 TO E-8
           DISPLAY 'EDS0110 <' E-8 '>'.
      *TEST EDS0111
           MOVE A-9 TO E-9
           DISPLAY 'EDS0111 <' E-9 '>'.
      *TEST EDS0112
           MOVE A-10 TO E-10
           DISPLAY 'EDS0112 <' E-10 '>'.
      *TEST EDS0113
           MOVE A-11 TO E-11
           DISPLAY 'EDS0113 <' E-11 '>'.
      *TEST EDS0114
           MOVE A-12 TO E-12
           DISPLAY 'EDS0114 <' E-12 '>'.
      *TEST EDS0115
           MOVE A-13 TO E-13
           DISPLAY 'EDS0115 <' E-13 '>'.
      *TEST EDS0116
           MOVE A-14 TO E-14
           DISPLAY 'EDS0116 <' E-14 '>'.
      *TEST EDS0117
           MOVE A-15 TO E-15
           DISPLAY 'EDS0117 <' E-15 '>'.
      *TEST EDS0118
           MOVE A-16 TO E-16
           DISPLAY 'EDS0118 <' E-16 '>'.
      *TEST EDS0119
           MOVE A-17 TO E-17
           DISPLAY 'EDS0119 <' E-17 '>'.
      *TEST EDS0120
           MOVE A-18 TO E-18
           DISPLAY 'EDS0120 <' E-18 '>'.
      *TEST EDS0121
           MOVE A-19 TO E-19
           DISPLAY 'EDS0121 <' E-19 '>'.
      *TEST EDS0122
           MOVE A-20 TO E-20
           DISPLAY 'EDS0122 <' E-20 '>'.
      *TEST EDS0123
           MOVE A-21 TO E-21
           DISPLAY 'EDS0123 <' E-21 '>'.
      *TEST EDS0124
           MOVE A-22 TO E-22
           DISPLAY 'EDS0124 <' E-22 '>'.
      *TEST EDS0125
           MOVE A-23 TO E-23
           DISPLAY 'EDS0125 <' E-23 '>'.
      *TEST EDS0126
           MOVE A-24 TO E-24
           DISPLAY 'EDS0126 <' E-24 '>'.
      *TEST EDS0127
           MOVE A-25 TO E-25
           DISPLAY 'EDS0127 <' E-25 '>'.
      *TEST EDS0128
           MOVE A-26 TO E-26
           DISPLAY 'EDS0128 <' E-26 '>'.
      *TEST EDS0129
           MOVE A-27 TO E-27
           DISPLAY 'EDS0129 <' E-27 '>'.
      *TEST EDS0130
           MOVE A-28 TO E-28
           DISPLAY 'EDS0130 <' E-28 '>'.
      *TEST EDS0131
           MOVE A-29 TO E-29
           DISPLAY 'EDS0131 <' E-29 '>'.
      *TEST EDS0132
           MOVE A-30 TO E-30
           DISPLAY 'EDS0132 <' E-30 '>'.
      *TEST EDS0133
           MOVE A-31 TO E-31
           DISPLAY 'EDS0133 <' E-31 '>'.
      *TEST EDS0134
           MOVE A-32 TO E-32
           DISPLAY 'EDS0134 <' E-32 '>'.
      *TEST EDS0135
           MOVE A-33 TO E-33
           DISPLAY 'EDS0135 <' E-33 '>'.
      *TEST EDS0136
           MOVE A-34 TO E-34
           DISPLAY 'EDS0136 <' E-34 '>'.
      *TEST EDS0137
           MOVE A-35 TO E-35
           DISPLAY 'EDS0137 <' E-35 '>'.
      *TEST EDS0138
           MOVE A-36 TO E-36
           DISPLAY 'EDS0138 <' E-36 '>'.
      *TEST EDS0139
           MOVE A-37 TO E-37
           DISPLAY 'EDS0139 <' E-37 '>'.
      *TEST EDS0140
           MOVE A-38 TO E-38
           DISPLAY 'EDS0140 <' E-38 '>'.
      *TEST EDS0141
           MOVE A-39 TO E-39
           DISPLAY 'EDS0141 <' E-39 '>'.
      *TEST EDS0142
           MOVE A-40 TO E-40
           DISPLAY 'EDS0142 <' E-40 '>'.
      *TEST EDS0143
           MOVE A-41 TO E-41
           DISPLAY 'EDS0143 <' E-41 '>'.
      *TEST EDS0144
           MOVE A-42 TO E-42
           DISPLAY 'EDS0144 <' E-42 '>'.
      *TEST EDS0145
           MOVE A-43 TO E-43
           DISPLAY 'EDS0145 <' E-43 '>'.
      *TEST EDS0146
           MOVE A-44 TO E-44
           DISPLAY 'EDS0146 <' E-44 '>'.
      *TEST EDS0147
           MOVE A-45 TO E-45
           DISPLAY 'EDS0147 <' E-45 '>'.
      *TEST EDS0148
           MOVE A-46 TO E-46
           DISPLAY 'EDS0148 <' E-46 '>'.
      *TEST EDS0149
           MOVE A-47 TO E-47
           DISPLAY 'EDS0149 <' E-47 '>'.
      *TEST EDS0150
           MOVE A-48 TO E-48
           DISPLAY 'EDS0150 <' E-48 '>'.
      *TEST EDS0151
           MOVE A-49 TO E-49
           DISPLAY 'EDS0151 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDS03'
           STOP RUN.
