       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDI11.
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
       01 A-0 PIC S9(7)V9(2) COMP-3 VALUE 1.80.
       01 E-0 PIC $(2)9.99.
       01 A-1 PIC S9(4)V9(1) COMP-3 VALUE -2026.5.
       01 E-1 PIC $*,**9.99CR.
       01 A-2 PIC S9(6) COMP-3 VALUE 7.
       01 E-2 PIC $(4)9.99.
       01 A-3 PIC S9(6)V9(2) COMP-3 VALUE 0.40.
       01 E-3 PIC Z(4)9.99.
       01 A-4 PIC S9(5) COMP-3 VALUE -22656.
       01 E-4 PIC --,--9.99.
       01 A-5 PIC S9(1) COMP-3 VALUE 6.
       01 E-5 PIC 0Z(6)9.
       01 A-6 PIC S9(1)V9(2) COMP-3 VALUE 0.00.
       01 E-6 PIC *(4)**.**.
       01 A-7 PIC S9(3)V9(3) COMP-3 VALUE 0.000.
       01 E-7 PIC Z(5)9.99-.
       01 A-8 PIC S9(1) COMP-3 VALUE 9.
       01 E-8 PIC $(6)9.99.
       01 A-9 PIC S9(5)V9(2) COMP-3 VALUE -22009.20.
       01 E-9 PIC Z(5).99.
       01 A-10 PIC S9(6)V9(1) COMP-3 VALUE -4.2.
       01 E-10 PIC +(3)9.99.
       01 A-11 PIC S9(3)V9(2) COMP-3 VALUE 0.06.
       01 E-11 PIC +ZZ,ZZ9.9.
       01 A-12 PIC S9(4)V9(2) COMP-3 VALUE -0.18.
       01 E-12 PIC Z,ZZZ.
       01 A-13 PIC S9(3)V9(1) COMP-3 VALUE 735.6.
       01 E-13 PIC *,***.99.
       01 A-14 PIC S9(6) COMP-3 VALUE -13.
       01 E-14 PIC Z(5)9.99-.
       01 A-15 PIC S9(5)V9(1) COMP-3 VALUE -10.0.
       01 E-15 PIC Z,ZZZ.
       01 A-16 PIC S9(7) COMP-3 VALUE 6824137.
       01 E-16 PIC $$$,$$$.$$.
       01 A-17 PIC S9(2)V9(2) COMP-3 VALUE 13.95.
       01 E-17 PIC Z(3).99.
       01 A-18 PIC S9(3) COMP-3 VALUE -857.
       01 E-18 PIC 0Z(5)9.
       01 A-19 PIC S9(6)V9(1) COMP-3 VALUE -0.8.
       01 E-19 PIC 99/99/99.
       01 A-20 PIC S9(6)V9(2) COMP-3 VALUE -677130.18.
       01 E-20 PIC --,---.--.
       01 A-21 PIC S9(4)V9(2) COMP-3 VALUE -1286.46.
       01 E-21 PIC Z(3).99.
       01 A-22 PIC S9(5)V9(1) COMP-3 VALUE 99.9.
       01 E-22 PIC $$,$$9.99.
       01 A-23 PIC S9(2)V9(3) COMP-3 VALUE 0.001.
       01 E-23 PIC +(5).
       01 A-24 PIC S9(5)V9(2) COMP-3 VALUE 8.25.
       01 E-24 PIC $(2).
       01 A-25 PIC S9(3)V9(1) COMP-3 VALUE 84.4.
       01 E-25 PIC $*,**9.99CR.
       01 A-26 PIC S9(3)V9(1) COMP-3 VALUE 0.4.
       01 E-26 PIC ****.
       01 A-27 PIC S9(7)V9(1) COMP-3 VALUE 6694522.0.
       01 E-27 PIC ZZ,ZZ9.99DB BLANK WHEN ZERO.
       01 A-28 PIC S9(1) COMP-3 VALUE 4.
       01 E-28 PIC $(2)9.99.
       01 A-29 PIC S9(6) COMP-3 VALUE 6.
       01 E-29 PIC 0Z(4)9.
       01 A-30 PIC S9(5)V9(2) COMP-3 VALUE 0.08.
       01 E-30 PIC Z(4)ZZ.ZZ.
       01 A-31 PIC S9(1) COMP-3 VALUE 2.
       01 E-31 PIC Z(5)9B-.
       01 A-32 PIC S9(7)V9(2) COMP-3 VALUE -0.05.
       01 E-32 PIC 9(5).99.
       01 A-33 PIC S9(3)V9(2) COMP-3 VALUE 882.38.
       01 E-33 PIC ZZZ,ZZZ,ZZ9.
       01 A-34 PIC S9(6)V9(2) COMP-3 VALUE 807704.81.
       01 E-34 PIC +(6).
       01 A-35 PIC S9(3)V9(2) COMP-3 VALUE -0.05.
       01 E-35 PIC 0Z(4)9.
       01 A-36 PIC S9(7)V9(2) COMP-3 VALUE -0.09.
       01 E-36 PIC ****.
       01 A-37 PIC S9(3) COMP-3 VALUE 444.
       01 E-37 PIC ZZ,ZZ9.99DB.
       01 A-38 PIC S9(4)V9(3) COMP-3 VALUE 8709.617.
       01 E-38 PIC Z,ZZZ.
       01 A-39 PIC S9(4) COMP-3 VALUE -5954.
       01 E-39 PIC +ZZ,ZZ9.9.
       01 A-40 PIC S9(4)V9(3) COMP-3 VALUE -0.099.
       01 E-40 PIC Z(2)9.99.
       01 A-41 PIC S9(7)V9(3) COMP-3 VALUE 0.010.
       01 E-41 PIC *(4)**.**.
       01 A-42 PIC S9(2)V9(2) COMP-3 VALUE 0.00.
       01 E-42 PIC ZZ,ZZZ.ZZCR.
       01 A-43 PIC S9(2)V9(2) COMP-3 VALUE -9.24.
       01 E-43 PIC $$,$$9.99.
       01 A-44 PIC S9(5) COMP-3 VALUE -6707.
       01 E-44 PIC ZZ,ZZ9.99DB.
       01 A-45 PIC S9(5)V9(3) COMP-3 VALUE -0.004.
       01 E-45 PIC ZZ0ZZ9.
       01 A-46 PIC S9(2)V9(1) COMP-3 VALUE 0.8.
       01 E-46 PIC ****.
       01 A-47 PIC S9(6)V9(1) COMP-3 VALUE -0.3.
       01 E-47 PIC +9(6).9.
       01 A-48 PIC S9(7)V9(2) COMP-3 VALUE 0.00.
       01 E-48 PIC +(5).
       01 A-49 PIC S9(4) COMP-3 VALUE 7633.
       01 E-49 PIC 99/99/99.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDI11'.
      *TEST EDI0516
           MOVE A-0 TO E-0
           DISPLAY 'EDI0516 <' E-0 '>'.
      *TEST EDI0517
           MOVE A-1 TO E-1
           DISPLAY 'EDI0517 <' E-1 '>'.
      *TEST EDI0518
           MOVE A-2 TO E-2
           DISPLAY 'EDI0518 <' E-2 '>'.
      *TEST EDI0519
           MOVE A-3 TO E-3
           DISPLAY 'EDI0519 <' E-3 '>'.
      *TEST EDI0520
           MOVE A-4 TO E-4
           DISPLAY 'EDI0520 <' E-4 '>'.
      *TEST EDI0521
           MOVE A-5 TO E-5
           DISPLAY 'EDI0521 <' E-5 '>'.
      *TEST EDI0522
           MOVE A-6 TO E-6
           DISPLAY 'EDI0522 <' E-6 '>'.
      *TEST EDI0523
           MOVE A-7 TO E-7
           DISPLAY 'EDI0523 <' E-7 '>'.
      *TEST EDI0524
           MOVE A-8 TO E-8
           DISPLAY 'EDI0524 <' E-8 '>'.
      *TEST EDI0525
           MOVE A-9 TO E-9
           DISPLAY 'EDI0525 <' E-9 '>'.
      *TEST EDI0526
           MOVE A-10 TO E-10
           DISPLAY 'EDI0526 <' E-10 '>'.
      *TEST EDI0527
           MOVE A-11 TO E-11
           DISPLAY 'EDI0527 <' E-11 '>'.
      *TEST EDI0528
           MOVE A-12 TO E-12
           DISPLAY 'EDI0528 <' E-12 '>'.
      *TEST EDI0529
           MOVE A-13 TO E-13
           DISPLAY 'EDI0529 <' E-13 '>'.
      *TEST EDI0530
           MOVE A-14 TO E-14
           DISPLAY 'EDI0530 <' E-14 '>'.
      *TEST EDI0531
           MOVE A-15 TO E-15
           DISPLAY 'EDI0531 <' E-15 '>'.
      *TEST EDI0532
           MOVE A-16 TO E-16
           DISPLAY 'EDI0532 <' E-16 '>'.
      *TEST EDI0533
           MOVE A-17 TO E-17
           DISPLAY 'EDI0533 <' E-17 '>'.
      *TEST EDI0534
           MOVE A-18 TO E-18
           DISPLAY 'EDI0534 <' E-18 '>'.
      *TEST EDI0535
           MOVE A-19 TO E-19
           DISPLAY 'EDI0535 <' E-19 '>'.
      *TEST EDI0536
           MOVE A-20 TO E-20
           DISPLAY 'EDI0536 <' E-20 '>'.
      *TEST EDI0537
           MOVE A-21 TO E-21
           DISPLAY 'EDI0537 <' E-21 '>'.
      *TEST EDI0538
           MOVE A-22 TO E-22
           DISPLAY 'EDI0538 <' E-22 '>'.
      *TEST EDI0539
           MOVE A-23 TO E-23
           DISPLAY 'EDI0539 <' E-23 '>'.
      *TEST EDI0540
           MOVE A-24 TO E-24
           DISPLAY 'EDI0540 <' E-24 '>'.
      *TEST EDI0541
           MOVE A-25 TO E-25
           DISPLAY 'EDI0541 <' E-25 '>'.
      *TEST EDI0542
           MOVE A-26 TO E-26
           DISPLAY 'EDI0542 <' E-26 '>'.
      *TEST EDI0543
           MOVE A-27 TO E-27
           DISPLAY 'EDI0543 <' E-27 '>'.
      *TEST EDI0544
           MOVE A-28 TO E-28
           DISPLAY 'EDI0544 <' E-28 '>'.
      *TEST EDI0545
           MOVE A-29 TO E-29
           DISPLAY 'EDI0545 <' E-29 '>'.
      *TEST EDI0546
           MOVE A-30 TO E-30
           DISPLAY 'EDI0546 <' E-30 '>'.
      *TEST EDI0547
           MOVE A-31 TO E-31
           DISPLAY 'EDI0547 <' E-31 '>'.
      *TEST EDI0548
           MOVE A-32 TO E-32
           DISPLAY 'EDI0548 <' E-32 '>'.
      *TEST EDI0549
           MOVE A-33 TO E-33
           DISPLAY 'EDI0549 <' E-33 '>'.
      *TEST EDI0550
           MOVE A-34 TO E-34
           DISPLAY 'EDI0550 <' E-34 '>'.
      *TEST EDI0551
           MOVE A-35 TO E-35
           DISPLAY 'EDI0551 <' E-35 '>'.
      *TEST EDI0552
           MOVE A-36 TO E-36
           DISPLAY 'EDI0552 <' E-36 '>'.
      *TEST EDI0553
           MOVE A-37 TO E-37
           DISPLAY 'EDI0553 <' E-37 '>'.
      *TEST EDI0554
           MOVE A-38 TO E-38
           DISPLAY 'EDI0554 <' E-38 '>'.
      *TEST EDI0555
           MOVE A-39 TO E-39
           DISPLAY 'EDI0555 <' E-39 '>'.
      *TEST EDI0556
           MOVE A-40 TO E-40
           DISPLAY 'EDI0556 <' E-40 '>'.
      *TEST EDI0557
           MOVE A-41 TO E-41
           DISPLAY 'EDI0557 <' E-41 '>'.
      *TEST EDI0558
           MOVE A-42 TO E-42
           DISPLAY 'EDI0558 <' E-42 '>'.
      *TEST EDI0559
           MOVE A-43 TO E-43
           DISPLAY 'EDI0559 <' E-43 '>'.
      *TEST EDI0560
           MOVE A-44 TO E-44
           DISPLAY 'EDI0560 <' E-44 '>'.
      *TEST EDI0561
           MOVE A-45 TO E-45
           DISPLAY 'EDI0561 <' E-45 '>'.
      *TEST EDI0562
           MOVE A-46 TO E-46
           DISPLAY 'EDI0562 <' E-46 '>'.
      *TEST EDI0563
           MOVE A-47 TO E-47
           DISPLAY 'EDI0563 <' E-47 '>'.
      *TEST EDI0564
           MOVE A-48 TO E-48
           DISPLAY 'EDI0564 <' E-48 '>'.
      *TEST EDI0565
           MOVE A-49 TO E-49
           DISPLAY 'EDI0565 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDI11'
           STOP RUN.
