       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDI01.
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
       01 A-0 PIC S9(2) COMP-3 VALUE -7.
       01 E-0 PIC ++,++9.
       01 A-1 PIC S9(4) COMP-3 VALUE 5.
       01 E-1 PIC 9B99B99.
       01 A-2 PIC S9(1)V9(1) COMP-3 VALUE 1.5.
       01 E-2 PIC ++,++9.
       01 A-3 PIC S9(1)V9(3) COMP-3 VALUE -0.009.
       01 E-3 PIC Z,ZZZ.
       01 A-4 PIC S9(2)V9(1) COMP-3 VALUE 0.4.
       01 E-4 PIC --,---.--.
       01 A-5 PIC S9(3)V9(3) COMP-3 VALUE 3.501.
       01 E-5 PIC Z(3)9B-.
       01 A-6 PIC S9(3)V9(3) COMP-3 VALUE -512.740.
       01 E-6 PIC ++,++9.
       01 A-7 PIC S9(5)V9(2) COMP-3 VALUE 79521.51.
       01 E-7 PIC *(5)9.99.
       01 A-8 PIC S9(2)V9(3) COMP-3 VALUE -13.965.
       01 E-8 PIC ZZ0ZZ9.
       01 A-9 PIC S9(5) COMP-3 VALUE -42.
       01 E-9 PIC Z(2)9.99 BLANK WHEN ZERO.
       01 A-10 PIC S9(2)V9(3) COMP-3 VALUE 96.805.
       01 E-10 PIC $$,$$9.99.
       01 A-11 PIC S9(1)V9(1) COMP-3 VALUE 0.2.
       01 E-11 PIC ZZ0ZZ9.
       01 A-12 PIC S9(7)V9(2) COMP-3 VALUE -9999999.99.
       01 E-12 PIC Z(3)9B-.
       01 A-13 PIC S9(7)V9(2) COMP-3 VALUE 0.05.
       01 E-13 PIC Z(4)9.
       01 A-14 PIC S9(2)V9(3) COMP-3 VALUE -95.309.
       01 E-14 PIC $ZZ,ZZ9.99.
       01 A-15 PIC S9(3)V9(1) COMP-3 VALUE -842.5.
       01 E-15 PIC Z(5)9.99-.
       01 A-16 PIC S9(3)V9(2) COMP-3 VALUE -114.98.
       01 E-16 PIC 0Z(2)9 BLANK WHEN ZERO.
       01 A-17 PIC S9(1)V9(3) COMP-3 VALUE 0.000.
       01 E-17 PIC ++,++9.
       01 A-18 PIC S9(2)V9(2) COMP-3 VALUE 95.29.
       01 E-18 PIC $*,**9.99CR.
       01 A-19 PIC S9(1)V9(2) COMP-3 VALUE -1.00.
       01 E-19 PIC ZZZ,ZZZ,ZZ9.
       01 A-20 PIC S9(4)V9(2) COMP-3 VALUE 0.93.
       01 E-20 PIC 0Z(6)9.
       01 A-21 PIC S9(1)V9(2) COMP-3 VALUE 8.05.
       01 E-21 PIC Z(5)ZZ.ZZ.
       01 A-22 PIC S9(5)V9(2) COMP-3 VALUE 0.47.
       01 E-22 PIC ****.
       01 A-23 PIC S9(5)V9(3) COMP-3 VALUE 0.999.
       01 E-23 PIC 9B99B99.
       01 A-24 PIC S9(1)V9(2) COMP-3 VALUE 9.99.
       01 E-24 PIC $$$,$$$.$$.
       01 A-25 PIC S9(6)V9(3) COMP-3 VALUE 0.066.
       01 E-25 PIC 99/99/99.
       01 A-26 PIC S9(3)V9(2) COMP-3 VALUE -411.77.
       01 E-26 PIC Z(6)9B-.
       01 A-27 PIC S9(2)V9(1) COMP-3 VALUE -38.9.
       01 E-27 PIC Z,ZZZ.
       01 A-28 PIC S9(2)V9(2) COMP-3 VALUE -88.04.
       01 E-28 PIC --,---.--.
       01 A-29 PIC S9(4)V9(3) COMP-3 VALUE 0.084.
       01 E-29 PIC *(4)9.99.
       01 A-30 PIC S9(7)V9(2) COMP-3 VALUE -0.01.
       01 E-30 PIC *,***.99.
       01 A-31 PIC S9(4)V9(2) COMP-3 VALUE -0.62.
       01 E-31 PIC ZZ,ZZ9.99DB.
       01 A-32 PIC S9(7)V9(1) COMP-3 VALUE 2536846.6.
       01 E-32 PIC --,---.--.
       01 A-33 PIC S9(3)V9(2) COMP-3 VALUE 757.97.
       01 E-33 PIC $ZZ,ZZ9.99.
       01 A-34 PIC S9(5)V9(3) COMP-3 VALUE 69172.177.
       01 E-34 PIC --,---.--.
       01 A-35 PIC S9(3) COMP-3 VALUE 274.
       01 E-35 PIC 99/99/99.
       01 A-36 PIC S9(3) COMP-3 VALUE -75.
       01 E-36 PIC -(2)9.99.
       01 A-37 PIC S9(3)V9(2) COMP-3 VALUE 999.99.
       01 E-37 PIC +(2)9.99.
       01 A-38 PIC S9(3)V9(2) COMP-3 VALUE 705.85.
       01 E-38 PIC ZZB9/9.
       01 A-39 PIC S9(7)V9(3) COMP-3 VALUE 0.199.
       01 E-39 PIC $$$,$$$.$$.
       01 A-40 PIC S9(4) COMP-3 VALUE 9999.
       01 E-40 PIC Z(3)9.99.
       01 A-41 PIC S9(6)V9(3) COMP-3 VALUE 0.013.
       01 E-41 PIC BZZ9.9.
       01 A-42 PIC S9(2)V9(2) COMP-3 VALUE -1.42.
       01 E-42 PIC Z(5)9.99.
       01 A-43 PIC S9(6)V9(1) COMP-3 VALUE -949250.0.
       01 E-43 PIC ****.
       01 A-44 PIC S9(7)V9(3) COMP-3 VALUE 7.227.
       01 E-44 PIC --,--9.99.
       01 A-45 PIC S9(4)V9(3) COMP-3 VALUE -0.072.
       01 E-45 PIC --,---.--.
       01 A-46 PIC S9(2)V9(3) COMP-3 VALUE 0.056.
       01 E-46 PIC $(5).
       01 A-47 PIC S9(6)V9(3) COMP-3 VALUE 0.570.
       01 E-47 PIC ZZ,ZZ9.99DB.
       01 A-48 PIC S9(7)V9(2) COMP-3 VALUE -1581082.80.
       01 E-48 PIC Z(4)9.99.
       01 A-49 PIC S9(2)V9(2) COMP-3 VALUE 68.26.
       01 E-49 PIC $ZZ,ZZ9.99.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDI01'.
      *TEST EDI0001
           MOVE A-0 TO E-0
           DISPLAY 'EDI0001 <' E-0 '>'.
      *TEST EDI0002
           MOVE A-1 TO E-1
           DISPLAY 'EDI0002 <' E-1 '>'.
      *TEST EDI0003
           MOVE A-2 TO E-2
           DISPLAY 'EDI0003 <' E-2 '>'.
      *TEST EDI0004
           MOVE A-3 TO E-3
           DISPLAY 'EDI0004 <' E-3 '>'.
      *TEST EDI0005
           MOVE A-4 TO E-4
           DISPLAY 'EDI0005 <' E-4 '>'.
      *TEST EDI0006
           MOVE A-5 TO E-5
           DISPLAY 'EDI0006 <' E-5 '>'.
      *TEST EDI0007
           MOVE A-6 TO E-6
           DISPLAY 'EDI0007 <' E-6 '>'.
      *TEST EDI0008
           MOVE A-7 TO E-7
           DISPLAY 'EDI0008 <' E-7 '>'.
      *TEST EDI0010
           MOVE A-8 TO E-8
           DISPLAY 'EDI0010 <' E-8 '>'.
      *TEST EDI0012
           MOVE A-9 TO E-9
           DISPLAY 'EDI0012 <' E-9 '>'.
      *TEST EDI0013
           MOVE A-10 TO E-10
           DISPLAY 'EDI0013 <' E-10 '>'.
      *TEST EDI0014
           MOVE A-11 TO E-11
           DISPLAY 'EDI0014 <' E-11 '>'.
      *TEST EDI0015
           MOVE A-12 TO E-12
           DISPLAY 'EDI0015 <' E-12 '>'.
      *TEST EDI0016
           MOVE A-13 TO E-13
           DISPLAY 'EDI0016 <' E-13 '>'.
      *TEST EDI0017
           MOVE A-14 TO E-14
           DISPLAY 'EDI0017 <' E-14 '>'.
      *TEST EDI0018
           MOVE A-15 TO E-15
           DISPLAY 'EDI0018 <' E-15 '>'.
      *TEST EDI0019
           MOVE A-16 TO E-16
           DISPLAY 'EDI0019 <' E-16 '>'.
      *TEST EDI0020
           MOVE A-17 TO E-17
           DISPLAY 'EDI0020 <' E-17 '>'.
      *TEST EDI0021
           MOVE A-18 TO E-18
           DISPLAY 'EDI0021 <' E-18 '>'.
      *TEST EDI0022
           MOVE A-19 TO E-19
           DISPLAY 'EDI0022 <' E-19 '>'.
      *TEST EDI0023
           MOVE A-20 TO E-20
           DISPLAY 'EDI0023 <' E-20 '>'.
      *TEST EDI0024
           MOVE A-21 TO E-21
           DISPLAY 'EDI0024 <' E-21 '>'.
      *TEST EDI0025
           MOVE A-22 TO E-22
           DISPLAY 'EDI0025 <' E-22 '>'.
      *TEST EDI0026
           MOVE A-23 TO E-23
           DISPLAY 'EDI0026 <' E-23 '>'.
      *TEST EDI0027
           MOVE A-24 TO E-24
           DISPLAY 'EDI0027 <' E-24 '>'.
      *TEST EDI0028
           MOVE A-25 TO E-25
           DISPLAY 'EDI0028 <' E-25 '>'.
      *TEST EDI0029
           MOVE A-26 TO E-26
           DISPLAY 'EDI0029 <' E-26 '>'.
      *TEST EDI0030
           MOVE A-27 TO E-27
           DISPLAY 'EDI0030 <' E-27 '>'.
      *TEST EDI0031
           MOVE A-28 TO E-28
           DISPLAY 'EDI0031 <' E-28 '>'.
      *TEST EDI0032
           MOVE A-29 TO E-29
           DISPLAY 'EDI0032 <' E-29 '>'.
      *TEST EDI0033
           MOVE A-30 TO E-30
           DISPLAY 'EDI0033 <' E-30 '>'.
      *TEST EDI0034
           MOVE A-31 TO E-31
           DISPLAY 'EDI0034 <' E-31 '>'.
      *TEST EDI0035
           MOVE A-32 TO E-32
           DISPLAY 'EDI0035 <' E-32 '>'.
      *TEST EDI0036
           MOVE A-33 TO E-33
           DISPLAY 'EDI0036 <' E-33 '>'.
      *TEST EDI0037
           MOVE A-34 TO E-34
           DISPLAY 'EDI0037 <' E-34 '>'.
      *TEST EDI0038
           MOVE A-35 TO E-35
           DISPLAY 'EDI0038 <' E-35 '>'.
      *TEST EDI0039
           MOVE A-36 TO E-36
           DISPLAY 'EDI0039 <' E-36 '>'.
      *TEST EDI0040
           MOVE A-37 TO E-37
           DISPLAY 'EDI0040 <' E-37 '>'.
      *TEST EDI0041
           MOVE A-38 TO E-38
           DISPLAY 'EDI0041 <' E-38 '>'.
      *TEST EDI0042
           MOVE A-39 TO E-39
           DISPLAY 'EDI0042 <' E-39 '>'.
      *TEST EDI0043
           MOVE A-40 TO E-40
           DISPLAY 'EDI0043 <' E-40 '>'.
      *TEST EDI0044
           MOVE A-41 TO E-41
           DISPLAY 'EDI0044 <' E-41 '>'.
      *TEST EDI0045
           MOVE A-42 TO E-42
           DISPLAY 'EDI0045 <' E-42 '>'.
      *TEST EDI0046
           MOVE A-43 TO E-43
           DISPLAY 'EDI0046 <' E-43 '>'.
      *TEST EDI0047
           MOVE A-44 TO E-44
           DISPLAY 'EDI0047 <' E-44 '>'.
      *TEST EDI0048
           MOVE A-45 TO E-45
           DISPLAY 'EDI0048 <' E-45 '>'.
      *TEST EDI0049
           MOVE A-46 TO E-46
           DISPLAY 'EDI0049 <' E-46 '>'.
      *TEST EDI0050
           MOVE A-47 TO E-47
           DISPLAY 'EDI0050 <' E-47 '>'.
      *TEST EDI0051
           MOVE A-48 TO E-48
           DISPLAY 'EDI0051 <' E-48 '>'.
      *TEST EDI0052
           MOVE A-49 TO E-49
           DISPLAY 'EDI0052 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDI01'
           STOP RUN.
