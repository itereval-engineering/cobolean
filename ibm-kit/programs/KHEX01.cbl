       IDENTIFICATION DIVISION.
       PROGRAM-ID. KHEX01.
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
       01 A-0 PIC X VALUE 'b'.
       01 G-0 PIC X.
       01 A-1 PIC X VALUE 'o'.
       01 G-1 PIC X.
       01 A-2 PIC X VALUE X'C6'.
       01 A-3 PIC X VALUE X'F8'.
       01 A-4 PIC X VALUE 'k'.
       01 G-4 PIC X.
       01 A-5 PIC X VALUE X'C2'.
       01 A-6 PIC X VALUE X'C6'.
       01 A-7 PIC X VALUE 'D'.
       01 G-7 PIC X.
       01 A-8 PIC X VALUE 'q'.
       01 G-8 PIC X.
       01 A-9 PIC X VALUE '+'.
       01 G-9 PIC X.
       01 A-10 PIC X VALUE X'C8'.
       01 A-11 PIC X VALUE X'F1'.
       01 A-12 PIC X VALUE 'M'.
       01 G-12 PIC X.
       01 A-13 PIC X VALUE X'A5'.
       01 A-14 PIC X VALUE X'95'.
       01 A-15 PIC X VALUE 'Y'.
       01 G-15 PIC X.
       01 A-16 PIC X VALUE 'd'.
       01 G-16 PIC X.
       01 A-17 PIC X VALUE 'X'.
       01 G-17 PIC X.
       01 A-18 PIC X VALUE X'F2'.
       01 A-19 PIC X VALUE 'Z'.
       01 G-19 PIC X.
       01 A-20 PIC X VALUE 'e'.
       01 G-20 PIC X.
       01 A-21 PIC X VALUE '7'.
       01 G-21 PIC X.
       01 A-22 PIC X VALUE 'p'.
       01 G-22 PIC X.
       01 A-23 PIC X VALUE X'F3'.
       01 A-24 PIC X VALUE 'L'.
       01 G-24 PIC X.
       01 A-25 PIC X VALUE X'A4'.
       01 A-26 PIC X VALUE '_'.
       01 G-26 PIC X.
       01 A-27 PIC X VALUE X'93'.
       01 A-28 PIC X VALUE '6'.
       01 G-28 PIC X.
       01 A-29 PIC X VALUE X'A2'.
       01 A-30 PIC X VALUE X'95'.
       01 A-31 PIC X VALUE '1'.
       01 G-31 PIC X.
       01 A-32 PIC X VALUE 'B'.
       01 G-32 PIC X.
       01 A-33 PIC X VALUE X'86'.
       01 A-34 PIC X VALUE X'C4'.
       01 A-35 PIC X VALUE '%'.
       01 G-35 PIC X.
       01 A-36 PIC X VALUE X'A9'.
       01 A-37 PIC X VALUE X'D4'.
       01 A-38 PIC X VALUE '?'.
       01 G-38 PIC X.
       01 A-39 PIC X VALUE X'D6'.
       01 A-40 PIC X VALUE '>'.
       01 G-40 PIC X.
       01 A-41 PIC X VALUE X'C2'.
       01 A-42 PIC X VALUE 'z'.
       01 G-42 PIC X.
       01 A-43 PIC X VALUE 'T'.
       01 G-43 PIC X.
       01 A-44 PIC X VALUE X'98'.
       01 A-45 PIC X VALUE X'94'.
       01 A-46 PIC X VALUE X'E6'.
       01 A-47 PIC X VALUE 'C'.
       01 G-47 PIC X.
       01 A-48 PIC X VALUE 't'.
       01 G-48 PIC X.
       01 A-49 PIC X VALUE X'94'.
       01 A-50 PIC X VALUE X'E9'.
       01 A-51 PIC X VALUE X'D7'.
       01 A-52 PIC X VALUE X'D8'.
       01 A-53 PIC X VALUE X'F5'.
       01 A-54 PIC X VALUE X'99'.
       01 A-55 PIC X VALUE 'A'.
       01 G-55 PIC X.
       01 A-56 PIC X VALUE X'F0'.
       01 A-57 PIC X VALUE X'87'.
       01 A-58 PIC X VALUE X'81'.
       01 A-59 PIC X VALUE X'E7'.
       01 A-60 PIC X VALUE 'P'.
       01 G-60 PIC X.
       01 A-61 PIC X VALUE 'E'.
       01 G-61 PIC X.
       01 A-62 PIC X VALUE X'D4'.
       01 A-63 PIC X VALUE 'j'.
       01 G-63 PIC X.
       01 A-64 PIC X VALUE X'E4'.
       01 A-65 PIC X VALUE '3'.
       01 G-65 PIC X.
       01 A-66 PIC X VALUE X'F7'.
       01 A-67 PIC X VALUE X'C9'.
       01 A-68 PIC X VALUE X'A7'.
       01 A-69 PIC X VALUE X'F7'.
       01 A-70 PIC X VALUE 'u'.
       01 G-70 PIC X.
       01 A-71 PIC X VALUE X'83'.
       01 A-72 PIC X VALUE '('.
       01 G-72 PIC X.
       01 A-73 PIC X VALUE X'D1'.
       01 A-74 PIC X VALUE X'D3'.
       01 A-75 PIC X VALUE 'U'.
       01 G-75 PIC X.
       01 A-76 PIC X VALUE '*'.
       01 G-76 PIC X.
       01 A-77 PIC X VALUE X'C8'.
       01 A-78 PIC X VALUE 'r'.
       01 G-78 PIC X.
       01 A-79 PIC X VALUE X'F2'.
       01 A-80 PIC X VALUE X'85'.
       01 A-81 PIC X VALUE 'H'.
       01 G-81 PIC X.
       01 A-82 PIC X VALUE X'91'.
       01 A-83 PIC X VALUE 'm'.
       01 G-83 PIC X.
       01 A-84 PIC X VALUE 'F'.
       01 G-84 PIC X.
       01 A-85 PIC X VALUE '0'.
       01 G-85 PIC X.
       01 A-86 PIC X VALUE '='.
       01 G-86 PIC X.
       01 A-87 PIC X VALUE X'E4'.
       01 A-88 PIC X VALUE 'R'.
       01 G-88 PIC X.
       01 A-89 PIC X VALUE X'E8'.
       01 A-90 PIC X VALUE X'88'.
       01 A-91 PIC X VALUE X'E2'.
       01 A-92 PIC X VALUE X'F0'.
       01 A-93 PIC X VALUE 'w'.
       01 G-93 PIC X.
       01 A-94 PIC X VALUE X'95'.
       01 A-95 PIC X VALUE X'A4'.
       01 A-96 PIC X VALUE X'D8'.
       01 A-97 PIC X VALUE '2'.
       01 G-97 PIC X.
       01 A-98 PIC X VALUE X'D2'.
       01 A-99 PIC X VALUE X'93'.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KHEX01'.
      *TEST HEX0001
           MOVE A-0 TO G-0
           MOVE G-0 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0001' TO HXT
           PERFORM HEXA.
      *TEST HEX0002
           MOVE A-1 TO G-1
           MOVE G-1 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0002' TO HXT
           PERFORM HEXA.
      *TEST HEX0003
           IF A-2 = 'F'
           DISPLAY 'HEX0003 =' ELSE DISPLAY 'HEX0003 N' END-IF
           DISPLAY 'HEX0003 ' A-2.
      *TEST HEX0004
           IF A-3 = 'L'
           DISPLAY 'HEX0004 =' ELSE DISPLAY 'HEX0004 N' END-IF
           DISPLAY 'HEX0004 ' A-3.
      *TEST HEX0005
           MOVE A-4 TO G-4
           MOVE G-4 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0005' TO HXT
           PERFORM HEXA.
      *TEST HEX0006
           IF A-5 = 'g'
           DISPLAY 'HEX0006 =' ELSE DISPLAY 'HEX0006 N' END-IF
           DISPLAY 'HEX0006 ' A-5.
      *TEST HEX0007
           IF A-6 = 'i'
           DISPLAY 'HEX0007 =' ELSE DISPLAY 'HEX0007 N' END-IF
           DISPLAY 'HEX0007 ' A-6.
      *TEST HEX0008
           MOVE A-7 TO G-7
           MOVE G-7 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0008' TO HXT
           PERFORM HEXA.
      *TEST HEX0009
           MOVE A-8 TO G-8
           MOVE G-8 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0009' TO HXT
           PERFORM HEXA.
      *TEST HEX0010
           MOVE A-9 TO G-9
           MOVE G-9 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0010' TO HXT
           PERFORM HEXA.
      *TEST HEX0011
           IF A-10 = 'H'
           DISPLAY 'HEX0011 =' ELSE DISPLAY 'HEX0011 N' END-IF
           DISPLAY 'HEX0011 ' A-10.
      *TEST HEX0012
           IF A-11 = 'j'
           DISPLAY 'HEX0012 =' ELSE DISPLAY 'HEX0012 N' END-IF
           DISPLAY 'HEX0012 ' A-11.
      *TEST HEX0013
           MOVE A-12 TO G-12
           MOVE G-12 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0013' TO HXT
           PERFORM HEXA.
      *TEST HEX0014
           IF A-13 = 'v'
           DISPLAY 'HEX0014 =' ELSE DISPLAY 'HEX0014 N' END-IF
           DISPLAY 'HEX0014 ' A-13.
      *TEST HEX0015
           IF A-14 = 'n'
           DISPLAY 'HEX0015 =' ELSE DISPLAY 'HEX0015 N' END-IF
           DISPLAY 'HEX0015 ' A-14.
      *TEST HEX0016
           MOVE A-15 TO G-15
           MOVE G-15 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0016' TO HXT
           PERFORM HEXA.
      *TEST HEX0017
           MOVE A-16 TO G-16
           MOVE G-16 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0017' TO HXT
           PERFORM HEXA.
      *TEST HEX0018
           MOVE A-17 TO G-17
           MOVE G-17 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0018' TO HXT
           PERFORM HEXA.
      *TEST HEX0019
           IF A-18 = '2'
           DISPLAY 'HEX0019 =' ELSE DISPLAY 'HEX0019 N' END-IF
           DISPLAY 'HEX0019 ' A-18.
      *TEST HEX0020
           MOVE A-19 TO G-19
           MOVE G-19 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0020' TO HXT
           PERFORM HEXA.
      *TEST HEX0021
           MOVE A-20 TO G-20
           MOVE G-20 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0021' TO HXT
           PERFORM HEXA.
      *TEST HEX0022
           MOVE A-21 TO G-21
           MOVE G-21 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0022' TO HXT
           PERFORM HEXA.
      *TEST HEX0023
           MOVE A-22 TO G-22
           MOVE G-22 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0023' TO HXT
           PERFORM HEXA.
      *TEST HEX0024
           IF A-23 = '3'
           DISPLAY 'HEX0024 =' ELSE DISPLAY 'HEX0024 N' END-IF
           DISPLAY 'HEX0024 ' A-23.
      *TEST HEX0025
           MOVE A-24 TO G-24
           MOVE G-24 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0025' TO HXT
           PERFORM HEXA.
      *TEST HEX0026
           IF A-25 = 'g'
           DISPLAY 'HEX0026 =' ELSE DISPLAY 'HEX0026 N' END-IF
           DISPLAY 'HEX0026 ' A-25.
      *TEST HEX0027
           MOVE A-26 TO G-26
           MOVE G-26 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0027' TO HXT
           PERFORM HEXA.
      *TEST HEX0028
           IF A-27 = 'b'
           DISPLAY 'HEX0028 =' ELSE DISPLAY 'HEX0028 N' END-IF
           DISPLAY 'HEX0028 ' A-27.
      *TEST HEX0029
           MOVE A-28 TO G-28
           MOVE G-28 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0029' TO HXT
           PERFORM HEXA.
      *TEST HEX0030
           IF A-29 = 's'
           DISPLAY 'HEX0030 =' ELSE DISPLAY 'HEX0030 N' END-IF
           DISPLAY 'HEX0030 ' A-29.
      *TEST HEX0031
           IF A-30 = 'V'
           DISPLAY 'HEX0031 =' ELSE DISPLAY 'HEX0031 N' END-IF
           DISPLAY 'HEX0031 ' A-30.
      *TEST HEX0032
           MOVE A-31 TO G-31
           MOVE G-31 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0032' TO HXT
           PERFORM HEXA.
      *TEST HEX0033
           MOVE A-32 TO G-32
           MOVE G-32 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0033' TO HXT
           PERFORM HEXA.
      *TEST HEX0034
           IF A-33 = 'f'
           DISPLAY 'HEX0034 =' ELSE DISPLAY 'HEX0034 N' END-IF
           DISPLAY 'HEX0034 ' A-33.
      *TEST HEX0035
           IF A-34 = 'D'
           DISPLAY 'HEX0035 =' ELSE DISPLAY 'HEX0035 N' END-IF
           DISPLAY 'HEX0035 ' A-34.
      *TEST HEX0036
           MOVE A-35 TO G-35
           MOVE G-35 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0036' TO HXT
           PERFORM HEXA.
      *TEST HEX0037
           IF A-36 = 'z'
           DISPLAY 'HEX0037 =' ELSE DISPLAY 'HEX0037 N' END-IF
           DISPLAY 'HEX0037 ' A-36.
      *TEST HEX0038
           IF A-37 = 'M'
           DISPLAY 'HEX0038 =' ELSE DISPLAY 'HEX0038 N' END-IF
           DISPLAY 'HEX0038 ' A-37.
      *TEST HEX0039
           MOVE A-38 TO G-38
           MOVE G-38 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0039' TO HXT
           PERFORM HEXA.
      *TEST HEX0040
           IF A-39 = 'O'
           DISPLAY 'HEX0040 =' ELSE DISPLAY 'HEX0040 N' END-IF
           DISPLAY 'HEX0040 ' A-39.
      *TEST HEX0041
           MOVE A-40 TO G-40
           MOVE G-40 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0041' TO HXT
           PERFORM HEXA.
      *TEST HEX0042
           IF A-41 = 'B'
           DISPLAY 'HEX0042 =' ELSE DISPLAY 'HEX0042 N' END-IF
           DISPLAY 'HEX0042 ' A-41.
      *TEST HEX0043
           MOVE A-42 TO G-42
           MOVE G-42 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0043' TO HXT
           PERFORM HEXA.
      *TEST HEX0044
           MOVE A-43 TO G-43
           MOVE G-43 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0044' TO HXT
           PERFORM HEXA.
      *TEST HEX0045
           IF A-44 = 'y'
           DISPLAY 'HEX0045 =' ELSE DISPLAY 'HEX0045 N' END-IF
           DISPLAY 'HEX0045 ' A-44.
      *TEST HEX0046
           IF A-45 = 'C'
           DISPLAY 'HEX0046 =' ELSE DISPLAY 'HEX0046 N' END-IF
           DISPLAY 'HEX0046 ' A-45.
      *TEST HEX0047
           IF A-46 = 'W'
           DISPLAY 'HEX0047 =' ELSE DISPLAY 'HEX0047 N' END-IF
           DISPLAY 'HEX0047 ' A-46.
      *TEST HEX0048
           MOVE A-47 TO G-47
           MOVE G-47 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0048' TO HXT
           PERFORM HEXA.
      *TEST HEX0049
           MOVE A-48 TO G-48
           MOVE G-48 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0049' TO HXT
           PERFORM HEXA.
      *TEST HEX0050
           IF A-49 = 'm'
           DISPLAY 'HEX0050 =' ELSE DISPLAY 'HEX0050 N' END-IF
           DISPLAY 'HEX0050 ' A-49.
      *TEST HEX0051
           IF A-50 = 'Z'
           DISPLAY 'HEX0051 =' ELSE DISPLAY 'HEX0051 N' END-IF
           DISPLAY 'HEX0051 ' A-50.
      *TEST HEX0052
           IF A-51 = 'P'
           DISPLAY 'HEX0052 =' ELSE DISPLAY 'HEX0052 N' END-IF
           DISPLAY 'HEX0052 ' A-51.
      *TEST HEX0053
           IF A-52 = 'R'
           DISPLAY 'HEX0053 =' ELSE DISPLAY 'HEX0053 N' END-IF
           DISPLAY 'HEX0053 ' A-52.
      *TEST HEX0054
           IF A-53 = 'x'
           DISPLAY 'HEX0054 =' ELSE DISPLAY 'HEX0054 N' END-IF
           DISPLAY 'HEX0054 ' A-53.
      *TEST HEX0055
           IF A-54 = 'y'
           DISPLAY 'HEX0055 =' ELSE DISPLAY 'HEX0055 N' END-IF
           DISPLAY 'HEX0055 ' A-54.
      *TEST HEX0056
           MOVE A-55 TO G-55
           MOVE G-55 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0056' TO HXT
           PERFORM HEXA.
      *TEST HEX0057
           IF A-56 = 'J'
           DISPLAY 'HEX0057 =' ELSE DISPLAY 'HEX0057 N' END-IF
           DISPLAY 'HEX0057 ' A-56.
      *TEST HEX0058
           IF A-57 = 'g'
           DISPLAY 'HEX0058 =' ELSE DISPLAY 'HEX0058 N' END-IF
           DISPLAY 'HEX0058 ' A-57.
      *TEST HEX0059
           IF A-58 = 'a'
           DISPLAY 'HEX0059 =' ELSE DISPLAY 'HEX0059 N' END-IF
           DISPLAY 'HEX0059 ' A-58.
      *TEST HEX0060
           IF A-59 = 'X'
           DISPLAY 'HEX0060 =' ELSE DISPLAY 'HEX0060 N' END-IF
           DISPLAY 'HEX0060 ' A-59.
      *TEST HEX0061
           MOVE A-60 TO G-60
           MOVE G-60 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0061' TO HXT
           PERFORM HEXA.
      *TEST HEX0062
           MOVE A-61 TO G-61
           MOVE G-61 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0062' TO HXT
           PERFORM HEXA.
      *TEST HEX0063
           IF A-62 = 'f'
           DISPLAY 'HEX0063 =' ELSE DISPLAY 'HEX0063 N' END-IF
           DISPLAY 'HEX0063 ' A-62.
      *TEST HEX0064
           MOVE A-63 TO G-63
           MOVE G-63 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0064' TO HXT
           PERFORM HEXA.
      *TEST HEX0065
           IF A-64 = 'x'
           DISPLAY 'HEX0065 =' ELSE DISPLAY 'HEX0065 N' END-IF
           DISPLAY 'HEX0065 ' A-64.
      *TEST HEX0066
           MOVE A-65 TO G-65
           MOVE G-65 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0066' TO HXT
           PERFORM HEXA.
      *TEST HEX0067
           IF A-66 = '7'
           DISPLAY 'HEX0067 =' ELSE DISPLAY 'HEX0067 N' END-IF
           DISPLAY 'HEX0067 ' A-66.
      *TEST HEX0068
           IF A-67 = 'I'
           DISPLAY 'HEX0068 =' ELSE DISPLAY 'HEX0068 N' END-IF
           DISPLAY 'HEX0068 ' A-67.
      *TEST HEX0069
           IF A-68 = 'x'
           DISPLAY 'HEX0069 =' ELSE DISPLAY 'HEX0069 N' END-IF
           DISPLAY 'HEX0069 ' A-68.
      *TEST HEX0070
           IF A-69 = 'i'
           DISPLAY 'HEX0070 =' ELSE DISPLAY 'HEX0070 N' END-IF
           DISPLAY 'HEX0070 ' A-69.
      *TEST HEX0071
           MOVE A-70 TO G-70
           MOVE G-70 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0071' TO HXT
           PERFORM HEXA.
      *TEST HEX0072
           IF A-71 = 'c'
           DISPLAY 'HEX0072 =' ELSE DISPLAY 'HEX0072 N' END-IF
           DISPLAY 'HEX0072 ' A-71.
      *TEST HEX0073
           MOVE A-72 TO G-72
           MOVE G-72 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0073' TO HXT
           PERFORM HEXA.
      *TEST HEX0074
           IF A-73 = 'J'
           DISPLAY 'HEX0074 =' ELSE DISPLAY 'HEX0074 N' END-IF
           DISPLAY 'HEX0074 ' A-73.
      *TEST HEX0075
           IF A-74 = 'L'
           DISPLAY 'HEX0075 =' ELSE DISPLAY 'HEX0075 N' END-IF
           DISPLAY 'HEX0075 ' A-74.
      *TEST HEX0076
           MOVE A-75 TO G-75
           MOVE G-75 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0076' TO HXT
           PERFORM HEXA.
      *TEST HEX0077
           MOVE A-76 TO G-76
           MOVE G-76 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0077' TO HXT
           PERFORM HEXA.
      *TEST HEX0078
           IF A-77 = 'C'
           DISPLAY 'HEX0078 =' ELSE DISPLAY 'HEX0078 N' END-IF
           DISPLAY 'HEX0078 ' A-77.
      *TEST HEX0079
           MOVE A-78 TO G-78
           MOVE G-78 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0079' TO HXT
           PERFORM HEXA.
      *TEST HEX0080
           IF A-79 = '1'
           DISPLAY 'HEX0080 =' ELSE DISPLAY 'HEX0080 N' END-IF
           DISPLAY 'HEX0080 ' A-79.
      *TEST HEX0081
           IF A-80 = 'm'
           DISPLAY 'HEX0081 =' ELSE DISPLAY 'HEX0081 N' END-IF
           DISPLAY 'HEX0081 ' A-80.
      *TEST HEX0082
           MOVE A-81 TO G-81
           MOVE G-81 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0082' TO HXT
           PERFORM HEXA.
      *TEST HEX0083
           IF A-82 = 'j'
           DISPLAY 'HEX0083 =' ELSE DISPLAY 'HEX0083 N' END-IF
           DISPLAY 'HEX0083 ' A-82.
      *TEST HEX0084
           MOVE A-83 TO G-83
           MOVE G-83 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0084' TO HXT
           PERFORM HEXA.
      *TEST HEX0085
           MOVE A-84 TO G-84
           MOVE G-84 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0085' TO HXT
           PERFORM HEXA.
      *TEST HEX0086
           MOVE A-85 TO G-85
           MOVE G-85 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0086' TO HXT
           PERFORM HEXA.
      *TEST HEX0087
           MOVE A-86 TO G-86
           MOVE G-86 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0087' TO HXT
           PERFORM HEXA.
      *TEST HEX0088
           IF A-87 = '3'
           DISPLAY 'HEX0088 =' ELSE DISPLAY 'HEX0088 N' END-IF
           DISPLAY 'HEX0088 ' A-87.
      *TEST HEX0089
           MOVE A-88 TO G-88
           MOVE G-88 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0089' TO HXT
           PERFORM HEXA.
      *TEST HEX0090
           IF A-89 = 'Y'
           DISPLAY 'HEX0090 =' ELSE DISPLAY 'HEX0090 N' END-IF
           DISPLAY 'HEX0090 ' A-89.
      *TEST HEX0091
           IF A-90 = 'h'
           DISPLAY 'HEX0091 =' ELSE DISPLAY 'HEX0091 N' END-IF
           DISPLAY 'HEX0091 ' A-90.
      *TEST HEX0092
           IF A-91 = 'C'
           DISPLAY 'HEX0092 =' ELSE DISPLAY 'HEX0092 N' END-IF
           DISPLAY 'HEX0092 ' A-91.
      *TEST HEX0093
           IF A-92 = '0'
           DISPLAY 'HEX0093 =' ELSE DISPLAY 'HEX0093 N' END-IF
           DISPLAY 'HEX0093 ' A-92.
      *TEST HEX0094
           MOVE A-93 TO G-93
           MOVE G-93 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0094' TO HXT
           PERFORM HEXA.
      *TEST HEX0095
           IF A-94 = 'l'
           DISPLAY 'HEX0095 =' ELSE DISPLAY 'HEX0095 N' END-IF
           DISPLAY 'HEX0095 ' A-94.
      *TEST HEX0096
           IF A-95 = 'u'
           DISPLAY 'HEX0096 =' ELSE DISPLAY 'HEX0096 N' END-IF
           DISPLAY 'HEX0096 ' A-95.
      *TEST HEX0097
           IF A-96 = 'Q'
           DISPLAY 'HEX0097 =' ELSE DISPLAY 'HEX0097 N' END-IF
           DISPLAY 'HEX0097 ' A-96.
      *TEST HEX0098
           MOVE A-97 TO G-97
           MOVE G-97 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0098' TO HXT
           PERFORM HEXA.
      *TEST HEX0099
           IF A-98 = 'K'
           DISPLAY 'HEX0099 =' ELSE DISPLAY 'HEX0099 N' END-IF
           DISPLAY 'HEX0099 ' A-98.
      *TEST HEX0100
           IF A-99 = 'l'
           DISPLAY 'HEX0100 =' ELSE DISPLAY 'HEX0100 N' END-IF
           DISPLAY 'HEX0100 ' A-99.
      *ENDTESTS
           DISPLAY '*END KHEX01'
           STOP RUN.
       HEXA.
           MOVE SPACES TO HXS
           PERFORM VARYING HXK FROM 1 BY 1 UNTIL HXK > HXN
           MOVE FUNCTION ORD(HXI(HXK:1)) TO HXO
           SUBTRACT 1 FROM HXO
           DIVIDE HXO BY 16 GIVING HXQ REMAINDER HXR
           ADD 1 TO HXQ
           ADD 1 TO HXR
           COMPUTE HXO = HXK * 2
           MOVE HXD(HXR:1) TO HXS(HXO:1)
           SUBTRACT 1 FROM HXO
           MOVE HXD(HXQ:1) TO HXS(HXO:1)
           END-PERFORM
           DISPLAY HXT ' ' HXS.
