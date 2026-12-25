       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDI09.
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
       01 A-0 PIC S9(7)V9(3) COMP-3 VALUE 0.082.
       01 E-0 PIC +(3)9.99.
       01 A-1 PIC S9(6)V9(2) COMP-3 VALUE 96498.87.
       01 E-1 PIC Z(3)9.99+.
       01 A-2 PIC S9(3)V9(3) COMP-3 VALUE -440.265.
       01 E-2 PIC 0Z(5)9.
       01 A-3 PIC S9(3)V9(1) COMP-3 VALUE 0.3.
       01 E-3 PIC *(2)**.**.
       01 A-4 PIC S9(3)V9(2) COMP-3 VALUE -999.99.
       01 E-4 PIC ZZ,ZZZ.ZZCR.
       01 A-5 PIC S9(4)V9(2) COMP-3 VALUE 0.99.
       01 E-5 PIC BZZ9.9.
       01 A-6 PIC S9(4)V9(2) COMP-3 VALUE 0.00.
       01 E-6 PIC ZZ,ZZZ.ZZCR.
       01 A-7 PIC S9(7)V9(2) COMP-3 VALUE -0.15.
       01 E-7 PIC $$$,$$$.$$.
       01 A-8 PIC S9(2)V9(3) COMP-3 VALUE 0.255.
       01 E-8 PIC Z(2)9.99+.
       01 A-9 PIC S9(7)V9(2) COMP-3 VALUE 0.00.
       01 E-9 PIC 0Z(2)9 BLANK WHEN ZERO.
       01 A-10 PIC S9(1)V9(2) COMP-3 VALUE 8.84.
       01 E-10 PIC *(2)**.**.
       01 A-11 PIC S9(5)V9(2) COMP-3 VALUE -27307.65.
       01 E-11 PIC ZZ,ZZZ.ZZCR.
       01 A-12 PIC S9(1)V9(3) COMP-3 VALUE 1.000.
       01 E-12 PIC 99/99/99.
       01 A-13 PIC S9(2) COMP-3 VALUE 36.
       01 E-13 PIC --,---.--.
       01 A-14 PIC S9(5)V9(2) COMP-3 VALUE 8.30.
       01 E-14 PIC +9(6).9.
       01 A-15 PIC S9(2)V9(3) COMP-3 VALUE -99.999.
       01 E-15 PIC Z(5)9.99.
       01 A-16 PIC S9(3) COMP-3 VALUE 999.
       01 E-16 PIC $ZZ,ZZ9.99.
       01 A-17 PIC S9(4)V9(2) COMP-3 VALUE -1880.68.
       01 E-17 PIC Z(3)9.99CR.
       01 A-18 PIC S9(5)V9(3) COMP-3 VALUE -0.093.
       01 E-18 PIC $*,**9.99CR.
       01 A-19 PIC S9(6)V9(2) COMP-3 VALUE 0.05.
       01 E-19 PIC +(3)9.99.
       01 A-20 PIC S9(7)V9(1) COMP-3 VALUE 2.3.
       01 E-20 PIC Z,ZZZ.
       01 A-21 PIC S9(2)V9(2) COMP-3 VALUE -0.03.
       01 E-21 PIC 99/99/99.
       01 A-22 PIC S9(1)V9(3) COMP-3 VALUE -0.070.
       01 E-22 PIC Z(3)9.99+ BLANK WHEN ZERO.
       01 A-23 PIC S9(2)V9(1) COMP-3 VALUE -9.9.
       01 E-23 PIC -(4)9.99.
       01 A-24 PIC S9(4)V9(2) COMP-3 VALUE -0.03.
       01 E-24 PIC -(3)9.99.
       01 A-25 PIC S9(2)V9(2) COMP-3 VALUE -0.07.
       01 E-25 PIC ****.
       01 A-26 PIC S9(6)V9(3) COMP-3 VALUE -976443.272.
       01 E-26 PIC $*,**9.99CR.
       01 A-27 PIC S9(7)V9(2) COMP-3 VALUE 2078074.78.
       01 E-27 PIC Z(6)9.99-.
       01 A-28 PIC S9(5)V9(2) COMP-3 VALUE 0.22.
       01 E-28 PIC Z(5)ZZ.ZZ.
       01 A-29 PIC S9(4) COMP-3 VALUE 9695.
       01 E-29 PIC Z(4)9.99+.
       01 A-30 PIC S9(7)V9(2) COMP-3 VALUE -0.46.
       01 E-30 PIC ZZ,ZZZ.ZZCR.
       01 A-31 PIC S9(5)V9(2) COMP-3 VALUE 8.81.
       01 E-31 PIC $(4)9.99.
       01 A-32 PIC S9(6)V9(3) COMP-3 VALUE 0.000.
       01 E-32 PIC --,---.--.
       01 A-33 PIC S9(2)V9(1) COMP-3 VALUE 71.0.
       01 E-33 PIC ****.
       01 A-34 PIC S9(6) COMP-3 VALUE 2.
       01 E-34 PIC Z(3)9.99-.
       01 A-35 PIC S9(5) COMP-3 VALUE 1.
       01 E-35 PIC 9(2)CR.
       01 A-36 PIC S9(7) COMP-3 VALUE -67.
       01 E-36 PIC 9(6)CR.
       01 A-37 PIC S9(1) COMP-3 VALUE -4.
       01 E-37 PIC *(3)9.99.
       01 A-38 PIC S9(3) COMP-3 VALUE -2.
       01 E-38 PIC --,--9.99.
       01 A-39 PIC S9(3)V9(2) COMP-3 VALUE 0.86.
       01 E-39 PIC Z(3)9.99.
       01 A-40 PIC S9(6)V9(3) COMP-3 VALUE 0.000.
       01 E-40 PIC $*,**9.99CR.
       01 A-41 PIC S9(2) COMP-3 VALUE 4.
       01 E-41 PIC 9(4)CR.
       01 A-42 PIC S9(7)V9(3) COMP-3 VALUE 694.674.
       01 E-42 PIC ZZ,ZZZ.ZZCR.
       01 A-43 PIC S9(4)V9(2) COMP-3 VALUE 0.00.
       01 E-43 PIC -(5)9.99 BLANK WHEN ZERO.
       01 A-44 PIC S9(6) COMP-3 VALUE 4.
       01 E-44 PIC BZZ9.9.
       01 A-45 PIC S9(3) COMP-3 VALUE 141.
       01 E-45 PIC $$$,$$$.$$.
       01 A-46 PIC S9(6)V9(2) COMP-3 VALUE 636928.09.
       01 E-46 PIC Z(6)9.99CR.
       01 A-47 PIC S9(6)V9(2) COMP-3 VALUE -0.03.
       01 E-47 PIC BZZ9.9.
       01 A-48 PIC S9(7) COMP-3 VALUE 2.
       01 E-48 PIC $$$,$$$.$$.
       01 A-49 PIC S9(3)V9(3) COMP-3 VALUE -0.009.
       01 E-49 PIC $(4).
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDI09'.
      *TEST EDI0416
           MOVE A-0 TO E-0
           DISPLAY 'EDI0416 <' E-0 '>'.
      *TEST EDI0417
           MOVE A-1 TO E-1
           DISPLAY 'EDI0417 <' E-1 '>'.
      *TEST EDI0418
           MOVE A-2 TO E-2
           DISPLAY 'EDI0418 <' E-2 '>'.
      *TEST EDI0419
           MOVE A-3 TO E-3
           DISPLAY 'EDI0419 <' E-3 '>'.
      *TEST EDI0420
           MOVE A-4 TO E-4
           DISPLAY 'EDI0420 <' E-4 '>'.
      *TEST EDI0421
           MOVE A-5 TO E-5
           DISPLAY 'EDI0421 <' E-5 '>'.
      *TEST EDI0422
           MOVE A-6 TO E-6
           DISPLAY 'EDI0422 <' E-6 '>'.
      *TEST EDI0423
           MOVE A-7 TO E-7
           DISPLAY 'EDI0423 <' E-7 '>'.
      *TEST EDI0424
           MOVE A-8 TO E-8
           DISPLAY 'EDI0424 <' E-8 '>'.
      *TEST EDI0425
           MOVE A-9 TO E-9
           DISPLAY 'EDI0425 <' E-9 '>'.
      *TEST EDI0426
           MOVE A-10 TO E-10
           DISPLAY 'EDI0426 <' E-10 '>'.
      *TEST EDI0427
           MOVE A-11 TO E-11
           DISPLAY 'EDI0427 <' E-11 '>'.
      *TEST EDI0428
           MOVE A-12 TO E-12
           DISPLAY 'EDI0428 <' E-12 '>'.
      *TEST EDI0429
           MOVE A-13 TO E-13
           DISPLAY 'EDI0429 <' E-13 '>'.
      *TEST EDI0430
           MOVE A-14 TO E-14
           DISPLAY 'EDI0430 <' E-14 '>'.
      *TEST EDI0431
           MOVE A-15 TO E-15
           DISPLAY 'EDI0431 <' E-15 '>'.
      *TEST EDI0432
           MOVE A-16 TO E-16
           DISPLAY 'EDI0432 <' E-16 '>'.
      *TEST EDI0433
           MOVE A-17 TO E-17
           DISPLAY 'EDI0433 <' E-17 '>'.
      *TEST EDI0434
           MOVE A-18 TO E-18
           DISPLAY 'EDI0434 <' E-18 '>'.
      *TEST EDI0435
           MOVE A-19 TO E-19
           DISPLAY 'EDI0435 <' E-19 '>'.
      *TEST EDI0436
           MOVE A-20 TO E-20
           DISPLAY 'EDI0436 <' E-20 '>'.
      *TEST EDI0437
           MOVE A-21 TO E-21
           DISPLAY 'EDI0437 <' E-21 '>'.
      *TEST EDI0438
           MOVE A-22 TO E-22
           DISPLAY 'EDI0438 <' E-22 '>'.
      *TEST EDI0439
           MOVE A-23 TO E-23
           DISPLAY 'EDI0439 <' E-23 '>'.
      *TEST EDI0440
           MOVE A-24 TO E-24
           DISPLAY 'EDI0440 <' E-24 '>'.
      *TEST EDI0441
           MOVE A-25 TO E-25
           DISPLAY 'EDI0441 <' E-25 '>'.
      *TEST EDI0442
           MOVE A-26 TO E-26
           DISPLAY 'EDI0442 <' E-26 '>'.
      *TEST EDI0443
           MOVE A-27 TO E-27
           DISPLAY 'EDI0443 <' E-27 '>'.
      *TEST EDI0444
           MOVE A-28 TO E-28
           DISPLAY 'EDI0444 <' E-28 '>'.
      *TEST EDI0445
           MOVE A-29 TO E-29
           DISPLAY 'EDI0445 <' E-29 '>'.
      *TEST EDI0446
           MOVE A-30 TO E-30
           DISPLAY 'EDI0446 <' E-30 '>'.
      *TEST EDI0447
           MOVE A-31 TO E-31
           DISPLAY 'EDI0447 <' E-31 '>'.
      *TEST EDI0448
           MOVE A-32 TO E-32
           DISPLAY 'EDI0448 <' E-32 '>'.
      *TEST EDI0449
           MOVE A-33 TO E-33
           DISPLAY 'EDI0449 <' E-33 '>'.
      *TEST EDI0450
           MOVE A-34 TO E-34
           DISPLAY 'EDI0450 <' E-34 '>'.
      *TEST EDI0451
           MOVE A-35 TO E-35
           DISPLAY 'EDI0451 <' E-35 '>'.
      *TEST EDI0452
           MOVE A-36 TO E-36
           DISPLAY 'EDI0452 <' E-36 '>'.
      *TEST EDI0453
           MOVE A-37 TO E-37
           DISPLAY 'EDI0453 <' E-37 '>'.
      *TEST EDI0454
           MOVE A-38 TO E-38
           DISPLAY 'EDI0454 <' E-38 '>'.
      *TEST EDI0455
           MOVE A-39 TO E-39
           DISPLAY 'EDI0455 <' E-39 '>'.
      *TEST EDI0456
           MOVE A-40 TO E-40
           DISPLAY 'EDI0456 <' E-40 '>'.
      *TEST EDI0457
           MOVE A-41 TO E-41
           DISPLAY 'EDI0457 <' E-41 '>'.
      *TEST EDI0458
           MOVE A-42 TO E-42
           DISPLAY 'EDI0458 <' E-42 '>'.
      *TEST EDI0459
           MOVE A-43 TO E-43
           DISPLAY 'EDI0459 <' E-43 '>'.
      *TEST EDI0460
           MOVE A-44 TO E-44
           DISPLAY 'EDI0460 <' E-44 '>'.
      *TEST EDI0461
           MOVE A-45 TO E-45
           DISPLAY 'EDI0461 <' E-45 '>'.
      *TEST EDI0462
           MOVE A-46 TO E-46
           DISPLAY 'EDI0462 <' E-46 '>'.
      *TEST EDI0463
           MOVE A-47 TO E-47
           DISPLAY 'EDI0463 <' E-47 '>'.
      *TEST EDI0464
           MOVE A-48 TO E-48
           DISPLAY 'EDI0464 <' E-48 '>'.
      *TEST EDI0465
           MOVE A-49 TO E-49
           DISPLAY 'EDI0465 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDI09'
           STOP RUN.
