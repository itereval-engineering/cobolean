       IDENTIFICATION DIVISION.
       PROGRAM-ID. KEDS01.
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
       01 A-0 PIC S9(3)V9(2) COMP-3 VALUE 0.01.
       01 E-0 PIC +$ZZ9.99.
       01 A-1 PIC S9(5)V9(2) COMP-3 VALUE 0.49.
       01 E-1 PIC $**9.99CR.
       01 A-2 PIC S9(1)V9(1) COMP-3 VALUE -9.9.
       01 E-2 PIC $**9.99CR.
       01 A-3 PIC S9(4)V9(3) COMP-3 VALUE 8.654.
       01 E-3 PIC $**9.99CR.
       01 A-4 PIC S9(1)V9(1) COMP-3 VALUE 9.9.
       01 E-4 PIC -$ZZ9.99.
       01 A-5 PIC S9(7)V9(2) COMP-3 VALUE 9.99.
       01 E-5 PIC +$**,**9.99.
       01 A-6 PIC S9(3)V9(3) COMP-3 VALUE -198.584.
       01 E-6 PIC +$ZZ9.99.
       01 A-7 PIC S9(7)V9(3) COMP-3 VALUE 0.006.
       01 E-7 PIC -$ZZ9.99.
       01 A-8 PIC S9(4)V9(1) COMP-3 VALUE 8901.6.
       01 E-8 PIC $ZZ9.99+.
       01 A-9 PIC S9(2)V9(2) COMP-3 VALUE 21.92.
       01 E-9 PIC +$(6)9.99.
       01 A-10 PIC S9(2)V9(2) COMP-3 VALUE 99.99.
       01 E-10 PIC $**9.99CR.
       01 A-11 PIC S9(2)V9(2) COMP-3 VALUE 0.01.
       01 E-11 PIC -$9(5).9.
       01 A-12 PIC S9(2)V9(2) COMP-3 VALUE 4.59.
       01 E-12 PIC $ZZ9.99+.
       01 A-13 PIC S9(6)V9(2) COMP-3 VALUE 0.00.
       01 E-13 PIC +$ZZ9.99 BLANK WHEN ZERO.
       01 A-14 PIC S9(7) COMP-3 VALUE -6.
       01 E-14 PIC $(4)9.99-.
       01 A-15 PIC S9(6)V9(1) COMP-3 VALUE 237737.3.
       01 E-15 PIC +$(6)9.99.
       01 A-16 PIC S9(5)V9(2) COMP-3 VALUE -0.03.
       01 E-16 PIC $(2)9.99-.
       01 A-17 PIC S9(2)V9(1) COMP-3 VALUE -0.8.
       01 E-17 PIC -$ZZ9.99.
       01 A-18 PIC S9(6)V9(2) COMP-3 VALUE -0.09.
       01 E-18 PIC +$ZZ9.99.
       01 A-19 PIC S9(3)V9(2) COMP-3 VALUE 999.99.
       01 E-19 PIC $**9.99CR.
       01 A-20 PIC S9(4)V9(3) COMP-3 VALUE -2.743.
       01 E-20 PIC +$ZZ9.99.
       01 A-21 PIC S9(1)V9(2) COMP-3 VALUE 0.08.
       01 E-21 PIC +$**,**9.99.
       01 A-22 PIC S9(5)V9(2) COMP-3 VALUE 1.42.
       01 E-22 PIC $ZZ9.99+.
       01 A-23 PIC S9(2) COMP-3 VALUE 34.
       01 E-23 PIC +$ZZ9.99.
       01 A-24 PIC S9(5) COMP-3 VALUE 68.
       01 E-24 PIC $**9.99CR.
       01 A-25 PIC S9(3)V9(2) COMP-3 VALUE 0.02.
       01 E-25 PIC $ZZ9.99+.
       01 A-26 PIC S9(6)V9(3) COMP-3 VALUE 0.005.
       01 E-26 PIC +$**,**9.99.
       01 A-27 PIC S9(7)V9(3) COMP-3 VALUE 0.836.
       01 E-27 PIC $**9.99CR.
       01 A-28 PIC S9(2)V9(1) COMP-3 VALUE 3.7.
       01 E-28 PIC $ZZ9.99+.
       01 A-29 PIC S9(2) COMP-3 VALUE -99.
       01 E-29 PIC +$**,**9.99.
       01 A-30 PIC S9(6)V9(1) COMP-3 VALUE 0.0.
       01 E-30 PIC -$ZZ9.99.
       01 A-31 PIC S9(4)V9(2) COMP-3 VALUE 1.00.
       01 E-31 PIC +$ZZ9.99.
       01 A-32 PIC S9(6)V9(1) COMP-3 VALUE 275369.1.
       01 E-32 PIC -$9(3).9.
       01 A-33 PIC S9(7)V9(2) COMP-3 VALUE -2117206.40.
       01 E-33 PIC $(2)9.99- BLANK WHEN ZERO.
       01 A-34 PIC S9(6)V9(3) COMP-3 VALUE -131778.948.
       01 E-34 PIC $**9.99CR.
       01 A-35 PIC S9(5)V9(3) COMP-3 VALUE -0.332.
       01 E-35 PIC -$ZZ9.99.
       01 A-36 PIC S9(1)V9(3) COMP-3 VALUE 0.061.
       01 E-36 PIC $**9.99CR.
       01 A-37 PIC S9(5)V9(2) COMP-3 VALUE 2.25.
       01 E-37 PIC +$ZZ9.99.
       01 A-38 PIC S9(5)V9(3) COMP-3 VALUE -58809.525.
       01 E-38 PIC +$ZZ9.99.
       01 A-39 PIC S9(3)V9(2) COMP-3 VALUE -0.05.
       01 E-39 PIC $(6)9.99-.
       01 A-40 PIC S9(2)V9(3) COMP-3 VALUE 52.071.
       01 E-40 PIC $**9.99CR.
       01 A-41 PIC S9(2) COMP-3 VALUE 81.
       01 E-41 PIC $**9.99CR.
       01 A-42 PIC S9(3) COMP-3 VALUE 0.
       01 E-42 PIC -$ZZ9.99.
       01 A-43 PIC S9(2) COMP-3 VALUE -27.
       01 E-43 PIC $(3)9.99-.
       01 A-44 PIC S9(4) COMP-3 VALUE 0.
       01 E-44 PIC -$9(2).9 BLANK WHEN ZERO.
       01 A-45 PIC S9(7)V9(2) COMP-3 VALUE 0.07.
       01 E-45 PIC +$**,**9.99.
       01 A-46 PIC S9(6)V9(3) COMP-3 VALUE -288737.034.
       01 E-46 PIC +$ZZ9.99.
       01 A-47 PIC S9(5) COMP-3 VALUE -73.
       01 E-47 PIC +$(2)9.99.
       01 A-48 PIC S9(6) COMP-3 VALUE -368722.
       01 E-48 PIC $**9.99CR.
       01 A-49 PIC S9(3)V9(1) COMP-3 VALUE 0.0.
       01 E-49 PIC -$ZZ9.99.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KEDS01'.
      *TEST EDS0001
           MOVE A-0 TO E-0
           DISPLAY 'EDS0001 <' E-0 '>'.
      *TEST EDS0002
           MOVE A-1 TO E-1
           DISPLAY 'EDS0002 <' E-1 '>'.
      *TEST EDS0003
           MOVE A-2 TO E-2
           DISPLAY 'EDS0003 <' E-2 '>'.
      *TEST EDS0004
           MOVE A-3 TO E-3
           DISPLAY 'EDS0004 <' E-3 '>'.
      *TEST EDS0005
           MOVE A-4 TO E-4
           DISPLAY 'EDS0005 <' E-4 '>'.
      *TEST EDS0006
           MOVE A-5 TO E-5
           DISPLAY 'EDS0006 <' E-5 '>'.
      *TEST EDS0007
           MOVE A-6 TO E-6
           DISPLAY 'EDS0007 <' E-6 '>'.
      *TEST EDS0008
           MOVE A-7 TO E-7
           DISPLAY 'EDS0008 <' E-7 '>'.
      *TEST EDS0009
           MOVE A-8 TO E-8
           DISPLAY 'EDS0009 <' E-8 '>'.
      *TEST EDS0010
           MOVE A-9 TO E-9
           DISPLAY 'EDS0010 <' E-9 '>'.
      *TEST EDS0011
           MOVE A-10 TO E-10
           DISPLAY 'EDS0011 <' E-10 '>'.
      *TEST EDS0012
           MOVE A-11 TO E-11
           DISPLAY 'EDS0012 <' E-11 '>'.
      *TEST EDS0013
           MOVE A-12 TO E-12
           DISPLAY 'EDS0013 <' E-12 '>'.
      *TEST EDS0014
           MOVE A-13 TO E-13
           DISPLAY 'EDS0014 <' E-13 '>'.
      *TEST EDS0015
           MOVE A-14 TO E-14
           DISPLAY 'EDS0015 <' E-14 '>'.
      *TEST EDS0016
           MOVE A-15 TO E-15
           DISPLAY 'EDS0016 <' E-15 '>'.
      *TEST EDS0017
           MOVE A-16 TO E-16
           DISPLAY 'EDS0017 <' E-16 '>'.
      *TEST EDS0018
           MOVE A-17 TO E-17
           DISPLAY 'EDS0018 <' E-17 '>'.
      *TEST EDS0019
           MOVE A-18 TO E-18
           DISPLAY 'EDS0019 <' E-18 '>'.
      *TEST EDS0020
           MOVE A-19 TO E-19
           DISPLAY 'EDS0020 <' E-19 '>'.
      *TEST EDS0021
           MOVE A-20 TO E-20
           DISPLAY 'EDS0021 <' E-20 '>'.
      *TEST EDS0022
           MOVE A-21 TO E-21
           DISPLAY 'EDS0022 <' E-21 '>'.
      *TEST EDS0023
           MOVE A-22 TO E-22
           DISPLAY 'EDS0023 <' E-22 '>'.
      *TEST EDS0024
           MOVE A-23 TO E-23
           DISPLAY 'EDS0024 <' E-23 '>'.
      *TEST EDS0025
           MOVE A-24 TO E-24
           DISPLAY 'EDS0025 <' E-24 '>'.
      *TEST EDS0026
           MOVE A-25 TO E-25
           DISPLAY 'EDS0026 <' E-25 '>'.
      *TEST EDS0027
           MOVE A-26 TO E-26
           DISPLAY 'EDS0027 <' E-26 '>'.
      *TEST EDS0028
           MOVE A-27 TO E-27
           DISPLAY 'EDS0028 <' E-27 '>'.
      *TEST EDS0029
           MOVE A-28 TO E-28
           DISPLAY 'EDS0029 <' E-28 '>'.
      *TEST EDS0030
           MOVE A-29 TO E-29
           DISPLAY 'EDS0030 <' E-29 '>'.
      *TEST EDS0031
           MOVE A-30 TO E-30
           DISPLAY 'EDS0031 <' E-30 '>'.
      *TEST EDS0032
           MOVE A-31 TO E-31
           DISPLAY 'EDS0032 <' E-31 '>'.
      *TEST EDS0033
           MOVE A-32 TO E-32
           DISPLAY 'EDS0033 <' E-32 '>'.
      *TEST EDS0034
           MOVE A-33 TO E-33
           DISPLAY 'EDS0034 <' E-33 '>'.
      *TEST EDS0035
           MOVE A-34 TO E-34
           DISPLAY 'EDS0035 <' E-34 '>'.
      *TEST EDS0036
           MOVE A-35 TO E-35
           DISPLAY 'EDS0036 <' E-35 '>'.
      *TEST EDS0037
           MOVE A-36 TO E-36
           DISPLAY 'EDS0037 <' E-36 '>'.
      *TEST EDS0038
           MOVE A-37 TO E-37
           DISPLAY 'EDS0038 <' E-37 '>'.
      *TEST EDS0039
           MOVE A-38 TO E-38
           DISPLAY 'EDS0039 <' E-38 '>'.
      *TEST EDS0040
           MOVE A-39 TO E-39
           DISPLAY 'EDS0040 <' E-39 '>'.
      *TEST EDS0041
           MOVE A-40 TO E-40
           DISPLAY 'EDS0041 <' E-40 '>'.
      *TEST EDS0042
           MOVE A-41 TO E-41
           DISPLAY 'EDS0042 <' E-41 '>'.
      *TEST EDS0043
           MOVE A-42 TO E-42
           DISPLAY 'EDS0043 <' E-42 '>'.
      *TEST EDS0044
           MOVE A-43 TO E-43
           DISPLAY 'EDS0044 <' E-43 '>'.
      *TEST EDS0045
           MOVE A-44 TO E-44
           DISPLAY 'EDS0045 <' E-44 '>'.
      *TEST EDS0046
           MOVE A-45 TO E-45
           DISPLAY 'EDS0046 <' E-45 '>'.
      *TEST EDS0047
           MOVE A-46 TO E-46
           DISPLAY 'EDS0047 <' E-46 '>'.
      *TEST EDS0048
           MOVE A-47 TO E-47
           DISPLAY 'EDS0048 <' E-47 '>'.
      *TEST EDS0049
           MOVE A-48 TO E-48
           DISPLAY 'EDS0049 <' E-48 '>'.
      *TEST EDS0050
           MOVE A-49 TO E-49
           DISPLAY 'EDS0050 <' E-49 '>'.
      *ENDTESTS
           DISPLAY '*END KEDS01'
           STOP RUN.
