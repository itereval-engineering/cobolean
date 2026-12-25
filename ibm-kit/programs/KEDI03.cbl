       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDI03.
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
       01 A-0 PIC S9(6)V9(2) COMP-3 VALUE 0.00.
       01 E-0 PIC Z(3)9 BLANK WHEN ZERO.
       01 A-1 PIC S9(6)V9(2) COMP-3 VALUE 581989.78.
       01 E-1 PIC ZZ,ZZZ.ZZCR.
       01 A-2 PIC S9(2) COMP-3 VALUE -7.
       01 E-2 PIC ****.
       01 A-3 PIC S9(4)V9(3) COMP-3 VALUE 9999.999.
       01 E-3 PIC Z(5)9B-.
       01 A-4 PIC S9(1) COMP-3 VALUE 0.
       01 E-4 PIC $ZZ,ZZ9.99 BLANK WHEN ZERO.
       01 A-5 PIC S9(5)V9(2) COMP-3 VALUE -6.10.
       01 E-5 PIC 0Z(5)9.
       01 A-6 PIC S9(7)V9(1) COMP-3 VALUE 0.1.
       01 E-6 PIC Z(2)9.99+.
       01 A-7 PIC S9(2)V9(3) COMP-3 VALUE 0.009.
       01 E-7 PIC Z(5)9.99+.
       01 A-8 PIC S9(5)V9(3) COMP-3 VALUE 10000.000.
       01 E-8 PIC $ZZ,ZZ9.99.
       01 A-9 PIC S9(2)V9(2) COMP-3 VALUE -0.57.
       01 E-9 PIC $$,$$9.99.
       01 A-10 PIC S9(5) COMP-3 VALUE -42811.
       01 E-10 PIC Z(6)9.99-.
       01 A-11 PIC S9(3)V9(2) COMP-3 VALUE -180.51.
       01 E-11 PIC $ZZ,ZZ9.99.
       01 A-12 PIC S9(2)V9(2) COMP-3 VALUE 69.69.
       01 E-12 PIC +(3)9.99.
       01 A-13 PIC S9(2)V9(3) COMP-3 VALUE -9.067.
       01 E-13 PIC ZZ,ZZ9.99DB.
       01 A-14 PIC S9(4)V9(1) COMP-3 VALUE 0.0.
       01 E-14 PIC $ZZ,ZZ9.99.
       01 A-15 PIC S9(5) COMP-3 VALUE 56512.
       01 E-15 PIC ****.
       01 A-16 PIC S9(2)V9(2) COMP-3 VALUE 0.09.
       01 E-16 PIC Z(6)9.99+.
       01 A-17 PIC S9(5)V9(2) COMP-3 VALUE -61085.98.
       01 E-17 PIC *,***.99.
       01 A-18 PIC S9(4)V9(2) COMP-3 VALUE -0.04.
       01 E-18 PIC Z(5)9.99+.
       01 A-19 PIC S9(6)V9(3) COMP-3 VALUE 0.001.
       01 E-19 PIC ZZZ,ZZZ,ZZ9 BLANK WHEN ZERO.
       01 A-20 PIC S9(2) COMP-3 VALUE 10.
       01 E-20 PIC +ZZ,ZZ9.9.
       01 A-21 PIC S9(2)V9(2) COMP-3 VALUE 86.55.
       01 E-21 PIC *(6)**.**.
       01 A-22 PIC S9(2) COMP-3 VALUE -82.
       01 E-22 PIC Z(4)9.
       01 A-23 PIC S9(7)V9(2) COMP-3 VALUE 9.29.
       01 E-23 PIC Z,ZZZ.
       01 A-24 PIC S9(5) COMP-3 VALUE 35986.
       01 E-24 PIC *(5)**.**.
       01 A-25 PIC S9(7)V9(2) COMP-3 VALUE 0.09.
       01 E-25 PIC $ZZ,ZZ9.99.
       01 A-26 PIC S9(4)V9(3) COMP-3 VALUE -77.475.
       01 E-26 PIC --,---.--.
       01 A-27 PIC S9(1)V9(3) COMP-3 VALUE 7.085.
       01 E-27 PIC Z(6)9.99CR.
       01 A-28 PIC S9(2)V9(1) COMP-3 VALUE 34.0.
       01 E-28 PIC 9(3)CR.
       01 A-29 PIC S9(4)V9(2) COMP-3 VALUE 5415.61.
       01 E-29 PIC 9(2)CR.
       01 A-30 PIC S9(2)V9(2) COMP-3 VALUE 0.00.
       01 E-30 PIC Z(3)9.99CR.
       01 A-31 PIC S9(5)V9(3) COMP-3 VALUE 0.095.
       01 E-31 PIC ZZ,ZZ9.99DB.
       01 A-32 PIC S9(5)V9(2) COMP-3 VALUE 9.32.
       01 E-32 PIC 9B99B99.
       01 A-33 PIC S9(7)V9(2) COMP-3 VALUE 8.63.
       01 E-33 PIC **,***,**9.99-.
       01 A-34 PIC S9(1)V9(1) COMP-3 VALUE -0.7.
       01 E-34 PIC --,---.--.
       01 A-35 PIC S9(4)V9(1) COMP-3 VALUE 1814.9.
       01 E-35 PIC +(4)9.99.
       01 A-36 PIC S9(6)V9(2) COMP-3 VALUE 184028.20.
       01 E-36 PIC Z(5)9.99+.
       01 A-37 PIC S9(2)V9(2) COMP-3 VALUE 10.44.
       01 E-37 PIC Z(4)9.99CR.
       01 A-38 PIC S9(7) COMP-3 VALUE 7.
       01 E-38 PIC Z(2)9.99CR.
       01 A-39 PIC S9(6) COMP-3 VALUE 0.
       01 E-39 PIC Z(3)9B-.
       01 A-40 PIC S9(1)V9(1) COMP-3 VALUE 4.0.
       01 E-40 PIC Z(4)9.99.
       01 A-41 PIC S9(2)V9(2) COMP-3 VALUE -3.74.
       01 E-41 PIC +(3).
       01 A-42 PIC S9(2)V9(2) COMP-3 VALUE -0.35.
       01 E-42 PIC Z(6)9.
       01 A-43 PIC S9(5)V9(1) COMP-3 VALUE 51210.9.
       01 E-43 PIC +ZZ,ZZ9.9.
       01 A-44 PIC S9(3)V9(2) COMP-3 VALUE 999.99.
       01 E-44 PIC ++,++9.
       01 A-45 PIC S9(1) COMP-3 VALUE -1.
       01 E-45 PIC ZZ0ZZ9.
       01 A-46 PIC S9(4)V9(2) COMP-3 VALUE 1000.00.
       01 E-46 PIC *(2)9.99.
       01 A-47 PIC S9(7)V9(2) COMP-3 VALUE 0.07.
       01 E-47 PIC ZZ0ZZ9.
       01 A-48 PIC S9(2)V9(2) COMP-3 VALUE -78.39.
       01 E-48 PIC 0Z(2)9.
       01 A-49 PIC S9(6)V9(3) COMP-3 VALUE -0.066.
       01 E-49 PIC ZZZ,ZZZ,ZZ9.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDI03'.
      *TEST EDI0106
           MOVE A-0 TO E-0
           DISPLAY 'EDI0106 <' E-0 '>'.
      *TEST EDI0107
           MOVE A-1 TO E-1
           DISPLAY 'EDI0107 <' E-1 '>'.
      *TEST EDI0108
           MOVE A-2 TO E-2
           DISPLAY 'EDI0108 <' E-2 '>'.
      *TEST EDI0109
           MOVE A-3 TO E-3
           DISPLAY 'EDI0109 <' E-3 '>'.
      *TEST EDI0110
           MOVE A-4 TO E-4
           DISPLAY 'EDI0110 <' E-4 '>'.
      *TEST EDI0111
           MOVE A-5 TO E-5
           DISPLAY 'EDI0111 <' E-5 '>'.
      *TEST EDI0112
           MOVE A-6 TO E-6
           DISPLAY 'EDI0112 <' E-6 '>'.
      *TEST EDI0113
           MOVE A-7 TO E-7
           DISPLAY 'EDI0113 <' E-7 '>'.
      *TEST EDI0114
           MOVE A-8 TO E-8
           DISPLAY 'EDI0114 <' E-8 '>'.
      *TEST EDI0115
           MOVE A-9 TO E-9
           DISPLAY 'EDI0115 <' E-9 '>'.
      *TEST EDI0116
           MOVE A-10 TO E-10
           DISPLAY 'EDI0116 <' E-10 '>'.
      *TEST EDI0117
           MOVE A-11 TO E-11
           DISPLAY 'EDI0117 <' E-11 '>'.
      *TEST EDI0118
           MOVE A-12 TO E-12
           DISPLAY 'EDI0118 <' E-12 '>'.
      *TEST EDI0119
           MOVE A-13 TO E-13
           DISPLAY 'EDI0119 <' E-13 '>'.
      *TEST EDI0120
           MOVE A-14 TO E-14
           DISPLAY 'EDI0120 <' E-14 '>'.
      *TEST EDI0121
           MOVE A-15 TO E-15
           DISPLAY 'EDI0121 <' E-15 '>'.
      *TEST EDI0122
           MOVE A-16 TO E-16
           DISPLAY 'EDI0122 <' E-16 '>'.
      *TEST EDI0123
           MOVE A-17 TO E-17
           DISPLAY 'EDI0123 <' E-17 '>'.
      *TEST EDI0124
           MOVE A-18 TO E-18
           DISPLAY 'EDI0124 <' E-18 '>'.
      *TEST EDI0125
           MOVE A-19 TO E-19
           DISPLAY 'EDI0125 <' E-19 '>'.
      *TEST EDI0126
           MOVE A-20 TO E-20
           DISPLAY 'EDI0126 <' E-20 '>'.
      *TEST EDI0127
           MOVE A-21 TO E-21
           DISPLAY 'EDI0127 <' E-21 '>'.
      *TEST EDI0128
           MOVE A-22 TO E-22
           DISPLAY 'EDI0128 <' E-22 '>'.
      *TEST EDI0129
           MOVE A-23 TO E-23
           DISPLAY 'EDI0129 <' E-23 '>'.
      *TEST EDI0130
           MOVE A-24 TO E-24
           DISPLAY 'EDI0130 <' E-24 '>'.
      *TEST EDI0131
           MOVE A-25 TO E-25
           DISPLAY 'EDI0131 <' E-25 '>'.
      *TEST EDI0132
           MOVE A-26 TO E-26
           DISPLAY 'EDI0132 <' E-26 '>'.
      *TEST EDI0133
           MOVE A-27 TO E-27
           DISPLAY 'EDI0133 <' E-27 '>'.
      *TEST EDI0134
           MOVE A-28 TO E-28
           DISPLAY 'EDI0134 <' E-28 '>'.
      *TEST EDI0135
           MOVE A-29 TO E-29
           DISPLAY 'EDI0135 <' E-29 '>'.
      *TEST EDI0136
           MOVE A-30 TO E-30
           DISPLAY 'EDI0136 <' E-30 '>'.
      *TEST EDI0137
           MOVE A-31 TO E-31
           DISPLAY 'EDI0137 <' E-31 '>'.
      *TEST EDI0138
           MOVE A-32 TO E-32
           DISPLAY 'EDI0138 <' E-32 '>'.
      *TEST EDI0139
           MOVE A-33 TO E-33
           DISPLAY 'EDI0139 <' E-33 '>'.
      *TEST EDI0140
           MOVE A-34 TO E-34
           DISPLAY 'EDI0140 <' E-34 '>'.
      *TEST EDI0141
           MOVE A-35 TO E-35
           DISPLAY 'EDI0141 <' E-35 '>'.
      *TEST EDI0142
           MOVE A-36 TO E-36
           DISPLAY 'EDI0142 <' E-36 '>'.
      *TEST EDI0143
           MOVE A-37 TO E-37
           DISPLAY 'EDI0143 <' E-37 '>'.
      *TEST EDI0144
           MOVE A-38 TO E-38
           DISPLAY 'EDI0144 <' E-38 '>'.
      *TEST EDI0145
           MOVE A-39 TO E-39
           DISPLAY 'EDI0145 <' E-39 '>'.
      *TEST EDI0146
           MOVE A-40 TO E-40
           DISPLAY 'EDI0146 <' E-40 '>'.
      *TEST EDI0147
           MOVE A-41 TO E-41
           DISPLAY 'EDI0147 <' E-41 '>'.
      *TEST EDI0148
           MOVE A-42 TO E-42
           DISPLAY 'EDI0148 <' E-42 '>'.
      *TEST EDI0149
           MOVE A-43 TO E-43
           DISPLAY 'EDI0149 <' E-43 '>'.
      *TEST EDI0150
           MOVE A-44 TO E-44
           DISPLAY 'EDI0150 <' E-44 '>'.
      *TEST EDI0151
           MOVE A-45 TO E-45
           DISPLAY 'EDI0151 <' E-45 '>'.
      *TEST EDI0152
           MOVE A-46 TO E-46
           DISPLAY 'EDI0152 <' E-46 '>'.
      *TEST EDI0153
           MOVE A-47 TO E-47
           DISPLAY 'EDI0153 <' E-47 '>'.
      *TEST EDI0154
           MOVE A-48 TO E-48
           DISPLAY 'EDI0154 <' E-48 '>'.
      *TEST EDI0155
           MOVE A-49 TO E-49
           DISPLAY 'EDI0155 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDI03'
           STOP RUN.
