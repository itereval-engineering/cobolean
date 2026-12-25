       IDENTIFICATION DIVISION.
       PROGRAM-ID. KJUS01.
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
       01 B-0 PIC X(1).
       01 B-1 PIC X(9).
       01 B-2 PIC X(3).
       01 B-3 PIC X(7).
       01 B-4 PIC X(1) JUSTIFIED RIGHT.
       01 B-5 PIC X(12) JUSTIFIED RIGHT.
       01 B-6 PIC X(5) JUSTIFIED RIGHT.
       01 B-7 PIC X(9) JUSTIFIED RIGHT.
       01 B-8 PIC X(7) JUSTIFIED RIGHT.
       01 B-9 PIC X(6) JUSTIFIED RIGHT.
       01 B-10 PIC X(2) JUSTIFIED RIGHT.
       01 B-11 PIC X(6).
       01 B-12 PIC X(8).
       01 B-13 PIC X(11) JUSTIFIED RIGHT.
       01 B-14 PIC X(3) JUSTIFIED RIGHT.
       01 B-15 PIC X(5).
       01 B-16 PIC X(6) JUSTIFIED RIGHT.
       01 B-17 PIC X(2) JUSTIFIED RIGHT.
       01 B-18 PIC X(1).
       01 B-19 PIC X(10).
       01 B-20 PIC X(10) JUSTIFIED RIGHT.
       01 B-21 PIC X(1).
       01 B-22 PIC X(3) JUSTIFIED RIGHT.
       01 B-23 PIC X(7).
       01 B-24 PIC X(11).
       01 B-25 PIC X(2) JUSTIFIED RIGHT.
       01 B-26 PIC X(2).
       01 B-27 PIC X(1) JUSTIFIED RIGHT.
       01 B-28 PIC X(1).
       01 B-29 PIC X(13).
       01 B-30 PIC X(13).
       01 B-31 PIC X(9).
       01 B-32 PIC X(4).
       01 B-33 PIC X(7) JUSTIFIED RIGHT.
       01 B-34 PIC X(5).
       01 B-35 PIC X(12) JUSTIFIED RIGHT.
       01 B-36 PIC X(8) JUSTIFIED RIGHT.
       01 B-37 PIC X(4) JUSTIFIED RIGHT.
       01 B-38 PIC X(9).
       01 B-39 PIC X(4).
       01 B-40 PIC X(7).
       01 B-41 PIC X(8).
       01 B-42 PIC X(11).
       01 B-43 PIC X(9) JUSTIFIED RIGHT.
       01 B-44 PIC X(12).
       01 B-45 PIC X(2) JUSTIFIED RIGHT.
       01 B-46 PIC X(4) JUSTIFIED RIGHT.
       01 B-47 PIC X(12).
       01 B-48 PIC X(8).
       01 B-49 PIC X(2).
       01 B-50 PIC X(5) JUSTIFIED RIGHT.
       01 B-51 PIC X(13) JUSTIFIED RIGHT.
       01 B-52 PIC X(13).
       01 B-53 PIC X(4) JUSTIFIED RIGHT.
       01 B-54 PIC X(6).
       01 B-55 PIC X(12) JUSTIFIED RIGHT.
       01 B-56 PIC X(6) JUSTIFIED RIGHT.
       01 B-57 PIC X(9) JUSTIFIED RIGHT.
       01 B-58 PIC X(9).
       01 B-59 PIC X(3).
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KJUS01'.
      *TEST JUS0001
           MOVE ALL 'AB' TO B-0
           DISPLAY 'JUS0001 <' B-0 '>'.
      *TEST JUS0002
           MOVE ALL 'ABC' TO B-1
           DISPLAY 'JUS0002 <' B-1 '>'.
      *TEST JUS0003
           MOVE ALL 'AB' TO B-2
           DISPLAY 'JUS0003 <' B-2 '>'.
      *TEST JUS0004
           MOVE ALL 'AB' TO B-3
           DISPLAY 'JUS0004 <' B-3 '>'.
      *TEST JUS0005
           MOVE ALL 'A' TO B-4
           DISPLAY 'JUS0005 <' B-4 '>'.
      *TEST JUS0006
           MOVE ALL 'A' TO B-5
           DISPLAY 'JUS0006 <' B-5 '>'.
      *TEST JUS0007
           MOVE ALL 'XYZW' TO B-6
           DISPLAY 'JUS0007 <' B-6 '>'.
      *TEST JUS0008
           MOVE ALL 'AB' TO B-7
           DISPLAY 'JUS0008 <' B-7 '>'.
      *TEST JUS0009
           MOVE ALL 'ABC' TO B-8
           DISPLAY 'JUS0009 <' B-8 '>'.
      *TEST JUS0010
           MOVE ALL 'AB' TO B-9
           DISPLAY 'JUS0010 <' B-9 '>'.
      *TEST JUS0011
           MOVE ALL 'A' TO B-10
           DISPLAY 'JUS0011 <' B-10 '>'.
      *TEST JUS0012
           MOVE ALL 'ABC' TO B-11
           DISPLAY 'JUS0012 <' B-11 '>'.
      *TEST JUS0013
           MOVE ALL 'XYZW' TO B-12
           DISPLAY 'JUS0013 <' B-12 '>'.
      *TEST JUS0014
           MOVE ALL 'AB' TO B-13
           DISPLAY 'JUS0014 <' B-13 '>'.
      *TEST JUS0015
           MOVE ALL 'XYZW' TO B-14
           DISPLAY 'JUS0015 <' B-14 '>'.
      *TEST JUS0016
           MOVE ALL 'AB' TO B-15
           DISPLAY 'JUS0016 <' B-15 '>'.
      *TEST JUS0017
           MOVE ALL 'A' TO B-16
           DISPLAY 'JUS0017 <' B-16 '>'.
      *TEST JUS0018
           MOVE ALL 'ABC' TO B-17
           DISPLAY 'JUS0018 <' B-17 '>'.
      *TEST JUS0019
           MOVE ALL 'ABC' TO B-18
           DISPLAY 'JUS0019 <' B-18 '>'.
      *TEST JUS0020
           MOVE ALL 'AB' TO B-19
           DISPLAY 'JUS0020 <' B-19 '>'.
      *TEST JUS0021
           MOVE ALL 'AB' TO B-20
           DISPLAY 'JUS0021 <' B-20 '>'.
      *TEST JUS0022
           MOVE ALL 'XYZW' TO B-21
           DISPLAY 'JUS0022 <' B-21 '>'.
      *TEST JUS0023
           MOVE ALL 'AB' TO B-22
           DISPLAY 'JUS0023 <' B-22 '>'.
      *TEST JUS0024
           MOVE ALL 'XYZW' TO B-23
           DISPLAY 'JUS0024 <' B-23 '>'.
      *TEST JUS0025
           MOVE ALL 'ABC' TO B-24
           DISPLAY 'JUS0025 <' B-24 '>'.
      *TEST JUS0026
           MOVE ALL 'AB' TO B-25
           DISPLAY 'JUS0026 <' B-25 '>'.
      *TEST JUS0027
           MOVE ALL 'XYZW' TO B-26
           DISPLAY 'JUS0027 <' B-26 '>'.
      *TEST JUS0028
           MOVE ALL 'AB' TO B-27
           DISPLAY 'JUS0028 <' B-27 '>'.
      *TEST JUS0029
           MOVE ALL 'A' TO B-28
           DISPLAY 'JUS0029 <' B-28 '>'.
      *TEST JUS0030
           MOVE ALL 'AB' TO B-29
           DISPLAY 'JUS0030 <' B-29 '>'.
      *TEST JUS0031
           MOVE ALL 'A' TO B-30
           DISPLAY 'JUS0031 <' B-30 '>'.
      *TEST JUS0032
           MOVE ALL 'XYZW' TO B-31
           DISPLAY 'JUS0032 <' B-31 '>'.
      *TEST JUS0033
           MOVE ALL 'ABC' TO B-32
           DISPLAY 'JUS0033 <' B-32 '>'.
      *TEST JUS0034
           MOVE ALL 'XYZW' TO B-33
           DISPLAY 'JUS0034 <' B-33 '>'.
      *TEST JUS0035
           MOVE ALL 'A' TO B-34
           DISPLAY 'JUS0035 <' B-34 '>'.
      *TEST JUS0036
           MOVE ALL 'AB' TO B-35
           DISPLAY 'JUS0036 <' B-35 '>'.
      *TEST JUS0037
           MOVE ALL 'AB' TO B-36
           DISPLAY 'JUS0037 <' B-36 '>'.
      *TEST JUS0038
           MOVE ALL 'A' TO B-37
           DISPLAY 'JUS0038 <' B-37 '>'.
      *TEST JUS0039
           MOVE ALL 'A' TO B-38
           DISPLAY 'JUS0039 <' B-38 '>'.
      *TEST JUS0040
           MOVE ALL 'XYZW' TO B-39
           DISPLAY 'JUS0040 <' B-39 '>'.
      *TEST JUS0041
           MOVE ALL 'ABC' TO B-40
           DISPLAY 'JUS0041 <' B-40 '>'.
      *TEST JUS0042
           MOVE ALL 'AB' TO B-41
           DISPLAY 'JUS0042 <' B-41 '>'.
      *TEST JUS0043
           MOVE ALL 'AB' TO B-42
           DISPLAY 'JUS0043 <' B-42 '>'.
      *TEST JUS0044
           MOVE ALL 'ABC' TO B-43
           DISPLAY 'JUS0044 <' B-43 '>'.
      *TEST JUS0045
           MOVE ALL 'AB' TO B-44
           DISPLAY 'JUS0045 <' B-44 '>'.
      *TEST JUS0046
           MOVE ALL 'XYZW' TO B-45
           DISPLAY 'JUS0046 <' B-45 '>'.
      *TEST JUS0047
           MOVE ALL 'AB' TO B-46
           DISPLAY 'JUS0047 <' B-46 '>'.
      *TEST JUS0048
           MOVE ALL 'A' TO B-47
           DISPLAY 'JUS0048 <' B-47 '>'.
      *TEST JUS0049
           MOVE ALL 'ABC' TO B-48
           DISPLAY 'JUS0049 <' B-48 '>'.
      *TEST JUS0050
           MOVE ALL 'A' TO B-49
           DISPLAY 'JUS0050 <' B-49 '>'.
      *TEST JUS0051
           MOVE ALL 'AB' TO B-50
           DISPLAY 'JUS0051 <' B-50 '>'.
      *TEST JUS0052
           MOVE ALL 'ABC' TO B-51
           DISPLAY 'JUS0052 <' B-51 '>'.
      *TEST JUS0053
           MOVE ALL 'ABC' TO B-52
           DISPLAY 'JUS0053 <' B-52 '>'.
      *TEST JUS0054
           MOVE ALL 'XYZW' TO B-53
           DISPLAY 'JUS0054 <' B-53 '>'.
      *TEST JUS0055
           MOVE ALL 'XYZW' TO B-54
           DISPLAY 'JUS0055 <' B-54 '>'.
      *TEST JUS0056
           MOVE ALL 'ABC' TO B-55
           DISPLAY 'JUS0056 <' B-55 '>'.
      *TEST JUS0057
           MOVE ALL 'XYZW' TO B-56
           DISPLAY 'JUS0057 <' B-56 '>'.
      *TEST JUS0058
           MOVE ALL 'A' TO B-57
           DISPLAY 'JUS0058 <' B-57 '>'.
      *TEST JUS0059
           MOVE ALL 'AB' TO B-58
           DISPLAY 'JUS0059 <' B-58 '>'.
      *TEST JUS0060
           MOVE ALL 'ABC' TO B-59
           DISPLAY 'JUS0060 <' B-59 '>'.
      *ENDTESTS
           DISPLAY '*END KJUS01'
           STOP RUN.
