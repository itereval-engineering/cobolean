       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDI19.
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
       01 A-0 PIC S9(1) COMP-3 VALUE -9.
       01 E-0 PIC Z(6)9B-.
       01 A-1 PIC S9(4) COMP-3 VALUE 8501.
       01 E-1 PIC 9(5)CR.
       01 A-2 PIC S9(4)V9(1) COMP-3 VALUE -71.2.
       01 E-2 PIC Z,ZZZ.
       01 A-3 PIC S9(2)V9(1) COMP-3 VALUE 7.3.
       01 E-3 PIC Z(5)9.99.
       01 A-4 PIC S9(3)V9(2) COMP-3 VALUE 0.00.
       01 E-4 PIC *(5)**.**.
       01 A-5 PIC S9(3)V9(3) COMP-3 VALUE -0.089.
       01 E-5 PIC ZZ0ZZ9.
       01 A-6 PIC S9(4)V9(1) COMP-3 VALUE 1.2.
       01 E-6 PIC 9(4).99.
       01 A-7 PIC S9(4)V9(2) COMP-3 VALUE 9999.99.
       01 E-7 PIC *,***.99.
       01 A-8 PIC S9(2)V9(1) COMP-3 VALUE 73.1.
       01 E-8 PIC Z(5)9.99.
       01 A-9 PIC S9(2)V9(3) COMP-3 VALUE -55.713.
       01 E-9 PIC +(4).
       01 A-10 PIC S9(6)V9(3) COMP-3 VALUE 528873.197.
       01 E-10 PIC 99/99/99.
       01 A-11 PIC S9(6)V9(1) COMP-3 VALUE 754699.1.
       01 E-11 PIC *(3)9.99.
       01 A-12 PIC S9(5)V9(3) COMP-3 VALUE 99999.999.
       01 E-12 PIC $*,**9.99CR.
       01 A-13 PIC S9(1)V9(2) COMP-3 VALUE -9.19.
       01 E-13 PIC +(5).
       01 A-14 PIC S9(2)V9(2) COMP-3 VALUE 0.91.
       01 E-14 PIC $(3)9.99 BLANK WHEN ZERO.
       01 A-15 PIC S9(6)V9(2) COMP-3 VALUE 0.61.
       01 E-15 PIC ZZ,ZZ9.99DB.
       01 A-16 PIC S9(4)V9(3) COMP-3 VALUE 0.120.
       01 E-16 PIC ****.
       01 A-17 PIC S9(3)V9(1) COMP-3 VALUE -7.1.
       01 E-17 PIC Z(3)9.
       01 A-18 PIC S9(3) COMP-3 VALUE -889.
       01 E-18 PIC -9(4).
       01 A-19 PIC S9(1)V9(1) COMP-3 VALUE 0.4.
       01 E-19 PIC $(2).
       01 A-20 PIC S9(1)V9(2) COMP-3 VALUE 0.00.
       01 E-20 PIC ZZB9/9 BLANK WHEN ZERO.
       01 A-21 PIC S9(6)V9(1) COMP-3 VALUE -629667.3.
       01 E-21 PIC +(5)9.99 BLANK WHEN ZERO.
       01 A-22 PIC S9(5)V9(1) COMP-3 VALUE 0.6.
       01 E-22 PIC $ZZ,ZZ9.99.
       01 A-23 PIC S9(4)V9(1) COMP-3 VALUE 0.5.
       01 E-23 PIC ****.
       01 A-24 PIC S9(1)V9(1) COMP-3 VALUE 9.9.
       01 E-24 PIC $$,$$9.99.
       01 A-25 PIC S9(4) COMP-3 VALUE -608.
       01 E-25 PIC 9B99B99.
       01 A-26 PIC S9(6) COMP-3 VALUE -9408.
       01 E-26 PIC ZZ0ZZ9.
       01 A-27 PIC S9(4)V9(2) COMP-3 VALUE 0.57.
       01 E-27 PIC 9B99B99.
       01 A-28 PIC S9(7)V9(1) COMP-3 VALUE 6.6.
       01 E-28 PIC ZZB9/9.
       01 A-29 PIC S9(7) COMP-3 VALUE 0.
       01 E-29 PIC Z(4)9B- BLANK WHEN ZERO.
       01 A-30 PIC S9(6) COMP-3 VALUE -999999.
       01 E-30 PIC Z(2)9B-.
       01 A-31 PIC S9(5)V9(2) COMP-3 VALUE 6.14.
       01 E-31 PIC $(2)9.99.
       01 A-32 PIC S9(7)V9(1) COMP-3 VALUE 0.1.
       01 E-32 PIC **,***,**9.99-.
       01 A-33 PIC S9(3)V9(2) COMP-3 VALUE 4.47.
       01 E-33 PIC +ZZ,ZZ9.9.
       01 A-34 PIC S9(3)V9(1) COMP-3 VALUE 25.5.
       01 E-34 PIC 9(4).99.
       01 A-35 PIC S9(5) COMP-3 VALUE 43213.
       01 E-35 PIC --,---.--.
       01 A-36 PIC S9(1)V9(2) COMP-3 VALUE 9.99.
       01 E-36 PIC **,***,**9.99-.
       01 A-37 PIC S9(3) COMP-3 VALUE -9.
       01 E-37 PIC 9(4).99.
       01 A-38 PIC S9(3)V9(3) COMP-3 VALUE 0.000.
       01 E-38 PIC 99/99/99.
       01 A-39 PIC S9(2)V9(3) COMP-3 VALUE -63.067.
       01 E-39 PIC 99/99/99.
       01 A-40 PIC S9(5)V9(3) COMP-3 VALUE 19.740.
       01 E-40 PIC ZZ,ZZ9.99DB.
       01 A-41 PIC S9(5)V9(1) COMP-3 VALUE 30725.6.
       01 E-41 PIC 9(3).99.
       01 A-42 PIC S9(3) COMP-3 VALUE 0.
       01 E-42 PIC ++,++9 BLANK WHEN ZERO.
       01 A-43 PIC S9(6) COMP-3 VALUE 766591.
       01 E-43 PIC +(4)9.99.
       01 A-44 PIC S9(7)V9(2) COMP-3 VALUE -1428032.62.
       01 E-44 PIC Z(6)9.99.
       01 A-45 PIC S9(6)V9(2) COMP-3 VALUE -979.68.
       01 E-45 PIC ****.
       01 A-46 PIC S9(5)V9(2) COMP-3 VALUE 0.91.
       01 E-46 PIC Z(5)9.99+.
       01 A-47 PIC S9(6)V9(1) COMP-3 VALUE -790064.3.
       01 E-47 PIC 0Z(3)9.
       01 A-48 PIC S9(5)V9(2) COMP-3 VALUE -14326.96.
       01 E-48 PIC *(2)9.99.
       01 A-49 PIC S9(3)V9(2) COMP-3 VALUE 0.73.
       01 E-49 PIC 99/99/99.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDI19'.
      *TEST EDI0921
           MOVE A-0 TO E-0
           DISPLAY 'EDI0921 <' E-0 '>'.
      *TEST EDI0922
           MOVE A-1 TO E-1
           DISPLAY 'EDI0922 <' E-1 '>'.
      *TEST EDI0923
           MOVE A-2 TO E-2
           DISPLAY 'EDI0923 <' E-2 '>'.
      *TEST EDI0924
           MOVE A-3 TO E-3
           DISPLAY 'EDI0924 <' E-3 '>'.
      *TEST EDI0926
           MOVE A-4 TO E-4
           DISPLAY 'EDI0926 <' E-4 '>'.
      *TEST EDI0927
           MOVE A-5 TO E-5
           DISPLAY 'EDI0927 <' E-5 '>'.
      *TEST EDI0928
           MOVE A-6 TO E-6
           DISPLAY 'EDI0928 <' E-6 '>'.
      *TEST EDI0929
           MOVE A-7 TO E-7
           DISPLAY 'EDI0929 <' E-7 '>'.
      *TEST EDI0930
           MOVE A-8 TO E-8
           DISPLAY 'EDI0930 <' E-8 '>'.
      *TEST EDI0931
           MOVE A-9 TO E-9
           DISPLAY 'EDI0931 <' E-9 '>'.
      *TEST EDI0932
           MOVE A-10 TO E-10
           DISPLAY 'EDI0932 <' E-10 '>'.
      *TEST EDI0933
           MOVE A-11 TO E-11
           DISPLAY 'EDI0933 <' E-11 '>'.
      *TEST EDI0934
           MOVE A-12 TO E-12
           DISPLAY 'EDI0934 <' E-12 '>'.
      *TEST EDI0935
           MOVE A-13 TO E-13
           DISPLAY 'EDI0935 <' E-13 '>'.
      *TEST EDI0936
           MOVE A-14 TO E-14
           DISPLAY 'EDI0936 <' E-14 '>'.
      *TEST EDI0937
           MOVE A-15 TO E-15
           DISPLAY 'EDI0937 <' E-15 '>'.
      *TEST EDI0938
           MOVE A-16 TO E-16
           DISPLAY 'EDI0938 <' E-16 '>'.
      *TEST EDI0939
           MOVE A-17 TO E-17
           DISPLAY 'EDI0939 <' E-17 '>'.
      *TEST EDI0940
           MOVE A-18 TO E-18
           DISPLAY 'EDI0940 <' E-18 '>'.
      *TEST EDI0941
           MOVE A-19 TO E-19
           DISPLAY 'EDI0941 <' E-19 '>'.
      *TEST EDI0942
           MOVE A-20 TO E-20
           DISPLAY 'EDI0942 <' E-20 '>'.
      *TEST EDI0943
           MOVE A-21 TO E-21
           DISPLAY 'EDI0943 <' E-21 '>'.
      *TEST EDI0944
           MOVE A-22 TO E-22
           DISPLAY 'EDI0944 <' E-22 '>'.
      *TEST EDI0945
           MOVE A-23 TO E-23
           DISPLAY 'EDI0945 <' E-23 '>'.
      *TEST EDI0946
           MOVE A-24 TO E-24
           DISPLAY 'EDI0946 <' E-24 '>'.
      *TEST EDI0947
           MOVE A-25 TO E-25
           DISPLAY 'EDI0947 <' E-25 '>'.
      *TEST EDI0948
           MOVE A-26 TO E-26
           DISPLAY 'EDI0948 <' E-26 '>'.
      *TEST EDI0949
           MOVE A-27 TO E-27
           DISPLAY 'EDI0949 <' E-27 '>'.
      *TEST EDI0950
           MOVE A-28 TO E-28
           DISPLAY 'EDI0950 <' E-28 '>'.
      *TEST EDI0951
           MOVE A-29 TO E-29
           DISPLAY 'EDI0951 <' E-29 '>'.
      *TEST EDI0952
           MOVE A-30 TO E-30
           DISPLAY 'EDI0952 <' E-30 '>'.
      *TEST EDI0953
           MOVE A-31 TO E-31
           DISPLAY 'EDI0953 <' E-31 '>'.
      *TEST EDI0954
           MOVE A-32 TO E-32
           DISPLAY 'EDI0954 <' E-32 '>'.
      *TEST EDI0955
           MOVE A-33 TO E-33
           DISPLAY 'EDI0955 <' E-33 '>'.
      *TEST EDI0956
           MOVE A-34 TO E-34
           DISPLAY 'EDI0956 <' E-34 '>'.
      *TEST EDI0957
           MOVE A-35 TO E-35
           DISPLAY 'EDI0957 <' E-35 '>'.
      *TEST EDI0958
           MOVE A-36 TO E-36
           DISPLAY 'EDI0958 <' E-36 '>'.
      *TEST EDI0959
           MOVE A-37 TO E-37
           DISPLAY 'EDI0959 <' E-37 '>'.
      *TEST EDI0960
           MOVE A-38 TO E-38
           DISPLAY 'EDI0960 <' E-38 '>'.
      *TEST EDI0961
           MOVE A-39 TO E-39
           DISPLAY 'EDI0961 <' E-39 '>'.
      *TEST EDI0962
           MOVE A-40 TO E-40
           DISPLAY 'EDI0962 <' E-40 '>'.
      *TEST EDI0963
           MOVE A-41 TO E-41
           DISPLAY 'EDI0963 <' E-41 '>'.
      *TEST EDI0964
           MOVE A-42 TO E-42
           DISPLAY 'EDI0964 <' E-42 '>'.
      *TEST EDI0965
           MOVE A-43 TO E-43
           DISPLAY 'EDI0965 <' E-43 '>'.
      *TEST EDI0966
           MOVE A-44 TO E-44
           DISPLAY 'EDI0966 <' E-44 '>'.
      *TEST EDI0967
           MOVE A-45 TO E-45
           DISPLAY 'EDI0967 <' E-45 '>'.
      *TEST EDI0968
           MOVE A-46 TO E-46
           DISPLAY 'EDI0968 <' E-46 '>'.
      *TEST EDI0969
           MOVE A-47 TO E-47
           DISPLAY 'EDI0969 <' E-47 '>'.
      *TEST EDI0970
           MOVE A-48 TO E-48
           DISPLAY 'EDI0970 <' E-48 '>'.
      *TEST EDI0971
           MOVE A-49 TO E-49
           DISPLAY 'EDI0971 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDI19'
           STOP RUN.
