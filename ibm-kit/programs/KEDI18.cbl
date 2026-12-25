       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDI18.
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
       01 A-0 PIC S9(7)V9(1) COMP-3 VALUE 0.6.
       01 E-0 PIC Z(5)9.99CR.
       01 A-1 PIC S9(7)V9(1) COMP-3 VALUE -0.2.
       01 E-1 PIC 99/99/99.
       01 A-2 PIC S9(4)V9(2) COMP-3 VALUE 1.00.
       01 E-2 PIC +ZZ,ZZ9.9.
       01 A-3 PIC S9(2)V9(2) COMP-3 VALUE -43.16.
       01 E-3 PIC 99/99/99.
       01 A-4 PIC S9(2)V9(3) COMP-3 VALUE 0.028.
       01 E-4 PIC Z(2)9.99CR.
       01 A-5 PIC S9(4)V9(2) COMP-3 VALUE 0.00.
       01 E-5 PIC Z(6)9.99-.
       01 A-6 PIC S9(3)V9(1) COMP-3 VALUE -0.5.
       01 E-6 PIC $(3)9.99.
       01 A-7 PIC S9(2) COMP-3 VALUE 99.
       01 E-7 PIC --,---.-- BLANK WHEN ZERO.
       01 A-8 PIC S9(3) COMP-3 VALUE -205.
       01 E-8 PIC ****.
       01 A-9 PIC S9(4) COMP-3 VALUE 1967.
       01 E-9 PIC $$$,$$$.$$.
       01 A-10 PIC S9(4)V9(1) COMP-3 VALUE -0.4.
       01 E-10 PIC Z(6)9.
       01 A-11 PIC S9(3)V9(2) COMP-3 VALUE -89.55.
       01 E-11 PIC 9(4).99.
       01 A-12 PIC S9(6)V9(2) COMP-3 VALUE -0.52.
       01 E-12 PIC BZZ9.9.
       01 A-13 PIC S9(6)V9(3) COMP-3 VALUE -0.499.
       01 E-13 PIC *(3)**.**.
       01 A-14 PIC S9(5)V9(3) COMP-3 VALUE -0.060.
       01 E-14 PIC Z(3).99.
       01 A-15 PIC S9(7) COMP-3 VALUE 9428655.
       01 E-15 PIC Z(5).99.
       01 A-16 PIC S9(6)V9(2) COMP-3 VALUE 0.03.
       01 E-16 PIC Z(6)9.99+.
       01 A-17 PIC S9(5)V9(2) COMP-3 VALUE 93225.47.
       01 E-17 PIC --,--9.99.
       01 A-18 PIC S9(2)V9(1) COMP-3 VALUE 88.6.
       01 E-18 PIC *,***.99.
       01 A-19 PIC S9(1) COMP-3 VALUE 6.
       01 E-19 PIC ****.
       01 A-20 PIC S9(7) COMP-3 VALUE 0.
       01 E-20 PIC +ZZ,ZZ9.9.
       01 A-21 PIC S9(7)V9(1) COMP-3 VALUE -6092555.7.
       01 E-21 PIC *(3)9.99.
       01 A-22 PIC S9(1) COMP-3 VALUE 0.
       01 E-22 PIC $$$,$$$.$$ BLANK WHEN ZERO.
       01 A-23 PIC S9(6)V9(2) COMP-3 VALUE -1.00.
       01 E-23 PIC ****.
       01 A-24 PIC S9(6)V9(2) COMP-3 VALUE 250180.01.
       01 E-24 PIC Z(5)ZZ.ZZ.
       01 A-25 PIC S9(5)V9(2) COMP-3 VALUE 99999.99.
       01 E-25 PIC Z(2)9.99-.
       01 A-26 PIC S9(3) COMP-3 VALUE 249.
       01 E-26 PIC -(6)9.99.
       01 A-27 PIC S9(6)V9(2) COMP-3 VALUE -0.06.
       01 E-27 PIC Z(2)9.
       01 A-28 PIC S9(7) COMP-3 VALUE 932.
       01 E-28 PIC 99/99/99.
       01 A-29 PIC S9(2)V9(1) COMP-3 VALUE -67.3.
       01 E-29 PIC **,***,**9.99-.
       01 A-30 PIC S9(7)V9(3) COMP-3 VALUE 1372283.524.
       01 E-30 PIC ZZZ,ZZZ,ZZ9.
       01 A-31 PIC S9(3) COMP-3 VALUE -1.
       01 E-31 PIC $(6).
       01 A-32 PIC S9(5) COMP-3 VALUE -9.
       01 E-32 PIC **,***,**9.99-.
       01 A-33 PIC S9(5)V9(2) COMP-3 VALUE 10000.00.
       01 E-33 PIC 9B99B99.
       01 A-34 PIC S9(6)V9(3) COMP-3 VALUE 0.004.
       01 E-34 PIC 9(2)CR.
       01 A-35 PIC S9(1)V9(1) COMP-3 VALUE -1.1.
       01 E-35 PIC Z(6)9.99+.
       01 A-36 PIC S9(2) COMP-3 VALUE -5.
       01 E-36 PIC Z(3)9.
       01 A-37 PIC S9(2) COMP-3 VALUE 9.
       01 E-37 PIC **,***,**9.99-.
       01 A-38 PIC S9(7) COMP-3 VALUE -1.
       01 E-38 PIC ++,++9.
       01 A-39 PIC S9(1)V9(2) COMP-3 VALUE -0.08.
       01 E-39 PIC -(4)9.99.
       01 A-40 PIC S9(2)V9(2) COMP-3 VALUE 0.05.
       01 E-40 PIC ****.
       01 A-41 PIC S9(4)V9(3) COMP-3 VALUE 5536.546.
       01 E-41 PIC *,***.99.
       01 A-42 PIC S9(3)V9(2) COMP-3 VALUE 547.60.
       01 E-42 PIC **,***,**9.99-.
       01 A-43 PIC S9(3)V9(3) COMP-3 VALUE 107.524.
       01 E-43 PIC ZZ0ZZ9.
       01 A-44 PIC S9(2)V9(2) COMP-3 VALUE 0.00.
       01 E-44 PIC --,---.-- BLANK WHEN ZERO.
       01 A-45 PIC S9(5)V9(2) COMP-3 VALUE 0.59.
       01 E-45 PIC 9(5).99.
       01 A-46 PIC S9(4)V9(2) COMP-3 VALUE 7.48.
       01 E-46 PIC -(6)9.99.
       01 A-47 PIC S9(6)V9(1) COMP-3 VALUE -0.9.
       01 E-47 PIC +9(6).9.
       01 A-48 PIC S9(1)V9(3) COMP-3 VALUE -1.436.
       01 E-48 PIC ZZ,ZZZ.ZZCR.
       01 A-49 PIC S9(5)V9(1) COMP-3 VALUE -0.5.
       01 E-49 PIC Z,ZZZ.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDI18'.
      *TEST EDI0870
           MOVE A-0 TO E-0
           DISPLAY 'EDI0870 <' E-0 '>'.
      *TEST EDI0871
           MOVE A-1 TO E-1
           DISPLAY 'EDI0871 <' E-1 '>'.
      *TEST EDI0872
           MOVE A-2 TO E-2
           DISPLAY 'EDI0872 <' E-2 '>'.
      *TEST EDI0873
           MOVE A-3 TO E-3
           DISPLAY 'EDI0873 <' E-3 '>'.
      *TEST EDI0874
           MOVE A-4 TO E-4
           DISPLAY 'EDI0874 <' E-4 '>'.
      *TEST EDI0875
           MOVE A-5 TO E-5
           DISPLAY 'EDI0875 <' E-5 '>'.
      *TEST EDI0876
           MOVE A-6 TO E-6
           DISPLAY 'EDI0876 <' E-6 '>'.
      *TEST EDI0877
           MOVE A-7 TO E-7
           DISPLAY 'EDI0877 <' E-7 '>'.
      *TEST EDI0878
           MOVE A-8 TO E-8
           DISPLAY 'EDI0878 <' E-8 '>'.
      *TEST EDI0879
           MOVE A-9 TO E-9
           DISPLAY 'EDI0879 <' E-9 '>'.
      *TEST EDI0880
           MOVE A-10 TO E-10
           DISPLAY 'EDI0880 <' E-10 '>'.
      *TEST EDI0881
           MOVE A-11 TO E-11
           DISPLAY 'EDI0881 <' E-11 '>'.
      *TEST EDI0882
           MOVE A-12 TO E-12
           DISPLAY 'EDI0882 <' E-12 '>'.
      *TEST EDI0883
           MOVE A-13 TO E-13
           DISPLAY 'EDI0883 <' E-13 '>'.
      *TEST EDI0884
           MOVE A-14 TO E-14
           DISPLAY 'EDI0884 <' E-14 '>'.
      *TEST EDI0885
           MOVE A-15 TO E-15
           DISPLAY 'EDI0885 <' E-15 '>'.
      *TEST EDI0886
           MOVE A-16 TO E-16
           DISPLAY 'EDI0886 <' E-16 '>'.
      *TEST EDI0887
           MOVE A-17 TO E-17
           DISPLAY 'EDI0887 <' E-17 '>'.
      *TEST EDI0888
           MOVE A-18 TO E-18
           DISPLAY 'EDI0888 <' E-18 '>'.
      *TEST EDI0889
           MOVE A-19 TO E-19
           DISPLAY 'EDI0889 <' E-19 '>'.
      *TEST EDI0890
           MOVE A-20 TO E-20
           DISPLAY 'EDI0890 <' E-20 '>'.
      *TEST EDI0891
           MOVE A-21 TO E-21
           DISPLAY 'EDI0891 <' E-21 '>'.
      *TEST EDI0892
           MOVE A-22 TO E-22
           DISPLAY 'EDI0892 <' E-22 '>'.
      *TEST EDI0893
           MOVE A-23 TO E-23
           DISPLAY 'EDI0893 <' E-23 '>'.
      *TEST EDI0894
           MOVE A-24 TO E-24
           DISPLAY 'EDI0894 <' E-24 '>'.
      *TEST EDI0895
           MOVE A-25 TO E-25
           DISPLAY 'EDI0895 <' E-25 '>'.
      *TEST EDI0896
           MOVE A-26 TO E-26
           DISPLAY 'EDI0896 <' E-26 '>'.
      *TEST EDI0897
           MOVE A-27 TO E-27
           DISPLAY 'EDI0897 <' E-27 '>'.
      *TEST EDI0898
           MOVE A-28 TO E-28
           DISPLAY 'EDI0898 <' E-28 '>'.
      *TEST EDI0899
           MOVE A-29 TO E-29
           DISPLAY 'EDI0899 <' E-29 '>'.
      *TEST EDI0900
           MOVE A-30 TO E-30
           DISPLAY 'EDI0900 <' E-30 '>'.
      *TEST EDI0901
           MOVE A-31 TO E-31
           DISPLAY 'EDI0901 <' E-31 '>'.
      *TEST EDI0902
           MOVE A-32 TO E-32
           DISPLAY 'EDI0902 <' E-32 '>'.
      *TEST EDI0903
           MOVE A-33 TO E-33
           DISPLAY 'EDI0903 <' E-33 '>'.
      *TEST EDI0904
           MOVE A-34 TO E-34
           DISPLAY 'EDI0904 <' E-34 '>'.
      *TEST EDI0905
           MOVE A-35 TO E-35
           DISPLAY 'EDI0905 <' E-35 '>'.
      *TEST EDI0906
           MOVE A-36 TO E-36
           DISPLAY 'EDI0906 <' E-36 '>'.
      *TEST EDI0908
           MOVE A-37 TO E-37
           DISPLAY 'EDI0908 <' E-37 '>'.
      *TEST EDI0909
           MOVE A-38 TO E-38
           DISPLAY 'EDI0909 <' E-38 '>'.
      *TEST EDI0910
           MOVE A-39 TO E-39
           DISPLAY 'EDI0910 <' E-39 '>'.
      *TEST EDI0911
           MOVE A-40 TO E-40
           DISPLAY 'EDI0911 <' E-40 '>'.
      *TEST EDI0912
           MOVE A-41 TO E-41
           DISPLAY 'EDI0912 <' E-41 '>'.
      *TEST EDI0913
           MOVE A-42 TO E-42
           DISPLAY 'EDI0913 <' E-42 '>'.
      *TEST EDI0914
           MOVE A-43 TO E-43
           DISPLAY 'EDI0914 <' E-43 '>'.
      *TEST EDI0915
           MOVE A-44 TO E-44
           DISPLAY 'EDI0915 <' E-44 '>'.
      *TEST EDI0916
           MOVE A-45 TO E-45
           DISPLAY 'EDI0916 <' E-45 '>'.
      *TEST EDI0917
           MOVE A-46 TO E-46
           DISPLAY 'EDI0917 <' E-46 '>'.
      *TEST EDI0918
           MOVE A-47 TO E-47
           DISPLAY 'EDI0918 <' E-47 '>'.
      *TEST EDI0919
           MOVE A-48 TO E-48
           DISPLAY 'EDI0919 <' E-48 '>'.
      *TEST EDI0920
           MOVE A-49 TO E-49
           DISPLAY 'EDI0920 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDI18'
           STOP RUN.
