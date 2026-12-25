       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDI04.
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
       01 A-0 PIC S9(3)V9(3) COMP-3 VALUE 0.999.
       01 E-0 PIC ZZ0ZZ9 BLANK WHEN ZERO.
       01 A-1 PIC S9(5)V9(3) COMP-3 VALUE 88973.432.
       01 E-1 PIC ZZB9/9.
       01 A-2 PIC S9(6)V9(2) COMP-3 VALUE 69817.83.
       01 E-2 PIC Z(6)9.99.
       01 A-3 PIC S9(7)V9(1) COMP-3 VALUE 3063763.6.
       01 E-3 PIC ZZZ,ZZZ,ZZ9.
       01 A-4 PIC S9(2)V9(1) COMP-3 VALUE 0.2.
       01 E-4 PIC Z(6)9B- BLANK WHEN ZERO.
       01 A-5 PIC S9(7)V9(2) COMP-3 VALUE 5332926.63.
       01 E-5 PIC Z,ZZZ BLANK WHEN ZERO.
       01 A-6 PIC S9(2)V9(2) COMP-3 VALUE -0.01.
       01 E-6 PIC ZZ,ZZZ.ZZCR.
       01 A-7 PIC S9(7)V9(3) COMP-3 VALUE -0.009.
       01 E-7 PIC ****.
       01 A-8 PIC S9(5)V9(1) COMP-3 VALUE 0.7.
       01 E-8 PIC $$,$$9.99.
       01 A-9 PIC S9(4)V9(1) COMP-3 VALUE 4201.2.
       01 E-9 PIC +(4)9.99.
       01 A-10 PIC S9(7)V9(2) COMP-3 VALUE -0.06.
       01 E-10 PIC Z(2)9.99CR BLANK WHEN ZERO.
       01 A-11 PIC S9(3)V9(3) COMP-3 VALUE 218.794.
       01 E-11 PIC Z(3)9.99CR.
       01 A-12 PIC S9(6) COMP-3 VALUE 281181.
       01 E-12 PIC $$$,$$$.$$.
       01 A-13 PIC S9(5) COMP-3 VALUE -92.
       01 E-13 PIC $ZZ,ZZ9.99.
       01 A-14 PIC S9(5) COMP-3 VALUE 55810.
       01 E-14 PIC +9(2).9.
       01 A-15 PIC S9(6)V9(3) COMP-3 VALUE -737702.201.
       01 E-15 PIC 0Z(6)9.
       01 A-16 PIC S9(2) COMP-3 VALUE 40.
       01 E-16 PIC -(5)9.99.
       01 A-17 PIC S9(3)V9(3) COMP-3 VALUE 0.002.
       01 E-17 PIC ++,++9 BLANK WHEN ZERO.
       01 A-18 PIC S9(2)V9(2) COMP-3 VALUE 0.01.
       01 E-18 PIC 9(3)CR.
       01 A-19 PIC S9(7) COMP-3 VALUE 1000000.
       01 E-19 PIC $(5).
       01 A-20 PIC S9(1)V9(1) COMP-3 VALUE 0.0.
       01 E-20 PIC ZZ,ZZ9.99DB.
       01 A-21 PIC S9(6) COMP-3 VALUE -83.
       01 E-21 PIC **,***,**9.99-.
       01 A-22 PIC S9(2)V9(3) COMP-3 VALUE 0.001.
       01 E-22 PIC ZZ0ZZ9.
       01 A-23 PIC S9(6) COMP-3 VALUE -1411.
       01 E-23 PIC --,--9.99.
       01 A-24 PIC S9(6)V9(3) COMP-3 VALUE 0.006.
       01 E-24 PIC 9(3)CR.
       01 A-25 PIC S9(7)V9(1) COMP-3 VALUE 6397705.0.
       01 E-25 PIC --,---.--.
       01 A-26 PIC S9(5)V9(2) COMP-3 VALUE 83193.82.
       01 E-26 PIC +(3)9.99.
       01 A-27 PIC S9(1)V9(2) COMP-3 VALUE 8.46.
       01 E-27 PIC +ZZ,ZZ9.9.
       01 A-28 PIC S9(6)V9(3) COMP-3 VALUE 0.004.
       01 E-28 PIC **,***,**9.99-.
       01 A-29 PIC S9(6)V9(1) COMP-3 VALUE -1268.5.
       01 E-29 PIC $*,**9.99CR.
       01 A-30 PIC S9(4)V9(2) COMP-3 VALUE 9425.99.
       01 E-30 PIC $(5)9.99.
       01 A-31 PIC S9(5)V9(2) COMP-3 VALUE -8939.30.
       01 E-31 PIC Z(3).99.
       01 A-32 PIC S9(4) COMP-3 VALUE 1000.
       01 E-32 PIC **,***,**9.99-.
       01 A-33 PIC S9(2) COMP-3 VALUE 4.
       01 E-33 PIC **,***,**9.99-.
       01 A-34 PIC S9(4)V9(2) COMP-3 VALUE 0.51.
       01 E-34 PIC 9(3)CR.
       01 A-35 PIC S9(4)V9(1) COMP-3 VALUE 4412.2.
       01 E-35 PIC ZZ,ZZ9.99DB.
       01 A-36 PIC S9(7)V9(2) COMP-3 VALUE 7100613.23.
       01 E-36 PIC +9(2).9.
       01 A-37 PIC S9(5)V9(2) COMP-3 VALUE -0.03.
       01 E-37 PIC ZZ0ZZ9.
       01 A-38 PIC S9(5) COMP-3 VALUE -51426.
       01 E-38 PIC ++,++9.
       01 A-39 PIC S9(7)V9(2) COMP-3 VALUE 6281703.25.
       01 E-39 PIC **,***,**9.99-.
       01 A-40 PIC S9(7)V9(2) COMP-3 VALUE -4552500.66.
       01 E-40 PIC -(4)9.99.
       01 A-41 PIC S9(4)V9(3) COMP-3 VALUE 86.074.
       01 E-41 PIC **,***,**9.99-.
       01 A-42 PIC S9(6)V9(1) COMP-3 VALUE 189979.0.
       01 E-42 PIC $$,$$9.99.
       01 A-43 PIC S9(3)V9(2) COMP-3 VALUE 0.00.
       01 E-43 PIC +(3)9.99 BLANK WHEN ZERO.
       01 A-44 PIC S9(4)V9(2) COMP-3 VALUE 0.09.
       01 E-44 PIC Z(4)ZZ.ZZ.
       01 A-45 PIC S9(1)V9(3) COMP-3 VALUE 0.000.
       01 E-45 PIC ++,++9 BLANK WHEN ZERO.
       01 A-46 PIC S9(3)V9(2) COMP-3 VALUE 168.78.
       01 E-46 PIC +(6)9.99.
       01 A-47 PIC S9(5)V9(2) COMP-3 VALUE 99999.99.
       01 E-47 PIC +9(2).9.
       01 A-48 PIC S9(2) COMP-3 VALUE -37.
       01 E-48 PIC ZZ0ZZ9.
       01 A-49 PIC S9(3)V9(1) COMP-3 VALUE 0.5.
       01 E-49 PIC Z(4).99.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDI04'.
      *TEST EDI0156
           MOVE A-0 TO E-0
           DISPLAY 'EDI0156 <' E-0 '>'.
      *TEST EDI0157
           MOVE A-1 TO E-1
           DISPLAY 'EDI0157 <' E-1 '>'.
      *TEST EDI0158
           MOVE A-2 TO E-2
           DISPLAY 'EDI0158 <' E-2 '>'.
      *TEST EDI0159
           MOVE A-3 TO E-3
           DISPLAY 'EDI0159 <' E-3 '>'.
      *TEST EDI0160
           MOVE A-4 TO E-4
           DISPLAY 'EDI0160 <' E-4 '>'.
      *TEST EDI0161
           MOVE A-5 TO E-5
           DISPLAY 'EDI0161 <' E-5 '>'.
      *TEST EDI0162
           MOVE A-6 TO E-6
           DISPLAY 'EDI0162 <' E-6 '>'.
      *TEST EDI0163
           MOVE A-7 TO E-7
           DISPLAY 'EDI0163 <' E-7 '>'.
      *TEST EDI0164
           MOVE A-8 TO E-8
           DISPLAY 'EDI0164 <' E-8 '>'.
      *TEST EDI0165
           MOVE A-9 TO E-9
           DISPLAY 'EDI0165 <' E-9 '>'.
      *TEST EDI0168
           MOVE A-10 TO E-10
           DISPLAY 'EDI0168 <' E-10 '>'.
      *TEST EDI0169
           MOVE A-11 TO E-11
           DISPLAY 'EDI0169 <' E-11 '>'.
      *TEST EDI0170
           MOVE A-12 TO E-12
           DISPLAY 'EDI0170 <' E-12 '>'.
      *TEST EDI0171
           MOVE A-13 TO E-13
           DISPLAY 'EDI0171 <' E-13 '>'.
      *TEST EDI0172
           MOVE A-14 TO E-14
           DISPLAY 'EDI0172 <' E-14 '>'.
      *TEST EDI0173
           MOVE A-15 TO E-15
           DISPLAY 'EDI0173 <' E-15 '>'.
      *TEST EDI0174
           MOVE A-16 TO E-16
           DISPLAY 'EDI0174 <' E-16 '>'.
      *TEST EDI0175
           MOVE A-17 TO E-17
           DISPLAY 'EDI0175 <' E-17 '>'.
      *TEST EDI0176
           MOVE A-18 TO E-18
           DISPLAY 'EDI0176 <' E-18 '>'.
      *TEST EDI0177
           MOVE A-19 TO E-19
           DISPLAY 'EDI0177 <' E-19 '>'.
      *TEST EDI0178
           MOVE A-20 TO E-20
           DISPLAY 'EDI0178 <' E-20 '>'.
      *TEST EDI0179
           MOVE A-21 TO E-21
           DISPLAY 'EDI0179 <' E-21 '>'.
      *TEST EDI0180
           MOVE A-22 TO E-22
           DISPLAY 'EDI0180 <' E-22 '>'.
      *TEST EDI0181
           MOVE A-23 TO E-23
           DISPLAY 'EDI0181 <' E-23 '>'.
      *TEST EDI0182
           MOVE A-24 TO E-24
           DISPLAY 'EDI0182 <' E-24 '>'.
      *TEST EDI0183
           MOVE A-25 TO E-25
           DISPLAY 'EDI0183 <' E-25 '>'.
      *TEST EDI0184
           MOVE A-26 TO E-26
           DISPLAY 'EDI0184 <' E-26 '>'.
      *TEST EDI0185
           MOVE A-27 TO E-27
           DISPLAY 'EDI0185 <' E-27 '>'.
      *TEST EDI0186
           MOVE A-28 TO E-28
           DISPLAY 'EDI0186 <' E-28 '>'.
      *TEST EDI0187
           MOVE A-29 TO E-29
           DISPLAY 'EDI0187 <' E-29 '>'.
      *TEST EDI0188
           MOVE A-30 TO E-30
           DISPLAY 'EDI0188 <' E-30 '>'.
      *TEST EDI0189
           MOVE A-31 TO E-31
           DISPLAY 'EDI0189 <' E-31 '>'.
      *TEST EDI0190
           MOVE A-32 TO E-32
           DISPLAY 'EDI0190 <' E-32 '>'.
      *TEST EDI0191
           MOVE A-33 TO E-33
           DISPLAY 'EDI0191 <' E-33 '>'.
      *TEST EDI0192
           MOVE A-34 TO E-34
           DISPLAY 'EDI0192 <' E-34 '>'.
      *TEST EDI0193
           MOVE A-35 TO E-35
           DISPLAY 'EDI0193 <' E-35 '>'.
      *TEST EDI0194
           MOVE A-36 TO E-36
           DISPLAY 'EDI0194 <' E-36 '>'.
      *TEST EDI0195
           MOVE A-37 TO E-37
           DISPLAY 'EDI0195 <' E-37 '>'.
      *TEST EDI0196
           MOVE A-38 TO E-38
           DISPLAY 'EDI0196 <' E-38 '>'.
      *TEST EDI0197
           MOVE A-39 TO E-39
           DISPLAY 'EDI0197 <' E-39 '>'.
      *TEST EDI0198
           MOVE A-40 TO E-40
           DISPLAY 'EDI0198 <' E-40 '>'.
      *TEST EDI0199
           MOVE A-41 TO E-41
           DISPLAY 'EDI0199 <' E-41 '>'.
      *TEST EDI0200
           MOVE A-42 TO E-42
           DISPLAY 'EDI0200 <' E-42 '>'.
      *TEST EDI0201
           MOVE A-43 TO E-43
           DISPLAY 'EDI0201 <' E-43 '>'.
      *TEST EDI0202
           MOVE A-44 TO E-44
           DISPLAY 'EDI0202 <' E-44 '>'.
      *TEST EDI0203
           MOVE A-45 TO E-45
           DISPLAY 'EDI0203 <' E-45 '>'.
      *TEST EDI0204
           MOVE A-46 TO E-46
           DISPLAY 'EDI0204 <' E-46 '>'.
      *TEST EDI0205
           MOVE A-47 TO E-47
           DISPLAY 'EDI0205 <' E-47 '>'.
      *TEST EDI0206
           MOVE A-48 TO E-48
           DISPLAY 'EDI0206 <' E-48 '>'.
      *TEST EDI0207
           MOVE A-49 TO E-49
           DISPLAY 'EDI0207 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDI04'
           STOP RUN.
