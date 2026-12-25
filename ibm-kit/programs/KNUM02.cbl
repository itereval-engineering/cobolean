       IDENTIFICATION DIVISION.
       PROGRAM-ID. KNUM02.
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
       01 A-0 PIC X(2) VALUE '28'.
       01 B-0 PIC S9(5) SIGN LEADING SEPARATE.
       01 A-1 PIC 9(1) VALUE 4.
       01 B-1 PIC X(5).
       01 A-2 PIC X(3) VALUE '450'.
       01 B-2 PIC S9(3) SIGN LEADING SEPARATE.
       01 A-3 PIC 9(2) VALUE 92.
       01 B-3 PIC X(7).
       01 A-4 PIC X(1) VALUE '2'.
       01 B-4 PIC S9(8)V9(2) SIGN LEADING SEPARATE.
       01 A-5 PIC X(7) VALUE '7099631'.
       01 B-5 PIC S9(6) SIGN LEADING SEPARATE.
       01 A-6 PIC X(1) VALUE '6'.
       01 B-6 PIC S9(3) SIGN LEADING SEPARATE.
       01 A-7 PIC X(4) VALUE '9292'.
       01 B-7 PIC S9(2)V9(2) SIGN LEADING SEPARATE.
       01 A-8 PIC X(5) VALUE '76874'.
       01 B-8 PIC S9(5) SIGN LEADING SEPARATE.
       01 A-9 PIC X(2) VALUE '55'.
       01 B-9 PIC S9(8) SIGN LEADING SEPARATE.
       01 A-10 PIC 9(5) VALUE 83366.
       01 B-10 PIC X(4).
       01 A-11 PIC 9(4) VALUE 6292.
       01 B-11 PIC X(4).
       01 A-12 PIC 9(6) VALUE 791276.
       01 B-12 PIC X(5).
       01 A-13 PIC 9(6) VALUE 839153.
       01 B-13 PIC X(5).
       01 A-14 PIC 9(3) VALUE 195.
       01 B-14 PIC X(4).
       01 A-15 PIC X(6) VALUE '137016'.
       01 B-15 PIC S9(6)V9(2) SIGN LEADING SEPARATE.
       01 A-16 PIC X(2) VALUE '90'.
       01 B-16 PIC S9(3) SIGN LEADING SEPARATE.
       01 A-17 PIC X(3) VALUE '474'.
       01 B-17 PIC S9(1) SIGN LEADING SEPARATE.
       01 A-18 PIC X(2) VALUE '53'.
       01 B-18 PIC S9(5) SIGN LEADING SEPARATE.
       01 A-19 PIC 9(5) VALUE 52443.
       01 B-19 PIC X(8).
       01 A-20 PIC 9(2) VALUE 81.
       01 B-20 PIC X(4).
       01 A-21 PIC 9(2) VALUE 24.
       01 B-21 PIC X(8).
       01 A-22 PIC X(2) VALUE '50'.
       01 B-22 PIC S9(5) SIGN LEADING SEPARATE.
       01 A-23 PIC X(6) VALUE '737270'.
       01 B-23 PIC S9(8)V9(2) SIGN LEADING SEPARATE.
       01 A-24 PIC X(3) VALUE '302'.
       01 B-24 PIC S9(3) SIGN LEADING SEPARATE.
       01 A-25 PIC X(4) VALUE '8167'.
       01 B-25 PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       01 A-26 PIC X(7) VALUE '1377916'.
       01 B-26 PIC S9(8) SIGN LEADING SEPARATE.
       01 A-27 PIC 9(3) VALUE 967.
       01 B-27 PIC X(5).
       01 A-28 PIC 9(7) VALUE 155604.
       01 B-28 PIC X(7).
       01 A-29 PIC X(6) VALUE '214632'.
       01 B-29 PIC S9(8) SIGN LEADING SEPARATE.
       01 A-30 PIC X(4) VALUE '8746'.
       01 B-30 PIC S9(8) SIGN LEADING SEPARATE.
       01 A-31 PIC X(5) VALUE '01310'.
       01 B-31 PIC S9(1) SIGN LEADING SEPARATE.
       01 A-32 PIC X(4) VALUE '7039'.
       01 B-32 PIC S9(8) SIGN LEADING SEPARATE.
       01 A-33 PIC X(6) VALUE '176057'.
       01 B-33 PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       01 A-34 PIC 9(1) VALUE 9.
       01 B-34 PIC X(1).
       01 A-35 PIC X(2) VALUE '76'.
       01 B-35 PIC S9(5) SIGN LEADING SEPARATE.
       01 A-36 PIC X(5) VALUE '30593'.
       01 B-36 PIC S9(7) SIGN LEADING SEPARATE.
       01 A-37 PIC X(4) VALUE '6367'.
       01 B-37 PIC S9(5) SIGN LEADING SEPARATE.
       01 A-38 PIC X(7) VALUE '4900418'.
       01 B-38 PIC S9(8) SIGN LEADING SEPARATE.
       01 A-39 PIC X(7) VALUE '1078356'.
       01 B-39 PIC S9(6) SIGN LEADING SEPARATE.
       01 A-40 PIC 9(1) VALUE 3.
       01 B-40 PIC X(4).
       01 A-41 PIC 9(5) VALUE 80845.
       01 B-41 PIC X(3).
       01 A-42 PIC 9(5) VALUE 40760.
       01 B-42 PIC X(3).
       01 A-43 PIC 9(2) VALUE 0.
       01 B-43 PIC X(3).
       01 A-44 PIC 9(4) VALUE 2310.
       01 B-44 PIC X(1).
       01 A-45 PIC X(7) VALUE '3810950'.
       01 B-45 PIC S9(8) SIGN LEADING SEPARATE.
       01 A-46 PIC X(3) VALUE '352'.
       01 B-46 PIC S9(8)V9(2) SIGN LEADING SEPARATE.
       01 A-47 PIC 9(5) VALUE 53754.
       01 B-47 PIC X(1).
       01 A-48 PIC 9(3) VALUE 445.
       01 B-48 PIC X(1).
       01 A-49 PIC X(5) VALUE '35665'.
       01 B-49 PIC S9(2) SIGN LEADING SEPARATE.
       01 A-50 PIC X(7) VALUE '3364854'.
       01 B-50 PIC S9(6) SIGN LEADING SEPARATE.
       01 A-51 PIC 9(1) VALUE 0.
       01 B-51 PIC X(8).
       01 A-52 PIC 9(1) VALUE 6.
       01 B-52 PIC X(5).
       01 A-53 PIC X(4) VALUE '6595'.
       01 B-53 PIC S9(7) SIGN LEADING SEPARATE.
       01 A-54 PIC X(3) VALUE '407'.
       01 B-54 PIC S9(5) SIGN LEADING SEPARATE.
       01 A-55 PIC X(5) VALUE '00791'.
       01 B-55 PIC S9(6) SIGN LEADING SEPARATE.
       01 A-56 PIC X(7) VALUE '5947536'.
       01 B-56 PIC S9(4)V9(2) SIGN LEADING SEPARATE.
       01 A-57 PIC 9(2) VALUE 37.
       01 B-57 PIC X(7).
       01 A-58 PIC X(1) VALUE '7'.
       01 B-58 PIC S9(2)V9(2) SIGN LEADING SEPARATE.
       01 A-59 PIC X(1) VALUE '8'.
       01 B-59 PIC S9(8)V9(2) SIGN LEADING SEPARATE.
       01 A-60 PIC X(3) VALUE '813'.
       01 B-60 PIC S9(2) SIGN LEADING SEPARATE.
       01 A-61 PIC X(4) VALUE '0710'.
       01 B-61 PIC S9(2) SIGN LEADING SEPARATE.
       01 A-62 PIC X(7) VALUE '2817963'.
       01 B-62 PIC S9(7)V9(2) SIGN LEADING SEPARATE.
       01 A-63 PIC X(6) VALUE '202574'.
       01 B-63 PIC S9(5)V9(2) SIGN LEADING SEPARATE.
       01 A-64 PIC 9(3) VALUE 973.
       01 B-64 PIC X(2).
       01 A-65 PIC X(6) VALUE '661863'.
       01 B-65 PIC S9(4)V9(2) SIGN LEADING SEPARATE.
       01 A-66 PIC X(2) VALUE '37'.
       01 B-66 PIC S9(1) SIGN LEADING SEPARATE.
       01 A-67 PIC 9(3) VALUE 311.
       01 B-67 PIC X(3).
       01 A-68 PIC X(5) VALUE '60628'.
       01 B-68 PIC S9(3) SIGN LEADING SEPARATE.
       01 A-69 PIC 9(1) VALUE 9.
       01 B-69 PIC X(8).
       01 A-70 PIC 9(3) VALUE 111.
       01 B-70 PIC X(4).
       01 A-71 PIC X(5) VALUE '96336'.
       01 B-71 PIC S9(1) SIGN LEADING SEPARATE.
       01 A-72 PIC X(7) VALUE '6408311'.
       01 B-72 PIC S9(8)V9(2) SIGN LEADING SEPARATE.
       01 A-73 PIC X(4) VALUE '3536'.
       01 B-73 PIC S9(8) SIGN LEADING SEPARATE.
       01 A-74 PIC X(3) VALUE '862'.
       01 B-74 PIC S9(2) SIGN LEADING SEPARATE.
       01 A-75 PIC 9(3) VALUE 355.
       01 B-75 PIC X(8).
       01 A-76 PIC X(1) VALUE '9'.
       01 B-76 PIC S9(6) SIGN LEADING SEPARATE.
       01 A-77 PIC 9(5) VALUE 34898.
       01 B-77 PIC X(4).
       01 A-78 PIC X(1) VALUE '3'.
       01 B-78 PIC S9(3) SIGN LEADING SEPARATE.
       01 A-79 PIC 9(6) VALUE 263416.
       01 B-79 PIC X(4).
       01 A-80 PIC X(3) VALUE '663'.
       01 B-80 PIC S9(2) SIGN LEADING SEPARATE.
       01 A-81 PIC X(2) VALUE '19'.
       01 B-81 PIC S9(6) SIGN LEADING SEPARATE.
       01 A-82 PIC X(6) VALUE '747999'.
       01 B-82 PIC S9(3) SIGN LEADING SEPARATE.
       01 A-83 PIC 9(5) VALUE 60156.
       01 B-83 PIC X(7).
       01 A-84 PIC X(5) VALUE '79877'.
       01 B-84 PIC S9(5)V9(2) SIGN LEADING SEPARATE.
       01 A-85 PIC X(2) VALUE '66'.
       01 B-85 PIC S9(6)V9(2) SIGN LEADING SEPARATE.
       01 A-86 PIC X(1) VALUE '1'.
       01 B-86 PIC S9(7) SIGN LEADING SEPARATE.
       01 A-87 PIC 9(6) VALUE 607150.
       01 B-87 PIC X(3).
       01 A-88 PIC X(6) VALUE '265927'.
       01 B-88 PIC S9(3) SIGN LEADING SEPARATE.
       01 A-89 PIC X(1) VALUE '5'.
       01 B-89 PIC S9(2) SIGN LEADING SEPARATE.
       01 A-90 PIC 9(5) VALUE 86148.
       01 B-90 PIC X(6).
       01 A-91 PIC 9(3) VALUE 985.
       01 B-91 PIC X(6).
       01 A-92 PIC 9(5) VALUE 30319.
       01 B-92 PIC X(1).
       01 A-93 PIC X(6) VALUE '927178'.
       01 B-93 PIC S9(3)V9(2) SIGN LEADING SEPARATE.
       01 A-94 PIC 9(4) VALUE 5041.
       01 B-94 PIC X(4).
       01 A-95 PIC 9(7) VALUE 9471744.
       01 B-95 PIC X(3).
       01 A-96 PIC 9(2) VALUE 26.
       01 B-96 PIC X(3).
       01 A-97 PIC X(7) VALUE '4922201'.
       01 B-97 PIC S9(6)V9(2) SIGN LEADING SEPARATE.
       01 A-98 PIC 9(5) VALUE 44213.
       01 B-98 PIC X(6).
       01 A-99 PIC 9(3) VALUE 598.
       01 B-99 PIC X(4).
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KNUM02'.
      *TEST NUM0101
           MOVE A-0 TO B-0
           DISPLAY 'NUM0101 ' B-0.
      *TEST NUM0102
           MOVE A-1 TO B-1
           DISPLAY 'NUM0102 <' B-1 '>'.
      *TEST NUM0103
           MOVE A-2 TO B-2
           DISPLAY 'NUM0103 ' B-2.
      *TEST NUM0104
           MOVE A-3 TO B-3
           DISPLAY 'NUM0104 <' B-3 '>'.
      *TEST NUM0105
           MOVE A-4 TO B-4
           DISPLAY 'NUM0105 ' B-4.
      *TEST NUM0106
           MOVE A-5 TO B-5
           DISPLAY 'NUM0106 ' B-5.
      *TEST NUM0107
           MOVE A-6 TO B-6
           DISPLAY 'NUM0107 ' B-6.
      *TEST NUM0108
           MOVE A-7 TO B-7
           DISPLAY 'NUM0108 ' B-7.
      *TEST NUM0109
           MOVE A-8 TO B-8
           DISPLAY 'NUM0109 ' B-8.
      *TEST NUM0110
           MOVE A-9 TO B-9
           DISPLAY 'NUM0110 ' B-9.
      *TEST NUM0111
           MOVE A-10 TO B-10
           DISPLAY 'NUM0111 <' B-10 '>'.
      *TEST NUM0112
           MOVE A-11 TO B-11
           DISPLAY 'NUM0112 <' B-11 '>'.
      *TEST NUM0113
           MOVE A-12 TO B-12
           DISPLAY 'NUM0113 <' B-12 '>'.
      *TEST NUM0114
           MOVE A-13 TO B-13
           DISPLAY 'NUM0114 <' B-13 '>'.
      *TEST NUM0115
           MOVE A-14 TO B-14
           DISPLAY 'NUM0115 <' B-14 '>'.
      *TEST NUM0116
           MOVE A-15 TO B-15
           DISPLAY 'NUM0116 ' B-15.
      *TEST NUM0117
           MOVE A-16 TO B-16
           DISPLAY 'NUM0117 ' B-16.
      *TEST NUM0118
           MOVE A-17 TO B-17
           DISPLAY 'NUM0118 ' B-17.
      *TEST NUM0119
           MOVE A-18 TO B-18
           DISPLAY 'NUM0119 ' B-18.
      *TEST NUM0120
           MOVE A-19 TO B-19
           DISPLAY 'NUM0120 <' B-19 '>'.
      *TEST NUM0121
           MOVE A-20 TO B-20
           DISPLAY 'NUM0121 <' B-20 '>'.
      *TEST NUM0122
           MOVE A-21 TO B-21
           DISPLAY 'NUM0122 <' B-21 '>'.
      *TEST NUM0123
           MOVE A-22 TO B-22
           DISPLAY 'NUM0123 ' B-22.
      *TEST NUM0124
           MOVE A-23 TO B-23
           DISPLAY 'NUM0124 ' B-23.
      *TEST NUM0125
           MOVE A-24 TO B-24
           DISPLAY 'NUM0125 ' B-24.
      *TEST NUM0126
           MOVE A-25 TO B-25
           DISPLAY 'NUM0126 ' B-25.
      *TEST NUM0127
           MOVE A-26 TO B-26
           DISPLAY 'NUM0127 ' B-26.
      *TEST NUM0128
           MOVE A-27 TO B-27
           DISPLAY 'NUM0128 <' B-27 '>'.
      *TEST NUM0129
           MOVE A-28 TO B-28
           DISPLAY 'NUM0129 <' B-28 '>'.
      *TEST NUM0130
           MOVE A-29 TO B-29
           DISPLAY 'NUM0130 ' B-29.
      *TEST NUM0131
           MOVE A-30 TO B-30
           DISPLAY 'NUM0131 ' B-30.
      *TEST NUM0132
           MOVE A-31 TO B-31
           DISPLAY 'NUM0132 ' B-31.
      *TEST NUM0133
           MOVE A-32 TO B-32
           DISPLAY 'NUM0133 ' B-32.
      *TEST NUM0134
           MOVE A-33 TO B-33
           DISPLAY 'NUM0134 ' B-33.
      *TEST NUM0135
           MOVE A-34 TO B-34
           DISPLAY 'NUM0135 <' B-34 '>'.
      *TEST NUM0136
           MOVE A-35 TO B-35
           DISPLAY 'NUM0136 ' B-35.
      *TEST NUM0137
           MOVE A-36 TO B-36
           DISPLAY 'NUM0137 ' B-36.
      *TEST NUM0138
           MOVE A-37 TO B-37
           DISPLAY 'NUM0138 ' B-37.
      *TEST NUM0139
           MOVE A-38 TO B-38
           DISPLAY 'NUM0139 ' B-38.
      *TEST NUM0140
           MOVE A-39 TO B-39
           DISPLAY 'NUM0140 ' B-39.
      *TEST NUM0141
           MOVE A-40 TO B-40
           DISPLAY 'NUM0141 <' B-40 '>'.
      *TEST NUM0142
           MOVE A-41 TO B-41
           DISPLAY 'NUM0142 <' B-41 '>'.
      *TEST NUM0143
           MOVE A-42 TO B-42
           DISPLAY 'NUM0143 <' B-42 '>'.
      *TEST NUM0144
           MOVE A-43 TO B-43
           DISPLAY 'NUM0144 <' B-43 '>'.
      *TEST NUM0145
           MOVE A-44 TO B-44
           DISPLAY 'NUM0145 <' B-44 '>'.
      *TEST NUM0146
           MOVE A-45 TO B-45
           DISPLAY 'NUM0146 ' B-45.
      *TEST NUM0147
           MOVE A-46 TO B-46
           DISPLAY 'NUM0147 ' B-46.
      *TEST NUM0148
           MOVE A-47 TO B-47
           DISPLAY 'NUM0148 <' B-47 '>'.
      *TEST NUM0149
           MOVE A-48 TO B-48
           DISPLAY 'NUM0149 <' B-48 '>'.
      *TEST NUM0150
           MOVE A-49 TO B-49
           DISPLAY 'NUM0150 ' B-49.
      *TEST NUM0151
           MOVE A-50 TO B-50
           DISPLAY 'NUM0151 ' B-50.
      *TEST NUM0152
           MOVE A-51 TO B-51
           DISPLAY 'NUM0152 <' B-51 '>'.
      *TEST NUM0153
           MOVE A-52 TO B-52
           DISPLAY 'NUM0153 <' B-52 '>'.
      *TEST NUM0154
           MOVE A-53 TO B-53
           DISPLAY 'NUM0154 ' B-53.
      *TEST NUM0155
           MOVE A-54 TO B-54
           DISPLAY 'NUM0155 ' B-54.
      *TEST NUM0156
           MOVE A-55 TO B-55
           DISPLAY 'NUM0156 ' B-55.
      *TEST NUM0157
           MOVE A-56 TO B-56
           DISPLAY 'NUM0157 ' B-56.
      *TEST NUM0158
           MOVE A-57 TO B-57
           DISPLAY 'NUM0158 <' B-57 '>'.
      *TEST NUM0159
           MOVE A-58 TO B-58
           DISPLAY 'NUM0159 ' B-58.
      *TEST NUM0160
           MOVE A-59 TO B-59
           DISPLAY 'NUM0160 ' B-59.
      *TEST NUM0161
           MOVE A-60 TO B-60
           DISPLAY 'NUM0161 ' B-60.
      *TEST NUM0162
           MOVE A-61 TO B-61
           DISPLAY 'NUM0162 ' B-61.
      *TEST NUM0163
           MOVE A-62 TO B-62
           DISPLAY 'NUM0163 ' B-62.
      *TEST NUM0164
           MOVE A-63 TO B-63
           DISPLAY 'NUM0164 ' B-63.
      *TEST NUM0165
           MOVE A-64 TO B-64
           DISPLAY 'NUM0165 <' B-64 '>'.
      *TEST NUM0166
           MOVE A-65 TO B-65
           DISPLAY 'NUM0166 ' B-65.
      *TEST NUM0167
           MOVE A-66 TO B-66
           DISPLAY 'NUM0167 ' B-66.
      *TEST NUM0168
           MOVE A-67 TO B-67
           DISPLAY 'NUM0168 <' B-67 '>'.
      *TEST NUM0169
           MOVE A-68 TO B-68
           DISPLAY 'NUM0169 ' B-68.
      *TEST NUM0170
           MOVE A-69 TO B-69
           DISPLAY 'NUM0170 <' B-69 '>'.
      *TEST NUM0171
           MOVE A-70 TO B-70
           DISPLAY 'NUM0171 <' B-70 '>'.
      *TEST NUM0172
           MOVE A-71 TO B-71
           DISPLAY 'NUM0172 ' B-71.
      *TEST NUM0173
           MOVE A-72 TO B-72
           DISPLAY 'NUM0173 ' B-72.
      *TEST NUM0174
           MOVE A-73 TO B-73
           DISPLAY 'NUM0174 ' B-73.
      *TEST NUM0175
           MOVE A-74 TO B-74
           DISPLAY 'NUM0175 ' B-74.
      *TEST NUM0176
           MOVE A-75 TO B-75
           DISPLAY 'NUM0176 <' B-75 '>'.
      *TEST NUM0177
           MOVE A-76 TO B-76
           DISPLAY 'NUM0177 ' B-76.
      *TEST NUM0178
           MOVE A-77 TO B-77
           DISPLAY 'NUM0178 <' B-77 '>'.
      *TEST NUM0179
           MOVE A-78 TO B-78
           DISPLAY 'NUM0179 ' B-78.
      *TEST NUM0180
           MOVE A-79 TO B-79
           DISPLAY 'NUM0180 <' B-79 '>'.
      *TEST NUM0181
           MOVE A-80 TO B-80
           DISPLAY 'NUM0181 ' B-80.
      *TEST NUM0182
           MOVE A-81 TO B-81
           DISPLAY 'NUM0182 ' B-81.
      *TEST NUM0183
           MOVE A-82 TO B-82
           DISPLAY 'NUM0183 ' B-82.
      *TEST NUM0184
           MOVE A-83 TO B-83
           DISPLAY 'NUM0184 <' B-83 '>'.
      *TEST NUM0185
           MOVE A-84 TO B-84
           DISPLAY 'NUM0185 ' B-84.
      *TEST NUM0186
           MOVE A-85 TO B-85
           DISPLAY 'NUM0186 ' B-85.
      *TEST NUM0187
           MOVE A-86 TO B-86
           DISPLAY 'NUM0187 ' B-86.
      *TEST NUM0188
           MOVE A-87 TO B-87
           DISPLAY 'NUM0188 <' B-87 '>'.
      *TEST NUM0189
           MOVE A-88 TO B-88
           DISPLAY 'NUM0189 ' B-88.
      *TEST NUM0190
           MOVE A-89 TO B-89
           DISPLAY 'NUM0190 ' B-89.
      *TEST NUM0191
           MOVE A-90 TO B-90
           DISPLAY 'NUM0191 <' B-90 '>'.
      *TEST NUM0192
           MOVE A-91 TO B-91
           DISPLAY 'NUM0192 <' B-91 '>'.
      *TEST NUM0193
           MOVE A-92 TO B-92
           DISPLAY 'NUM0193 <' B-92 '>'.
      *TEST NUM0194
           MOVE A-93 TO B-93
           DISPLAY 'NUM0194 ' B-93.
      *TEST NUM0195
           MOVE A-94 TO B-94
           DISPLAY 'NUM0195 <' B-94 '>'.
      *TEST NUM0196
           MOVE A-95 TO B-95
           DISPLAY 'NUM0196 <' B-95 '>'.
      *TEST NUM0197
           MOVE A-96 TO B-96
           DISPLAY 'NUM0197 <' B-96 '>'.
      *TEST NUM0198
           MOVE A-97 TO B-97
           DISPLAY 'NUM0198 ' B-97.
      *TEST NUM0199
           MOVE A-98 TO B-98
           DISPLAY 'NUM0199 <' B-98 '>'.
      *TEST NUM0200
           MOVE A-99 TO B-99
           DISPLAY 'NUM0200 <' B-99 '>'.
      *ENDTESTS
           DISPLAY '*END KNUM02'
           STOP RUN.
