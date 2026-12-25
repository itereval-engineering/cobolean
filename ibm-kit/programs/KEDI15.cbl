       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDI15.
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
       01 A-0 PIC S9(1) COMP-3 VALUE 6.
       01 E-0 PIC Z(3)9B-.
       01 A-1 PIC S9(7) COMP-3 VALUE -6.
       01 E-1 PIC 9(4).99.
       01 A-2 PIC S9(3)V9(1) COMP-3 VALUE 6.3.
       01 E-2 PIC *,***.99.
       01 A-3 PIC S9(5) COMP-3 VALUE -200.
       01 E-3 PIC $(5)9.99.
       01 A-4 PIC S9(4)V9(1) COMP-3 VALUE 9997.7.
       01 E-4 PIC *(5)**.**.
       01 A-5 PIC S9(7)V9(2) COMP-3 VALUE 1.00.
       01 E-5 PIC $ZZ,ZZ9.99.
       01 A-6 PIC S9(4) COMP-3 VALUE -9999.
       01 E-6 PIC 0Z(4)9.
       01 A-7 PIC S9(6)V9(2) COMP-3 VALUE 0.05.
       01 E-7 PIC ZZZ,ZZZ,ZZ9.
       01 A-8 PIC S9(5)V9(1) COMP-3 VALUE 65302.2.
       01 E-8 PIC -9(3) BLANK WHEN ZERO.
       01 A-9 PIC S9(3)V9(2) COMP-3 VALUE 284.86.
       01 E-9 PIC ZZ0ZZ9.
       01 A-10 PIC S9(5)V9(2) COMP-3 VALUE 46251.31.
       01 E-10 PIC ++,++9.
       01 A-11 PIC S9(1)V9(1) COMP-3 VALUE 0.0.
       01 E-11 PIC 9B99B99 BLANK WHEN ZERO.
       01 A-12 PIC S9(7) COMP-3 VALUE 3628627.
       01 E-12 PIC ZZ,ZZ9.99DB.
       01 A-13 PIC S9(3)V9(2) COMP-3 VALUE 6.25.
       01 E-13 PIC *(6)9.99.
       01 A-14 PIC S9(4)V9(2) COMP-3 VALUE -305.05.
       01 E-14 PIC 99/99/99.
       01 A-15 PIC S9(6)V9(1) COMP-3 VALUE 0.4.
       01 E-15 PIC $$$,$$$.$$.
       01 A-16 PIC S9(4)V9(3) COMP-3 VALUE -0.007.
       01 E-16 PIC Z(2)ZZ.ZZ BLANK WHEN ZERO.
       01 A-17 PIC S9(5)V9(3) COMP-3 VALUE 30256.213.
       01 E-17 PIC --,--9.99.
       01 A-18 PIC S9(2)V9(2) COMP-3 VALUE 0.07.
       01 E-18 PIC $(4).
       01 A-19 PIC S9(7)V9(1) COMP-3 VALUE 36.4.
       01 E-19 PIC Z,ZZZ.
       01 A-20 PIC S9(1)V9(2) COMP-3 VALUE 0.18.
       01 E-20 PIC **,***,**9.99-.
       01 A-21 PIC S9(5)V9(3) COMP-3 VALUE 81963.027.
       01 E-21 PIC +(3)9.99.
       01 A-22 PIC S9(7)V9(2) COMP-3 VALUE -0.07.
       01 E-22 PIC $$,$$9.99.
       01 A-23 PIC S9(5) COMP-3 VALUE 0.
       01 E-23 PIC 9(6).99 BLANK WHEN ZERO.
       01 A-24 PIC S9(4)V9(3) COMP-3 VALUE -1000.000.
       01 E-24 PIC *,***.99.
       01 A-25 PIC S9(1)V9(2) COMP-3 VALUE 0.03.
       01 E-25 PIC ****.
       01 A-26 PIC S9(2)V9(2) COMP-3 VALUE -9.99.
       01 E-26 PIC *,***.99.
       01 A-27 PIC S9(7) COMP-3 VALUE 9063985.
       01 E-27 PIC Z(6)9B-.
       01 A-28 PIC S9(3)V9(2) COMP-3 VALUE -4.68.
       01 E-28 PIC +(2).
       01 A-29 PIC S9(4) COMP-3 VALUE -31.
       01 E-29 PIC -9(5).
       01 A-30 PIC S9(5)V9(2) COMP-3 VALUE -3275.14.
       01 E-30 PIC ****.
       01 A-31 PIC S9(3)V9(1) COMP-3 VALUE -999.9.
       01 E-31 PIC +ZZ,ZZ9.9.
       01 A-32 PIC S9(1)V9(1) COMP-3 VALUE 7.4.
       01 E-32 PIC $$,$$9.99.
       01 A-33 PIC S9(5)V9(3) COMP-3 VALUE 99614.480.
       01 E-33 PIC $*,**9.99CR.
       01 A-34 PIC S9(7)V9(2) COMP-3 VALUE 290996.80.
       01 E-34 PIC Z(4)9.
       01 A-35 PIC S9(6)V9(1) COMP-3 VALUE 999999.9.
       01 E-35 PIC -(5)9.99.
       01 A-36 PIC S9(3) COMP-3 VALUE 7.
       01 E-36 PIC Z(2)9B-.
       01 A-37 PIC S9(2)V9(3) COMP-3 VALUE -0.219.
       01 E-37 PIC BZZ9.9.
       01 A-38 PIC S9(6)V9(3) COMP-3 VALUE -5.187.
       01 E-38 PIC $$,$$9.99 BLANK WHEN ZERO.
       01 A-39 PIC S9(6)V9(2) COMP-3 VALUE 0.01.
       01 E-39 PIC ZZZ,ZZZ,ZZ9.
       01 A-40 PIC S9(2)V9(2) COMP-3 VALUE 0.74.
       01 E-40 PIC Z(2)ZZ.ZZ.
       01 A-41 PIC S9(1)V9(2) COMP-3 VALUE 0.12.
       01 E-41 PIC $(4).
       01 A-42 PIC S9(7) COMP-3 VALUE 13.
       01 E-42 PIC *,***.99.
       01 A-43 PIC S9(1) COMP-3 VALUE 0.
       01 E-43 PIC Z(6)9B- BLANK WHEN ZERO.
       01 A-44 PIC S9(1)V9(1) COMP-3 VALUE 0.9.
       01 E-44 PIC 9(2)CR.
       01 A-45 PIC S9(3)V9(3) COMP-3 VALUE 0.000.
       01 E-45 PIC Z(2)9.99.
       01 A-46 PIC S9(3)V9(3) COMP-3 VALUE -0.004.
       01 E-46 PIC *(4)**.**.
       01 A-47 PIC S9(3)V9(2) COMP-3 VALUE -2.46.
       01 E-47 PIC Z(6)ZZ.ZZ.
       01 A-48 PIC S9(1)V9(2) COMP-3 VALUE 0.66.
       01 E-48 PIC $(6)9.99.
       01 A-49 PIC S9(5)V9(2) COMP-3 VALUE 37829.57.
       01 E-49 PIC Z(6)9.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDI15'.
      *TEST EDI0718
           MOVE A-0 TO E-0
           DISPLAY 'EDI0718 <' E-0 '>'.
      *TEST EDI0719
           MOVE A-1 TO E-1
           DISPLAY 'EDI0719 <' E-1 '>'.
      *TEST EDI0720
           MOVE A-2 TO E-2
           DISPLAY 'EDI0720 <' E-2 '>'.
      *TEST EDI0721
           MOVE A-3 TO E-3
           DISPLAY 'EDI0721 <' E-3 '>'.
      *TEST EDI0722
           MOVE A-4 TO E-4
           DISPLAY 'EDI0722 <' E-4 '>'.
      *TEST EDI0723
           MOVE A-5 TO E-5
           DISPLAY 'EDI0723 <' E-5 '>'.
      *TEST EDI0724
           MOVE A-6 TO E-6
           DISPLAY 'EDI0724 <' E-6 '>'.
      *TEST EDI0725
           MOVE A-7 TO E-7
           DISPLAY 'EDI0725 <' E-7 '>'.
      *TEST EDI0726
           MOVE A-8 TO E-8
           DISPLAY 'EDI0726 <' E-8 '>'.
      *TEST EDI0727
           MOVE A-9 TO E-9
           DISPLAY 'EDI0727 <' E-9 '>'.
      *TEST EDI0728
           MOVE A-10 TO E-10
           DISPLAY 'EDI0728 <' E-10 '>'.
      *TEST EDI0729
           MOVE A-11 TO E-11
           DISPLAY 'EDI0729 <' E-11 '>'.
      *TEST EDI0730
           MOVE A-12 TO E-12
           DISPLAY 'EDI0730 <' E-12 '>'.
      *TEST EDI0731
           MOVE A-13 TO E-13
           DISPLAY 'EDI0731 <' E-13 '>'.
      *TEST EDI0732
           MOVE A-14 TO E-14
           DISPLAY 'EDI0732 <' E-14 '>'.
      *TEST EDI0733
           MOVE A-15 TO E-15
           DISPLAY 'EDI0733 <' E-15 '>'.
      *TEST EDI0734
           MOVE A-16 TO E-16
           DISPLAY 'EDI0734 <' E-16 '>'.
      *TEST EDI0735
           MOVE A-17 TO E-17
           DISPLAY 'EDI0735 <' E-17 '>'.
      *TEST EDI0736
           MOVE A-18 TO E-18
           DISPLAY 'EDI0736 <' E-18 '>'.
      *TEST EDI0737
           MOVE A-19 TO E-19
           DISPLAY 'EDI0737 <' E-19 '>'.
      *TEST EDI0738
           MOVE A-20 TO E-20
           DISPLAY 'EDI0738 <' E-20 '>'.
      *TEST EDI0739
           MOVE A-21 TO E-21
           DISPLAY 'EDI0739 <' E-21 '>'.
      *TEST EDI0740
           MOVE A-22 TO E-22
           DISPLAY 'EDI0740 <' E-22 '>'.
      *TEST EDI0741
           MOVE A-23 TO E-23
           DISPLAY 'EDI0741 <' E-23 '>'.
      *TEST EDI0742
           MOVE A-24 TO E-24
           DISPLAY 'EDI0742 <' E-24 '>'.
      *TEST EDI0743
           MOVE A-25 TO E-25
           DISPLAY 'EDI0743 <' E-25 '>'.
      *TEST EDI0744
           MOVE A-26 TO E-26
           DISPLAY 'EDI0744 <' E-26 '>'.
      *TEST EDI0745
           MOVE A-27 TO E-27
           DISPLAY 'EDI0745 <' E-27 '>'.
      *TEST EDI0746
           MOVE A-28 TO E-28
           DISPLAY 'EDI0746 <' E-28 '>'.
      *TEST EDI0747
           MOVE A-29 TO E-29
           DISPLAY 'EDI0747 <' E-29 '>'.
      *TEST EDI0748
           MOVE A-30 TO E-30
           DISPLAY 'EDI0748 <' E-30 '>'.
      *TEST EDI0749
           MOVE A-31 TO E-31
           DISPLAY 'EDI0749 <' E-31 '>'.
      *TEST EDI0750
           MOVE A-32 TO E-32
           DISPLAY 'EDI0750 <' E-32 '>'.
      *TEST EDI0751
           MOVE A-33 TO E-33
           DISPLAY 'EDI0751 <' E-33 '>'.
      *TEST EDI0752
           MOVE A-34 TO E-34
           DISPLAY 'EDI0752 <' E-34 '>'.
      *TEST EDI0753
           MOVE A-35 TO E-35
           DISPLAY 'EDI0753 <' E-35 '>'.
      *TEST EDI0754
           MOVE A-36 TO E-36
           DISPLAY 'EDI0754 <' E-36 '>'.
      *TEST EDI0755
           MOVE A-37 TO E-37
           DISPLAY 'EDI0755 <' E-37 '>'.
      *TEST EDI0756
           MOVE A-38 TO E-38
           DISPLAY 'EDI0756 <' E-38 '>'.
      *TEST EDI0757
           MOVE A-39 TO E-39
           DISPLAY 'EDI0757 <' E-39 '>'.
      *TEST EDI0758
           MOVE A-40 TO E-40
           DISPLAY 'EDI0758 <' E-40 '>'.
      *TEST EDI0759
           MOVE A-41 TO E-41
           DISPLAY 'EDI0759 <' E-41 '>'.
      *TEST EDI0760
           MOVE A-42 TO E-42
           DISPLAY 'EDI0760 <' E-42 '>'.
      *TEST EDI0761
           MOVE A-43 TO E-43
           DISPLAY 'EDI0761 <' E-43 '>'.
      *TEST EDI0762
           MOVE A-44 TO E-44
           DISPLAY 'EDI0762 <' E-44 '>'.
      *TEST EDI0763
           MOVE A-45 TO E-45
           DISPLAY 'EDI0763 <' E-45 '>'.
      *TEST EDI0764
           MOVE A-46 TO E-46
           DISPLAY 'EDI0764 <' E-46 '>'.
      *TEST EDI0766
           MOVE A-47 TO E-47
           DISPLAY 'EDI0766 <' E-47 '>'.
      *TEST EDI0767
           MOVE A-48 TO E-48
           DISPLAY 'EDI0767 <' E-48 '>'.
      *TEST EDI0768
           MOVE A-49 TO E-49
           DISPLAY 'EDI0768 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDI15'
           STOP RUN.
