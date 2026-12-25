       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDI08.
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
       01 A-0 PIC S9(5)V9(1) COMP-3 VALUE 0.0.
       01 E-0 PIC $(5)9.99 BLANK WHEN ZERO.
       01 A-1 PIC S9(3)V9(3) COMP-3 VALUE 231.738.
       01 E-1 PIC BZZ9.9.
       01 A-2 PIC S9(6) COMP-3 VALUE 839.
       01 E-2 PIC 99/99/99.
       01 A-3 PIC S9(1) COMP-3 VALUE 6.
       01 E-3 PIC BZZ9.9.
       01 A-4 PIC S9(1)V9(2) COMP-3 VALUE 7.22.
       01 E-4 PIC Z(3)9.
       01 A-5 PIC S9(2) COMP-3 VALUE -99.
       01 E-5 PIC ZZB9/9.
       01 A-6 PIC S9(1)V9(3) COMP-3 VALUE 7.703.
       01 E-6 PIC $(6)9.99.
       01 A-7 PIC S9(2) COMP-3 VALUE -10.
       01 E-7 PIC Z(2)9.99-.
       01 A-8 PIC S9(5)V9(1) COMP-3 VALUE 9228.8.
       01 E-8 PIC +(5)9.99.
       01 A-9 PIC S9(7)V9(1) COMP-3 VALUE 57.9.
       01 E-9 PIC +ZZ,ZZ9.9.
       01 A-10 PIC S9(1) COMP-3 VALUE 9.
       01 E-10 PIC ZZZ,ZZZ,ZZ9.
       01 A-11 PIC S9(5)V9(1) COMP-3 VALUE 44.9.
       01 E-11 PIC 9B99B99.
       01 A-12 PIC S9(1) COMP-3 VALUE 3.
       01 E-12 PIC $$,$$9.99.
       01 A-13 PIC S9(2)V9(3) COMP-3 VALUE -0.008.
       01 E-13 PIC *,***.99.
       01 A-14 PIC S9(5)V9(3) COMP-3 VALUE -0.084.
       01 E-14 PIC *(6)**.**.
       01 A-15 PIC S9(6)V9(3) COMP-3 VALUE 0.633.
       01 E-15 PIC Z(2).99.
       01 A-16 PIC S9(3) COMP-3 VALUE -4.
       01 E-16 PIC +(3)9.99.
       01 A-17 PIC S9(5) COMP-3 VALUE -183.
       01 E-17 PIC *(4)**.**.
       01 A-18 PIC S9(1)V9(3) COMP-3 VALUE 8.745.
       01 E-18 PIC ++,++9.
       01 A-19 PIC S9(1)V9(3) COMP-3 VALUE 0.001.
       01 E-19 PIC $(6).
       01 A-20 PIC S9(7)V9(2) COMP-3 VALUE -9999999.99.
       01 E-20 PIC 9(5).99.
       01 A-21 PIC S9(6) COMP-3 VALUE 829146.
       01 E-21 PIC ZZ0ZZ9.
       01 A-22 PIC S9(5)V9(2) COMP-3 VALUE -99999.99.
       01 E-22 PIC --,--9.99.
       01 A-23 PIC S9(1)V9(2) COMP-3 VALUE 0.92.
       01 E-23 PIC Z(4)9.
       01 A-24 PIC S9(4)V9(1) COMP-3 VALUE 6477.9.
       01 E-24 PIC Z(3)9.99+.
       01 A-25 PIC S9(3) COMP-3 VALUE -948.
       01 E-25 PIC *,***.99.
       01 A-26 PIC S9(7)V9(2) COMP-3 VALUE 0.07.
       01 E-26 PIC +9(4).9 BLANK WHEN ZERO.
       01 A-27 PIC S9(6)V9(1) COMP-3 VALUE -22.7.
       01 E-27 PIC +(2)9.99.
       01 A-28 PIC S9(4)V9(3) COMP-3 VALUE 0.000.
       01 E-28 PIC **,***,**9.99-.
       01 A-29 PIC S9(4)V9(3) COMP-3 VALUE -8777.784.
       01 E-29 PIC **,***,**9.99-.
       01 A-30 PIC S9(3) COMP-3 VALUE -949.
       01 E-30 PIC *,***.99.
       01 A-31 PIC S9(6)V9(2) COMP-3 VALUE -0.07.
       01 E-31 PIC $$$,$$$.$$.
       01 A-32 PIC S9(6)V9(2) COMP-3 VALUE -292723.53.
       01 E-32 PIC $ZZ,ZZ9.99.
       01 A-33 PIC S9(6)V9(2) COMP-3 VALUE -299899.46.
       01 E-33 PIC +(2)9.99.
       01 A-34 PIC S9(1)V9(2) COMP-3 VALUE 9.99.
       01 E-34 PIC Z(4)9.99-.
       01 A-35 PIC S9(4) COMP-3 VALUE 6.
       01 E-35 PIC +(6).
       01 A-36 PIC S9(7)V9(1) COMP-3 VALUE 6474382.2.
       01 E-36 PIC ZZ,ZZZ.ZZCR.
       01 A-37 PIC S9(2)V9(1) COMP-3 VALUE 14.3.
       01 E-37 PIC Z(4)9.99+.
       01 A-38 PIC S9(7)V9(2) COMP-3 VALUE 0.01.
       01 E-38 PIC ZZ,ZZ9.99DB.
       01 A-39 PIC S9(7)V9(2) COMP-3 VALUE -8577230.84.
       01 E-39 PIC $$$,$$$.$$.
       01 A-40 PIC S9(7)V9(3) COMP-3 VALUE 960001.504.
       01 E-40 PIC 9(3).99.
       01 A-41 PIC S9(6)V9(2) COMP-3 VALUE 0.00.
       01 E-41 PIC +9(4).9 BLANK WHEN ZERO.
       01 A-42 PIC S9(4)V9(3) COMP-3 VALUE -5.516.
       01 E-42 PIC ++,++9.
       01 A-43 PIC S9(5)V9(1) COMP-3 VALUE 95.0.
       01 E-43 PIC *(3)**.**.
       01 A-44 PIC S9(5) COMP-3 VALUE 46145.
       01 E-44 PIC **,***,**9.99-.
       01 A-45 PIC S9(5)V9(2) COMP-3 VALUE 1.00.
       01 E-45 PIC Z(4)9.
       01 A-46 PIC S9(1) COMP-3 VALUE -3.
       01 E-46 PIC BZZ9.9.
       01 A-47 PIC S9(4)V9(2) COMP-3 VALUE 0.04.
       01 E-47 PIC 0Z(6)9.
       01 A-48 PIC S9(3)V9(2) COMP-3 VALUE 133.87.
       01 E-48 PIC Z(3)ZZ.ZZ.
       01 A-49 PIC S9(7)V9(1) COMP-3 VALUE 3390804.6.
       01 E-49 PIC ZZ0ZZ9.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDI08'.
      *TEST EDI0361
           MOVE A-0 TO E-0
           DISPLAY 'EDI0361 <' E-0 '>'.
      *TEST EDI0362
           MOVE A-1 TO E-1
           DISPLAY 'EDI0362 <' E-1 '>'.
      *TEST EDI0363
           MOVE A-2 TO E-2
           DISPLAY 'EDI0363 <' E-2 '>'.
      *TEST EDI0365
           MOVE A-3 TO E-3
           DISPLAY 'EDI0365 <' E-3 '>'.
      *TEST EDI0367
           MOVE A-4 TO E-4
           DISPLAY 'EDI0367 <' E-4 '>'.
      *TEST EDI0368
           MOVE A-5 TO E-5
           DISPLAY 'EDI0368 <' E-5 '>'.
      *TEST EDI0369
           MOVE A-6 TO E-6
           DISPLAY 'EDI0369 <' E-6 '>'.
      *TEST EDI0370
           MOVE A-7 TO E-7
           DISPLAY 'EDI0370 <' E-7 '>'.
      *TEST EDI0372
           MOVE A-8 TO E-8
           DISPLAY 'EDI0372 <' E-8 '>'.
      *TEST EDI0373
           MOVE A-9 TO E-9
           DISPLAY 'EDI0373 <' E-9 '>'.
      *TEST EDI0374
           MOVE A-10 TO E-10
           DISPLAY 'EDI0374 <' E-10 '>'.
      *TEST EDI0375
           MOVE A-11 TO E-11
           DISPLAY 'EDI0375 <' E-11 '>'.
      *TEST EDI0376
           MOVE A-12 TO E-12
           DISPLAY 'EDI0376 <' E-12 '>'.
      *TEST EDI0377
           MOVE A-13 TO E-13
           DISPLAY 'EDI0377 <' E-13 '>'.
      *TEST EDI0378
           MOVE A-14 TO E-14
           DISPLAY 'EDI0378 <' E-14 '>'.
      *TEST EDI0379
           MOVE A-15 TO E-15
           DISPLAY 'EDI0379 <' E-15 '>'.
      *TEST EDI0380
           MOVE A-16 TO E-16
           DISPLAY 'EDI0380 <' E-16 '>'.
      *TEST EDI0381
           MOVE A-17 TO E-17
           DISPLAY 'EDI0381 <' E-17 '>'.
      *TEST EDI0382
           MOVE A-18 TO E-18
           DISPLAY 'EDI0382 <' E-18 '>'.
      *TEST EDI0383
           MOVE A-19 TO E-19
           DISPLAY 'EDI0383 <' E-19 '>'.
      *TEST EDI0384
           MOVE A-20 TO E-20
           DISPLAY 'EDI0384 <' E-20 '>'.
      *TEST EDI0385
           MOVE A-21 TO E-21
           DISPLAY 'EDI0385 <' E-21 '>'.
      *TEST EDI0386
           MOVE A-22 TO E-22
           DISPLAY 'EDI0386 <' E-22 '>'.
      *TEST EDI0387
           MOVE A-23 TO E-23
           DISPLAY 'EDI0387 <' E-23 '>'.
      *TEST EDI0388
           MOVE A-24 TO E-24
           DISPLAY 'EDI0388 <' E-24 '>'.
      *TEST EDI0389
           MOVE A-25 TO E-25
           DISPLAY 'EDI0389 <' E-25 '>'.
      *TEST EDI0390
           MOVE A-26 TO E-26
           DISPLAY 'EDI0390 <' E-26 '>'.
      *TEST EDI0391
           MOVE A-27 TO E-27
           DISPLAY 'EDI0391 <' E-27 '>'.
      *TEST EDI0392
           MOVE A-28 TO E-28
           DISPLAY 'EDI0392 <' E-28 '>'.
      *TEST EDI0393
           MOVE A-29 TO E-29
           DISPLAY 'EDI0393 <' E-29 '>'.
      *TEST EDI0394
           MOVE A-30 TO E-30
           DISPLAY 'EDI0394 <' E-30 '>'.
      *TEST EDI0396
           MOVE A-31 TO E-31
           DISPLAY 'EDI0396 <' E-31 '>'.
      *TEST EDI0397
           MOVE A-32 TO E-32
           DISPLAY 'EDI0397 <' E-32 '>'.
      *TEST EDI0398
           MOVE A-33 TO E-33
           DISPLAY 'EDI0398 <' E-33 '>'.
      *TEST EDI0399
           MOVE A-34 TO E-34
           DISPLAY 'EDI0399 <' E-34 '>'.
      *TEST EDI0401
           MOVE A-35 TO E-35
           DISPLAY 'EDI0401 <' E-35 '>'.
      *TEST EDI0402
           MOVE A-36 TO E-36
           DISPLAY 'EDI0402 <' E-36 '>'.
      *TEST EDI0403
           MOVE A-37 TO E-37
           DISPLAY 'EDI0403 <' E-37 '>'.
      *TEST EDI0404
           MOVE A-38 TO E-38
           DISPLAY 'EDI0404 <' E-38 '>'.
      *TEST EDI0405
           MOVE A-39 TO E-39
           DISPLAY 'EDI0405 <' E-39 '>'.
      *TEST EDI0406
           MOVE A-40 TO E-40
           DISPLAY 'EDI0406 <' E-40 '>'.
      *TEST EDI0407
           MOVE A-41 TO E-41
           DISPLAY 'EDI0407 <' E-41 '>'.
      *TEST EDI0408
           MOVE A-42 TO E-42
           DISPLAY 'EDI0408 <' E-42 '>'.
      *TEST EDI0409
           MOVE A-43 TO E-43
           DISPLAY 'EDI0409 <' E-43 '>'.
      *TEST EDI0410
           MOVE A-44 TO E-44
           DISPLAY 'EDI0410 <' E-44 '>'.
      *TEST EDI0411
           MOVE A-45 TO E-45
           DISPLAY 'EDI0411 <' E-45 '>'.
      *TEST EDI0412
           MOVE A-46 TO E-46
           DISPLAY 'EDI0412 <' E-46 '>'.
      *TEST EDI0413
           MOVE A-47 TO E-47
           DISPLAY 'EDI0413 <' E-47 '>'.
      *TEST EDI0414
           MOVE A-48 TO E-48
           DISPLAY 'EDI0414 <' E-48 '>'.
      *TEST EDI0415
           MOVE A-49 TO E-49
           DISPLAY 'EDI0415 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDI08'
           STOP RUN.
