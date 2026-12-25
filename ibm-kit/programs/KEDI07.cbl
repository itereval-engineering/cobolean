       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDI07.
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
       01 A-0 PIC S9(2)V9(1) COMP-3 VALUE -76.4.
       01 E-0 PIC +(2).
       01 A-1 PIC S9(4)V9(2) COMP-3 VALUE 0.00.
       01 E-1 PIC +9(5).9.
       01 A-2 PIC S9(5) COMP-3 VALUE -99839.
       01 E-2 PIC -(2)9.99.
       01 A-3 PIC S9(5) COMP-3 VALUE -33560.
       01 E-3 PIC +9(2).9.
       01 A-4 PIC S9(6)V9(2) COMP-3 VALUE -108284.93.
       01 E-4 PIC ZZB9/9.
       01 A-5 PIC S9(4)V9(3) COMP-3 VALUE 0.050.
       01 E-5 PIC Z(6)9.
       01 A-6 PIC S9(5)V9(2) COMP-3 VALUE 0.65.
       01 E-6 PIC ZZ0ZZ9.
       01 A-7 PIC S9(3)V9(2) COMP-3 VALUE -5.77.
       01 E-7 PIC Z(2).99.
       01 A-8 PIC S9(2)V9(1) COMP-3 VALUE -9.9.
       01 E-8 PIC *(3)**.**.
       01 A-9 PIC S9(5)V9(1) COMP-3 VALUE 99999.9.
       01 E-9 PIC +ZZ,ZZ9.9.
       01 A-10 PIC S9(7) COMP-3 VALUE -2.
       01 E-10 PIC Z(3)9B-.
       01 A-11 PIC S9(2) COMP-3 VALUE 48.
       01 E-11 PIC +9(6).9.
       01 A-12 PIC S9(7)V9(2) COMP-3 VALUE 0.03.
       01 E-12 PIC Z(6)ZZ.ZZ.
       01 A-13 PIC S9(7)V9(1) COMP-3 VALUE 42.8.
       01 E-13 PIC ++,++9.
       01 A-14 PIC S9(3)V9(3) COMP-3 VALUE 0.001.
       01 E-14 PIC --,---.--.
       01 A-15 PIC S9(4)V9(3) COMP-3 VALUE -2659.105.
       01 E-15 PIC 9(2)CR.
       01 A-16 PIC S9(4)V9(2) COMP-3 VALUE 9.30.
       01 E-16 PIC **,***,**9.99-.
       01 A-17 PIC S9(1)V9(3) COMP-3 VALUE -2.794.
       01 E-17 PIC --,--9.99.
       01 A-18 PIC S9(6)V9(1) COMP-3 VALUE -373610.9.
       01 E-18 PIC --,--9.99.
       01 A-19 PIC S9(2)V9(3) COMP-3 VALUE 33.871.
       01 E-19 PIC --,---.--.
       01 A-20 PIC S9(2) COMP-3 VALUE 8.
       01 E-20 PIC **,***,**9.99-.
       01 A-21 PIC S9(1)V9(2) COMP-3 VALUE 0.39.
       01 E-21 PIC $(4).
       01 A-22 PIC S9(4) COMP-3 VALUE 96.
       01 E-22 PIC $ZZ,ZZ9.99.
       01 A-23 PIC S9(5) COMP-3 VALUE -3.
       01 E-23 PIC $(4).
       01 A-24 PIC S9(2)V9(3) COMP-3 VALUE 0.002.
       01 E-24 PIC Z(3)9.
       01 A-25 PIC S9(3)V9(1) COMP-3 VALUE -643.3.
       01 E-25 PIC 9B99B99.
       01 A-26 PIC S9(2) COMP-3 VALUE -97.
       01 E-26 PIC ZZ,ZZ9.99DB.
       01 A-27 PIC S9(2) COMP-3 VALUE -39.
       01 E-27 PIC ZZ,ZZ9.99DB.
       01 A-28 PIC S9(5)V9(2) COMP-3 VALUE 2.41.
       01 E-28 PIC BZZ9.9.
       01 A-29 PIC S9(5) COMP-3 VALUE 5670.
       01 E-29 PIC Z(3)9.99CR.
       01 A-30 PIC S9(3) COMP-3 VALUE 990.
       01 E-30 PIC ****.
       01 A-31 PIC S9(1)V9(3) COMP-3 VALUE -0.610.
       01 E-31 PIC 99/99/99.
       01 A-32 PIC S9(4)V9(3) COMP-3 VALUE -9999.999.
       01 E-32 PIC ZZB9/9.
       01 A-33 PIC S9(6) COMP-3 VALUE 524874.
       01 E-33 PIC -(4)9.99.
       01 A-34 PIC S9(7)V9(1) COMP-3 VALUE 0.0.
       01 E-34 PIC +(2) BLANK WHEN ZERO.
       01 A-35 PIC S9(1)V9(2) COMP-3 VALUE 9.57.
       01 E-35 PIC *(6)**.**.
       01 A-36 PIC S9(3)V9(2) COMP-3 VALUE 0.00.
       01 E-36 PIC Z(4)9.99.
       01 A-37 PIC S9(6)V9(1) COMP-3 VALUE -0.3.
       01 E-37 PIC $$$,$$$.$$.
       01 A-38 PIC S9(6)V9(2) COMP-3 VALUE 199.78.
       01 E-38 PIC +9(5).9.
       01 A-39 PIC S9(2)V9(3) COMP-3 VALUE 39.655.
       01 E-39 PIC --,--9.99.
       01 A-40 PIC S9(3)V9(2) COMP-3 VALUE -9.36.
       01 E-40 PIC 9(5)CR BLANK WHEN ZERO.
       01 A-41 PIC S9(6)V9(3) COMP-3 VALUE 0.001.
       01 E-41 PIC Z(2)9.
       01 A-42 PIC S9(5)V9(2) COMP-3 VALUE -0.04.
       01 E-42 PIC ZZB9/9.
       01 A-43 PIC S9(6)V9(2) COMP-3 VALUE -748561.89.
       01 E-43 PIC 99/99/99.
       01 A-44 PIC S9(3) COMP-3 VALUE 473.
       01 E-44 PIC 9(6)CR BLANK WHEN ZERO.
       01 A-45 PIC S9(6)V9(1) COMP-3 VALUE -854417.9.
       01 E-45 PIC $(6).
       01 A-46 PIC S9(6)V9(1) COMP-3 VALUE 0.3.
       01 E-46 PIC 0Z(2)9.
       01 A-47 PIC S9(2)V9(2) COMP-3 VALUE 8.33.
       01 E-47 PIC Z(4).99.
       01 A-48 PIC S9(5)V9(2) COMP-3 VALUE 10000.00.
       01 E-48 PIC *(2)9.99.
       01 A-49 PIC S9(3)V9(2) COMP-3 VALUE 0.00.
       01 E-49 PIC *(5)9.99.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDI07'.
      *TEST EDI0308
           MOVE A-0 TO E-0
           DISPLAY 'EDI0308 <' E-0 '>'.
      *TEST EDI0309
           MOVE A-1 TO E-1
           DISPLAY 'EDI0309 <' E-1 '>'.
      *TEST EDI0310
           MOVE A-2 TO E-2
           DISPLAY 'EDI0310 <' E-2 '>'.
      *TEST EDI0311
           MOVE A-3 TO E-3
           DISPLAY 'EDI0311 <' E-3 '>'.
      *TEST EDI0312
           MOVE A-4 TO E-4
           DISPLAY 'EDI0312 <' E-4 '>'.
      *TEST EDI0313
           MOVE A-5 TO E-5
           DISPLAY 'EDI0313 <' E-5 '>'.
      *TEST EDI0314
           MOVE A-6 TO E-6
           DISPLAY 'EDI0314 <' E-6 '>'.
      *TEST EDI0315
           MOVE A-7 TO E-7
           DISPLAY 'EDI0315 <' E-7 '>'.
      *TEST EDI0316
           MOVE A-8 TO E-8
           DISPLAY 'EDI0316 <' E-8 '>'.
      *TEST EDI0317
           MOVE A-9 TO E-9
           DISPLAY 'EDI0317 <' E-9 '>'.
      *TEST EDI0318
           MOVE A-10 TO E-10
           DISPLAY 'EDI0318 <' E-10 '>'.
      *TEST EDI0319
           MOVE A-11 TO E-11
           DISPLAY 'EDI0319 <' E-11 '>'.
      *TEST EDI0320
           MOVE A-12 TO E-12
           DISPLAY 'EDI0320 <' E-12 '>'.
      *TEST EDI0321
           MOVE A-13 TO E-13
           DISPLAY 'EDI0321 <' E-13 '>'.
      *TEST EDI0323
           MOVE A-14 TO E-14
           DISPLAY 'EDI0323 <' E-14 '>'.
      *TEST EDI0324
           MOVE A-15 TO E-15
           DISPLAY 'EDI0324 <' E-15 '>'.
      *TEST EDI0325
           MOVE A-16 TO E-16
           DISPLAY 'EDI0325 <' E-16 '>'.
      *TEST EDI0326
           MOVE A-17 TO E-17
           DISPLAY 'EDI0326 <' E-17 '>'.
      *TEST EDI0327
           MOVE A-18 TO E-18
           DISPLAY 'EDI0327 <' E-18 '>'.
      *TEST EDI0328
           MOVE A-19 TO E-19
           DISPLAY 'EDI0328 <' E-19 '>'.
      *TEST EDI0329
           MOVE A-20 TO E-20
           DISPLAY 'EDI0329 <' E-20 '>'.
      *TEST EDI0330
           MOVE A-21 TO E-21
           DISPLAY 'EDI0330 <' E-21 '>'.
      *TEST EDI0331
           MOVE A-22 TO E-22
           DISPLAY 'EDI0331 <' E-22 '>'.
      *TEST EDI0332
           MOVE A-23 TO E-23
           DISPLAY 'EDI0332 <' E-23 '>'.
      *TEST EDI0333
           MOVE A-24 TO E-24
           DISPLAY 'EDI0333 <' E-24 '>'.
      *TEST EDI0334
           MOVE A-25 TO E-25
           DISPLAY 'EDI0334 <' E-25 '>'.
      *TEST EDI0335
           MOVE A-26 TO E-26
           DISPLAY 'EDI0335 <' E-26 '>'.
      *TEST EDI0336
           MOVE A-27 TO E-27
           DISPLAY 'EDI0336 <' E-27 '>'.
      *TEST EDI0337
           MOVE A-28 TO E-28
           DISPLAY 'EDI0337 <' E-28 '>'.
      *TEST EDI0338
           MOVE A-29 TO E-29
           DISPLAY 'EDI0338 <' E-29 '>'.
      *TEST EDI0339
           MOVE A-30 TO E-30
           DISPLAY 'EDI0339 <' E-30 '>'.
      *TEST EDI0341
           MOVE A-31 TO E-31
           DISPLAY 'EDI0341 <' E-31 '>'.
      *TEST EDI0342
           MOVE A-32 TO E-32
           DISPLAY 'EDI0342 <' E-32 '>'.
      *TEST EDI0343
           MOVE A-33 TO E-33
           DISPLAY 'EDI0343 <' E-33 '>'.
      *TEST EDI0344
           MOVE A-34 TO E-34
           DISPLAY 'EDI0344 <' E-34 '>'.
      *TEST EDI0345
           MOVE A-35 TO E-35
           DISPLAY 'EDI0345 <' E-35 '>'.
      *TEST EDI0346
           MOVE A-36 TO E-36
           DISPLAY 'EDI0346 <' E-36 '>'.
      *TEST EDI0347
           MOVE A-37 TO E-37
           DISPLAY 'EDI0347 <' E-37 '>'.
      *TEST EDI0348
           MOVE A-38 TO E-38
           DISPLAY 'EDI0348 <' E-38 '>'.
      *TEST EDI0349
           MOVE A-39 TO E-39
           DISPLAY 'EDI0349 <' E-39 '>'.
      *TEST EDI0350
           MOVE A-40 TO E-40
           DISPLAY 'EDI0350 <' E-40 '>'.
      *TEST EDI0351
           MOVE A-41 TO E-41
           DISPLAY 'EDI0351 <' E-41 '>'.
      *TEST EDI0352
           MOVE A-42 TO E-42
           DISPLAY 'EDI0352 <' E-42 '>'.
      *TEST EDI0353
           MOVE A-43 TO E-43
           DISPLAY 'EDI0353 <' E-43 '>'.
      *TEST EDI0354
           MOVE A-44 TO E-44
           DISPLAY 'EDI0354 <' E-44 '>'.
      *TEST EDI0355
           MOVE A-45 TO E-45
           DISPLAY 'EDI0355 <' E-45 '>'.
      *TEST EDI0356
           MOVE A-46 TO E-46
           DISPLAY 'EDI0356 <' E-46 '>'.
      *TEST EDI0357
           MOVE A-47 TO E-47
           DISPLAY 'EDI0357 <' E-47 '>'.
      *TEST EDI0359
           MOVE A-48 TO E-48
           DISPLAY 'EDI0359 <' E-48 '>'.
      *TEST EDI0360
           MOVE A-49 TO E-49
           DISPLAY 'EDI0360 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDI07'
           STOP RUN.
