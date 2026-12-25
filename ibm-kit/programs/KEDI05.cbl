       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDI05.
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
       01 A-0 PIC S9(7)V9(3) COMP-3 VALUE -9099.640.
       01 E-0 PIC Z(4)ZZ.ZZ.
       01 A-1 PIC S9(7)V9(3) COMP-3 VALUE -1763975.085.
       01 E-1 PIC 99/99/99.
       01 A-2 PIC S9(4)V9(1) COMP-3 VALUE 4.6.
       01 E-2 PIC 99/99/99.
       01 A-3 PIC S9(4)V9(2) COMP-3 VALUE 0.04.
       01 E-3 PIC +(4)9.99.
       01 A-4 PIC S9(1)V9(2) COMP-3 VALUE 5.56.
       01 E-4 PIC +(3).
       01 A-5 PIC S9(2)V9(2) COMP-3 VALUE 0.14.
       01 E-5 PIC +(3)9.99.
       01 A-6 PIC S9(7)V9(1) COMP-3 VALUE 4247171.5.
       01 E-6 PIC Z(6)ZZ.ZZ.
       01 A-7 PIC S9(3)V9(3) COMP-3 VALUE 0.000.
       01 E-7 PIC **,***,**9.99-.
       01 A-8 PIC S9(7)V9(2) COMP-3 VALUE 7.44.
       01 E-8 PIC $ZZ,ZZ9.99 BLANK WHEN ZERO.
       01 A-9 PIC S9(4)V9(1) COMP-3 VALUE -545.1.
       01 E-9 PIC Z(5)9.99CR.
       01 A-10 PIC S9(7)V9(2) COMP-3 VALUE -0.57.
       01 E-10 PIC Z(5)ZZ.ZZ.
       01 A-11 PIC S9(5)V9(3) COMP-3 VALUE -0.002.
       01 E-11 PIC BZZ9.9.
       01 A-12 PIC S9(2)V9(2) COMP-3 VALUE -17.46.
       01 E-12 PIC 0Z(6)9.
       01 A-13 PIC S9(4)V9(3) COMP-3 VALUE 735.272.
       01 E-13 PIC 9(5).99.
       01 A-14 PIC S9(7)V9(2) COMP-3 VALUE 7338.03.
       01 E-14 PIC -9(6).
       01 A-15 PIC S9(6)V9(3) COMP-3 VALUE 999999.999.
       01 E-15 PIC 0Z(5)9.
       01 A-16 PIC S9(1)V9(2) COMP-3 VALUE -0.01.
       01 E-16 PIC 99/99/99.
       01 A-17 PIC S9(1)V9(1) COMP-3 VALUE -4.1.
       01 E-17 PIC ++,++9.
       01 A-18 PIC S9(7)V9(2) COMP-3 VALUE -0.07.
       01 E-18 PIC +(3)9.99.
       01 A-19 PIC S9(4)V9(3) COMP-3 VALUE 9999.999.
       01 E-19 PIC $*,**9.99CR.
       01 A-20 PIC S9(1)V9(3) COMP-3 VALUE 0.063.
       01 E-20 PIC $ZZ,ZZ9.99.
       01 A-21 PIC S9(4)V9(3) COMP-3 VALUE 3128.374.
       01 E-21 PIC Z(5).99.
       01 A-22 PIC S9(7) COMP-3 VALUE 1.
       01 E-22 PIC Z(3)9B-.
       01 A-23 PIC S9(7)V9(2) COMP-3 VALUE 1.65.
       01 E-23 PIC 99/99/99.
       01 A-24 PIC S9(5)V9(1) COMP-3 VALUE 0.0.
       01 E-24 PIC *(6)**.**.
       01 A-25 PIC S9(1)V9(2) COMP-3 VALUE 0.09.
       01 E-25 PIC --,--9.99.
       01 A-26 PIC S9(3)V9(1) COMP-3 VALUE -298.1.
       01 E-26 PIC Z(6)9.99-.
       01 A-27 PIC S9(2)V9(2) COMP-3 VALUE 99.99.
       01 E-27 PIC $$,$$9.99.
       01 A-28 PIC S9(7)V9(1) COMP-3 VALUE 0.0.
       01 E-28 PIC *,***.99.
       01 A-29 PIC S9(5)V9(2) COMP-3 VALUE 34.18.
       01 E-29 PIC $ZZ,ZZ9.99.
       01 A-30 PIC S9(5)V9(1) COMP-3 VALUE 40472.0.
       01 E-30 PIC 99/99/99.
       01 A-31 PIC S9(2)V9(1) COMP-3 VALUE -11.5.
       01 E-31 PIC $(6)9.99 BLANK WHEN ZERO.
       01 A-32 PIC S9(1) COMP-3 VALUE 9.
       01 E-32 PIC 9B99B99.
       01 A-33 PIC S9(5)V9(3) COMP-3 VALUE 0.009.
       01 E-33 PIC $$$,$$$.$$.
       01 A-34 PIC S9(3)V9(3) COMP-3 VALUE 821.381.
       01 E-34 PIC Z(6).99.
       01 A-35 PIC S9(6)V9(2) COMP-3 VALUE 262.36.
       01 E-35 PIC --,---.--.
       01 A-36 PIC S9(3)V9(2) COMP-3 VALUE -7.94.
       01 E-36 PIC Z(4)9.99.
       01 A-37 PIC S9(3)V9(1) COMP-3 VALUE 0.0.
       01 E-37 PIC *,***.99.
       01 A-38 PIC S9(6)V9(1) COMP-3 VALUE 851153.8.
       01 E-38 PIC $ZZ,ZZ9.99.
       01 A-39 PIC S9(6) COMP-3 VALUE 755196.
       01 E-39 PIC ZZ,ZZZ.ZZCR.
       01 A-40 PIC S9(4)V9(3) COMP-3 VALUE -4218.482.
       01 E-40 PIC Z(5)9B-.
       01 A-41 PIC S9(7)V9(3) COMP-3 VALUE 85996.058.
       01 E-41 PIC +9(3).9.
       01 A-42 PIC S9(6)V9(3) COMP-3 VALUE -0.001.
       01 E-42 PIC 99/99/99.
       01 A-43 PIC S9(2)V9(1) COMP-3 VALUE 0.0.
       01 E-43 PIC **,***,**9.99-.
       01 A-44 PIC S9(3)V9(2) COMP-3 VALUE 63.56.
       01 E-44 PIC **,***,**9.99-.
       01 A-45 PIC S9(4)V9(1) COMP-3 VALUE 0.7.
       01 E-45 PIC ZZB9/9.
       01 A-46 PIC S9(2)V9(2) COMP-3 VALUE 0.00.
       01 E-46 PIC 9(3).99 BLANK WHEN ZERO.
       01 A-47 PIC S9(6)V9(1) COMP-3 VALUE -0.6.
       01 E-47 PIC $(6).
       01 A-48 PIC S9(4)V9(2) COMP-3 VALUE 0.00.
       01 E-48 PIC ZZ0ZZ9 BLANK WHEN ZERO.
       01 A-49 PIC S9(4) COMP-3 VALUE 9.
       01 E-49 PIC Z(2)9.99-.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDI05'.
      *TEST EDI0208
           MOVE A-0 TO E-0
           DISPLAY 'EDI0208 <' E-0 '>'.
      *TEST EDI0209
           MOVE A-1 TO E-1
           DISPLAY 'EDI0209 <' E-1 '>'.
      *TEST EDI0210
           MOVE A-2 TO E-2
           DISPLAY 'EDI0210 <' E-2 '>'.
      *TEST EDI0211
           MOVE A-3 TO E-3
           DISPLAY 'EDI0211 <' E-3 '>'.
      *TEST EDI0212
           MOVE A-4 TO E-4
           DISPLAY 'EDI0212 <' E-4 '>'.
      *TEST EDI0213
           MOVE A-5 TO E-5
           DISPLAY 'EDI0213 <' E-5 '>'.
      *TEST EDI0214
           MOVE A-6 TO E-6
           DISPLAY 'EDI0214 <' E-6 '>'.
      *TEST EDI0215
           MOVE A-7 TO E-7
           DISPLAY 'EDI0215 <' E-7 '>'.
      *TEST EDI0216
           MOVE A-8 TO E-8
           DISPLAY 'EDI0216 <' E-8 '>'.
      *TEST EDI0217
           MOVE A-9 TO E-9
           DISPLAY 'EDI0217 <' E-9 '>'.
      *TEST EDI0218
           MOVE A-10 TO E-10
           DISPLAY 'EDI0218 <' E-10 '>'.
      *TEST EDI0219
           MOVE A-11 TO E-11
           DISPLAY 'EDI0219 <' E-11 '>'.
      *TEST EDI0220
           MOVE A-12 TO E-12
           DISPLAY 'EDI0220 <' E-12 '>'.
      *TEST EDI0221
           MOVE A-13 TO E-13
           DISPLAY 'EDI0221 <' E-13 '>'.
      *TEST EDI0222
           MOVE A-14 TO E-14
           DISPLAY 'EDI0222 <' E-14 '>'.
      *TEST EDI0223
           MOVE A-15 TO E-15
           DISPLAY 'EDI0223 <' E-15 '>'.
      *TEST EDI0224
           MOVE A-16 TO E-16
           DISPLAY 'EDI0224 <' E-16 '>'.
      *TEST EDI0225
           MOVE A-17 TO E-17
           DISPLAY 'EDI0225 <' E-17 '>'.
      *TEST EDI0226
           MOVE A-18 TO E-18
           DISPLAY 'EDI0226 <' E-18 '>'.
      *TEST EDI0227
           MOVE A-19 TO E-19
           DISPLAY 'EDI0227 <' E-19 '>'.
      *TEST EDI0228
           MOVE A-20 TO E-20
           DISPLAY 'EDI0228 <' E-20 '>'.
      *TEST EDI0229
           MOVE A-21 TO E-21
           DISPLAY 'EDI0229 <' E-21 '>'.
      *TEST EDI0230
           MOVE A-22 TO E-22
           DISPLAY 'EDI0230 <' E-22 '>'.
      *TEST EDI0231
           MOVE A-23 TO E-23
           DISPLAY 'EDI0231 <' E-23 '>'.
      *TEST EDI0232
           MOVE A-24 TO E-24
           DISPLAY 'EDI0232 <' E-24 '>'.
      *TEST EDI0233
           MOVE A-25 TO E-25
           DISPLAY 'EDI0233 <' E-25 '>'.
      *TEST EDI0234
           MOVE A-26 TO E-26
           DISPLAY 'EDI0234 <' E-26 '>'.
      *TEST EDI0235
           MOVE A-27 TO E-27
           DISPLAY 'EDI0235 <' E-27 '>'.
      *TEST EDI0236
           MOVE A-28 TO E-28
           DISPLAY 'EDI0236 <' E-28 '>'.
      *TEST EDI0237
           MOVE A-29 TO E-29
           DISPLAY 'EDI0237 <' E-29 '>'.
      *TEST EDI0238
           MOVE A-30 TO E-30
           DISPLAY 'EDI0238 <' E-30 '>'.
      *TEST EDI0239
           MOVE A-31 TO E-31
           DISPLAY 'EDI0239 <' E-31 '>'.
      *TEST EDI0240
           MOVE A-32 TO E-32
           DISPLAY 'EDI0240 <' E-32 '>'.
      *TEST EDI0241
           MOVE A-33 TO E-33
           DISPLAY 'EDI0241 <' E-33 '>'.
      *TEST EDI0242
           MOVE A-34 TO E-34
           DISPLAY 'EDI0242 <' E-34 '>'.
      *TEST EDI0243
           MOVE A-35 TO E-35
           DISPLAY 'EDI0243 <' E-35 '>'.
      *TEST EDI0244
           MOVE A-36 TO E-36
           DISPLAY 'EDI0244 <' E-36 '>'.
      *TEST EDI0245
           MOVE A-37 TO E-37
           DISPLAY 'EDI0245 <' E-37 '>'.
      *TEST EDI0246
           MOVE A-38 TO E-38
           DISPLAY 'EDI0246 <' E-38 '>'.
      *TEST EDI0247
           MOVE A-39 TO E-39
           DISPLAY 'EDI0247 <' E-39 '>'.
      *TEST EDI0248
           MOVE A-40 TO E-40
           DISPLAY 'EDI0248 <' E-40 '>'.
      *TEST EDI0249
           MOVE A-41 TO E-41
           DISPLAY 'EDI0249 <' E-41 '>'.
      *TEST EDI0250
           MOVE A-42 TO E-42
           DISPLAY 'EDI0250 <' E-42 '>'.
      *TEST EDI0251
           MOVE A-43 TO E-43
           DISPLAY 'EDI0251 <' E-43 '>'.
      *TEST EDI0252
           MOVE A-44 TO E-44
           DISPLAY 'EDI0252 <' E-44 '>'.
      *TEST EDI0253
           MOVE A-45 TO E-45
           DISPLAY 'EDI0253 <' E-45 '>'.
      *TEST EDI0254
           MOVE A-46 TO E-46
           DISPLAY 'EDI0254 <' E-46 '>'.
      *TEST EDI0255
           MOVE A-47 TO E-47
           DISPLAY 'EDI0255 <' E-47 '>'.
      *TEST EDI0256
           MOVE A-48 TO E-48
           DISPLAY 'EDI0256 <' E-48 '>'.
      *TEST EDI0257
           MOVE A-49 TO E-49
           DISPLAY 'EDI0257 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDI05'
           STOP RUN.
