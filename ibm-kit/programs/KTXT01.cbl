       IDENTIFICATION DIVISION.
       PROGRAM-ID. KTXT01.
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
       01 A-0 PIC X(5) VALUE '=);jc'.
       01 B-0 PIC X(2).
       01 A-1 PIC X(8) VALUE 'N3;NP?E>'.
       01 B-1 PIC X(4) JUSTIFIED RIGHT.
       01 A-2 PIC X(1) VALUE 'x'.
       01 B-2 PIC X(4).
       01 A-3 PIC X(2) VALUE 'IE'.
       01 B-3 PIC X(3).
       01 A-4 PIC X(6) VALUE ';B>OK2'.
       01 B-4 PIC X(10) JUSTIFIED RIGHT.
       01 A-5 PIC X(6) VALUE 'B(NKz,'.
       01 B-5 PIC X(10) JUSTIFIED RIGHT.
       01 A-6 PIC X(8) VALUE 'CRI/dhym'.
       01 B-6 PIC X(1) JUSTIFIED RIGHT.
       01 A-7 PIC X(2) VALUE 'V;'.
       01 B-7 PIC X(10).
       01 A-8 PIC X(6) VALUE 'g&IT8L'.
       01 B-8 PIC X(3).
       01 A-9 PIC X(1) VALUE 'q'.
       01 B-9 PIC X(4).
       01 A-10 PIC X(3) VALUE 'WHe'.
       01 B-10 PIC X(3).
       01 A-11 PIC X(4) VALUE '>kq-'.
       01 B-11 PIC X(3).
       01 A-12 PIC X(7) VALUE 'IaI:y;R'.
       01 B-12 PIC X(7) JUSTIFIED RIGHT.
       01 A-13 PIC X(6) VALUE '_qb-0T'.
       01 B-13 PIC X(4) JUSTIFIED RIGHT.
       01 A-14 PIC X(1) VALUE '&'.
       01 B-14 PIC X(4) JUSTIFIED RIGHT.
       01 A-15 PIC X(4) VALUE '/&JA'.
       01 B-15 PIC X(5) JUSTIFIED RIGHT.
       01 A-16 PIC X(8) VALUE 'ih:=UJvd'.
       01 B-16 PIC X(8).
       01 A-17 PIC X(4) VALUE '7D&*'.
       01 B-17 PIC X(6) JUSTIFIED RIGHT.
       01 A-18 PIC X(4) VALUE 'Pq+:'.
       01 B-18 PIC X(8).
       01 A-19 PIC X(7) VALUE '_A*Z.7T'.
       01 B-19 PIC X(9).
       01 A-20 PIC X(7) VALUE 'Bsl>S?e'.
       01 B-20 PIC X(10).
       01 A-21 PIC X(2) VALUE 'd5'.
       01 B-21 PIC X(3) JUSTIFIED RIGHT.
       01 A-22 PIC X(4) VALUE 'b/bj'.
       01 B-22 PIC X(1).
       01 A-23 PIC X(6) VALUE '9un>:;'.
       01 B-23 PIC X(3).
       01 A-24 PIC X(8) VALUE 'A%KUoeZB'.
       01 B-24 PIC X(4).
       01 A-25 PIC X(3) VALUE 'dP8'.
       01 B-25 PIC X(4).
       01 A-26 PIC X(1) VALUE 'V'.
       01 B-26 PIC X(1) JUSTIFIED RIGHT.
       01 A-27 PIC X(5) VALUE '>.svh'.
       01 B-27 PIC X(8) JUSTIFIED RIGHT.
       01 A-28 PIC X(6) VALUE 'AWY1uX'.
       01 B-28 PIC X(10) JUSTIFIED RIGHT.
       01 A-29 PIC X(7) VALUE 'NE4Gtke'.
       01 B-29 PIC X(9).
       01 A-30 PIC X(3) VALUE 'JzM'.
       01 B-30 PIC X(4).
       01 A-31 PIC X(1) VALUE '('.
       01 B-31 PIC X(8).
       01 A-32 PIC X(6) VALUE 'mR1%uL'.
       01 B-32 PIC X(8) JUSTIFIED RIGHT.
       01 A-33 PIC X(4) VALUE 'JwH*'.
       01 B-33 PIC X(8).
       01 A-34 PIC X(6) VALUE 'Gxnioe'.
       01 B-34 PIC X(1).
       01 A-35 PIC X(2) VALUE ')T'.
       01 B-35 PIC X(2).
       01 A-36 PIC X(2) VALUE 'H?'.
       01 B-36 PIC X(1).
       01 A-37 PIC X(8) VALUE ',Al)(?v '.
       01 B-37 PIC X(4).
       01 A-38 PIC X(3) VALUE 's )'.
       01 B-38 PIC X(6).
       01 A-39 PIC X(8) VALUE 'ObGOw1RE'.
       01 B-39 PIC X(4) JUSTIFIED RIGHT.
       01 A-40 PIC X(6) VALUE '*q%oYo'.
       01 B-40 PIC X(8).
       01 A-41 PIC X(1) VALUE 'H'.
       01 B-41 PIC X(4).
       01 A-42 PIC X(8) VALUE 'ZTTRDIdo'.
       01 B-42 PIC X(5).
       01 A-43 PIC X(2) VALUE 'qJ'.
       01 B-43 PIC X(5) JUSTIFIED RIGHT.
       01 A-44 PIC X(6) VALUE '(9Fw5F'.
       01 B-44 PIC X(10) JUSTIFIED RIGHT.
       01 A-45 PIC X(3) VALUE 'fGM'.
       01 B-45 PIC X(8) JUSTIFIED RIGHT.
       01 A-46 PIC X(6) VALUE 'e-(Y(A'.
       01 B-46 PIC X(10) JUSTIFIED RIGHT.
       01 A-47 PIC X(1) VALUE 'Z'.
       01 B-47 PIC X(1) JUSTIFIED RIGHT.
       01 A-48 PIC X(6) VALUE 'fM2*oO'.
       01 B-48 PIC X(4) JUSTIFIED RIGHT.
       01 A-49 PIC X(2) VALUE '3k'.
       01 B-49 PIC X(7).
       01 A-50 PIC X(3) VALUE 'EUe'.
       01 B-50 PIC X(9).
       01 A-51 PIC X(7) VALUE 'z, E&,z'.
       01 B-51 PIC X(8).
       01 A-52 PIC X(7) VALUE 'ltxGLhY'.
       01 B-52 PIC X(4) JUSTIFIED RIGHT.
       01 A-53 PIC X(6) VALUE '94dI>%'.
       01 B-53 PIC X(5).
       01 A-54 PIC X(4) VALUE 'SJ5z'.
       01 B-54 PIC X(8).
       01 A-55 PIC X(6) VALUE 'hF>xCr'.
       01 B-55 PIC X(5).
       01 A-56 PIC X(5) VALUE 'Fw(W0'.
       01 B-56 PIC X(10).
       01 A-57 PIC X(7) VALUE 'gp2T7<x'.
       01 B-57 PIC X(4).
       01 A-58 PIC X(4) VALUE '9 6L'.
       01 B-58 PIC X(10).
       01 A-59 PIC X(2) VALUE 'FZ'.
       01 B-59 PIC X(7) JUSTIFIED RIGHT.
       01 A-60 PIC X(8) VALUE '?__mTy*8'.
       01 B-60 PIC X(7).
       01 A-61 PIC X(1) VALUE '/'.
       01 B-61 PIC X(5).
       01 A-62 PIC X(3) VALUE ';3s'.
       01 B-62 PIC X(6) JUSTIFIED RIGHT.
       01 A-63 PIC X(2) VALUE 'lx'.
       01 B-63 PIC X(8).
       01 A-64 PIC X(5) VALUE 's/MCG'.
       01 B-64 PIC X(1).
       01 A-65 PIC X(1) VALUE '7'.
       01 B-65 PIC X(3) JUSTIFIED RIGHT.
       01 A-66 PIC X(1) VALUE 'i'.
       01 B-66 PIC X(7).
       01 A-67 PIC X(4) VALUE '0NOy'.
       01 B-67 PIC X(5) JUSTIFIED RIGHT.
       01 A-68 PIC X(4) VALUE 'D(OZ'.
       01 B-68 PIC X(3).
       01 A-69 PIC X(4) VALUE ';YSg'.
       01 B-69 PIC X(4).
       01 A-70 PIC X(1) VALUE '5'.
       01 B-70 PIC X(10) JUSTIFIED RIGHT.
       01 A-71 PIC X(1) VALUE '?'.
       01 B-71 PIC X(3).
       01 A-72 PIC X(4) VALUE '1s_L'.
       01 B-72 PIC X(3).
       01 A-73 PIC X(1) VALUE '3'.
       01 B-73 PIC X(6).
       01 A-74 PIC X(7) VALUE '/gw(uLZ'.
       01 B-74 PIC X(10) JUSTIFIED RIGHT.
       01 A-75 PIC X(7) VALUE 'X?8wTkq'.
       01 B-75 PIC X(10).
       01 A-76 PIC X(1) VALUE 'R'.
       01 B-76 PIC X(7) JUSTIFIED RIGHT.
       01 A-77 PIC X(1) VALUE 'b'.
       01 B-77 PIC X(2) JUSTIFIED RIGHT.
       01 A-78 PIC X(3) VALUE '3DX'.
       01 B-78 PIC X(7).
       01 A-79 PIC X(5) VALUE 'Bh%LI'.
       01 B-79 PIC X(3).
       01 A-80 PIC X(8) VALUE 'hTdjjGM.'.
       01 B-80 PIC X(7) JUSTIFIED RIGHT.
       01 A-81 PIC X(7) VALUE '7t.mwvi'.
       01 B-81 PIC X(6).
       01 A-82 PIC X(3) VALUE '5>Q'.
       01 B-82 PIC X(5).
       01 A-83 PIC X(8) VALUE 'PZWxcglA'.
       01 B-83 PIC X(1).
       01 A-84 PIC X(4) VALUE '.kaS'.
       01 B-84 PIC X(2).
       01 A-85 PIC X(7) VALUE '-ovtLnV'.
       01 B-85 PIC X(10).
       01 A-86 PIC X(1) VALUE 'b'.
       01 B-86 PIC X(9).
       01 A-87 PIC X(2) VALUE 'Yt'.
       01 B-87 PIC X(2).
       01 A-88 PIC X(2) VALUE ':x'.
       01 B-88 PIC X(7) JUSTIFIED RIGHT.
       01 A-89 PIC X(1) VALUE 'q'.
       01 B-89 PIC X(2).
       01 A-90 PIC X(8) VALUE '*+zh:6(d'.
       01 B-90 PIC X(4).
       01 A-91 PIC X(5) VALUE 'TErGp'.
       01 B-91 PIC X(6).
       01 A-92 PIC X(7) VALUE '>OcScn2'.
       01 B-92 PIC X(2).
       01 A-93 PIC X(6) VALUE 'BKW3KG'.
       01 B-93 PIC X(9).
       01 A-94 PIC X(4) VALUE 'sO?S'.
       01 B-94 PIC X(9).
       01 A-95 PIC X(4) VALUE 'VowR'.
       01 B-95 PIC X(3).
       01 A-96 PIC X(1) VALUE '>'.
       01 B-96 PIC X(3).
       01 A-97 PIC X(1) VALUE 'C'.
       01 B-97 PIC X(9).
       01 A-98 PIC X(6) VALUE '4*qGw,'.
       01 B-98 PIC X(7).
       01 A-99 PIC X(6) VALUE '0&SO-b'.
       01 B-99 PIC X(1).
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KTXT01'.
      *TEST TXT0001
           MOVE A-0 TO B-0
           DISPLAY 'TXT0001 <' B-0 '>'.
      *TEST TXT0002
           MOVE A-1 TO B-1
           DISPLAY 'TXT0002 <' B-1 '>'.
      *TEST TXT0003
           MOVE A-2 TO B-2
           DISPLAY 'TXT0003 <' B-2 '>'.
      *TEST TXT0004
           MOVE A-3 TO B-3
           DISPLAY 'TXT0004 <' B-3 '>'.
      *TEST TXT0005
           MOVE A-4 TO B-4
           DISPLAY 'TXT0005 <' B-4 '>'.
      *TEST TXT0006
           MOVE SPACES TO B-5
           DISPLAY 'TXT0006 <' B-5 '>'.
      *TEST TXT0007
           MOVE A-6 TO B-6
           DISPLAY 'TXT0007 <' B-6 '>'.
      *TEST TXT0008
           MOVE ZEROS TO B-7
           DISPLAY 'TXT0008 <' B-7 '>'.
      *TEST TXT0009
           MOVE 'XYZ' TO B-8
           DISPLAY 'TXT0009 <' B-8 '>'.
      *TEST TXT0010
           MOVE ZEROS TO B-9
           DISPLAY 'TXT0010 <' B-9 '>'.
      *TEST TXT0011
           MOVE A-10 TO B-10
           DISPLAY 'TXT0011 <' B-10 '>'.
      *TEST TXT0012
           MOVE A-11 TO B-11
           DISPLAY 'TXT0012 <' B-11 '>'.
      *TEST TXT0013
           MOVE ALL 'AB' TO B-12
           DISPLAY 'TXT0013 <' B-12 '>'.
      *TEST TXT0014
           MOVE A-13 TO B-13
           DISPLAY 'TXT0014 <' B-13 '>'.
      *TEST TXT0015
           MOVE 'XYZ' TO B-14
           DISPLAY 'TXT0015 <' B-14 '>'.
      *TEST TXT0016
           MOVE 'XYZ' TO B-15
           DISPLAY 'TXT0016 <' B-15 '>'.
      *TEST TXT0017
           MOVE 'XYZ' TO B-16
           DISPLAY 'TXT0017 <' B-16 '>'.
      *TEST TXT0018
           MOVE 'XYZ' TO B-17
           DISPLAY 'TXT0018 <' B-17 '>'.
      *TEST TXT0019
           MOVE A-18 TO B-18
           DISPLAY 'TXT0019 <' B-18 '>'.
      *TEST TXT0020
           MOVE A-19 TO B-19
           DISPLAY 'TXT0020 <' B-19 '>'.
      *TEST TXT0021
           MOVE A-20 TO B-20
           DISPLAY 'TXT0021 <' B-20 '>'.
      *TEST TXT0022
           MOVE A-21 TO B-21
           DISPLAY 'TXT0022 <' B-21 '>'.
      *TEST TXT0023
           MOVE A-22 TO B-22
           DISPLAY 'TXT0023 <' B-22 '>'.
      *TEST TXT0024
           MOVE A-23 TO B-23
           DISPLAY 'TXT0024 <' B-23 '>'.
      *TEST TXT0025
           MOVE A-24 TO B-24
           DISPLAY 'TXT0025 <' B-24 '>'.
      *TEST TXT0026
           MOVE A-25 TO B-25
           DISPLAY 'TXT0026 <' B-25 '>'.
      *TEST TXT0027
           MOVE A-26 TO B-26
           DISPLAY 'TXT0027 <' B-26 '>'.
      *TEST TXT0028
           MOVE A-27 TO B-27
           DISPLAY 'TXT0028 <' B-27 '>'.
      *TEST TXT0029
           MOVE ZEROS TO B-28
           DISPLAY 'TXT0029 <' B-28 '>'.
      *TEST TXT0030
           MOVE A-29 TO B-29
           DISPLAY 'TXT0030 <' B-29 '>'.
      *TEST TXT0031
           MOVE A-30 TO B-30
           DISPLAY 'TXT0031 <' B-30 '>'.
      *TEST TXT0032
           MOVE A-31 TO B-31
           DISPLAY 'TXT0032 <' B-31 '>'.
      *TEST TXT0033
           MOVE A-32 TO B-32
           DISPLAY 'TXT0033 <' B-32 '>'.
      *TEST TXT0034
           MOVE A-33 TO B-33
           DISPLAY 'TXT0034 <' B-33 '>'.
      *TEST TXT0035
           MOVE 'XYZ' TO B-34
           DISPLAY 'TXT0035 <' B-34 '>'.
      *TEST TXT0036
           MOVE ALL 'AB' TO B-35
           DISPLAY 'TXT0036 <' B-35 '>'.
      *TEST TXT0037
           MOVE A-36 TO B-36
           DISPLAY 'TXT0037 <' B-36 '>'.
      *TEST TXT0038
           MOVE A-37 TO B-37
           DISPLAY 'TXT0038 <' B-37 '>'.
      *TEST TXT0039
           MOVE SPACES TO B-38
           DISPLAY 'TXT0039 <' B-38 '>'.
      *TEST TXT0040
           MOVE A-39 TO B-39
           DISPLAY 'TXT0040 <' B-39 '>'.
      *TEST TXT0041
           MOVE 'XYZ' TO B-40
           DISPLAY 'TXT0041 <' B-40 '>'.
      *TEST TXT0042
           MOVE A-41 TO B-41
           DISPLAY 'TXT0042 <' B-41 '>'.
      *TEST TXT0043
           MOVE 'XYZ' TO B-42
           DISPLAY 'TXT0043 <' B-42 '>'.
      *TEST TXT0044
           MOVE A-43 TO B-43
           DISPLAY 'TXT0044 <' B-43 '>'.
      *TEST TXT0045
           MOVE A-44 TO B-44
           DISPLAY 'TXT0045 <' B-44 '>'.
      *TEST TXT0046
           MOVE A-45 TO B-45
           DISPLAY 'TXT0046 <' B-45 '>'.
      *TEST TXT0047
           MOVE A-46 TO B-46
           DISPLAY 'TXT0047 <' B-46 '>'.
      *TEST TXT0048
           MOVE A-47 TO B-47
           DISPLAY 'TXT0048 <' B-47 '>'.
      *TEST TXT0049
           MOVE ALL 'AB' TO B-48
           DISPLAY 'TXT0049 <' B-48 '>'.
      *TEST TXT0050
           MOVE 'XYZ' TO B-49
           DISPLAY 'TXT0050 <' B-49 '>'.
      *TEST TXT0051
           MOVE 'XYZ' TO B-50
           DISPLAY 'TXT0051 <' B-50 '>'.
      *TEST TXT0052
           MOVE A-51 TO B-51
           DISPLAY 'TXT0052 <' B-51 '>'.
      *TEST TXT0053
           MOVE A-52 TO B-52
           DISPLAY 'TXT0053 <' B-52 '>'.
      *TEST TXT0054
           MOVE 'XYZ' TO B-53
           DISPLAY 'TXT0054 <' B-53 '>'.
      *TEST TXT0055
           MOVE A-54 TO B-54
           DISPLAY 'TXT0055 <' B-54 '>'.
      *TEST TXT0056
           MOVE ALL 'AB' TO B-55
           DISPLAY 'TXT0056 <' B-55 '>'.
      *TEST TXT0057
           MOVE A-56 TO B-56
           DISPLAY 'TXT0057 <' B-56 '>'.
      *TEST TXT0058
           MOVE SPACES TO B-57
           DISPLAY 'TXT0058 <' B-57 '>'.
      *TEST TXT0059
           MOVE A-58 TO B-58
           DISPLAY 'TXT0059 <' B-58 '>'.
      *TEST TXT0060
           MOVE A-59 TO B-59
           DISPLAY 'TXT0060 <' B-59 '>'.
      *TEST TXT0061
           MOVE A-60 TO B-60
           DISPLAY 'TXT0061 <' B-60 '>'.
      *TEST TXT0062
           MOVE A-61 TO B-61
           DISPLAY 'TXT0062 <' B-61 '>'.
      *TEST TXT0063
           MOVE A-62 TO B-62
           DISPLAY 'TXT0063 <' B-62 '>'.
      *TEST TXT0064
           MOVE A-63 TO B-63
           DISPLAY 'TXT0064 <' B-63 '>'.
      *TEST TXT0065
           MOVE A-64 TO B-64
           DISPLAY 'TXT0065 <' B-64 '>'.
      *TEST TXT0066
           MOVE ALL 'AB' TO B-65
           DISPLAY 'TXT0066 <' B-65 '>'.
      *TEST TXT0067
           MOVE A-66 TO B-66
           DISPLAY 'TXT0067 <' B-66 '>'.
      *TEST TXT0068
           MOVE A-67 TO B-67
           DISPLAY 'TXT0068 <' B-67 '>'.
      *TEST TXT0069
           MOVE ZEROS TO B-68
           DISPLAY 'TXT0069 <' B-68 '>'.
      *TEST TXT0070
           MOVE A-69 TO B-69
           DISPLAY 'TXT0070 <' B-69 '>'.
      *TEST TXT0071
           MOVE A-70 TO B-70
           DISPLAY 'TXT0071 <' B-70 '>'.
      *TEST TXT0072
           MOVE ZEROS TO B-71
           DISPLAY 'TXT0072 <' B-71 '>'.
      *TEST TXT0073
           MOVE ALL 'AB' TO B-72
           DISPLAY 'TXT0073 <' B-72 '>'.
      *TEST TXT0074
           MOVE A-73 TO B-73
           DISPLAY 'TXT0074 <' B-73 '>'.
      *TEST TXT0075
           MOVE 'XYZ' TO B-74
           DISPLAY 'TXT0075 <' B-74 '>'.
      *TEST TXT0076
           MOVE A-75 TO B-75
           DISPLAY 'TXT0076 <' B-75 '>'.
      *TEST TXT0077
           MOVE SPACES TO B-76
           DISPLAY 'TXT0077 <' B-76 '>'.
      *TEST TXT0078
           MOVE ZEROS TO B-77
           DISPLAY 'TXT0078 <' B-77 '>'.
      *TEST TXT0079
           MOVE A-78 TO B-78
           DISPLAY 'TXT0079 <' B-78 '>'.
      *TEST TXT0080
           MOVE SPACES TO B-79
           DISPLAY 'TXT0080 <' B-79 '>'.
      *TEST TXT0081
           MOVE ZEROS TO B-80
           DISPLAY 'TXT0081 <' B-80 '>'.
      *TEST TXT0082
           MOVE A-81 TO B-81
           DISPLAY 'TXT0082 <' B-81 '>'.
      *TEST TXT0083
           MOVE A-82 TO B-82
           DISPLAY 'TXT0083 <' B-82 '>'.
      *TEST TXT0084
           MOVE A-83 TO B-83
           DISPLAY 'TXT0084 <' B-83 '>'.
      *TEST TXT0085
           MOVE A-84 TO B-84
           DISPLAY 'TXT0085 <' B-84 '>'.
      *TEST TXT0086
           MOVE A-85 TO B-85
           DISPLAY 'TXT0086 <' B-85 '>'.
      *TEST TXT0087
           MOVE 'XYZ' TO B-86
           DISPLAY 'TXT0087 <' B-86 '>'.
      *TEST TXT0088
           MOVE A-87 TO B-87
           DISPLAY 'TXT0088 <' B-87 '>'.
      *TEST TXT0089
           MOVE SPACES TO B-88
           DISPLAY 'TXT0089 <' B-88 '>'.
      *TEST TXT0090
           MOVE ZEROS TO B-89
           DISPLAY 'TXT0090 <' B-89 '>'.
      *TEST TXT0091
           MOVE A-90 TO B-90
           DISPLAY 'TXT0091 <' B-90 '>'.
      *TEST TXT0092
           MOVE A-91 TO B-91
           DISPLAY 'TXT0092 <' B-91 '>'.
      *TEST TXT0093
           MOVE A-92 TO B-92
           DISPLAY 'TXT0093 <' B-92 '>'.
      *TEST TXT0094
           MOVE A-93 TO B-93
           DISPLAY 'TXT0094 <' B-93 '>'.
      *TEST TXT0095
           MOVE A-94 TO B-94
           DISPLAY 'TXT0095 <' B-94 '>'.
      *TEST TXT0096
           MOVE A-95 TO B-95
           DISPLAY 'TXT0096 <' B-95 '>'.
      *TEST TXT0097
           MOVE A-96 TO B-96
           DISPLAY 'TXT0097 <' B-96 '>'.
      *TEST TXT0098
           MOVE A-97 TO B-97
           DISPLAY 'TXT0098 <' B-97 '>'.
      *TEST TXT0099
           MOVE SPACES TO B-98
           DISPLAY 'TXT0099 <' B-98 '>'.
      *TEST TXT0100
           MOVE 'XYZ' TO B-99
           DISPLAY 'TXT0100 <' B-99 '>'.
      *ENDTESTS
           DISPLAY '*END KTXT01'
           STOP RUN.
