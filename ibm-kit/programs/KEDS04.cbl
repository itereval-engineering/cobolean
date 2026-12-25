       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDS04.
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
       01 A-0 PIC S9(1)V9(1) COMP-3 VALUE -4.3.
       01 E-0 PIC $**9.99CR.
       01 A-1 PIC S9(4)V9(2) COMP-3 VALUE -0.60.
       01 E-1 PIC $(5)9.99-.
       01 A-2 PIC S9(2)V9(3) COMP-3 VALUE 0.009.
       01 E-2 PIC $**9.99CR.
       01 A-3 PIC S9(7)V9(3) COMP-3 VALUE 0.001.
       01 E-3 PIC $ZZ9.99+.
       01 A-4 PIC S9(3)V9(2) COMP-3 VALUE 0.00.
       01 E-4 PIC -$9(4).9 BLANK WHEN ZERO.
       01 A-5 PIC S9(6)V9(2) COMP-3 VALUE 0.01.
       01 E-5 PIC +$**,**9.99.
       01 A-6 PIC S9(6)V9(2) COMP-3 VALUE -0.01.
       01 E-6 PIC $(3)9.99-.
       01 A-7 PIC S9(4)V9(1) COMP-3 VALUE -0.5.
       01 E-7 PIC +$ZZ9.99.
       01 A-8 PIC S9(7)V9(3) COMP-3 VALUE 5516180.707.
       01 E-8 PIC +$**,**9.99.
       01 A-9 PIC S9(6)V9(2) COMP-3 VALUE 0.00.
       01 E-9 PIC $(4)9.99- BLANK WHEN ZERO.
       01 A-10 PIC S9(3) COMP-3 VALUE 92.
       01 E-10 PIC $**9.99CR.
       01 A-11 PIC S9(2)V9(2) COMP-3 VALUE 0.00.
       01 E-11 PIC -$9(6).9.
       01 A-12 PIC S9(4)V9(1) COMP-3 VALUE 9999.9.
       01 E-12 PIC +$**,**9.99.
       01 A-13 PIC S9(1)V9(2) COMP-3 VALUE 0.00.
       01 E-13 PIC +$ZZ9.99.
       01 A-14 PIC S9(3)V9(2) COMP-3 VALUE -0.38.
       01 E-14 PIC -$9(3).9.
       01 A-15 PIC S9(1)V9(2) COMP-3 VALUE 0.00.
       01 E-15 PIC $ZZ9.99+ BLANK WHEN ZERO.
       01 A-16 PIC S9(1)V9(1) COMP-3 VALUE 0.2.
       01 E-16 PIC +$**,**9.99.
       01 A-17 PIC S9(2)V9(2) COMP-3 VALUE 0.00.
       01 E-17 PIC $**9.99CR.
       01 A-18 PIC S9(5)V9(1) COMP-3 VALUE -87557.9.
       01 E-18 PIC -$ZZ9.99.
       01 A-19 PIC S9(5)V9(2) COMP-3 VALUE 11802.30.
       01 E-19 PIC +$(2)9.99.
       01 A-20 PIC S9(1)V9(2) COMP-3 VALUE 0.08.
       01 E-20 PIC $(6)9.99-.
       01 A-21 PIC S9(4)V9(1) COMP-3 VALUE 88.3.
       01 E-21 PIC -$ZZ9.99.
       01 A-22 PIC S9(3)V9(1) COMP-3 VALUE 3.8.
       01 E-22 PIC -$9(3).9.
       01 A-23 PIC S9(2)V9(3) COMP-3 VALUE 0.005.
       01 E-23 PIC +$**,**9.99.
       01 A-24 PIC S9(2)V9(3) COMP-3 VALUE -65.867.
       01 E-24 PIC $(4)9.99-.
       01 A-25 PIC S9(3)V9(2) COMP-3 VALUE 0.09.
       01 E-25 PIC -$9(6).9.
       01 A-26 PIC S9(2)V9(2) COMP-3 VALUE 0.02.
       01 E-26 PIC +$ZZ9.99.
       01 A-27 PIC S9(7)V9(1) COMP-3 VALUE 0.9.
       01 E-27 PIC +$(2)9.99.
       01 A-28 PIC S9(2)V9(2) COMP-3 VALUE 99.99.
       01 E-28 PIC +$ZZ9.99.
       01 A-29 PIC S9(1)V9(1) COMP-3 VALUE 0.0.
       01 E-29 PIC $(6)9.99- BLANK WHEN ZERO.
       01 A-30 PIC S9(3)V9(2) COMP-3 VALUE 0.05.
       01 E-30 PIC -$ZZ9.99.
       01 A-31 PIC S9(1)V9(1) COMP-3 VALUE -0.2.
       01 E-31 PIC +$(6)9.99.
       01 A-32 PIC S9(2)V9(1) COMP-3 VALUE 0.9.
       01 E-32 PIC +$(5)9.99.
       01 A-33 PIC S9(3)V9(2) COMP-3 VALUE 0.37.
       01 E-33 PIC +$ZZ9.99.
       01 A-34 PIC S9(4)V9(1) COMP-3 VALUE 2.4.
       01 E-34 PIC $**9.99CR.
       01 A-35 PIC S9(1) COMP-3 VALUE -6.
       01 E-35 PIC $ZZ9.99+.
       01 A-36 PIC S9(7)V9(2) COMP-3 VALUE 0.00.
       01 E-36 PIC -$ZZ9.99 BLANK WHEN ZERO.
       01 A-37 PIC S9(2)V9(1) COMP-3 VALUE 9.2.
       01 E-37 PIC +$(3)9.99.
       01 A-38 PIC S9(1)V9(2) COMP-3 VALUE 7.24.
       01 E-38 PIC -$9(3).9.
       01 A-39 PIC S9(4) COMP-3 VALUE 41.
       01 E-39 PIC $**9.99CR.
       01 A-40 PIC S9(7)V9(1) COMP-3 VALUE 2.1.
       01 E-40 PIC $**9.99CR.
       01 A-41 PIC S9(2) COMP-3 VALUE 1.
       01 E-41 PIC +$**,**9.99.
       01 A-42 PIC S9(7)V9(3) COMP-3 VALUE 38986.293.
       01 E-42 PIC +$**,**9.99.
       01 A-43 PIC S9(4) COMP-3 VALUE 9999.
       01 E-43 PIC +$**,**9.99.
       01 A-44 PIC S9(2)V9(1) COMP-3 VALUE 0.3.
       01 E-44 PIC -$9(5).9.
       01 A-45 PIC S9(3)V9(3) COMP-3 VALUE -187.588.
       01 E-45 PIC -$9(4).9.
       01 A-46 PIC S9(5) COMP-3 VALUE 1.
       01 E-46 PIC +$**,**9.99.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDS04'.
      *TEST EDS0152
           MOVE A-0 TO E-0
           DISPLAY 'EDS0152 <' E-0 '>'.
      *TEST EDS0153
           MOVE A-1 TO E-1
           DISPLAY 'EDS0153 <' E-1 '>'.
      *TEST EDS0154
           MOVE A-2 TO E-2
           DISPLAY 'EDS0154 <' E-2 '>'.
      *TEST EDS0155
           MOVE A-3 TO E-3
           DISPLAY 'EDS0155 <' E-3 '>'.
      *TEST EDS0156
           MOVE A-4 TO E-4
           DISPLAY 'EDS0156 <' E-4 '>'.
      *TEST EDS0157
           MOVE A-5 TO E-5
           DISPLAY 'EDS0157 <' E-5 '>'.
      *TEST EDS0158
           MOVE A-6 TO E-6
           DISPLAY 'EDS0158 <' E-6 '>'.
      *TEST EDS0159
           MOVE A-7 TO E-7
           DISPLAY 'EDS0159 <' E-7 '>'.
      *TEST EDS0160
           MOVE A-8 TO E-8
           DISPLAY 'EDS0160 <' E-8 '>'.
      *TEST EDS0161
           MOVE A-9 TO E-9
           DISPLAY 'EDS0161 <' E-9 '>'.
      *TEST EDS0163
           MOVE A-10 TO E-10
           DISPLAY 'EDS0163 <' E-10 '>'.
      *TEST EDS0164
           MOVE A-11 TO E-11
           DISPLAY 'EDS0164 <' E-11 '>'.
      *TEST EDS0165
           MOVE A-12 TO E-12
           DISPLAY 'EDS0165 <' E-12 '>'.
      *TEST EDS0166
           MOVE A-13 TO E-13
           DISPLAY 'EDS0166 <' E-13 '>'.
      *TEST EDS0167
           MOVE A-14 TO E-14
           DISPLAY 'EDS0167 <' E-14 '>'.
      *TEST EDS0168
           MOVE A-15 TO E-15
           DISPLAY 'EDS0168 <' E-15 '>'.
      *TEST EDS0169
           MOVE A-16 TO E-16
           DISPLAY 'EDS0169 <' E-16 '>'.
      *TEST EDS0170
           MOVE A-17 TO E-17
           DISPLAY 'EDS0170 <' E-17 '>'.
      *TEST EDS0171
           MOVE A-18 TO E-18
           DISPLAY 'EDS0171 <' E-18 '>'.
      *TEST EDS0172
           MOVE A-19 TO E-19
           DISPLAY 'EDS0172 <' E-19 '>'.
      *TEST EDS0173
           MOVE A-20 TO E-20
           DISPLAY 'EDS0173 <' E-20 '>'.
      *TEST EDS0174
           MOVE A-21 TO E-21
           DISPLAY 'EDS0174 <' E-21 '>'.
      *TEST EDS0175
           MOVE A-22 TO E-22
           DISPLAY 'EDS0175 <' E-22 '>'.
      *TEST EDS0176
           MOVE A-23 TO E-23
           DISPLAY 'EDS0176 <' E-23 '>'.
      *TEST EDS0177
           MOVE A-24 TO E-24
           DISPLAY 'EDS0177 <' E-24 '>'.
      *TEST EDS0178
           MOVE A-25 TO E-25
           DISPLAY 'EDS0178 <' E-25 '>'.
      *TEST EDS0179
           MOVE A-26 TO E-26
           DISPLAY 'EDS0179 <' E-26 '>'.
      *TEST EDS0180
           MOVE A-27 TO E-27
           DISPLAY 'EDS0180 <' E-27 '>'.
      *TEST EDS0181
           MOVE A-28 TO E-28
           DISPLAY 'EDS0181 <' E-28 '>'.
      *TEST EDS0182
           MOVE A-29 TO E-29
           DISPLAY 'EDS0182 <' E-29 '>'.
      *TEST EDS0183
           MOVE A-30 TO E-30
           DISPLAY 'EDS0183 <' E-30 '>'.
      *TEST EDS0184
           MOVE A-31 TO E-31
           DISPLAY 'EDS0184 <' E-31 '>'.
      *TEST EDS0185
           MOVE A-32 TO E-32
           DISPLAY 'EDS0185 <' E-32 '>'.
      *TEST EDS0186
           MOVE A-33 TO E-33
           DISPLAY 'EDS0186 <' E-33 '>'.
      *TEST EDS0187
           MOVE A-34 TO E-34
           DISPLAY 'EDS0187 <' E-34 '>'.
      *TEST EDS0188
           MOVE A-35 TO E-35
           DISPLAY 'EDS0188 <' E-35 '>'.
      *TEST EDS0189
           MOVE A-36 TO E-36
           DISPLAY 'EDS0189 <' E-36 '>'.
      *TEST EDS0190
           MOVE A-37 TO E-37
           DISPLAY 'EDS0190 <' E-37 '>'.
      *TEST EDS0191
           MOVE A-38 TO E-38
           DISPLAY 'EDS0191 <' E-38 '>'.
      *TEST EDS0192
           MOVE A-39 TO E-39
           DISPLAY 'EDS0192 <' E-39 '>'.
      *TEST EDS0193
           MOVE A-40 TO E-40
           DISPLAY 'EDS0193 <' E-40 '>'.
      *TEST EDS0194
           MOVE A-41 TO E-41
           DISPLAY 'EDS0194 <' E-41 '>'.
      *TEST EDS0195
           MOVE A-42 TO E-42
           DISPLAY 'EDS0195 <' E-42 '>'.
      *TEST EDS0196
           MOVE A-43 TO E-43
           DISPLAY 'EDS0196 <' E-43 '>'.
      *TEST EDS0197
           MOVE A-44 TO E-44
           DISPLAY 'EDS0197 <' E-44 '>'.
      *TEST EDS0198
           MOVE A-45 TO E-45
           DISPLAY 'EDS0198 <' E-45 '>'.
      *TEST EDS0200
           MOVE A-46 TO E-46
           DISPLAY 'EDS0200 <' E-46 '>'.
      *ENDTESTS
           DISPLAY '*END KEDS04'
           STOP RUN.
