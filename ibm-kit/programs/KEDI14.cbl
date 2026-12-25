       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDI14.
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
       01 A-0 PIC S9(3)V9(2) COMP-3 VALUE 67.50.
       01 E-0 PIC Z(4)9.99-.
       01 A-1 PIC S9(5) COMP-3 VALUE 0.
       01 E-1 PIC --,---.-- BLANK WHEN ZERO.
       01 A-2 PIC S9(6)V9(2) COMP-3 VALUE 0.99.
       01 E-2 PIC 99/99/99.
       01 A-3 PIC S9(5)V9(1) COMP-3 VALUE 4.7.
       01 E-3 PIC Z(3).99.
       01 A-4 PIC S9(1)V9(3) COMP-3 VALUE 1.000.
       01 E-4 PIC ZZ,ZZZ.ZZCR.
       01 A-5 PIC S9(7)V9(2) COMP-3 VALUE -9999999.99.
       01 E-5 PIC +(2)9.99 BLANK WHEN ZERO.
       01 A-6 PIC S9(3)V9(2) COMP-3 VALUE 463.40.
       01 E-6 PIC ****.
       01 A-7 PIC S9(1)V9(2) COMP-3 VALUE -8.46.
       01 E-7 PIC Z(4)9.99.
       01 A-8 PIC S9(7)V9(2) COMP-3 VALUE 0.23.
       01 E-8 PIC Z(4)9.99CR.
       01 A-9 PIC S9(6)V9(3) COMP-3 VALUE -81689.356.
       01 E-9 PIC BZZ9.9.
       01 A-10 PIC S9(1)V9(2) COMP-3 VALUE -6.43.
       01 E-10 PIC $ZZ,ZZ9.99.
       01 A-11 PIC S9(7)V9(1) COMP-3 VALUE -9388979.7.
       01 E-11 PIC --,---.--.
       01 A-12 PIC S9(4)V9(1) COMP-3 VALUE 0.0.
       01 E-12 PIC Z(2)9.99CR.
       01 A-13 PIC S9(1)V9(3) COMP-3 VALUE 7.430.
       01 E-13 PIC Z(4)9.99-.
       01 A-14 PIC S9(7)V9(2) COMP-3 VALUE 0.00.
       01 E-14 PIC ****.
       01 A-15 PIC S9(6)V9(2) COMP-3 VALUE 0.05.
       01 E-15 PIC 0Z(5)9.
       01 A-16 PIC S9(5)V9(2) COMP-3 VALUE 6.56.
       01 E-16 PIC +ZZ,ZZ9.9.
       01 A-17 PIC S9(6)V9(3) COMP-3 VALUE 24.718.
       01 E-17 PIC Z(4)9.
       01 A-18 PIC S9(7)V9(3) COMP-3 VALUE 0.100.
       01 E-18 PIC -(4)9.99.
       01 A-19 PIC S9(2)V9(3) COMP-3 VALUE -84.208.
       01 E-19 PIC $$$,$$$.$$.
       01 A-20 PIC S9(2) COMP-3 VALUE -90.
       01 E-20 PIC ZZ,ZZ9.99DB.
       01 A-21 PIC S9(5)V9(3) COMP-3 VALUE 99999.999.
       01 E-21 PIC 9(4).99.
       01 A-22 PIC S9(3)V9(3) COMP-3 VALUE 0.038.
       01 E-22 PIC $(6)9.99.
       01 A-23 PIC S9(3)V9(2) COMP-3 VALUE 100.00.
       01 E-23 PIC Z(6)ZZ.ZZ.
       01 A-24 PIC S9(5) COMP-3 VALUE -52158.
       01 E-24 PIC *(3)9.99.
       01 A-25 PIC S9(7)V9(3) COMP-3 VALUE -2814651.369.
       01 E-25 PIC --,---.--.
       01 A-26 PIC S9(3)V9(2) COMP-3 VALUE 6.28.
       01 E-26 PIC +ZZ,ZZ9.9.
       01 A-27 PIC S9(5)V9(1) COMP-3 VALUE 1.0.
       01 E-27 PIC 99/99/99 BLANK WHEN ZERO.
       01 A-28 PIC S9(5)V9(2) COMP-3 VALUE 5.87.
       01 E-28 PIC Z(6).99.
       01 A-29 PIC S9(4)V9(2) COMP-3 VALUE 3161.42.
       01 E-29 PIC $(2).
       01 A-30 PIC S9(4)V9(3) COMP-3 VALUE 3888.157.
       01 E-30 PIC 9B99B99 BLANK WHEN ZERO.
       01 A-31 PIC S9(5)V9(2) COMP-3 VALUE 460.02.
       01 E-31 PIC ZZ0ZZ9.
       01 A-32 PIC S9(2)V9(2) COMP-3 VALUE 4.86.
       01 E-32 PIC +(4).
       01 A-33 PIC S9(2)V9(1) COMP-3 VALUE 0.5.
       01 E-33 PIC ++,++9.
       01 A-34 PIC S9(7)V9(2) COMP-3 VALUE -1.00.
       01 E-34 PIC -(2)9.99.
       01 A-35 PIC S9(2)V9(2) COMP-3 VALUE 0.05.
       01 E-35 PIC ++,++9.
       01 A-36 PIC S9(3)V9(2) COMP-3 VALUE -0.17.
       01 E-36 PIC $(3)9.99.
       01 A-37 PIC S9(7)V9(2) COMP-3 VALUE 8179109.78.
       01 E-37 PIC BZZ9.9.
       01 A-38 PIC S9(3)V9(1) COMP-3 VALUE -9.9.
       01 E-38 PIC --,---.--.
       01 A-39 PIC S9(7)V9(1) COMP-3 VALUE -2928192.4.
       01 E-39 PIC BZZ9.9.
       01 A-40 PIC S9(5)V9(2) COMP-3 VALUE 0.01.
       01 E-40 PIC 9B99B99.
       01 A-41 PIC S9(1)V9(1) COMP-3 VALUE -8.2.
       01 E-41 PIC +ZZ,ZZ9.9.
       01 A-42 PIC S9(2) COMP-3 VALUE 27.
       01 E-42 PIC ++,++9.
       01 A-43 PIC S9(3)V9(1) COMP-3 VALUE 897.2.
       01 E-43 PIC 0Z(4)9.
       01 A-44 PIC S9(7) COMP-3 VALUE 0.
       01 E-44 PIC $(3)9.99 BLANK WHEN ZERO.
       01 A-45 PIC S9(7) COMP-3 VALUE 3796265.
       01 E-45 PIC **,***,**9.99-.
       01 A-46 PIC S9(3)V9(2) COMP-3 VALUE -282.60.
       01 E-46 PIC 99/99/99.
       01 A-47 PIC S9(3)V9(1) COMP-3 VALUE -9.9.
       01 E-47 PIC +ZZ,ZZ9.9.
       01 A-48 PIC S9(3)V9(3) COMP-3 VALUE 0.000.
       01 E-48 PIC Z(2)9B- BLANK WHEN ZERO.
       01 A-49 PIC S9(1)V9(2) COMP-3 VALUE 1.00.
       01 E-49 PIC BZZ9.9.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDI14'.
      *TEST EDI0668
           MOVE A-0 TO E-0
           DISPLAY 'EDI0668 <' E-0 '>'.
      *TEST EDI0669
           MOVE A-1 TO E-1
           DISPLAY 'EDI0669 <' E-1 '>'.
      *TEST EDI0670
           MOVE A-2 TO E-2
           DISPLAY 'EDI0670 <' E-2 '>'.
      *TEST EDI0671
           MOVE A-3 TO E-3
           DISPLAY 'EDI0671 <' E-3 '>'.
      *TEST EDI0672
           MOVE A-4 TO E-4
           DISPLAY 'EDI0672 <' E-4 '>'.
      *TEST EDI0673
           MOVE A-5 TO E-5
           DISPLAY 'EDI0673 <' E-5 '>'.
      *TEST EDI0674
           MOVE A-6 TO E-6
           DISPLAY 'EDI0674 <' E-6 '>'.
      *TEST EDI0675
           MOVE A-7 TO E-7
           DISPLAY 'EDI0675 <' E-7 '>'.
      *TEST EDI0676
           MOVE A-8 TO E-8
           DISPLAY 'EDI0676 <' E-8 '>'.
      *TEST EDI0677
           MOVE A-9 TO E-9
           DISPLAY 'EDI0677 <' E-9 '>'.
      *TEST EDI0678
           MOVE A-10 TO E-10
           DISPLAY 'EDI0678 <' E-10 '>'.
      *TEST EDI0679
           MOVE A-11 TO E-11
           DISPLAY 'EDI0679 <' E-11 '>'.
      *TEST EDI0680
           MOVE A-12 TO E-12
           DISPLAY 'EDI0680 <' E-12 '>'.
      *TEST EDI0681
           MOVE A-13 TO E-13
           DISPLAY 'EDI0681 <' E-13 '>'.
      *TEST EDI0682
           MOVE A-14 TO E-14
           DISPLAY 'EDI0682 <' E-14 '>'.
      *TEST EDI0683
           MOVE A-15 TO E-15
           DISPLAY 'EDI0683 <' E-15 '>'.
      *TEST EDI0684
           MOVE A-16 TO E-16
           DISPLAY 'EDI0684 <' E-16 '>'.
      *TEST EDI0685
           MOVE A-17 TO E-17
           DISPLAY 'EDI0685 <' E-17 '>'.
      *TEST EDI0686
           MOVE A-18 TO E-18
           DISPLAY 'EDI0686 <' E-18 '>'.
      *TEST EDI0687
           MOVE A-19 TO E-19
           DISPLAY 'EDI0687 <' E-19 '>'.
      *TEST EDI0688
           MOVE A-20 TO E-20
           DISPLAY 'EDI0688 <' E-20 '>'.
      *TEST EDI0689
           MOVE A-21 TO E-21
           DISPLAY 'EDI0689 <' E-21 '>'.
      *TEST EDI0690
           MOVE A-22 TO E-22
           DISPLAY 'EDI0690 <' E-22 '>'.
      *TEST EDI0691
           MOVE A-23 TO E-23
           DISPLAY 'EDI0691 <' E-23 '>'.
      *TEST EDI0692
           MOVE A-24 TO E-24
           DISPLAY 'EDI0692 <' E-24 '>'.
      *TEST EDI0693
           MOVE A-25 TO E-25
           DISPLAY 'EDI0693 <' E-25 '>'.
      *TEST EDI0694
           MOVE A-26 TO E-26
           DISPLAY 'EDI0694 <' E-26 '>'.
      *TEST EDI0695
           MOVE A-27 TO E-27
           DISPLAY 'EDI0695 <' E-27 '>'.
      *TEST EDI0696
           MOVE A-28 TO E-28
           DISPLAY 'EDI0696 <' E-28 '>'.
      *TEST EDI0697
           MOVE A-29 TO E-29
           DISPLAY 'EDI0697 <' E-29 '>'.
      *TEST EDI0698
           MOVE A-30 TO E-30
           DISPLAY 'EDI0698 <' E-30 '>'.
      *TEST EDI0699
           MOVE A-31 TO E-31
           DISPLAY 'EDI0699 <' E-31 '>'.
      *TEST EDI0700
           MOVE A-32 TO E-32
           DISPLAY 'EDI0700 <' E-32 '>'.
      *TEST EDI0701
           MOVE A-33 TO E-33
           DISPLAY 'EDI0701 <' E-33 '>'.
      *TEST EDI0702
           MOVE A-34 TO E-34
           DISPLAY 'EDI0702 <' E-34 '>'.
      *TEST EDI0703
           MOVE A-35 TO E-35
           DISPLAY 'EDI0703 <' E-35 '>'.
      *TEST EDI0704
           MOVE A-36 TO E-36
           DISPLAY 'EDI0704 <' E-36 '>'.
      *TEST EDI0705
           MOVE A-37 TO E-37
           DISPLAY 'EDI0705 <' E-37 '>'.
      *TEST EDI0706
           MOVE A-38 TO E-38
           DISPLAY 'EDI0706 <' E-38 '>'.
      *TEST EDI0707
           MOVE A-39 TO E-39
           DISPLAY 'EDI0707 <' E-39 '>'.
      *TEST EDI0708
           MOVE A-40 TO E-40
           DISPLAY 'EDI0708 <' E-40 '>'.
      *TEST EDI0709
           MOVE A-41 TO E-41
           DISPLAY 'EDI0709 <' E-41 '>'.
      *TEST EDI0710
           MOVE A-42 TO E-42
           DISPLAY 'EDI0710 <' E-42 '>'.
      *TEST EDI0711
           MOVE A-43 TO E-43
           DISPLAY 'EDI0711 <' E-43 '>'.
      *TEST EDI0712
           MOVE A-44 TO E-44
           DISPLAY 'EDI0712 <' E-44 '>'.
      *TEST EDI0713
           MOVE A-45 TO E-45
           DISPLAY 'EDI0713 <' E-45 '>'.
      *TEST EDI0714
           MOVE A-46 TO E-46
           DISPLAY 'EDI0714 <' E-46 '>'.
      *TEST EDI0715
           MOVE A-47 TO E-47
           DISPLAY 'EDI0715 <' E-47 '>'.
      *TEST EDI0716
           MOVE A-48 TO E-48
           DISPLAY 'EDI0716 <' E-48 '>'.
      *TEST EDI0717
           MOVE A-49 TO E-49
           DISPLAY 'EDI0717 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDI14'
           STOP RUN.
