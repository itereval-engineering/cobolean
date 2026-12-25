       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDI17.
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
       01 A-0 PIC S9(2)V9(2) COMP-3 VALUE -13.00.
       01 E-0 PIC +ZZ,ZZ9.9.
       01 A-1 PIC S9(3)V9(1) COMP-3 VALUE -3.6.
       01 E-1 PIC *,***.99.
       01 A-2 PIC S9(5)V9(3) COMP-3 VALUE -0.984.
       01 E-2 PIC Z(6).99.
       01 A-3 PIC S9(1)V9(1) COMP-3 VALUE -7.8.
       01 E-3 PIC *(5)**.**.
       01 A-4 PIC S9(2)V9(3) COMP-3 VALUE -0.999.
       01 E-4 PIC ZZB9/9.
       01 A-5 PIC S9(7)V9(2) COMP-3 VALUE 7493679.06.
       01 E-5 PIC 9B99B99 BLANK WHEN ZERO.
       01 A-6 PIC S9(1)V9(1) COMP-3 VALUE -5.8.
       01 E-6 PIC Z(2)9B-.
       01 A-7 PIC S9(7)V9(3) COMP-3 VALUE -5655294.922.
       01 E-7 PIC 9B99B99.
       01 A-8 PIC S9(7)V9(2) COMP-3 VALUE -3.55.
       01 E-8 PIC $$$,$$$.$$.
       01 A-9 PIC S9(4)V9(2) COMP-3 VALUE 0.00.
       01 E-9 PIC +ZZ,ZZ9.9 BLANK WHEN ZERO.
       01 A-10 PIC S9(7)V9(1) COMP-3 VALUE -5821157.1.
       01 E-10 PIC Z(5)9.99CR.
       01 A-11 PIC S9(4)V9(3) COMP-3 VALUE 0.009.
       01 E-11 PIC $$,$$9.99.
       01 A-12 PIC S9(3) COMP-3 VALUE 456.
       01 E-12 PIC +9(4).9 BLANK WHEN ZERO.
       01 A-13 PIC S9(7)V9(1) COMP-3 VALUE 283814.5.
       01 E-13 PIC *(5)9.99.
       01 A-14 PIC S9(3)V9(1) COMP-3 VALUE 0.0.
       01 E-14 PIC Z(4).99 BLANK WHEN ZERO.
       01 A-15 PIC S9(5)V9(2) COMP-3 VALUE 99999.99.
       01 E-15 PIC --,---.--.
       01 A-16 PIC S9(2)V9(2) COMP-3 VALUE 18.83.
       01 E-16 PIC 0Z(2)9.
       01 A-17 PIC S9(2) COMP-3 VALUE -71.
       01 E-17 PIC Z(3).99.
       01 A-18 PIC S9(1)V9(2) COMP-3 VALUE -1.00.
       01 E-18 PIC ZZ0ZZ9.
       01 A-19 PIC S9(1)V9(2) COMP-3 VALUE 1.00.
       01 E-19 PIC $(2)9.99.
       01 A-20 PIC S9(5)V9(1) COMP-3 VALUE -0.8.
       01 E-20 PIC *(5)9.99.
       01 A-21 PIC S9(2)V9(2) COMP-3 VALUE 8.34.
       01 E-21 PIC 9(6)CR.
       01 A-22 PIC S9(5) COMP-3 VALUE 41711.
       01 E-22 PIC *(3)9.99.
       01 A-23 PIC S9(7)V9(2) COMP-3 VALUE -66701.84.
       01 E-23 PIC 9(6).99.
       01 A-24 PIC S9(6) COMP-3 VALUE -5999.
       01 E-24 PIC Z(5)9.99- BLANK WHEN ZERO.
       01 A-25 PIC S9(6)V9(3) COMP-3 VALUE 0.041.
       01 E-25 PIC $$$,$$$.$$.
       01 A-26 PIC S9(4)V9(2) COMP-3 VALUE 0.00.
       01 E-26 PIC $$,$$9.99 BLANK WHEN ZERO.
       01 A-27 PIC S9(1) COMP-3 VALUE -1.
       01 E-27 PIC ZZ,ZZZ.ZZCR.
       01 A-28 PIC S9(2)V9(2) COMP-3 VALUE 99.99.
       01 E-28 PIC ZZ0ZZ9.
       01 A-29 PIC S9(7) COMP-3 VALUE -7.
       01 E-29 PIC **,***,**9.99-.
       01 A-30 PIC S9(2)V9(1) COMP-3 VALUE -74.0.
       01 E-30 PIC -(3)9.99.
       01 A-31 PIC S9(5)V9(2) COMP-3 VALUE 0.00.
       01 E-31 PIC ++,++9.
       01 A-32 PIC S9(6)V9(2) COMP-3 VALUE 0.19.
       01 E-32 PIC ZZ0ZZ9.
       01 A-33 PIC S9(2)V9(2) COMP-3 VALUE -3.18.
       01 E-33 PIC -9(6).
       01 A-34 PIC S9(6)V9(2) COMP-3 VALUE 0.00.
       01 E-34 PIC $(6)9.99 BLANK WHEN ZERO.
       01 A-35 PIC S9(1)V9(3) COMP-3 VALUE 0.839.
       01 E-35 PIC ++,++9.
       01 A-36 PIC S9(7) COMP-3 VALUE 411.
       01 E-36 PIC --,---.--.
       01 A-37 PIC S9(2)V9(2) COMP-3 VALUE -2.15.
       01 E-37 PIC Z(4)9.99+.
       01 A-38 PIC S9(6)V9(2) COMP-3 VALUE 0.01.
       01 E-38 PIC **,***,**9.99-.
       01 A-39 PIC S9(6)V9(2) COMP-3 VALUE -492636.54.
       01 E-39 PIC +ZZ,ZZ9.9.
       01 A-40 PIC S9(7)V9(2) COMP-3 VALUE 9087121.52.
       01 E-40 PIC *(6)9.99.
       01 A-41 PIC S9(6) COMP-3 VALUE -999999.
       01 E-41 PIC $(2)9.99.
       01 A-42 PIC S9(6)V9(2) COMP-3 VALUE 0.00.
       01 E-42 PIC $(5) BLANK WHEN ZERO.
       01 A-43 PIC S9(6)V9(1) COMP-3 VALUE 5.2.
       01 E-43 PIC Z(6)9.99CR.
       01 A-44 PIC S9(3)V9(2) COMP-3 VALUE -999.99.
       01 E-44 PIC 9(4)CR.
       01 A-45 PIC S9(5)V9(3) COMP-3 VALUE 0.026.
       01 E-45 PIC ****.
       01 A-46 PIC S9(3)V9(1) COMP-3 VALUE 9.0.
       01 E-46 PIC $$,$$9.99.
       01 A-47 PIC S9(2) COMP-3 VALUE -36.
       01 E-47 PIC Z(4)9.99.
       01 A-48 PIC S9(6)V9(3) COMP-3 VALUE 459381.862.
       01 E-48 PIC $ZZ,ZZ9.99.
       01 A-49 PIC S9(6)V9(1) COMP-3 VALUE -658309.8.
       01 E-49 PIC Z(6)9.99-.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDI17'.
      *TEST EDI0819
           MOVE A-0 TO E-0
           DISPLAY 'EDI0819 <' E-0 '>'.
      *TEST EDI0820
           MOVE A-1 TO E-1
           DISPLAY 'EDI0820 <' E-1 '>'.
      *TEST EDI0821
           MOVE A-2 TO E-2
           DISPLAY 'EDI0821 <' E-2 '>'.
      *TEST EDI0822
           MOVE A-3 TO E-3
           DISPLAY 'EDI0822 <' E-3 '>'.
      *TEST EDI0823
           MOVE A-4 TO E-4
           DISPLAY 'EDI0823 <' E-4 '>'.
      *TEST EDI0824
           MOVE A-5 TO E-5
           DISPLAY 'EDI0824 <' E-5 '>'.
      *TEST EDI0825
           MOVE A-6 TO E-6
           DISPLAY 'EDI0825 <' E-6 '>'.
      *TEST EDI0826
           MOVE A-7 TO E-7
           DISPLAY 'EDI0826 <' E-7 '>'.
      *TEST EDI0827
           MOVE A-8 TO E-8
           DISPLAY 'EDI0827 <' E-8 '>'.
      *TEST EDI0828
           MOVE A-9 TO E-9
           DISPLAY 'EDI0828 <' E-9 '>'.
      *TEST EDI0829
           MOVE A-10 TO E-10
           DISPLAY 'EDI0829 <' E-10 '>'.
      *TEST EDI0830
           MOVE A-11 TO E-11
           DISPLAY 'EDI0830 <' E-11 '>'.
      *TEST EDI0831
           MOVE A-12 TO E-12
           DISPLAY 'EDI0831 <' E-12 '>'.
      *TEST EDI0832
           MOVE A-13 TO E-13
           DISPLAY 'EDI0832 <' E-13 '>'.
      *TEST EDI0833
           MOVE A-14 TO E-14
           DISPLAY 'EDI0833 <' E-14 '>'.
      *TEST EDI0834
           MOVE A-15 TO E-15
           DISPLAY 'EDI0834 <' E-15 '>'.
      *TEST EDI0835
           MOVE A-16 TO E-16
           DISPLAY 'EDI0835 <' E-16 '>'.
      *TEST EDI0836
           MOVE A-17 TO E-17
           DISPLAY 'EDI0836 <' E-17 '>'.
      *TEST EDI0837
           MOVE A-18 TO E-18
           DISPLAY 'EDI0837 <' E-18 '>'.
      *TEST EDI0838
           MOVE A-19 TO E-19
           DISPLAY 'EDI0838 <' E-19 '>'.
      *TEST EDI0839
           MOVE A-20 TO E-20
           DISPLAY 'EDI0839 <' E-20 '>'.
      *TEST EDI0840
           MOVE A-21 TO E-21
           DISPLAY 'EDI0840 <' E-21 '>'.
      *TEST EDI0841
           MOVE A-22 TO E-22
           DISPLAY 'EDI0841 <' E-22 '>'.
      *TEST EDI0842
           MOVE A-23 TO E-23
           DISPLAY 'EDI0842 <' E-23 '>'.
      *TEST EDI0843
           MOVE A-24 TO E-24
           DISPLAY 'EDI0843 <' E-24 '>'.
      *TEST EDI0844
           MOVE A-25 TO E-25
           DISPLAY 'EDI0844 <' E-25 '>'.
      *TEST EDI0845
           MOVE A-26 TO E-26
           DISPLAY 'EDI0845 <' E-26 '>'.
      *TEST EDI0846
           MOVE A-27 TO E-27
           DISPLAY 'EDI0846 <' E-27 '>'.
      *TEST EDI0847
           MOVE A-28 TO E-28
           DISPLAY 'EDI0847 <' E-28 '>'.
      *TEST EDI0848
           MOVE A-29 TO E-29
           DISPLAY 'EDI0848 <' E-29 '>'.
      *TEST EDI0849
           MOVE A-30 TO E-30
           DISPLAY 'EDI0849 <' E-30 '>'.
      *TEST EDI0850
           MOVE A-31 TO E-31
           DISPLAY 'EDI0850 <' E-31 '>'.
      *TEST EDI0851
           MOVE A-32 TO E-32
           DISPLAY 'EDI0851 <' E-32 '>'.
      *TEST EDI0852
           MOVE A-33 TO E-33
           DISPLAY 'EDI0852 <' E-33 '>'.
      *TEST EDI0853
           MOVE A-34 TO E-34
           DISPLAY 'EDI0853 <' E-34 '>'.
      *TEST EDI0854
           MOVE A-35 TO E-35
           DISPLAY 'EDI0854 <' E-35 '>'.
      *TEST EDI0856
           MOVE A-36 TO E-36
           DISPLAY 'EDI0856 <' E-36 '>'.
      *TEST EDI0857
           MOVE A-37 TO E-37
           DISPLAY 'EDI0857 <' E-37 '>'.
      *TEST EDI0858
           MOVE A-38 TO E-38
           DISPLAY 'EDI0858 <' E-38 '>'.
      *TEST EDI0859
           MOVE A-39 TO E-39
           DISPLAY 'EDI0859 <' E-39 '>'.
      *TEST EDI0860
           MOVE A-40 TO E-40
           DISPLAY 'EDI0860 <' E-40 '>'.
      *TEST EDI0861
           MOVE A-41 TO E-41
           DISPLAY 'EDI0861 <' E-41 '>'.
      *TEST EDI0862
           MOVE A-42 TO E-42
           DISPLAY 'EDI0862 <' E-42 '>'.
      *TEST EDI0863
           MOVE A-43 TO E-43
           DISPLAY 'EDI0863 <' E-43 '>'.
      *TEST EDI0864
           MOVE A-44 TO E-44
           DISPLAY 'EDI0864 <' E-44 '>'.
      *TEST EDI0865
           MOVE A-45 TO E-45
           DISPLAY 'EDI0865 <' E-45 '>'.
      *TEST EDI0866
           MOVE A-46 TO E-46
           DISPLAY 'EDI0866 <' E-46 '>'.
      *TEST EDI0867
           MOVE A-47 TO E-47
           DISPLAY 'EDI0867 <' E-47 '>'.
      *TEST EDI0868
           MOVE A-48 TO E-48
           DISPLAY 'EDI0868 <' E-48 '>'.
      *TEST EDI0869
           MOVE A-49 TO E-49
           DISPLAY 'EDI0869 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDI17'
           STOP RUN.
