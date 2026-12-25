       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDI13.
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
       01 A-0 PIC S9(6)V9(2) COMP-3 VALUE -0.10.
       01 E-0 PIC ZZZ,ZZZ,ZZ9.
       01 A-1 PIC S9(6)V9(2) COMP-3 VALUE 7.32.
       01 E-1 PIC 0Z(5)9.
       01 A-2 PIC S9(2)V9(2) COMP-3 VALUE -99.99.
       01 E-2 PIC $(6).
       01 A-3 PIC S9(5)V9(2) COMP-3 VALUE 8.53.
       01 E-3 PIC *(2)**.**.
       01 A-4 PIC S9(5)V9(2) COMP-3 VALUE -54784.89.
       01 E-4 PIC --,---.--.
       01 A-5 PIC S9(2)V9(2) COMP-3 VALUE 36.46.
       01 E-5 PIC Z(5)9.
       01 A-6 PIC S9(4)V9(1) COMP-3 VALUE 9999.9.
       01 E-6 PIC **,***,**9.99-.
       01 A-7 PIC S9(3)V9(3) COMP-3 VALUE 0.000.
       01 E-7 PIC $$$,$$$.$$ BLANK WHEN ZERO.
       01 A-8 PIC S9(7)V9(1) COMP-3 VALUE 9492750.3.
       01 E-8 PIC -(2)9.99.
       01 A-9 PIC S9(6)V9(3) COMP-3 VALUE 0.024.
       01 E-9 PIC ZZ,ZZZ.ZZCR BLANK WHEN ZERO.
       01 A-10 PIC S9(7)V9(3) COMP-3 VALUE -9999999.999.
       01 E-10 PIC Z(5)9.99CR.
       01 A-11 PIC S9(2)V9(1) COMP-3 VALUE 4.6.
       01 E-11 PIC ZZ0ZZ9.
       01 A-12 PIC S9(5)V9(1) COMP-3 VALUE -99999.9.
       01 E-12 PIC Z(6)ZZ.ZZ.
       01 A-13 PIC S9(7) COMP-3 VALUE 0.
       01 E-13 PIC +(2).
       01 A-14 PIC S9(3)V9(3) COMP-3 VALUE 0.078.
       01 E-14 PIC +(2)9.99.
       01 A-15 PIC S9(5) COMP-3 VALUE 10000.
       01 E-15 PIC Z(5)9.99-.
       01 A-16 PIC S9(4)V9(2) COMP-3 VALUE -7729.18.
       01 E-16 PIC Z(3)ZZ.ZZ.
       01 A-17 PIC S9(1)V9(2) COMP-3 VALUE -5.74.
       01 E-17 PIC Z(3)9.99+.
       01 A-18 PIC S9(7)V9(3) COMP-3 VALUE -9999999.999.
       01 E-18 PIC +(2).
       01 A-19 PIC S9(5)V9(1) COMP-3 VALUE 0.0.
       01 E-19 PIC 9(4)CR.
       01 A-20 PIC S9(7)V9(3) COMP-3 VALUE -0.043.
       01 E-20 PIC ZZ0ZZ9.
       01 A-21 PIC S9(4)V9(2) COMP-3 VALUE 1.43.
       01 E-21 PIC *,***.99.
       01 A-22 PIC S9(5) COMP-3 VALUE -34892.
       01 E-22 PIC ****.
       01 A-23 PIC S9(6)V9(2) COMP-3 VALUE -752412.66.
       01 E-23 PIC +9(4).9.
       01 A-24 PIC S9(4)V9(3) COMP-3 VALUE 0.008.
       01 E-24 PIC $(3)9.99.
       01 A-25 PIC S9(7)V9(3) COMP-3 VALUE 0.000.
       01 E-25 PIC ZZ,ZZ9.99DB.
       01 A-26 PIC S9(1) COMP-3 VALUE -7.
       01 E-26 PIC Z(5)9.99+.
       01 A-27 PIC S9(5)V9(1) COMP-3 VALUE 64429.2.
       01 E-27 PIC 0Z(5)9.
       01 A-28 PIC S9(7) COMP-3 VALUE 7.
       01 E-28 PIC ZZ,ZZZ.ZZCR BLANK WHEN ZERO.
       01 A-29 PIC S9(6)V9(2) COMP-3 VALUE 0.01.
       01 E-29 PIC $$,$$9.99.
       01 A-30 PIC S9(3)V9(2) COMP-3 VALUE -401.82.
       01 E-30 PIC Z(4)9.99.
       01 A-31 PIC S9(3)V9(2) COMP-3 VALUE 345.17.
       01 E-31 PIC Z(2)9B- BLANK WHEN ZERO.
       01 A-32 PIC S9(1)V9(2) COMP-3 VALUE 0.08.
       01 E-32 PIC +(4)9.99.
       01 A-33 PIC S9(1) COMP-3 VALUE 0.
       01 E-33 PIC 99/99/99.
       01 A-34 PIC S9(4)V9(1) COMP-3 VALUE 0.1.
       01 E-34 PIC -(2)9.99.
       01 A-35 PIC S9(7)V9(1) COMP-3 VALUE -66.2.
       01 E-35 PIC --,---.--.
       01 A-36 PIC S9(3)V9(1) COMP-3 VALUE 0.6.
       01 E-36 PIC 99/99/99.
       01 A-37 PIC S9(5)V9(1) COMP-3 VALUE 10000.0.
       01 E-37 PIC $$$,$$$.$$.
       01 A-38 PIC S9(2)V9(2) COMP-3 VALUE -37.57.
       01 E-38 PIC +ZZ,ZZ9.9.
       01 A-39 PIC S9(2)V9(2) COMP-3 VALUE 0.00.
       01 E-39 PIC Z(3)9 BLANK WHEN ZERO.
       01 A-40 PIC S9(6)V9(1) COMP-3 VALUE -791.9.
       01 E-40 PIC Z(3)9B-.
       01 A-41 PIC S9(2)V9(3) COMP-3 VALUE 0.000.
       01 E-41 PIC ++,++9.
       01 A-42 PIC S9(2) COMP-3 VALUE 0.
       01 E-42 PIC --,--9.99 BLANK WHEN ZERO.
       01 A-43 PIC S9(2)V9(2) COMP-3 VALUE 0.83.
       01 E-43 PIC -9(4).
       01 A-44 PIC S9(2)V9(1) COMP-3 VALUE 3.7.
       01 E-44 PIC Z(2)9.99CR.
       01 A-45 PIC S9(3) COMP-3 VALUE 38.
       01 E-45 PIC ZZ0ZZ9.
       01 A-46 PIC S9(1)V9(1) COMP-3 VALUE 0.9.
       01 E-46 PIC *(4)**.**.
       01 A-47 PIC S9(7)V9(1) COMP-3 VALUE 0.8.
       01 E-47 PIC ****.
       01 A-48 PIC S9(6)V9(2) COMP-3 VALUE -100000.00.
       01 E-48 PIC $$$,$$$.$$.
       01 A-49 PIC S9(2)V9(3) COMP-3 VALUE 93.463.
       01 E-49 PIC ++,++9.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDI13'.
      *TEST EDI0617
           MOVE A-0 TO E-0
           DISPLAY 'EDI0617 <' E-0 '>'.
      *TEST EDI0618
           MOVE A-1 TO E-1
           DISPLAY 'EDI0618 <' E-1 '>'.
      *TEST EDI0619
           MOVE A-2 TO E-2
           DISPLAY 'EDI0619 <' E-2 '>'.
      *TEST EDI0620
           MOVE A-3 TO E-3
           DISPLAY 'EDI0620 <' E-3 '>'.
      *TEST EDI0621
           MOVE A-4 TO E-4
           DISPLAY 'EDI0621 <' E-4 '>'.
      *TEST EDI0622
           MOVE A-5 TO E-5
           DISPLAY 'EDI0622 <' E-5 '>'.
      *TEST EDI0623
           MOVE A-6 TO E-6
           DISPLAY 'EDI0623 <' E-6 '>'.
      *TEST EDI0624
           MOVE A-7 TO E-7
           DISPLAY 'EDI0624 <' E-7 '>'.
      *TEST EDI0625
           MOVE A-8 TO E-8
           DISPLAY 'EDI0625 <' E-8 '>'.
      *TEST EDI0626
           MOVE A-9 TO E-9
           DISPLAY 'EDI0626 <' E-9 '>'.
      *TEST EDI0627
           MOVE A-10 TO E-10
           DISPLAY 'EDI0627 <' E-10 '>'.
      *TEST EDI0628
           MOVE A-11 TO E-11
           DISPLAY 'EDI0628 <' E-11 '>'.
      *TEST EDI0629
           MOVE A-12 TO E-12
           DISPLAY 'EDI0629 <' E-12 '>'.
      *TEST EDI0630
           MOVE A-13 TO E-13
           DISPLAY 'EDI0630 <' E-13 '>'.
      *TEST EDI0631
           MOVE A-14 TO E-14
           DISPLAY 'EDI0631 <' E-14 '>'.
      *TEST EDI0632
           MOVE A-15 TO E-15
           DISPLAY 'EDI0632 <' E-15 '>'.
      *TEST EDI0633
           MOVE A-16 TO E-16
           DISPLAY 'EDI0633 <' E-16 '>'.
      *TEST EDI0634
           MOVE A-17 TO E-17
           DISPLAY 'EDI0634 <' E-17 '>'.
      *TEST EDI0635
           MOVE A-18 TO E-18
           DISPLAY 'EDI0635 <' E-18 '>'.
      *TEST EDI0636
           MOVE A-19 TO E-19
           DISPLAY 'EDI0636 <' E-19 '>'.
      *TEST EDI0637
           MOVE A-20 TO E-20
           DISPLAY 'EDI0637 <' E-20 '>'.
      *TEST EDI0638
           MOVE A-21 TO E-21
           DISPLAY 'EDI0638 <' E-21 '>'.
      *TEST EDI0639
           MOVE A-22 TO E-22
           DISPLAY 'EDI0639 <' E-22 '>'.
      *TEST EDI0640
           MOVE A-23 TO E-23
           DISPLAY 'EDI0640 <' E-23 '>'.
      *TEST EDI0641
           MOVE A-24 TO E-24
           DISPLAY 'EDI0641 <' E-24 '>'.
      *TEST EDI0642
           MOVE A-25 TO E-25
           DISPLAY 'EDI0642 <' E-25 '>'.
      *TEST EDI0643
           MOVE A-26 TO E-26
           DISPLAY 'EDI0643 <' E-26 '>'.
      *TEST EDI0644
           MOVE A-27 TO E-27
           DISPLAY 'EDI0644 <' E-27 '>'.
      *TEST EDI0645
           MOVE A-28 TO E-28
           DISPLAY 'EDI0645 <' E-28 '>'.
      *TEST EDI0646
           MOVE A-29 TO E-29
           DISPLAY 'EDI0646 <' E-29 '>'.
      *TEST EDI0647
           MOVE A-30 TO E-30
           DISPLAY 'EDI0647 <' E-30 '>'.
      *TEST EDI0648
           MOVE A-31 TO E-31
           DISPLAY 'EDI0648 <' E-31 '>'.
      *TEST EDI0649
           MOVE A-32 TO E-32
           DISPLAY 'EDI0649 <' E-32 '>'.
      *TEST EDI0650
           MOVE A-33 TO E-33
           DISPLAY 'EDI0650 <' E-33 '>'.
      *TEST EDI0651
           MOVE A-34 TO E-34
           DISPLAY 'EDI0651 <' E-34 '>'.
      *TEST EDI0652
           MOVE A-35 TO E-35
           DISPLAY 'EDI0652 <' E-35 '>'.
      *TEST EDI0653
           MOVE A-36 TO E-36
           DISPLAY 'EDI0653 <' E-36 '>'.
      *TEST EDI0654
           MOVE A-37 TO E-37
           DISPLAY 'EDI0654 <' E-37 '>'.
      *TEST EDI0655
           MOVE A-38 TO E-38
           DISPLAY 'EDI0655 <' E-38 '>'.
      *TEST EDI0656
           MOVE A-39 TO E-39
           DISPLAY 'EDI0656 <' E-39 '>'.
      *TEST EDI0657
           MOVE A-40 TO E-40
           DISPLAY 'EDI0657 <' E-40 '>'.
      *TEST EDI0659
           MOVE A-41 TO E-41
           DISPLAY 'EDI0659 <' E-41 '>'.
      *TEST EDI0660
           MOVE A-42 TO E-42
           DISPLAY 'EDI0660 <' E-42 '>'.
      *TEST EDI0661
           MOVE A-43 TO E-43
           DISPLAY 'EDI0661 <' E-43 '>'.
      *TEST EDI0662
           MOVE A-44 TO E-44
           DISPLAY 'EDI0662 <' E-44 '>'.
      *TEST EDI0663
           MOVE A-45 TO E-45
           DISPLAY 'EDI0663 <' E-45 '>'.
      *TEST EDI0664
           MOVE A-46 TO E-46
           DISPLAY 'EDI0664 <' E-46 '>'.
      *TEST EDI0665
           MOVE A-47 TO E-47
           DISPLAY 'EDI0665 <' E-47 '>'.
      *TEST EDI0666
           MOVE A-48 TO E-48
           DISPLAY 'EDI0666 <' E-48 '>'.
      *TEST EDI0667
           MOVE A-49 TO E-49
           DISPLAY 'EDI0667 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDI13'
           STOP RUN.
