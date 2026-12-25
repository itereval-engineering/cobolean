       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDI10.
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
       01 A-0 PIC S9(3)V9(1) COMP-3 VALUE 0.0.
       01 E-0 PIC $$,$$9.99.
       01 A-1 PIC S9(1)V9(3) COMP-3 VALUE -1.000.
       01 E-1 PIC --,--9.99.
       01 A-2 PIC S9(4)V9(1) COMP-3 VALUE 0.1.
       01 E-2 PIC --,--9.99.
       01 A-3 PIC S9(5)V9(2) COMP-3 VALUE 7.87.
       01 E-3 PIC *(6)9.99.
       01 A-4 PIC S9(6)V9(1) COMP-3 VALUE 5.9.
       01 E-4 PIC Z(6)9.
       01 A-5 PIC S9(5)V9(2) COMP-3 VALUE 0.07.
       01 E-5 PIC $(3).
       01 A-6 PIC S9(7)V9(3) COMP-3 VALUE -0.272.
       01 E-6 PIC $$,$$9.99.
       01 A-7 PIC S9(5)V9(1) COMP-3 VALUE 0.7.
       01 E-7 PIC *,***.99.
       01 A-8 PIC S9(6)V9(3) COMP-3 VALUE -509724.784.
       01 E-8 PIC $(6).
       01 A-9 PIC S9(4) COMP-3 VALUE 831.
       01 E-9 PIC $(3).
       01 A-10 PIC S9(2)V9(1) COMP-3 VALUE -57.9.
       01 E-10 PIC $(4).
       01 A-11 PIC S9(4)V9(2) COMP-3 VALUE 2133.36.
       01 E-11 PIC 9(2).99.
       01 A-12 PIC S9(7) COMP-3 VALUE -480.
       01 E-12 PIC 99/99/99.
       01 A-13 PIC S9(3)V9(1) COMP-3 VALUE -9.9.
       01 E-13 PIC ZZB9/9.
       01 A-14 PIC S9(4) COMP-3 VALUE 1000.
       01 E-14 PIC Z(4)9.99.
       01 A-15 PIC S9(7) COMP-3 VALUE -3694794.
       01 E-15 PIC Z,ZZZ.
       01 A-16 PIC S9(7)V9(2) COMP-3 VALUE 0.09.
       01 E-16 PIC **,***,**9.99-.
       01 A-17 PIC S9(3)V9(2) COMP-3 VALUE -0.09.
       01 E-17 PIC $*,**9.99CR.
       01 A-18 PIC S9(4)V9(2) COMP-3 VALUE 9289.99.
       01 E-18 PIC 99/99/99.
       01 A-19 PIC S9(7)V9(3) COMP-3 VALUE 0.000.
       01 E-19 PIC BZZ9.9 BLANK WHEN ZERO.
       01 A-20 PIC S9(7) COMP-3 VALUE 0.
       01 E-20 PIC -(6)9.99.
       01 A-21 PIC S9(4)V9(2) COMP-3 VALUE 1.02.
       01 E-21 PIC ****.
       01 A-22 PIC S9(5) COMP-3 VALUE -67971.
       01 E-22 PIC +(4)9.99.
       01 A-23 PIC S9(5) COMP-3 VALUE -56737.
       01 E-23 PIC Z(5)9.
       01 A-24 PIC S9(7) COMP-3 VALUE -2870166.
       01 E-24 PIC Z(2)9.99.
       01 A-25 PIC S9(1)V9(2) COMP-3 VALUE 1.00.
       01 E-25 PIC ZZ,ZZ9.99DB.
       01 A-26 PIC S9(3)V9(2) COMP-3 VALUE 0.00.
       01 E-26 PIC --,---.-- BLANK WHEN ZERO.
       01 A-27 PIC S9(7) COMP-3 VALUE 5636933.
       01 E-27 PIC --,---.--.
       01 A-28 PIC S9(1)V9(3) COMP-3 VALUE -0.078.
       01 E-28 PIC ****.
       01 A-29 PIC S9(7)V9(2) COMP-3 VALUE 7433526.52.
       01 E-29 PIC ****.
       01 A-30 PIC S9(5) COMP-3 VALUE 99999.
       01 E-30 PIC *(5)9.99.
       01 A-31 PIC S9(2)V9(1) COMP-3 VALUE 58.0.
       01 E-31 PIC Z(3)9.99+.
       01 A-32 PIC S9(4)V9(1) COMP-3 VALUE 6.4.
       01 E-32 PIC *(6)**.**.
       01 A-33 PIC S9(6)V9(2) COMP-3 VALUE 0.00.
       01 E-33 PIC +(6) BLANK WHEN ZERO.
       01 A-34 PIC S9(3)V9(2) COMP-3 VALUE 0.09.
       01 E-34 PIC 9(5).99.
       01 A-35 PIC S9(5)V9(1) COMP-3 VALUE 5.8.
       01 E-35 PIC 0Z(4)9.
       01 A-36 PIC S9(4)V9(1) COMP-3 VALUE 28.4.
       01 E-36 PIC *(4)**.**.
       01 A-37 PIC S9(6)V9(2) COMP-3 VALUE 1.80.
       01 E-37 PIC **,***,**9.99-.
       01 A-38 PIC S9(4)V9(2) COMP-3 VALUE 0.08.
       01 E-38 PIC 0Z(3)9.
       01 A-39 PIC S9(7)V9(1) COMP-3 VALUE 0.1.
       01 E-39 PIC Z,ZZZ.
       01 A-40 PIC S9(2)V9(2) COMP-3 VALUE 0.06.
       01 E-40 PIC $$,$$9.99.
       01 A-41 PIC S9(4) COMP-3 VALUE 99.
       01 E-41 PIC --,---.--.
       01 A-42 PIC S9(2)V9(3) COMP-3 VALUE 0.604.
       01 E-42 PIC Z(6)9.99+.
       01 A-43 PIC S9(1)V9(2) COMP-3 VALUE -9.99.
       01 E-43 PIC Z(2)9.99 BLANK WHEN ZERO.
       01 A-44 PIC S9(7) COMP-3 VALUE 4.
       01 E-44 PIC Z(5)9.99+.
       01 A-45 PIC S9(6)V9(2) COMP-3 VALUE -0.13.
       01 E-45 PIC Z(5)ZZ.ZZ.
       01 A-46 PIC S9(2)V9(1) COMP-3 VALUE 7.6.
       01 E-46 PIC ZZ0ZZ9.
       01 A-47 PIC S9(5)V9(3) COMP-3 VALUE -0.031.
       01 E-47 PIC Z(2)9.99.
       01 A-48 PIC S9(6)V9(2) COMP-3 VALUE 388407.87.
       01 E-48 PIC +(4)9.99.
       01 A-49 PIC S9(4)V9(2) COMP-3 VALUE 0.31.
       01 E-49 PIC -(5)9.99.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDI10'.
      *TEST EDI0466
           MOVE A-0 TO E-0
           DISPLAY 'EDI0466 <' E-0 '>'.
      *TEST EDI0467
           MOVE A-1 TO E-1
           DISPLAY 'EDI0467 <' E-1 '>'.
      *TEST EDI0468
           MOVE A-2 TO E-2
           DISPLAY 'EDI0468 <' E-2 '>'.
      *TEST EDI0469
           MOVE A-3 TO E-3
           DISPLAY 'EDI0469 <' E-3 '>'.
      *TEST EDI0470
           MOVE A-4 TO E-4
           DISPLAY 'EDI0470 <' E-4 '>'.
      *TEST EDI0471
           MOVE A-5 TO E-5
           DISPLAY 'EDI0471 <' E-5 '>'.
      *TEST EDI0472
           MOVE A-6 TO E-6
           DISPLAY 'EDI0472 <' E-6 '>'.
      *TEST EDI0473
           MOVE A-7 TO E-7
           DISPLAY 'EDI0473 <' E-7 '>'.
      *TEST EDI0474
           MOVE A-8 TO E-8
           DISPLAY 'EDI0474 <' E-8 '>'.
      *TEST EDI0475
           MOVE A-9 TO E-9
           DISPLAY 'EDI0475 <' E-9 '>'.
      *TEST EDI0476
           MOVE A-10 TO E-10
           DISPLAY 'EDI0476 <' E-10 '>'.
      *TEST EDI0477
           MOVE A-11 TO E-11
           DISPLAY 'EDI0477 <' E-11 '>'.
      *TEST EDI0478
           MOVE A-12 TO E-12
           DISPLAY 'EDI0478 <' E-12 '>'.
      *TEST EDI0479
           MOVE A-13 TO E-13
           DISPLAY 'EDI0479 <' E-13 '>'.
      *TEST EDI0480
           MOVE A-14 TO E-14
           DISPLAY 'EDI0480 <' E-14 '>'.
      *TEST EDI0481
           MOVE A-15 TO E-15
           DISPLAY 'EDI0481 <' E-15 '>'.
      *TEST EDI0482
           MOVE A-16 TO E-16
           DISPLAY 'EDI0482 <' E-16 '>'.
      *TEST EDI0483
           MOVE A-17 TO E-17
           DISPLAY 'EDI0483 <' E-17 '>'.
      *TEST EDI0484
           MOVE A-18 TO E-18
           DISPLAY 'EDI0484 <' E-18 '>'.
      *TEST EDI0485
           MOVE A-19 TO E-19
           DISPLAY 'EDI0485 <' E-19 '>'.
      *TEST EDI0486
           MOVE A-20 TO E-20
           DISPLAY 'EDI0486 <' E-20 '>'.
      *TEST EDI0487
           MOVE A-21 TO E-21
           DISPLAY 'EDI0487 <' E-21 '>'.
      *TEST EDI0488
           MOVE A-22 TO E-22
           DISPLAY 'EDI0488 <' E-22 '>'.
      *TEST EDI0489
           MOVE A-23 TO E-23
           DISPLAY 'EDI0489 <' E-23 '>'.
      *TEST EDI0490
           MOVE A-24 TO E-24
           DISPLAY 'EDI0490 <' E-24 '>'.
      *TEST EDI0491
           MOVE A-25 TO E-25
           DISPLAY 'EDI0491 <' E-25 '>'.
      *TEST EDI0492
           MOVE A-26 TO E-26
           DISPLAY 'EDI0492 <' E-26 '>'.
      *TEST EDI0493
           MOVE A-27 TO E-27
           DISPLAY 'EDI0493 <' E-27 '>'.
      *TEST EDI0494
           MOVE A-28 TO E-28
           DISPLAY 'EDI0494 <' E-28 '>'.
      *TEST EDI0495
           MOVE A-29 TO E-29
           DISPLAY 'EDI0495 <' E-29 '>'.
      *TEST EDI0496
           MOVE A-30 TO E-30
           DISPLAY 'EDI0496 <' E-30 '>'.
      *TEST EDI0497
           MOVE A-31 TO E-31
           DISPLAY 'EDI0497 <' E-31 '>'.
      *TEST EDI0498
           MOVE A-32 TO E-32
           DISPLAY 'EDI0498 <' E-32 '>'.
      *TEST EDI0499
           MOVE A-33 TO E-33
           DISPLAY 'EDI0499 <' E-33 '>'.
      *TEST EDI0500
           MOVE A-34 TO E-34
           DISPLAY 'EDI0500 <' E-34 '>'.
      *TEST EDI0501
           MOVE A-35 TO E-35
           DISPLAY 'EDI0501 <' E-35 '>'.
      *TEST EDI0502
           MOVE A-36 TO E-36
           DISPLAY 'EDI0502 <' E-36 '>'.
      *TEST EDI0503
           MOVE A-37 TO E-37
           DISPLAY 'EDI0503 <' E-37 '>'.
      *TEST EDI0504
           MOVE A-38 TO E-38
           DISPLAY 'EDI0504 <' E-38 '>'.
      *TEST EDI0505
           MOVE A-39 TO E-39
           DISPLAY 'EDI0505 <' E-39 '>'.
      *TEST EDI0506
           MOVE A-40 TO E-40
           DISPLAY 'EDI0506 <' E-40 '>'.
      *TEST EDI0507
           MOVE A-41 TO E-41
           DISPLAY 'EDI0507 <' E-41 '>'.
      *TEST EDI0508
           MOVE A-42 TO E-42
           DISPLAY 'EDI0508 <' E-42 '>'.
      *TEST EDI0509
           MOVE A-43 TO E-43
           DISPLAY 'EDI0509 <' E-43 '>'.
      *TEST EDI0510
           MOVE A-44 TO E-44
           DISPLAY 'EDI0510 <' E-44 '>'.
      *TEST EDI0511
           MOVE A-45 TO E-45
           DISPLAY 'EDI0511 <' E-45 '>'.
      *TEST EDI0512
           MOVE A-46 TO E-46
           DISPLAY 'EDI0512 <' E-46 '>'.
      *TEST EDI0513
           MOVE A-47 TO E-47
           DISPLAY 'EDI0513 <' E-47 '>'.
      *TEST EDI0514
           MOVE A-48 TO E-48
           DISPLAY 'EDI0514 <' E-48 '>'.
      *TEST EDI0515
           MOVE A-49 TO E-49
           DISPLAY 'EDI0515 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDI10'
           STOP RUN.
