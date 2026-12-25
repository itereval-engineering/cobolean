       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDI16.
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
       01 A-0 PIC S9(6)V9(3) COMP-3 VALUE 6.158.
       01 E-0 PIC $*,**9.99CR.
       01 A-1 PIC S9(4)V9(2) COMP-3 VALUE 6750.54.
       01 E-1 PIC ****.
       01 A-2 PIC S9(2)V9(2) COMP-3 VALUE 0.92.
       01 E-2 PIC $ZZ,ZZ9.99.
       01 A-3 PIC S9(2) COMP-3 VALUE -43.
       01 E-3 PIC $ZZ,ZZ9.99.
       01 A-4 PIC S9(2)V9(3) COMP-3 VALUE -0.568.
       01 E-4 PIC --,---.--.
       01 A-5 PIC S9(1)V9(2) COMP-3 VALUE -9.99.
       01 E-5 PIC +(2)9.99.
       01 A-6 PIC S9(4)V9(1) COMP-3 VALUE -8854.3.
       01 E-6 PIC +(5)9.99.
       01 A-7 PIC S9(4)V9(1) COMP-3 VALUE -9366.0.
       01 E-7 PIC ++,++9.
       01 A-8 PIC S9(6)V9(3) COMP-3 VALUE 582413.693.
       01 E-8 PIC Z,ZZZ.
       01 A-9 PIC S9(5)V9(2) COMP-3 VALUE 44597.70.
       01 E-9 PIC $$$,$$$.$$.
       01 A-10 PIC S9(5)V9(3) COMP-3 VALUE -282.099.
       01 E-10 PIC ZZ,ZZ9.99DB.
       01 A-11 PIC S9(5)V9(2) COMP-3 VALUE 0.00.
       01 E-11 PIC -9(4).
       01 A-12 PIC S9(1) COMP-3 VALUE -2.
       01 E-12 PIC ++,++9.
       01 A-13 PIC S9(6)V9(3) COMP-3 VALUE 290627.188.
       01 E-13 PIC -9(6) BLANK WHEN ZERO.
       01 A-14 PIC S9(4) COMP-3 VALUE -4186.
       01 E-14 PIC Z(2)9.99-.
       01 A-15 PIC S9(6)V9(2) COMP-3 VALUE 100000.00.
       01 E-15 PIC ZZZ,ZZZ,ZZ9.
       01 A-16 PIC S9(1)V9(3) COMP-3 VALUE 0.000.
       01 E-16 PIC Z(6)9.99-.
       01 A-17 PIC S9(4)V9(2) COMP-3 VALUE 9514.96.
       01 E-17 PIC --,--9.99.
       01 A-18 PIC S9(6) COMP-3 VALUE -23.
       01 E-18 PIC Z(2)9.99+.
       01 A-19 PIC S9(7)V9(1) COMP-3 VALUE 5828970.3.
       01 E-19 PIC Z(2)9.99-.
       01 A-20 PIC S9(7)V9(2) COMP-3 VALUE 9499218.93.
       01 E-20 PIC -9(5).
       01 A-21 PIC S9(1)V9(2) COMP-3 VALUE 9.99.
       01 E-21 PIC ++,++9.
       01 A-22 PIC S9(5) COMP-3 VALUE 24583.
       01 E-22 PIC ****.
       01 A-23 PIC S9(3)V9(2) COMP-3 VALUE -9.99.
       01 E-23 PIC ZZB9/9.
       01 A-24 PIC S9(7)V9(3) COMP-3 VALUE -0.013.
       01 E-24 PIC $$,$$9.99.
       01 A-25 PIC S9(2) COMP-3 VALUE -49.
       01 E-25 PIC *(4)9.99.
       01 A-26 PIC S9(3)V9(3) COMP-3 VALUE 5.248.
       01 E-26 PIC $(5).
       01 A-27 PIC S9(3)V9(2) COMP-3 VALUE -152.70.
       01 E-27 PIC $(3).
       01 A-28 PIC S9(5)V9(3) COMP-3 VALUE 0.890.
       01 E-28 PIC +9(4).9.
       01 A-29 PIC S9(1)V9(2) COMP-3 VALUE -0.04.
       01 E-29 PIC Z(5)9.
       01 A-30 PIC S9(6) COMP-3 VALUE -5.
       01 E-30 PIC Z(5)9.99CR.
       01 A-31 PIC S9(1)V9(3) COMP-3 VALUE -0.007.
       01 E-31 PIC Z(3)9.
       01 A-32 PIC S9(3)V9(2) COMP-3 VALUE -0.09.
       01 E-32 PIC 9(4).99.
       01 A-33 PIC S9(1)V9(1) COMP-3 VALUE -0.6.
       01 E-33 PIC ****.
       01 A-34 PIC S9(6)V9(3) COMP-3 VALUE -219629.908.
       01 E-34 PIC $(6)9.99.
       01 A-35 PIC S9(6)V9(2) COMP-3 VALUE 547343.39.
       01 E-35 PIC +ZZ,ZZ9.9.
       01 A-36 PIC S9(6)V9(2) COMP-3 VALUE 520884.35.
       01 E-36 PIC **,***,**9.99-.
       01 A-37 PIC S9(1)V9(2) COMP-3 VALUE -0.04.
       01 E-37 PIC ZZ,ZZ9.99DB BLANK WHEN ZERO.
       01 A-38 PIC S9(2)V9(1) COMP-3 VALUE -91.5.
       01 E-38 PIC Z(6)9.99+ BLANK WHEN ZERO.
       01 A-39 PIC S9(2)V9(3) COMP-3 VALUE -95.248.
       01 E-39 PIC 9(6)CR.
       01 A-40 PIC S9(3)V9(2) COMP-3 VALUE -544.68.
       01 E-40 PIC *(5)9.99.
       01 A-41 PIC S9(3)V9(2) COMP-3 VALUE 661.21.
       01 E-41 PIC Z(6)9.99 BLANK WHEN ZERO.
       01 A-42 PIC S9(3)V9(2) COMP-3 VALUE 348.30.
       01 E-42 PIC ZZ0ZZ9.
       01 A-43 PIC S9(4)V9(2) COMP-3 VALUE 0.06.
       01 E-43 PIC Z(3)9.
       01 A-44 PIC S9(2)V9(2) COMP-3 VALUE 66.89.
       01 E-44 PIC ++,++9.
       01 A-45 PIC S9(1)V9(2) COMP-3 VALUE 0.00.
       01 E-45 PIC Z(6)9 BLANK WHEN ZERO.
       01 A-46 PIC S9(1)V9(3) COMP-3 VALUE 6.243.
       01 E-46 PIC Z(4)9.
       01 A-47 PIC S9(3) COMP-3 VALUE 0.
       01 E-47 PIC *(6)9.99.
       01 A-48 PIC S9(4)V9(3) COMP-3 VALUE 0.091.
       01 E-48 PIC --,---.--.
       01 A-49 PIC S9(5)V9(2) COMP-3 VALUE 0.99.
       01 E-49 PIC *(2)**.**.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDI16'.
      *TEST EDI0769
           MOVE A-0 TO E-0
           DISPLAY 'EDI0769 <' E-0 '>'.
      *TEST EDI0770
           MOVE A-1 TO E-1
           DISPLAY 'EDI0770 <' E-1 '>'.
      *TEST EDI0771
           MOVE A-2 TO E-2
           DISPLAY 'EDI0771 <' E-2 '>'.
      *TEST EDI0772
           MOVE A-3 TO E-3
           DISPLAY 'EDI0772 <' E-3 '>'.
      *TEST EDI0773
           MOVE A-4 TO E-4
           DISPLAY 'EDI0773 <' E-4 '>'.
      *TEST EDI0774
           MOVE A-5 TO E-5
           DISPLAY 'EDI0774 <' E-5 '>'.
      *TEST EDI0775
           MOVE A-6 TO E-6
           DISPLAY 'EDI0775 <' E-6 '>'.
      *TEST EDI0776
           MOVE A-7 TO E-7
           DISPLAY 'EDI0776 <' E-7 '>'.
      *TEST EDI0777
           MOVE A-8 TO E-8
           DISPLAY 'EDI0777 <' E-8 '>'.
      *TEST EDI0778
           MOVE A-9 TO E-9
           DISPLAY 'EDI0778 <' E-9 '>'.
      *TEST EDI0779
           MOVE A-10 TO E-10
           DISPLAY 'EDI0779 <' E-10 '>'.
      *TEST EDI0780
           MOVE A-11 TO E-11
           DISPLAY 'EDI0780 <' E-11 '>'.
      *TEST EDI0781
           MOVE A-12 TO E-12
           DISPLAY 'EDI0781 <' E-12 '>'.
      *TEST EDI0782
           MOVE A-13 TO E-13
           DISPLAY 'EDI0782 <' E-13 '>'.
      *TEST EDI0783
           MOVE A-14 TO E-14
           DISPLAY 'EDI0783 <' E-14 '>'.
      *TEST EDI0784
           MOVE A-15 TO E-15
           DISPLAY 'EDI0784 <' E-15 '>'.
      *TEST EDI0785
           MOVE A-16 TO E-16
           DISPLAY 'EDI0785 <' E-16 '>'.
      *TEST EDI0786
           MOVE A-17 TO E-17
           DISPLAY 'EDI0786 <' E-17 '>'.
      *TEST EDI0787
           MOVE A-18 TO E-18
           DISPLAY 'EDI0787 <' E-18 '>'.
      *TEST EDI0788
           MOVE A-19 TO E-19
           DISPLAY 'EDI0788 <' E-19 '>'.
      *TEST EDI0789
           MOVE A-20 TO E-20
           DISPLAY 'EDI0789 <' E-20 '>'.
      *TEST EDI0790
           MOVE A-21 TO E-21
           DISPLAY 'EDI0790 <' E-21 '>'.
      *TEST EDI0791
           MOVE A-22 TO E-22
           DISPLAY 'EDI0791 <' E-22 '>'.
      *TEST EDI0792
           MOVE A-23 TO E-23
           DISPLAY 'EDI0792 <' E-23 '>'.
      *TEST EDI0793
           MOVE A-24 TO E-24
           DISPLAY 'EDI0793 <' E-24 '>'.
      *TEST EDI0794
           MOVE A-25 TO E-25
           DISPLAY 'EDI0794 <' E-25 '>'.
      *TEST EDI0795
           MOVE A-26 TO E-26
           DISPLAY 'EDI0795 <' E-26 '>'.
      *TEST EDI0796
           MOVE A-27 TO E-27
           DISPLAY 'EDI0796 <' E-27 '>'.
      *TEST EDI0797
           MOVE A-28 TO E-28
           DISPLAY 'EDI0797 <' E-28 '>'.
      *TEST EDI0798
           MOVE A-29 TO E-29
           DISPLAY 'EDI0798 <' E-29 '>'.
      *TEST EDI0799
           MOVE A-30 TO E-30
           DISPLAY 'EDI0799 <' E-30 '>'.
      *TEST EDI0800
           MOVE A-31 TO E-31
           DISPLAY 'EDI0800 <' E-31 '>'.
      *TEST EDI0801
           MOVE A-32 TO E-32
           DISPLAY 'EDI0801 <' E-32 '>'.
      *TEST EDI0802
           MOVE A-33 TO E-33
           DISPLAY 'EDI0802 <' E-33 '>'.
      *TEST EDI0803
           MOVE A-34 TO E-34
           DISPLAY 'EDI0803 <' E-34 '>'.
      *TEST EDI0804
           MOVE A-35 TO E-35
           DISPLAY 'EDI0804 <' E-35 '>'.
      *TEST EDI0805
           MOVE A-36 TO E-36
           DISPLAY 'EDI0805 <' E-36 '>'.
      *TEST EDI0806
           MOVE A-37 TO E-37
           DISPLAY 'EDI0806 <' E-37 '>'.
      *TEST EDI0807
           MOVE A-38 TO E-38
           DISPLAY 'EDI0807 <' E-38 '>'.
      *TEST EDI0808
           MOVE A-39 TO E-39
           DISPLAY 'EDI0808 <' E-39 '>'.
      *TEST EDI0809
           MOVE A-40 TO E-40
           DISPLAY 'EDI0809 <' E-40 '>'.
      *TEST EDI0810
           MOVE A-41 TO E-41
           DISPLAY 'EDI0810 <' E-41 '>'.
      *TEST EDI0811
           MOVE A-42 TO E-42
           DISPLAY 'EDI0811 <' E-42 '>'.
      *TEST EDI0812
           MOVE A-43 TO E-43
           DISPLAY 'EDI0812 <' E-43 '>'.
      *TEST EDI0813
           MOVE A-44 TO E-44
           DISPLAY 'EDI0813 <' E-44 '>'.
      *TEST EDI0814
           MOVE A-45 TO E-45
           DISPLAY 'EDI0814 <' E-45 '>'.
      *TEST EDI0815
           MOVE A-46 TO E-46
           DISPLAY 'EDI0815 <' E-46 '>'.
      *TEST EDI0816
           MOVE A-47 TO E-47
           DISPLAY 'EDI0816 <' E-47 '>'.
      *TEST EDI0817
           MOVE A-48 TO E-48
           DISPLAY 'EDI0817 <' E-48 '>'.
      *TEST EDI0818
           MOVE A-49 TO E-49
           DISPLAY 'EDI0818 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDI16'
           STOP RUN.
