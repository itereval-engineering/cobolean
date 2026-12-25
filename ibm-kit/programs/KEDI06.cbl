       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDI06.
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
       01 A-0 PIC S9(7)V9(2) COMP-3 VALUE 7395259.25.
       01 E-0 PIC *,***.99.
       01 A-1 PIC S9(2)V9(3) COMP-3 VALUE 0.170.
       01 E-1 PIC ZZ,ZZZ.ZZCR.
       01 A-2 PIC S9(7)V9(2) COMP-3 VALUE 0.32.
       01 E-2 PIC $*,**9.99CR.
       01 A-3 PIC S9(4) COMP-3 VALUE -1108.
       01 E-3 PIC Z(5)9.
       01 A-4 PIC S9(6)V9(2) COMP-3 VALUE -9.00.
       01 E-4 PIC $ZZ,ZZ9.99.
       01 A-5 PIC S9(4)V9(2) COMP-3 VALUE 0.98.
       01 E-5 PIC ZZ,ZZ9.99DB.
       01 A-6 PIC S9(5)V9(3) COMP-3 VALUE 0.005.
       01 E-6 PIC ZZZ,ZZZ,ZZ9.
       01 A-7 PIC S9(4)V9(2) COMP-3 VALUE -1856.40.
       01 E-7 PIC +ZZ,ZZ9.9.
       01 A-8 PIC S9(2)V9(2) COMP-3 VALUE 0.20.
       01 E-8 PIC +(3)9.99.
       01 A-9 PIC S9(1) COMP-3 VALUE -5.
       01 E-9 PIC ZZ0ZZ9.
       01 A-10 PIC S9(5)V9(2) COMP-3 VALUE 0.72.
       01 E-10 PIC 9(5)CR.
       01 A-11 PIC S9(6)V9(2) COMP-3 VALUE 1.00.
       01 E-11 PIC Z(3)9.99+.
       01 A-12 PIC S9(3)V9(3) COMP-3 VALUE 562.903.
       01 E-12 PIC $(5)9.99.
       01 A-13 PIC S9(4)V9(2) COMP-3 VALUE 0.37.
       01 E-13 PIC *(2)**.**.
       01 A-14 PIC S9(7)V9(3) COMP-3 VALUE 0.397.
       01 E-14 PIC --,--9.99.
       01 A-15 PIC S9(7) COMP-3 VALUE -8101638.
       01 E-15 PIC 99/99/99.
       01 A-16 PIC S9(7)V9(2) COMP-3 VALUE 0.00.
       01 E-16 PIC $(2) BLANK WHEN ZERO.
       01 A-17 PIC S9(4)V9(2) COMP-3 VALUE 0.02.
       01 E-17 PIC ++,++9.
       01 A-18 PIC S9(6)V9(2) COMP-3 VALUE 932062.00.
       01 E-18 PIC 99/99/99.
       01 A-19 PIC S9(7)V9(2) COMP-3 VALUE -27.91.
       01 E-19 PIC Z(5)9.99+.
       01 A-20 PIC S9(7)V9(2) COMP-3 VALUE -0.01.
       01 E-20 PIC $(3)9.99.
       01 A-21 PIC S9(4)V9(1) COMP-3 VALUE 47.3.
       01 E-21 PIC ZZ,ZZZ.ZZCR.
       01 A-22 PIC S9(2)V9(2) COMP-3 VALUE 84.12.
       01 E-22 PIC 0Z(6)9.
       01 A-23 PIC S9(7) COMP-3 VALUE 7918499.
       01 E-23 PIC $$$,$$$.$$.
       01 A-24 PIC S9(3)V9(2) COMP-3 VALUE 7.20.
       01 E-24 PIC Z(2)9.99 BLANK WHEN ZERO.
       01 A-25 PIC S9(6)V9(1) COMP-3 VALUE 276837.3.
       01 E-25 PIC 9(5)CR.
       01 A-26 PIC S9(2)V9(3) COMP-3 VALUE 16.088.
       01 E-26 PIC $$,$$9.99.
       01 A-27 PIC S9(2)V9(3) COMP-3 VALUE 29.776.
       01 E-27 PIC ZZ,ZZ9.99DB.
       01 A-28 PIC S9(2)V9(3) COMP-3 VALUE 13.861.
       01 E-28 PIC 9(3)CR.
       01 A-29 PIC S9(5) COMP-3 VALUE 7.
       01 E-29 PIC ZZ,ZZ9.99DB.
       01 A-30 PIC S9(2) COMP-3 VALUE 55.
       01 E-30 PIC 9(3)CR.
       01 A-31 PIC S9(4)V9(3) COMP-3 VALUE 0.009.
       01 E-31 PIC BZZ9.9.
       01 A-32 PIC S9(6) COMP-3 VALUE -810.
       01 E-32 PIC +ZZ,ZZ9.9.
       01 A-33 PIC S9(2)V9(1) COMP-3 VALUE 0.3.
       01 E-33 PIC Z(5)9.99.
       01 A-34 PIC S9(1) COMP-3 VALUE -5.
       01 E-34 PIC -(6)9.99.
       01 A-35 PIC S9(2)V9(2) COMP-3 VALUE -0.83.
       01 E-35 PIC +ZZ,ZZ9.9.
       01 A-36 PIC S9(1)V9(3) COMP-3 VALUE -0.056.
       01 E-36 PIC Z(2)9.99.
       01 A-37 PIC S9(3)V9(2) COMP-3 VALUE 1.00.
       01 E-37 PIC +ZZ,ZZ9.9.
       01 A-38 PIC S9(6)V9(1) COMP-3 VALUE 24.6.
       01 E-38 PIC ZZ0ZZ9.
       01 A-39 PIC S9(2)V9(2) COMP-3 VALUE 0.03.
       01 E-39 PIC $(6).
       01 A-40 PIC S9(7)V9(1) COMP-3 VALUE 0.0.
       01 E-40 PIC 99/99/99 BLANK WHEN ZERO.
       01 A-41 PIC S9(2)V9(2) COMP-3 VALUE 96.12.
       01 E-41 PIC +9(6).9.
       01 A-42 PIC S9(6)V9(3) COMP-3 VALUE -853705.880.
       01 E-42 PIC ZZ0ZZ9.
       01 A-43 PIC S9(6) COMP-3 VALUE 5708.
       01 E-43 PIC Z(5)ZZ.ZZ.
       01 A-44 PIC S9(5)V9(1) COMP-3 VALUE 0.0.
       01 E-44 PIC $$$,$$$.$$ BLANK WHEN ZERO.
       01 A-45 PIC S9(2)V9(2) COMP-3 VALUE 99.99.
       01 E-45 PIC $*,**9.99CR.
       01 A-46 PIC S9(2)V9(3) COMP-3 VALUE 0.010.
       01 E-46 PIC $$$,$$$.$$.
       01 A-47 PIC S9(2)V9(1) COMP-3 VALUE 27.0.
       01 E-47 PIC ZZ,ZZ9.99DB.
       01 A-48 PIC S9(5)V9(1) COMP-3 VALUE 5.2.
       01 E-48 PIC Z(3)9B-.
       01 A-49 PIC S9(6)V9(3) COMP-3 VALUE -9594.251.
       01 E-49 PIC $$$,$$$.$$ BLANK WHEN ZERO.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDI06'.
      *TEST EDI0258
           MOVE A-0 TO E-0
           DISPLAY 'EDI0258 <' E-0 '>'.
      *TEST EDI0259
           MOVE A-1 TO E-1
           DISPLAY 'EDI0259 <' E-1 '>'.
      *TEST EDI0260
           MOVE A-2 TO E-2
           DISPLAY 'EDI0260 <' E-2 '>'.
      *TEST EDI0261
           MOVE A-3 TO E-3
           DISPLAY 'EDI0261 <' E-3 '>'.
      *TEST EDI0262
           MOVE A-4 TO E-4
           DISPLAY 'EDI0262 <' E-4 '>'.
      *TEST EDI0263
           MOVE A-5 TO E-5
           DISPLAY 'EDI0263 <' E-5 '>'.
      *TEST EDI0264
           MOVE A-6 TO E-6
           DISPLAY 'EDI0264 <' E-6 '>'.
      *TEST EDI0265
           MOVE A-7 TO E-7
           DISPLAY 'EDI0265 <' E-7 '>'.
      *TEST EDI0266
           MOVE A-8 TO E-8
           DISPLAY 'EDI0266 <' E-8 '>'.
      *TEST EDI0267
           MOVE A-9 TO E-9
           DISPLAY 'EDI0267 <' E-9 '>'.
      *TEST EDI0268
           MOVE A-10 TO E-10
           DISPLAY 'EDI0268 <' E-10 '>'.
      *TEST EDI0269
           MOVE A-11 TO E-11
           DISPLAY 'EDI0269 <' E-11 '>'.
      *TEST EDI0270
           MOVE A-12 TO E-12
           DISPLAY 'EDI0270 <' E-12 '>'.
      *TEST EDI0271
           MOVE A-13 TO E-13
           DISPLAY 'EDI0271 <' E-13 '>'.
      *TEST EDI0272
           MOVE A-14 TO E-14
           DISPLAY 'EDI0272 <' E-14 '>'.
      *TEST EDI0273
           MOVE A-15 TO E-15
           DISPLAY 'EDI0273 <' E-15 '>'.
      *TEST EDI0274
           MOVE A-16 TO E-16
           DISPLAY 'EDI0274 <' E-16 '>'.
      *TEST EDI0275
           MOVE A-17 TO E-17
           DISPLAY 'EDI0275 <' E-17 '>'.
      *TEST EDI0276
           MOVE A-18 TO E-18
           DISPLAY 'EDI0276 <' E-18 '>'.
      *TEST EDI0277
           MOVE A-19 TO E-19
           DISPLAY 'EDI0277 <' E-19 '>'.
      *TEST EDI0278
           MOVE A-20 TO E-20
           DISPLAY 'EDI0278 <' E-20 '>'.
      *TEST EDI0279
           MOVE A-21 TO E-21
           DISPLAY 'EDI0279 <' E-21 '>'.
      *TEST EDI0280
           MOVE A-22 TO E-22
           DISPLAY 'EDI0280 <' E-22 '>'.
      *TEST EDI0281
           MOVE A-23 TO E-23
           DISPLAY 'EDI0281 <' E-23 '>'.
      *TEST EDI0282
           MOVE A-24 TO E-24
           DISPLAY 'EDI0282 <' E-24 '>'.
      *TEST EDI0283
           MOVE A-25 TO E-25
           DISPLAY 'EDI0283 <' E-25 '>'.
      *TEST EDI0284
           MOVE A-26 TO E-26
           DISPLAY 'EDI0284 <' E-26 '>'.
      *TEST EDI0285
           MOVE A-27 TO E-27
           DISPLAY 'EDI0285 <' E-27 '>'.
      *TEST EDI0286
           MOVE A-28 TO E-28
           DISPLAY 'EDI0286 <' E-28 '>'.
      *TEST EDI0287
           MOVE A-29 TO E-29
           DISPLAY 'EDI0287 <' E-29 '>'.
      *TEST EDI0288
           MOVE A-30 TO E-30
           DISPLAY 'EDI0288 <' E-30 '>'.
      *TEST EDI0289
           MOVE A-31 TO E-31
           DISPLAY 'EDI0289 <' E-31 '>'.
      *TEST EDI0290
           MOVE A-32 TO E-32
           DISPLAY 'EDI0290 <' E-32 '>'.
      *TEST EDI0291
           MOVE A-33 TO E-33
           DISPLAY 'EDI0291 <' E-33 '>'.
      *TEST EDI0292
           MOVE A-34 TO E-34
           DISPLAY 'EDI0292 <' E-34 '>'.
      *TEST EDI0293
           MOVE A-35 TO E-35
           DISPLAY 'EDI0293 <' E-35 '>'.
      *TEST EDI0294
           MOVE A-36 TO E-36
           DISPLAY 'EDI0294 <' E-36 '>'.
      *TEST EDI0295
           MOVE A-37 TO E-37
           DISPLAY 'EDI0295 <' E-37 '>'.
      *TEST EDI0296
           MOVE A-38 TO E-38
           DISPLAY 'EDI0296 <' E-38 '>'.
      *TEST EDI0297
           MOVE A-39 TO E-39
           DISPLAY 'EDI0297 <' E-39 '>'.
      *TEST EDI0298
           MOVE A-40 TO E-40
           DISPLAY 'EDI0298 <' E-40 '>'.
      *TEST EDI0299
           MOVE A-41 TO E-41
           DISPLAY 'EDI0299 <' E-41 '>'.
      *TEST EDI0300
           MOVE A-42 TO E-42
           DISPLAY 'EDI0300 <' E-42 '>'.
      *TEST EDI0301
           MOVE A-43 TO E-43
           DISPLAY 'EDI0301 <' E-43 '>'.
      *TEST EDI0302
           MOVE A-44 TO E-44
           DISPLAY 'EDI0302 <' E-44 '>'.
      *TEST EDI0303
           MOVE A-45 TO E-45
           DISPLAY 'EDI0303 <' E-45 '>'.
      *TEST EDI0304
           MOVE A-46 TO E-46
           DISPLAY 'EDI0304 <' E-46 '>'.
      *TEST EDI0305
           MOVE A-47 TO E-47
           DISPLAY 'EDI0305 <' E-47 '>'.
      *TEST EDI0306
           MOVE A-48 TO E-48
           DISPLAY 'EDI0306 <' E-48 '>'.
      *TEST EDI0307
           MOVE A-49 TO E-49
           DISPLAY 'EDI0307 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDI06'
           STOP RUN.
