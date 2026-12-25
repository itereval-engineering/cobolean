       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDI12.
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
       01 A-0 PIC S9(2)V9(1) COMP-3 VALUE 0.6.
       01 E-0 PIC --,--9.99.
       01 A-1 PIC S9(3)V9(2) COMP-3 VALUE 0.15.
       01 E-1 PIC $$$,$$$.$$.
       01 A-2 PIC S9(6)V9(2) COMP-3 VALUE 706018.77.
       01 E-2 PIC ZZB9/9.
       01 A-3 PIC S9(3) COMP-3 VALUE -83.
       01 E-3 PIC ZZ0ZZ9.
       01 A-4 PIC S9(7) COMP-3 VALUE 5486674.
       01 E-4 PIC ZZ0ZZ9.
       01 A-5 PIC S9(7) COMP-3 VALUE -9051834.
       01 E-5 PIC -9(5) BLANK WHEN ZERO.
       01 A-6 PIC S9(3)V9(3) COMP-3 VALUE 8.232.
       01 E-6 PIC --,---.--.
       01 A-7 PIC S9(5)V9(1) COMP-3 VALUE -96791.0.
       01 E-7 PIC $ZZ,ZZ9.99.
       01 A-8 PIC S9(2)V9(3) COMP-3 VALUE -0.012.
       01 E-8 PIC *,***.99.
       01 A-9 PIC S9(6)V9(2) COMP-3 VALUE 0.05.
       01 E-9 PIC ZZ,ZZ9.99DB.
       01 A-10 PIC S9(7)V9(2) COMP-3 VALUE -1.16.
       01 E-10 PIC *(4)**.**.
       01 A-11 PIC S9(1)V9(1) COMP-3 VALUE 9.8.
       01 E-11 PIC +(3).
       01 A-12 PIC S9(5) COMP-3 VALUE 0.
       01 E-12 PIC +(2)9.99 BLANK WHEN ZERO.
       01 A-13 PIC S9(4) COMP-3 VALUE 1000.
       01 E-13 PIC +(6) BLANK WHEN ZERO.
       01 A-14 PIC S9(4)V9(2) COMP-3 VALUE 0.08.
       01 E-14 PIC 9(2)CR BLANK WHEN ZERO.
       01 A-15 PIC S9(6) COMP-3 VALUE 3.
       01 E-15 PIC Z(6)9.99+.
       01 A-16 PIC S9(1)V9(2) COMP-3 VALUE -1.00.
       01 E-16 PIC $ZZ,ZZ9.99.
       01 A-17 PIC S9(4)V9(2) COMP-3 VALUE 6156.34.
       01 E-17 PIC 99/99/99.
       01 A-18 PIC S9(4)V9(3) COMP-3 VALUE 0.000.
       01 E-18 PIC ZZ,ZZ9.99DB BLANK WHEN ZERO.
       01 A-19 PIC S9(4)V9(1) COMP-3 VALUE -9820.5.
       01 E-19 PIC $*,**9.99CR.
       01 A-20 PIC S9(7)V9(1) COMP-3 VALUE -9999999.9.
       01 E-20 PIC +9(4).9.
       01 A-21 PIC S9(3)V9(2) COMP-3 VALUE -999.99.
       01 E-21 PIC Z(6)9.99CR.
       01 A-22 PIC S9(4)V9(3) COMP-3 VALUE 2881.312.
       01 E-22 PIC Z(4)9B-.
       01 A-23 PIC S9(5)V9(2) COMP-3 VALUE 41983.44.
       01 E-23 PIC 9(6).99 BLANK WHEN ZERO.
       01 A-24 PIC S9(4)V9(2) COMP-3 VALUE 0.32.
       01 E-24 PIC *,***.99.
       01 A-25 PIC S9(5)V9(1) COMP-3 VALUE -98481.4.
       01 E-25 PIC BZZ9.9.
       01 A-26 PIC S9(7)V9(2) COMP-3 VALUE 0.06.
       01 E-26 PIC $(2).
       01 A-27 PIC S9(7)V9(2) COMP-3 VALUE 4421041.52.
       01 E-27 PIC ZZB9/9.
       01 A-28 PIC S9(2) COMP-3 VALUE 0.
       01 E-28 PIC $(5)9.99 BLANK WHEN ZERO.
       01 A-29 PIC S9(4)V9(1) COMP-3 VALUE -0.2.
       01 E-29 PIC $$,$$9.99.
       01 A-30 PIC S9(4) COMP-3 VALUE 9068.
       01 E-30 PIC Z(3)9.99CR.
       01 A-31 PIC S9(1)V9(2) COMP-3 VALUE 0.99.
       01 E-31 PIC $ZZ,ZZ9.99.
       01 A-32 PIC S9(6)V9(2) COMP-3 VALUE 4383.76.
       01 E-32 PIC ZZB9/9.
       01 A-33 PIC S9(1)V9(2) COMP-3 VALUE 8.97.
       01 E-33 PIC -9(6).
       01 A-34 PIC S9(1)V9(1) COMP-3 VALUE 9.8.
       01 E-34 PIC 9(5).99.
       01 A-35 PIC S9(6)V9(2) COMP-3 VALUE 0.00.
       01 E-35 PIC ++,++9.
       01 A-36 PIC S9(3) COMP-3 VALUE 180.
       01 E-36 PIC Z(6)9.99CR.
       01 A-37 PIC S9(5)V9(1) COMP-3 VALUE 5.1.
       01 E-37 PIC Z(2).99.
       01 A-38 PIC S9(1)V9(2) COMP-3 VALUE 0.00.
       01 E-38 PIC $(4)9.99.
       01 A-39 PIC S9(4)V9(3) COMP-3 VALUE 8.893.
       01 E-39 PIC ZZ0ZZ9.
       01 A-40 PIC S9(5)V9(2) COMP-3 VALUE -51048.79.
       01 E-40 PIC BZZ9.9.
       01 A-41 PIC S9(2) COMP-3 VALUE -6.
       01 E-41 PIC -(6)9.99.
       01 A-42 PIC S9(2)V9(2) COMP-3 VALUE 33.33.
       01 E-42 PIC +9(2).9 BLANK WHEN ZERO.
       01 A-43 PIC S9(5)V9(1) COMP-3 VALUE 0.0.
       01 E-43 PIC 99/99/99 BLANK WHEN ZERO.
       01 A-44 PIC S9(2)V9(3) COMP-3 VALUE -0.100.
       01 E-44 PIC **,***,**9.99-.
       01 A-45 PIC S9(6)V9(2) COMP-3 VALUE -9.40.
       01 E-45 PIC 9(6)CR.
       01 A-46 PIC S9(3) COMP-3 VALUE 175.
       01 E-46 PIC **,***,**9.99-.
       01 A-47 PIC S9(5)V9(2) COMP-3 VALUE -1.00.
       01 E-47 PIC *(6)9.99.
       01 A-48 PIC S9(1)V9(2) COMP-3 VALUE 0.09.
       01 E-48 PIC $ZZ,ZZ9.99.
       01 A-49 PIC S9(3)V9(2) COMP-3 VALUE -999.99.
       01 E-49 PIC BZZ9.9.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDI12'.
      *TEST EDI0566
           MOVE A-0 TO E-0
           DISPLAY 'EDI0566 <' E-0 '>'.
      *TEST EDI0567
           MOVE A-1 TO E-1
           DISPLAY 'EDI0567 <' E-1 '>'.
      *TEST EDI0568
           MOVE A-2 TO E-2
           DISPLAY 'EDI0568 <' E-2 '>'.
      *TEST EDI0569
           MOVE A-3 TO E-3
           DISPLAY 'EDI0569 <' E-3 '>'.
      *TEST EDI0570
           MOVE A-4 TO E-4
           DISPLAY 'EDI0570 <' E-4 '>'.
      *TEST EDI0571
           MOVE A-5 TO E-5
           DISPLAY 'EDI0571 <' E-5 '>'.
      *TEST EDI0572
           MOVE A-6 TO E-6
           DISPLAY 'EDI0572 <' E-6 '>'.
      *TEST EDI0573
           MOVE A-7 TO E-7
           DISPLAY 'EDI0573 <' E-7 '>'.
      *TEST EDI0575
           MOVE A-8 TO E-8
           DISPLAY 'EDI0575 <' E-8 '>'.
      *TEST EDI0576
           MOVE A-9 TO E-9
           DISPLAY 'EDI0576 <' E-9 '>'.
      *TEST EDI0577
           MOVE A-10 TO E-10
           DISPLAY 'EDI0577 <' E-10 '>'.
      *TEST EDI0578
           MOVE A-11 TO E-11
           DISPLAY 'EDI0578 <' E-11 '>'.
      *TEST EDI0579
           MOVE A-12 TO E-12
           DISPLAY 'EDI0579 <' E-12 '>'.
      *TEST EDI0580
           MOVE A-13 TO E-13
           DISPLAY 'EDI0580 <' E-13 '>'.
      *TEST EDI0581
           MOVE A-14 TO E-14
           DISPLAY 'EDI0581 <' E-14 '>'.
      *TEST EDI0582
           MOVE A-15 TO E-15
           DISPLAY 'EDI0582 <' E-15 '>'.
      *TEST EDI0583
           MOVE A-16 TO E-16
           DISPLAY 'EDI0583 <' E-16 '>'.
      *TEST EDI0584
           MOVE A-17 TO E-17
           DISPLAY 'EDI0584 <' E-17 '>'.
      *TEST EDI0585
           MOVE A-18 TO E-18
           DISPLAY 'EDI0585 <' E-18 '>'.
      *TEST EDI0586
           MOVE A-19 TO E-19
           DISPLAY 'EDI0586 <' E-19 '>'.
      *TEST EDI0587
           MOVE A-20 TO E-20
           DISPLAY 'EDI0587 <' E-20 '>'.
      *TEST EDI0588
           MOVE A-21 TO E-21
           DISPLAY 'EDI0588 <' E-21 '>'.
      *TEST EDI0589
           MOVE A-22 TO E-22
           DISPLAY 'EDI0589 <' E-22 '>'.
      *TEST EDI0590
           MOVE A-23 TO E-23
           DISPLAY 'EDI0590 <' E-23 '>'.
      *TEST EDI0591
           MOVE A-24 TO E-24
           DISPLAY 'EDI0591 <' E-24 '>'.
      *TEST EDI0592
           MOVE A-25 TO E-25
           DISPLAY 'EDI0592 <' E-25 '>'.
      *TEST EDI0593
           MOVE A-26 TO E-26
           DISPLAY 'EDI0593 <' E-26 '>'.
      *TEST EDI0594
           MOVE A-27 TO E-27
           DISPLAY 'EDI0594 <' E-27 '>'.
      *TEST EDI0595
           MOVE A-28 TO E-28
           DISPLAY 'EDI0595 <' E-28 '>'.
      *TEST EDI0596
           MOVE A-29 TO E-29
           DISPLAY 'EDI0596 <' E-29 '>'.
      *TEST EDI0597
           MOVE A-30 TO E-30
           DISPLAY 'EDI0597 <' E-30 '>'.
      *TEST EDI0598
           MOVE A-31 TO E-31
           DISPLAY 'EDI0598 <' E-31 '>'.
      *TEST EDI0599
           MOVE A-32 TO E-32
           DISPLAY 'EDI0599 <' E-32 '>'.
      *TEST EDI0600
           MOVE A-33 TO E-33
           DISPLAY 'EDI0600 <' E-33 '>'.
      *TEST EDI0601
           MOVE A-34 TO E-34
           DISPLAY 'EDI0601 <' E-34 '>'.
      *TEST EDI0602
           MOVE A-35 TO E-35
           DISPLAY 'EDI0602 <' E-35 '>'.
      *TEST EDI0603
           MOVE A-36 TO E-36
           DISPLAY 'EDI0603 <' E-36 '>'.
      *TEST EDI0604
           MOVE A-37 TO E-37
           DISPLAY 'EDI0604 <' E-37 '>'.
      *TEST EDI0605
           MOVE A-38 TO E-38
           DISPLAY 'EDI0605 <' E-38 '>'.
      *TEST EDI0606
           MOVE A-39 TO E-39
           DISPLAY 'EDI0606 <' E-39 '>'.
      *TEST EDI0607
           MOVE A-40 TO E-40
           DISPLAY 'EDI0607 <' E-40 '>'.
      *TEST EDI0608
           MOVE A-41 TO E-41
           DISPLAY 'EDI0608 <' E-41 '>'.
      *TEST EDI0609
           MOVE A-42 TO E-42
           DISPLAY 'EDI0609 <' E-42 '>'.
      *TEST EDI0610
           MOVE A-43 TO E-43
           DISPLAY 'EDI0610 <' E-43 '>'.
      *TEST EDI0611
           MOVE A-44 TO E-44
           DISPLAY 'EDI0611 <' E-44 '>'.
      *TEST EDI0612
           MOVE A-45 TO E-45
           DISPLAY 'EDI0612 <' E-45 '>'.
      *TEST EDI0613
           MOVE A-46 TO E-46
           DISPLAY 'EDI0613 <' E-46 '>'.
      *TEST EDI0614
           MOVE A-47 TO E-47
           DISPLAY 'EDI0614 <' E-47 '>'.
      *TEST EDI0615
           MOVE A-48 TO E-48
           DISPLAY 'EDI0615 <' E-48 '>'.
      *TEST EDI0616
           MOVE A-49 TO E-49
           DISPLAY 'EDI0616 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDI12'
           STOP RUN.
