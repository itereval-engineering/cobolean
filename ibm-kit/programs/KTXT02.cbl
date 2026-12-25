       IDENTIFICATION DIVISION.
       PROGRAM-ID. KTXT02.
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
       01 A-0 PIC X(2) VALUE 'VM'.
       01 B-0 PIC X(1).
       01 A-1 PIC X(6) VALUE '80b&T+'.
       01 B-1 PIC X(1) JUSTIFIED RIGHT.
       01 A-2 PIC X(6) VALUE 'lw5YwJ'.
       01 B-2 PIC X(7).
       01 A-3 PIC X(7) VALUE 'fWxQaLM'.
       01 B-3 PIC X(4).
       01 A-4 PIC X(2) VALUE ';N'.
       01 B-4 PIC X(6).
       01 A-5 PIC X(2) VALUE 'd&'.
       01 B-5 PIC X(10).
       01 A-6 PIC X(6) VALUE 'WNhrSY'.
       01 B-6 PIC X(5).
       01 A-7 PIC X(1) VALUE 'x'.
       01 B-7 PIC X(8).
       01 A-8 PIC X(1) VALUE '6'.
       01 B-8 PIC X(5) JUSTIFIED RIGHT.
       01 A-9 PIC X(2) VALUE 'oo'.
       01 B-9 PIC X(1).
       01 A-10 PIC X(7) VALUE 'VVzO9?p'.
       01 B-10 PIC X(1) JUSTIFIED RIGHT.
       01 A-11 PIC X(3) VALUE ':OV'.
       01 B-11 PIC X(4).
       01 A-12 PIC X(2) VALUE '<r'.
       01 B-12 PIC X(7).
       01 A-13 PIC X(7) VALUE 't<Vc,7u'.
       01 B-13 PIC X(8) JUSTIFIED RIGHT.
       01 A-14 PIC X(2) VALUE '/5'.
       01 B-14 PIC X(8).
       01 A-15 PIC X(4) VALUE '8<T*'.
       01 B-15 PIC X(5) JUSTIFIED RIGHT.
       01 A-16 PIC X(2) VALUE '0n'.
       01 B-16 PIC X(3).
       01 A-17 PIC X(4) VALUE '?KOQ'.
       01 B-17 PIC X(8).
       01 A-18 PIC X(8) VALUE 'xG,4XnhN'.
       01 B-18 PIC X(9).
       01 A-19 PIC X(8) VALUE 'Yb6Q<wC.'.
       01 B-19 PIC X(6).
       01 A-20 PIC X(3) VALUE 'OU4'.
       01 B-20 PIC X(9).
       01 A-21 PIC X(7) VALUE 'r(WG>)X'.
       01 B-21 PIC X(10).
       01 A-22 PIC X(7) VALUE '6x>:Xy9'.
       01 B-22 PIC X(10).
       01 A-23 PIC X(8) VALUE ',/JXUab/'.
       01 B-23 PIC X(2).
       01 A-24 PIC X(6) VALUE 'j5LJJ_'.
       01 B-24 PIC X(10).
       01 A-25 PIC X(8) VALUE 'Sl.Nwb(P'.
       01 B-25 PIC X(4).
       01 A-26 PIC X(3) VALUE 'T8?'.
       01 B-26 PIC X(3) JUSTIFIED RIGHT.
       01 A-27 PIC X(8) VALUE 'JnJk<_y5'.
       01 B-27 PIC X(7).
       01 A-28 PIC X(6) VALUE 'Vp:.,2'.
       01 B-28 PIC X(5) JUSTIFIED RIGHT.
       01 A-29 PIC X(8) VALUE 'PwOEdxh>'.
       01 B-29 PIC X(8).
       01 A-30 PIC X(4) VALUE 'Kwe '.
       01 B-30 PIC X(4).
       01 A-31 PIC X(7) VALUE '5TQ2rq_'.
       01 B-31 PIC X(5).
       01 A-32 PIC X(2) VALUE 'fi'.
       01 B-32 PIC X(9).
       01 A-33 PIC X(3) VALUE 'ovs'.
       01 B-33 PIC X(9).
       01 A-34 PIC X(2) VALUE 'lF'.
       01 B-34 PIC X(9).
       01 A-35 PIC X(6) VALUE '5?ZSX4'.
       01 B-35 PIC X(8).
       01 A-36 PIC X(3) VALUE '<NG'.
       01 B-36 PIC X(8).
       01 A-37 PIC X(4) VALUE 'wiez'.
       01 B-37 PIC X(2) JUSTIFIED RIGHT.
       01 A-38 PIC X(8) VALUE 'hmCM(Z)7'.
       01 B-38 PIC X(8) JUSTIFIED RIGHT.
       01 A-39 PIC X(7) VALUE 'NWK0E_W'.
       01 B-39 PIC X(3) JUSTIFIED RIGHT.
       01 A-40 PIC X(8) VALUE 'kFhvzVs>'.
       01 B-40 PIC X(10).
       01 A-41 PIC X(8) VALUE 'hlgcQK-Q'.
       01 B-41 PIC X(10).
       01 A-42 PIC X(1) VALUE '1'.
       01 B-42 PIC X(7).
       01 A-43 PIC X(7) VALUE 'iv)t)ye'.
       01 B-43 PIC X(7).
       01 A-44 PIC X(7) VALUE 'VCcJ:YM'.
       01 B-44 PIC X(1).
       01 A-45 PIC X(3) VALUE 'yw;'.
       01 B-45 PIC X(1) JUSTIFIED RIGHT.
       01 A-46 PIC X(8) VALUE '1?ti>?jC'.
       01 B-46 PIC X(10).
       01 A-47 PIC X(7) VALUE 'Jd6Cwkx'.
       01 B-47 PIC X(6) JUSTIFIED RIGHT.
       01 A-48 PIC X(3) VALUE 'ijn'.
       01 B-48 PIC X(2).
       01 A-49 PIC X(5) VALUE '5Id4*'.
       01 B-49 PIC X(5).
       01 A-50 PIC X(2) VALUE '2Z'.
       01 B-50 PIC X(7) JUSTIFIED RIGHT.
       01 A-51 PIC X(5) VALUE 'ViLBm'.
       01 B-51 PIC X(7).
       01 A-52 PIC X(5) VALUE '+B 9M'.
       01 B-52 PIC X(8).
       01 A-53 PIC X(1) VALUE 'x'.
       01 B-53 PIC X(8).
       01 A-54 PIC X(1) VALUE 'y'.
       01 B-54 PIC X(8).
       01 A-55 PIC X(6) VALUE '?2DFBh'.
       01 B-55 PIC X(4).
       01 A-56 PIC X(8) VALUE 'o&;iPktN'.
       01 B-56 PIC X(5).
       01 A-57 PIC X(6) VALUE 'FzD9Gh'.
       01 B-57 PIC X(4).
       01 A-58 PIC X(2) VALUE '2O'.
       01 B-58 PIC X(7).
       01 A-59 PIC X(5) VALUE '?.AH<'.
       01 B-59 PIC X(4) JUSTIFIED RIGHT.
       01 A-60 PIC X(2) VALUE '<*'.
       01 B-60 PIC X(4).
       01 A-61 PIC X(3) VALUE '9()'.
       01 B-61 PIC X(6).
       01 A-62 PIC X(2) VALUE '6o'.
       01 B-62 PIC X(6).
       01 A-63 PIC X(4) VALUE 'dey8'.
       01 B-63 PIC X(7).
       01 A-64 PIC X(6) VALUE '-W.?g>'.
       01 B-64 PIC X(2).
       01 A-65 PIC X(8) VALUE '+g592=wH'.
       01 B-65 PIC X(2).
       01 A-66 PIC X(4) VALUE 'G=AR'.
       01 B-66 PIC X(3).
       01 A-67 PIC X(1) VALUE '8'.
       01 B-67 PIC X(5).
       01 A-68 PIC X(6) VALUE 'fatitT'.
       01 B-68 PIC X(1).
       01 A-69 PIC X(6) VALUE 'RbZ)fx'.
       01 B-69 PIC X(9).
       01 A-70 PIC X(4) VALUE 'WtCY'.
       01 B-70 PIC X(3) JUSTIFIED RIGHT.
       01 A-71 PIC X(3) VALUE 'XRk'.
       01 B-71 PIC X(1) JUSTIFIED RIGHT.
       01 A-72 PIC X(2) VALUE 'Q%'.
       01 B-72 PIC X(8).
       01 A-73 PIC X(2) VALUE 'io'.
       01 B-73 PIC X(7).
       01 A-74 PIC X(2) VALUE 'fR'.
       01 B-74 PIC X(4).
       01 A-75 PIC X(2) VALUE '?<'.
       01 B-75 PIC X(1).
       01 A-76 PIC X(1) VALUE 'm'.
       01 B-76 PIC X(2).
       01 A-77 PIC X(8) VALUE ':WWhE:W?'.
       01 B-77 PIC X(10).
       01 A-78 PIC X(2) VALUE 'tO'.
       01 B-78 PIC X(2) JUSTIFIED RIGHT.
       01 A-79 PIC X(5) VALUE 'OAeK1'.
       01 B-79 PIC X(7).
       01 A-80 PIC X(1) VALUE 'e'.
       01 B-80 PIC X(10).
       01 A-81 PIC X(7) VALUE ':A8WA-<'.
       01 B-81 PIC X(2).
       01 A-82 PIC X(3) VALUE 'F)i'.
       01 B-82 PIC X(1) JUSTIFIED RIGHT.
       01 A-83 PIC X(8) VALUE 'AMRlG57b'.
       01 B-83 PIC X(6).
       01 A-84 PIC X(3) VALUE 'ptU'.
       01 B-84 PIC X(8) JUSTIFIED RIGHT.
       01 A-85 PIC X(1) VALUE 'X'.
       01 B-85 PIC X(7).
       01 A-86 PIC X(6) VALUE 'vk28,L'.
       01 B-86 PIC X(10).
       01 A-87 PIC X(6) VALUE 'JKVe.b'.
       01 B-87 PIC X(2).
       01 A-88 PIC X(8) VALUE '8n/%kUXB'.
       01 B-88 PIC X(6).
       01 A-89 PIC X(4) VALUE 'J-eu'.
       01 B-89 PIC X(3).
       01 A-90 PIC X(8) VALUE 'rqkB>yp0'.
       01 B-90 PIC X(3).
       01 A-91 PIC X(6) VALUE 'V>i;wE'.
       01 B-91 PIC X(4) JUSTIFIED RIGHT.
       01 A-92 PIC X(4) VALUE '<4D/'.
       01 B-92 PIC X(10).
       01 A-93 PIC X(5) VALUE 'fO/L7'.
       01 B-93 PIC X(8).
       01 A-94 PIC X(6) VALUE '%CHa8j'.
       01 B-94 PIC X(6).
       01 A-95 PIC X(2) VALUE 'Ti'.
       01 B-95 PIC X(7).
       01 A-96 PIC X(6) VALUE '97&<R5'.
       01 B-96 PIC X(4).
       01 A-97 PIC X(2) VALUE 'L3'.
       01 B-97 PIC X(3).
       01 A-98 PIC X(4) VALUE 'P)*i'.
       01 B-98 PIC X(5).
       01 A-99 PIC X(1) VALUE 'P'.
       01 B-99 PIC X(7).
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KTXT02'.
      *TEST TXT0101
           MOVE A-0 TO B-0
           DISPLAY 'TXT0101 <' B-0 '>'.
      *TEST TXT0102
           MOVE A-1 TO B-1
           DISPLAY 'TXT0102 <' B-1 '>'.
      *TEST TXT0103
           MOVE A-2 TO B-2
           DISPLAY 'TXT0103 <' B-2 '>'.
      *TEST TXT0104
           MOVE 'XYZ' TO B-3
           DISPLAY 'TXT0104 <' B-3 '>'.
      *TEST TXT0105
           MOVE A-4 TO B-4
           DISPLAY 'TXT0105 <' B-4 '>'.
      *TEST TXT0106
           MOVE A-5 TO B-5
           DISPLAY 'TXT0106 <' B-5 '>'.
      *TEST TXT0107
           MOVE 'XYZ' TO B-6
           DISPLAY 'TXT0107 <' B-6 '>'.
      *TEST TXT0108
           MOVE A-7 TO B-7
           DISPLAY 'TXT0108 <' B-7 '>'.
      *TEST TXT0109
           MOVE A-8 TO B-8
           DISPLAY 'TXT0109 <' B-8 '>'.
      *TEST TXT0110
           MOVE A-9 TO B-9
           DISPLAY 'TXT0110 <' B-9 '>'.
      *TEST TXT0111
           MOVE SPACES TO B-10
           DISPLAY 'TXT0111 <' B-10 '>'.
      *TEST TXT0112
           MOVE A-11 TO B-11
           DISPLAY 'TXT0112 <' B-11 '>'.
      *TEST TXT0113
           MOVE 'XYZ' TO B-12
           DISPLAY 'TXT0113 <' B-12 '>'.
      *TEST TXT0114
           MOVE A-13 TO B-13
           DISPLAY 'TXT0114 <' B-13 '>'.
      *TEST TXT0115
           MOVE A-14 TO B-14
           DISPLAY 'TXT0115 <' B-14 '>'.
      *TEST TXT0116
           MOVE 'XYZ' TO B-15
           DISPLAY 'TXT0116 <' B-15 '>'.
      *TEST TXT0117
           MOVE A-16 TO B-16
           DISPLAY 'TXT0117 <' B-16 '>'.
      *TEST TXT0118
           MOVE A-17 TO B-17
           DISPLAY 'TXT0118 <' B-17 '>'.
      *TEST TXT0119
           MOVE A-18 TO B-18
           DISPLAY 'TXT0119 <' B-18 '>'.
      *TEST TXT0120
           MOVE A-19 TO B-19
           DISPLAY 'TXT0120 <' B-19 '>'.
      *TEST TXT0121
           MOVE A-20 TO B-20
           DISPLAY 'TXT0121 <' B-20 '>'.
      *TEST TXT0122
           MOVE SPACES TO B-21
           DISPLAY 'TXT0122 <' B-21 '>'.
      *TEST TXT0123
           MOVE A-22 TO B-22
           DISPLAY 'TXT0123 <' B-22 '>'.
      *TEST TXT0124
           MOVE SPACES TO B-23
           DISPLAY 'TXT0124 <' B-23 '>'.
      *TEST TXT0125
           MOVE 'XYZ' TO B-24
           DISPLAY 'TXT0125 <' B-24 '>'.
      *TEST TXT0126
           MOVE ALL 'AB' TO B-25
           DISPLAY 'TXT0126 <' B-25 '>'.
      *TEST TXT0127
           MOVE A-26 TO B-26
           DISPLAY 'TXT0127 <' B-26 '>'.
      *TEST TXT0128
           MOVE ZEROS TO B-27
           DISPLAY 'TXT0128 <' B-27 '>'.
      *TEST TXT0129
           MOVE A-28 TO B-28
           DISPLAY 'TXT0129 <' B-28 '>'.
      *TEST TXT0130
           MOVE A-29 TO B-29
           DISPLAY 'TXT0130 <' B-29 '>'.
      *TEST TXT0131
           MOVE A-30 TO B-30
           DISPLAY 'TXT0131 <' B-30 '>'.
      *TEST TXT0132
           MOVE A-31 TO B-31
           DISPLAY 'TXT0132 <' B-31 '>'.
      *TEST TXT0133
           MOVE A-32 TO B-32
           DISPLAY 'TXT0133 <' B-32 '>'.
      *TEST TXT0134
           MOVE ZEROS TO B-33
           DISPLAY 'TXT0134 <' B-33 '>'.
      *TEST TXT0135
           MOVE A-34 TO B-34
           DISPLAY 'TXT0135 <' B-34 '>'.
      *TEST TXT0136
           MOVE A-35 TO B-35
           DISPLAY 'TXT0136 <' B-35 '>'.
      *TEST TXT0137
           MOVE 'XYZ' TO B-36
           DISPLAY 'TXT0137 <' B-36 '>'.
      *TEST TXT0138
           MOVE A-37 TO B-37
           DISPLAY 'TXT0138 <' B-37 '>'.
      *TEST TXT0139
           MOVE A-38 TO B-38
           DISPLAY 'TXT0139 <' B-38 '>'.
      *TEST TXT0140
           MOVE ALL 'AB' TO B-39
           DISPLAY 'TXT0140 <' B-39 '>'.
      *TEST TXT0141
           MOVE ZEROS TO B-40
           DISPLAY 'TXT0141 <' B-40 '>'.
      *TEST TXT0142
           MOVE 'XYZ' TO B-41
           DISPLAY 'TXT0142 <' B-41 '>'.
      *TEST TXT0143
           MOVE A-42 TO B-42
           DISPLAY 'TXT0143 <' B-42 '>'.
      *TEST TXT0144
           MOVE A-43 TO B-43
           DISPLAY 'TXT0144 <' B-43 '>'.
      *TEST TXT0145
           MOVE A-44 TO B-44
           DISPLAY 'TXT0145 <' B-44 '>'.
      *TEST TXT0146
           MOVE A-45 TO B-45
           DISPLAY 'TXT0146 <' B-45 '>'.
      *TEST TXT0147
           MOVE A-46 TO B-46
           DISPLAY 'TXT0147 <' B-46 '>'.
      *TEST TXT0148
           MOVE A-47 TO B-47
           DISPLAY 'TXT0148 <' B-47 '>'.
      *TEST TXT0149
           MOVE A-48 TO B-48
           DISPLAY 'TXT0149 <' B-48 '>'.
      *TEST TXT0150
           MOVE A-49 TO B-49
           DISPLAY 'TXT0150 <' B-49 '>'.
      *TEST TXT0151
           MOVE ALL 'AB' TO B-50
           DISPLAY 'TXT0151 <' B-50 '>'.
      *TEST TXT0152
           MOVE A-51 TO B-51
           DISPLAY 'TXT0152 <' B-51 '>'.
      *TEST TXT0153
           MOVE A-52 TO B-52
           DISPLAY 'TXT0153 <' B-52 '>'.
      *TEST TXT0154
           MOVE ZEROS TO B-53
           DISPLAY 'TXT0154 <' B-53 '>'.
      *TEST TXT0155
           MOVE A-54 TO B-54
           DISPLAY 'TXT0155 <' B-54 '>'.
      *TEST TXT0156
           MOVE ZEROS TO B-55
           DISPLAY 'TXT0156 <' B-55 '>'.
      *TEST TXT0157
           MOVE ALL 'AB' TO B-56
           DISPLAY 'TXT0157 <' B-56 '>'.
      *TEST TXT0158
           MOVE A-57 TO B-57
           DISPLAY 'TXT0158 <' B-57 '>'.
      *TEST TXT0159
           MOVE A-58 TO B-58
           DISPLAY 'TXT0159 <' B-58 '>'.
      *TEST TXT0160
           MOVE A-59 TO B-59
           DISPLAY 'TXT0160 <' B-59 '>'.
      *TEST TXT0161
           MOVE SPACES TO B-60
           DISPLAY 'TXT0161 <' B-60 '>'.
      *TEST TXT0162
           MOVE ALL 'AB' TO B-61
           DISPLAY 'TXT0162 <' B-61 '>'.
      *TEST TXT0163
           MOVE A-62 TO B-62
           DISPLAY 'TXT0163 <' B-62 '>'.
      *TEST TXT0164
           MOVE A-63 TO B-63
           DISPLAY 'TXT0164 <' B-63 '>'.
      *TEST TXT0165
           MOVE A-64 TO B-64
           DISPLAY 'TXT0165 <' B-64 '>'.
      *TEST TXT0166
           MOVE A-65 TO B-65
           DISPLAY 'TXT0166 <' B-65 '>'.
      *TEST TXT0167
           MOVE ZEROS TO B-66
           DISPLAY 'TXT0167 <' B-66 '>'.
      *TEST TXT0168
           MOVE A-67 TO B-67
           DISPLAY 'TXT0168 <' B-67 '>'.
      *TEST TXT0169
           MOVE A-68 TO B-68
           DISPLAY 'TXT0169 <' B-68 '>'.
      *TEST TXT0170
           MOVE A-69 TO B-69
           DISPLAY 'TXT0170 <' B-69 '>'.
      *TEST TXT0171
           MOVE A-70 TO B-70
           DISPLAY 'TXT0171 <' B-70 '>'.
      *TEST TXT0172
           MOVE A-71 TO B-71
           DISPLAY 'TXT0172 <' B-71 '>'.
      *TEST TXT0173
           MOVE 'XYZ' TO B-72
           DISPLAY 'TXT0173 <' B-72 '>'.
      *TEST TXT0174
           MOVE A-73 TO B-73
           DISPLAY 'TXT0174 <' B-73 '>'.
      *TEST TXT0175
           MOVE A-74 TO B-74
           DISPLAY 'TXT0175 <' B-74 '>'.
      *TEST TXT0176
           MOVE A-75 TO B-75
           DISPLAY 'TXT0176 <' B-75 '>'.
      *TEST TXT0177
           MOVE A-76 TO B-76
           DISPLAY 'TXT0177 <' B-76 '>'.
      *TEST TXT0178
           MOVE A-77 TO B-77
           DISPLAY 'TXT0178 <' B-77 '>'.
      *TEST TXT0179
           MOVE 'XYZ' TO B-78
           DISPLAY 'TXT0179 <' B-78 '>'.
      *TEST TXT0180
           MOVE SPACES TO B-79
           DISPLAY 'TXT0180 <' B-79 '>'.
      *TEST TXT0181
           MOVE A-80 TO B-80
           DISPLAY 'TXT0181 <' B-80 '>'.
      *TEST TXT0182
           MOVE ZEROS TO B-81
           DISPLAY 'TXT0182 <' B-81 '>'.
      *TEST TXT0183
           MOVE A-82 TO B-82
           DISPLAY 'TXT0183 <' B-82 '>'.
      *TEST TXT0184
           MOVE A-83 TO B-83
           DISPLAY 'TXT0184 <' B-83 '>'.
      *TEST TXT0185
           MOVE A-84 TO B-84
           DISPLAY 'TXT0185 <' B-84 '>'.
      *TEST TXT0186
           MOVE 'XYZ' TO B-85
           DISPLAY 'TXT0186 <' B-85 '>'.
      *TEST TXT0187
           MOVE SPACES TO B-86
           DISPLAY 'TXT0187 <' B-86 '>'.
      *TEST TXT0188
           MOVE A-87 TO B-87
           DISPLAY 'TXT0188 <' B-87 '>'.
      *TEST TXT0189
           MOVE A-88 TO B-88
           DISPLAY 'TXT0189 <' B-88 '>'.
      *TEST TXT0190
           MOVE A-89 TO B-89
           DISPLAY 'TXT0190 <' B-89 '>'.
      *TEST TXT0191
           MOVE A-90 TO B-90
           DISPLAY 'TXT0191 <' B-90 '>'.
      *TEST TXT0192
           MOVE ZEROS TO B-91
           DISPLAY 'TXT0192 <' B-91 '>'.
      *TEST TXT0193
           MOVE A-92 TO B-92
           DISPLAY 'TXT0193 <' B-92 '>'.
      *TEST TXT0194
           MOVE ALL 'AB' TO B-93
           DISPLAY 'TXT0194 <' B-93 '>'.
      *TEST TXT0195
           MOVE A-94 TO B-94
           DISPLAY 'TXT0195 <' B-94 '>'.
      *TEST TXT0196
           MOVE A-95 TO B-95
           DISPLAY 'TXT0196 <' B-95 '>'.
      *TEST TXT0197
           MOVE A-96 TO B-96
           DISPLAY 'TXT0197 <' B-96 '>'.
      *TEST TXT0198
           MOVE ALL 'AB' TO B-97
           DISPLAY 'TXT0198 <' B-97 '>'.
      *TEST TXT0199
           MOVE A-98 TO B-98
           DISPLAY 'TXT0199 <' B-98 '>'.
      *TEST TXT0200
           MOVE A-99 TO B-99
           DISPLAY 'TXT0200 <' B-99 '>'.
      *ENDTESTS
           DISPLAY '*END KTXT02'
           STOP RUN.
