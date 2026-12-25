       IDENTIFICATION DIVISION.
       PROGRAM-ID. KORD02.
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
       01 A-0 PIC X(1) VALUE '6'.
       01 B-0 PIC X(1) VALUE '%'.
       01 A-1 PIC X(4) VALUE 'ZltK'.
       01 B-1 PIC X(4) VALUE '_CI,'.
       01 A-2 PIC X(4) VALUE 'KG)m'.
       01 B-2 PIC X(4) VALUE 'AX4N'.
       01 A-3 PIC X(1) VALUE 'P'.
       01 B-3 PIC X(1) VALUE 'P'.
       01 A-4 PIC X(4) VALUE '0c:I'.
       01 B-4 PIC X(4) VALUE '0c:I'.
       01 A-5 PIC X(4) VALUE '?a_e'.
       01 B-5 PIC X(3) VALUE '(>I'.
       01 A-6 PIC X(4) VALUE 'aamx'.
       01 B-6 PIC X(4) VALUE 'F11D'.
       01 A-7 PIC X(3) VALUE '&u_'.
       01 B-7 PIC X(2) VALUE '&u'.
       01 A-8 PIC X(1) VALUE 'J'.
       01 B-8 PIC X(1) VALUE 'J'.
       01 A-9 PIC X(1) VALUE 'y'.
       01 B-9 PIC X(4) VALUE '/UYl'.
       01 A-10 PIC X(2) VALUE 'z_'.
       01 B-10 PIC X(3) VALUE 'z_w'.
       01 A-11 PIC X(2) VALUE 'fl'.
       01 B-11 PIC X(3) VALUE 'flb'.
       01 A-12 PIC X(1) VALUE 'N'.
       01 B-12 PIC X(1) VALUE '2'.
       01 A-13 PIC X(1) VALUE 'p'.
       01 B-13 PIC X(2) VALUE '?.'.
       01 A-14 PIC X(1) VALUE '-'.
       01 B-14 PIC X(2) VALUE 'pS'.
       01 A-15 PIC X(3) VALUE '>K3'.
       01 B-15 PIC X(4) VALUE '=_Y%'.
       01 A-16 PIC X(4) VALUE 'Uw+*'.
       01 B-16 PIC X(4) VALUE 'Uw+*'.
       01 A-17 PIC X(3) VALUE '*OX'.
       01 B-17 PIC X(4) VALUE '0y3+'.
       01 A-18 PIC X(4) VALUE 'syF/'.
       01 B-18 PIC X(1) VALUE 'o'.
       01 A-19 PIC X(1) VALUE '4'.
       01 B-19 PIC X(3) VALUE '/+)'.
       01 A-20 PIC X(2) VALUE ',C'.
       01 B-20 PIC X(3) VALUE 'fa:'.
       01 A-21 PIC X(2) VALUE '&1'.
       01 B-21 PIC X(1) VALUE '&'.
       01 A-22 PIC X(4) VALUE 'q->j'.
       01 B-22 PIC X(1) VALUE '('.
       01 A-23 PIC X(2) VALUE '3T'.
       01 B-23 PIC X(3) VALUE ' zx'.
       01 A-24 PIC X(1) VALUE '*'.
       01 B-24 PIC X(1) VALUE ';'.
       01 A-25 PIC X(4) VALUE '?aFe'.
       01 B-25 PIC X(4) VALUE 'ORL_'.
       01 A-26 PIC X(1) VALUE 'o'.
       01 B-26 PIC X(1) VALUE 'o'.
       01 A-27 PIC X(2) VALUE 'Hc'.
       01 B-27 PIC X(3) VALUE 'Hco'.
       01 A-28 PIC X(2) VALUE 'E<'.
       01 B-28 PIC X(2) VALUE 'E<'.
       01 A-29 PIC X(3) VALUE '%t2'.
       01 B-29 PIC X(3) VALUE '%t2'.
       01 A-30 PIC X(1) VALUE ')'.
       01 B-30 PIC X(4) VALUE ')gbX'.
       01 A-31 PIC X(2) VALUE '98'.
       01 B-31 PIC X(4) VALUE '98hO'.
       01 A-32 PIC X(1) VALUE '/'.
       01 B-32 PIC X(1) VALUE 'R'.
       01 A-33 PIC X(2) VALUE 'OK'.
       01 B-33 PIC X(4) VALUE 'OK7w'.
       01 A-34 PIC X(4) VALUE 'U&TL'.
       01 B-34 PIC X(4) VALUE 'jUQ%'.
       01 A-35 PIC X(2) VALUE 'XO'.
       01 B-35 PIC X(2) VALUE 'gu'.
       01 A-36 PIC X(1) VALUE '5'.
       01 B-36 PIC X(4) VALUE 'Ao9+'.
       01 A-37 PIC X(2) VALUE 'xi'.
       01 B-37 PIC X(4) VALUE 'X1,_'.
       01 A-38 PIC X(3) VALUE 'deT'.
       01 B-38 PIC X(3) VALUE 'U98'.
       01 A-39 PIC X(2) VALUE '9S'.
       01 B-39 PIC X(1) VALUE '9'.
       01 A-40 PIC X(4) VALUE '0vNu'.
       01 B-40 PIC X(4) VALUE '0vNu'.
       01 A-41 PIC X(1) VALUE ':'.
       01 B-41 PIC X(2) VALUE '::'.
       01 A-42 PIC X(1) VALUE '6'.
       01 B-42 PIC X(4) VALUE 'IuUe'.
       01 A-43 PIC X(1) VALUE 'g'.
       01 B-43 PIC X(4) VALUE 'gmZ9'.
       01 A-44 PIC X(3) VALUE 'rRX'.
       01 B-44 PIC X(3) VALUE ' 3D'.
       01 A-45 PIC X(1) VALUE 'K'.
       01 B-45 PIC X(1) VALUE 't'.
       01 A-46 PIC X(2) VALUE 'to'.
       01 B-46 PIC X(3) VALUE '68 '.
       01 A-47 PIC X(1) VALUE '<'.
       01 B-47 PIC X(1) VALUE ')'.
       01 A-48 PIC X(2) VALUE 'bR'.
       01 B-48 PIC X(2) VALUE 'bR'.
       01 A-49 PIC X(1) VALUE 'Y'.
       01 B-49 PIC X(4) VALUE '97Be'.
       01 A-50 PIC X(2) VALUE 'G9'.
       01 B-50 PIC X(3) VALUE '=fL'.
       01 A-51 PIC X(1) VALUE ':'.
       01 B-51 PIC X(1) VALUE 'h'.
       01 A-52 PIC X(4) VALUE '8+cV'.
       01 B-52 PIC X(2) VALUE '8+'.
       01 A-53 PIC X(2) VALUE 'kf'.
       01 B-53 PIC X(2) VALUE 'u/'.
       01 A-54 PIC X(1) VALUE 'p'.
       01 B-54 PIC X(4) VALUE 'pyj5'.
       01 A-55 PIC X(3) VALUE '.>u'.
       01 B-55 PIC X(4) VALUE 'xLMz'.
       01 A-56 PIC X(4) VALUE '(c=%'.
       01 B-56 PIC X(4) VALUE '7kKS'.
       01 A-57 PIC X(3) VALUE 'w6<'.
       01 B-57 PIC X(3) VALUE 'w6<'.
       01 A-58 PIC X(2) VALUE '2Z'.
       01 B-58 PIC X(1) VALUE '2'.
       01 A-59 PIC X(4) VALUE 'Iyzo'.
       01 B-59 PIC X(3) VALUE 'Iyz'.
       01 A-60 PIC X(4) VALUE ':fuf'.
       01 B-60 PIC X(2) VALUE ':f'.
       01 A-61 PIC X(4) VALUE 'AI)v'.
       01 B-61 PIC X(3) VALUE 'AI)'.
       01 A-62 PIC X(1) VALUE 'g'.
       01 B-62 PIC X(2) VALUE ';K'.
       01 A-63 PIC X(4) VALUE 'EMI4'.
       01 B-63 PIC X(2) VALUE '(D'.
       01 A-64 PIC X(1) VALUE 'e'.
       01 B-64 PIC X(4) VALUE 'Xs=g'.
       01 A-65 PIC X(2) VALUE 'qw'.
       01 B-65 PIC X(1) VALUE 'q'.
       01 A-66 PIC X(1) VALUE 'Y'.
       01 B-66 PIC X(3) VALUE 'HIn'.
       01 A-67 PIC X(4) VALUE 'XgI,'.
       01 B-67 PIC X(4) VALUE 'QL4t'.
       01 A-68 PIC X(3) VALUE 'x1h'.
       01 B-68 PIC X(3) VALUE 'Cav'.
       01 A-69 PIC X(4) VALUE 'VRzt'.
       01 B-69 PIC X(3) VALUE 'VRz'.
       01 A-70 PIC X(2) VALUE 'Fz'.
       01 B-70 PIC X(1) VALUE 'F'.
       01 A-71 PIC X(3) VALUE '&(1'.
       01 B-71 PIC X(3) VALUE 'IzM'.
       01 A-72 PIC X(4) VALUE '-W=6'.
       01 B-72 PIC X(4) VALUE ' J+m'.
       01 A-73 PIC X(4) VALUE 'qhqz'.
       01 B-73 PIC X(4) VALUE 'qhqz'.
       01 A-74 PIC X(1) VALUE 'h'.
       01 B-74 PIC X(3) VALUE 'hOM'.
       01 A-75 PIC X(4) VALUE 'P(Vq'.
       01 B-75 PIC X(2) VALUE 'P('.
       01 A-76 PIC X(4) VALUE '-zo/'.
       01 B-76 PIC X(2) VALUE '-z'.
       01 A-77 PIC X(4) VALUE '5y(>'.
       01 B-77 PIC X(3) VALUE 'kVY'.
       01 A-78 PIC X(3) VALUE 'NL>'.
       01 B-78 PIC X(3) VALUE '?.E'.
       01 A-79 PIC X(2) VALUE 'Cx'.
       01 B-79 PIC X(2) VALUE 'Cx'.
       01 A-80 PIC X(2) VALUE 'Cl'.
       01 B-80 PIC X(4) VALUE 'Cl&e'.
       01 A-81 PIC X(1) VALUE 'U'.
       01 B-81 PIC X(1) VALUE 'U'.
       01 A-82 PIC X(3) VALUE 'l))'.
       01 B-82 PIC X(1) VALUE 'v'.
       01 A-83 PIC X(1) VALUE 'n'.
       01 B-83 PIC X(3) VALUE 'n>b'.
       01 A-84 PIC X(4) VALUE ')upw'.
       01 B-84 PIC X(1) VALUE 'b'.
       01 A-85 PIC X(3) VALUE 'f.*'.
       01 B-85 PIC X(4) VALUE 'f.*t'.
       01 A-86 PIC X(4) VALUE '6&lF'.
       01 B-86 PIC X(1) VALUE 'L'.
       01 A-87 PIC X(3) VALUE 'uzs'.
       01 B-87 PIC X(4) VALUE 'uzsr'.
       01 A-88 PIC X(3) VALUE 'afP'.
       01 B-88 PIC X(3) VALUE 'afP'.
       01 A-89 PIC X(1) VALUE '%'.
       01 B-89 PIC X(1) VALUE 'i'.
       01 A-90 PIC X(2) VALUE 'O_'.
       01 B-90 PIC X(3) VALUE 'O_R'.
       01 A-91 PIC X(1) VALUE 'B'.
       01 B-91 PIC X(1) VALUE 'B'.
       01 A-92 PIC X(1) VALUE '4'.
       01 B-92 PIC X(3) VALUE '4*b'.
       01 A-93 PIC X(1) VALUE 'L'.
       01 B-93 PIC X(3) VALUE 'SoH'.
       01 A-94 PIC X(3) VALUE 'BGL'.
       01 B-94 PIC X(2) VALUE 'BG'.
       01 A-95 PIC X(4) VALUE 'JgWd'.
       01 B-95 PIC X(2) VALUE 'Jg'.
       01 A-96 PIC X(2) VALUE 'WZ'.
       01 B-96 PIC X(4) VALUE 'Nk9a'.
       01 A-97 PIC X(3) VALUE 'YYm'.
       01 B-97 PIC X(1) VALUE 'Y'.
       01 A-98 PIC X(4) VALUE 'GQ,r'.
       01 B-98 PIC X(1) VALUE 'G'.
       01 A-99 PIC X(3) VALUE 'uKu'.
       01 B-99 PIC X(1) VALUE ')'.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KORD02'.
      *TEST ORD0101
           IF A-0 < B-0 DISPLAY 'ORD0101 <' ELSE
           IF A-0 > B-0 DISPLAY 'ORD0101 >' ELSE
           DISPLAY 'ORD0101 =' END-IF END-IF.
      *TEST ORD0102
           IF A-1 < B-1 DISPLAY 'ORD0102 <' ELSE
           IF A-1 > B-1 DISPLAY 'ORD0102 >' ELSE
           DISPLAY 'ORD0102 =' END-IF END-IF.
      *TEST ORD0103
           IF A-2 < B-2 DISPLAY 'ORD0103 <' ELSE
           IF A-2 > B-2 DISPLAY 'ORD0103 >' ELSE
           DISPLAY 'ORD0103 =' END-IF END-IF.
      *TEST ORD0104
           IF A-3 < B-3 DISPLAY 'ORD0104 <' ELSE
           IF A-3 > B-3 DISPLAY 'ORD0104 >' ELSE
           DISPLAY 'ORD0104 =' END-IF END-IF.
      *TEST ORD0105
           IF A-4 < B-4 DISPLAY 'ORD0105 <' ELSE
           IF A-4 > B-4 DISPLAY 'ORD0105 >' ELSE
           DISPLAY 'ORD0105 =' END-IF END-IF.
      *TEST ORD0106
           IF A-5 < B-5 DISPLAY 'ORD0106 <' ELSE
           IF A-5 > B-5 DISPLAY 'ORD0106 >' ELSE
           DISPLAY 'ORD0106 =' END-IF END-IF.
      *TEST ORD0107
           IF A-6 < B-6 DISPLAY 'ORD0107 <' ELSE
           IF A-6 > B-6 DISPLAY 'ORD0107 >' ELSE
           DISPLAY 'ORD0107 =' END-IF END-IF.
      *TEST ORD0108
           IF A-7 < B-7 DISPLAY 'ORD0108 <' ELSE
           IF A-7 > B-7 DISPLAY 'ORD0108 >' ELSE
           DISPLAY 'ORD0108 =' END-IF END-IF.
      *TEST ORD0109
           IF A-8 < B-8 DISPLAY 'ORD0109 <' ELSE
           IF A-8 > B-8 DISPLAY 'ORD0109 >' ELSE
           DISPLAY 'ORD0109 =' END-IF END-IF.
      *TEST ORD0110
           IF A-9 < B-9 DISPLAY 'ORD0110 <' ELSE
           IF A-9 > B-9 DISPLAY 'ORD0110 >' ELSE
           DISPLAY 'ORD0110 =' END-IF END-IF.
      *TEST ORD0111
           IF A-10 < B-10 DISPLAY 'ORD0111 <' ELSE
           IF A-10 > B-10 DISPLAY 'ORD0111 >' ELSE
           DISPLAY 'ORD0111 =' END-IF END-IF.
      *TEST ORD0112
           IF A-11 < B-11 DISPLAY 'ORD0112 <' ELSE
           IF A-11 > B-11 DISPLAY 'ORD0112 >' ELSE
           DISPLAY 'ORD0112 =' END-IF END-IF.
      *TEST ORD0113
           IF A-12 < B-12 DISPLAY 'ORD0113 <' ELSE
           IF A-12 > B-12 DISPLAY 'ORD0113 >' ELSE
           DISPLAY 'ORD0113 =' END-IF END-IF.
      *TEST ORD0114
           IF A-13 < B-13 DISPLAY 'ORD0114 <' ELSE
           IF A-13 > B-13 DISPLAY 'ORD0114 >' ELSE
           DISPLAY 'ORD0114 =' END-IF END-IF.
      *TEST ORD0115
           IF A-14 < B-14 DISPLAY 'ORD0115 <' ELSE
           IF A-14 > B-14 DISPLAY 'ORD0115 >' ELSE
           DISPLAY 'ORD0115 =' END-IF END-IF.
      *TEST ORD0116
           IF A-15 < B-15 DISPLAY 'ORD0116 <' ELSE
           IF A-15 > B-15 DISPLAY 'ORD0116 >' ELSE
           DISPLAY 'ORD0116 =' END-IF END-IF.
      *TEST ORD0117
           IF A-16 < B-16 DISPLAY 'ORD0117 <' ELSE
           IF A-16 > B-16 DISPLAY 'ORD0117 >' ELSE
           DISPLAY 'ORD0117 =' END-IF END-IF.
      *TEST ORD0118
           IF A-17 < B-17 DISPLAY 'ORD0118 <' ELSE
           IF A-17 > B-17 DISPLAY 'ORD0118 >' ELSE
           DISPLAY 'ORD0118 =' END-IF END-IF.
      *TEST ORD0119
           IF A-18 < B-18 DISPLAY 'ORD0119 <' ELSE
           IF A-18 > B-18 DISPLAY 'ORD0119 >' ELSE
           DISPLAY 'ORD0119 =' END-IF END-IF.
      *TEST ORD0120
           IF A-19 < B-19 DISPLAY 'ORD0120 <' ELSE
           IF A-19 > B-19 DISPLAY 'ORD0120 >' ELSE
           DISPLAY 'ORD0120 =' END-IF END-IF.
      *TEST ORD0121
           IF A-20 < B-20 DISPLAY 'ORD0121 <' ELSE
           IF A-20 > B-20 DISPLAY 'ORD0121 >' ELSE
           DISPLAY 'ORD0121 =' END-IF END-IF.
      *TEST ORD0122
           IF A-21 < B-21 DISPLAY 'ORD0122 <' ELSE
           IF A-21 > B-21 DISPLAY 'ORD0122 >' ELSE
           DISPLAY 'ORD0122 =' END-IF END-IF.
      *TEST ORD0123
           IF A-22 < B-22 DISPLAY 'ORD0123 <' ELSE
           IF A-22 > B-22 DISPLAY 'ORD0123 >' ELSE
           DISPLAY 'ORD0123 =' END-IF END-IF.
      *TEST ORD0124
           IF A-23 < B-23 DISPLAY 'ORD0124 <' ELSE
           IF A-23 > B-23 DISPLAY 'ORD0124 >' ELSE
           DISPLAY 'ORD0124 =' END-IF END-IF.
      *TEST ORD0125
           IF A-24 < B-24 DISPLAY 'ORD0125 <' ELSE
           IF A-24 > B-24 DISPLAY 'ORD0125 >' ELSE
           DISPLAY 'ORD0125 =' END-IF END-IF.
      *TEST ORD0126
           IF A-25 < B-25 DISPLAY 'ORD0126 <' ELSE
           IF A-25 > B-25 DISPLAY 'ORD0126 >' ELSE
           DISPLAY 'ORD0126 =' END-IF END-IF.
      *TEST ORD0127
           IF A-26 < B-26 DISPLAY 'ORD0127 <' ELSE
           IF A-26 > B-26 DISPLAY 'ORD0127 >' ELSE
           DISPLAY 'ORD0127 =' END-IF END-IF.
      *TEST ORD0128
           IF A-27 < B-27 DISPLAY 'ORD0128 <' ELSE
           IF A-27 > B-27 DISPLAY 'ORD0128 >' ELSE
           DISPLAY 'ORD0128 =' END-IF END-IF.
      *TEST ORD0129
           IF A-28 < B-28 DISPLAY 'ORD0129 <' ELSE
           IF A-28 > B-28 DISPLAY 'ORD0129 >' ELSE
           DISPLAY 'ORD0129 =' END-IF END-IF.
      *TEST ORD0130
           IF A-29 < B-29 DISPLAY 'ORD0130 <' ELSE
           IF A-29 > B-29 DISPLAY 'ORD0130 >' ELSE
           DISPLAY 'ORD0130 =' END-IF END-IF.
      *TEST ORD0131
           IF A-30 < B-30 DISPLAY 'ORD0131 <' ELSE
           IF A-30 > B-30 DISPLAY 'ORD0131 >' ELSE
           DISPLAY 'ORD0131 =' END-IF END-IF.
      *TEST ORD0132
           IF A-31 < B-31 DISPLAY 'ORD0132 <' ELSE
           IF A-31 > B-31 DISPLAY 'ORD0132 >' ELSE
           DISPLAY 'ORD0132 =' END-IF END-IF.
      *TEST ORD0133
           IF A-32 < B-32 DISPLAY 'ORD0133 <' ELSE
           IF A-32 > B-32 DISPLAY 'ORD0133 >' ELSE
           DISPLAY 'ORD0133 =' END-IF END-IF.
      *TEST ORD0134
           IF A-33 < B-33 DISPLAY 'ORD0134 <' ELSE
           IF A-33 > B-33 DISPLAY 'ORD0134 >' ELSE
           DISPLAY 'ORD0134 =' END-IF END-IF.
      *TEST ORD0135
           IF A-34 < B-34 DISPLAY 'ORD0135 <' ELSE
           IF A-34 > B-34 DISPLAY 'ORD0135 >' ELSE
           DISPLAY 'ORD0135 =' END-IF END-IF.
      *TEST ORD0136
           IF A-35 < B-35 DISPLAY 'ORD0136 <' ELSE
           IF A-35 > B-35 DISPLAY 'ORD0136 >' ELSE
           DISPLAY 'ORD0136 =' END-IF END-IF.
      *TEST ORD0137
           IF A-36 < B-36 DISPLAY 'ORD0137 <' ELSE
           IF A-36 > B-36 DISPLAY 'ORD0137 >' ELSE
           DISPLAY 'ORD0137 =' END-IF END-IF.
      *TEST ORD0138
           IF A-37 < B-37 DISPLAY 'ORD0138 <' ELSE
           IF A-37 > B-37 DISPLAY 'ORD0138 >' ELSE
           DISPLAY 'ORD0138 =' END-IF END-IF.
      *TEST ORD0139
           IF A-38 < B-38 DISPLAY 'ORD0139 <' ELSE
           IF A-38 > B-38 DISPLAY 'ORD0139 >' ELSE
           DISPLAY 'ORD0139 =' END-IF END-IF.
      *TEST ORD0140
           IF A-39 < B-39 DISPLAY 'ORD0140 <' ELSE
           IF A-39 > B-39 DISPLAY 'ORD0140 >' ELSE
           DISPLAY 'ORD0140 =' END-IF END-IF.
      *TEST ORD0141
           IF A-40 < B-40 DISPLAY 'ORD0141 <' ELSE
           IF A-40 > B-40 DISPLAY 'ORD0141 >' ELSE
           DISPLAY 'ORD0141 =' END-IF END-IF.
      *TEST ORD0142
           IF A-41 < B-41 DISPLAY 'ORD0142 <' ELSE
           IF A-41 > B-41 DISPLAY 'ORD0142 >' ELSE
           DISPLAY 'ORD0142 =' END-IF END-IF.
      *TEST ORD0143
           IF A-42 < B-42 DISPLAY 'ORD0143 <' ELSE
           IF A-42 > B-42 DISPLAY 'ORD0143 >' ELSE
           DISPLAY 'ORD0143 =' END-IF END-IF.
      *TEST ORD0144
           IF A-43 < B-43 DISPLAY 'ORD0144 <' ELSE
           IF A-43 > B-43 DISPLAY 'ORD0144 >' ELSE
           DISPLAY 'ORD0144 =' END-IF END-IF.
      *TEST ORD0145
           IF A-44 < B-44 DISPLAY 'ORD0145 <' ELSE
           IF A-44 > B-44 DISPLAY 'ORD0145 >' ELSE
           DISPLAY 'ORD0145 =' END-IF END-IF.
      *TEST ORD0146
           IF A-45 < B-45 DISPLAY 'ORD0146 <' ELSE
           IF A-45 > B-45 DISPLAY 'ORD0146 >' ELSE
           DISPLAY 'ORD0146 =' END-IF END-IF.
      *TEST ORD0147
           IF A-46 < B-46 DISPLAY 'ORD0147 <' ELSE
           IF A-46 > B-46 DISPLAY 'ORD0147 >' ELSE
           DISPLAY 'ORD0147 =' END-IF END-IF.
      *TEST ORD0148
           IF A-47 < B-47 DISPLAY 'ORD0148 <' ELSE
           IF A-47 > B-47 DISPLAY 'ORD0148 >' ELSE
           DISPLAY 'ORD0148 =' END-IF END-IF.
      *TEST ORD0149
           IF A-48 < B-48 DISPLAY 'ORD0149 <' ELSE
           IF A-48 > B-48 DISPLAY 'ORD0149 >' ELSE
           DISPLAY 'ORD0149 =' END-IF END-IF.
      *TEST ORD0150
           IF A-49 < B-49 DISPLAY 'ORD0150 <' ELSE
           IF A-49 > B-49 DISPLAY 'ORD0150 >' ELSE
           DISPLAY 'ORD0150 =' END-IF END-IF.
      *TEST ORD0151
           IF A-50 < B-50 DISPLAY 'ORD0151 <' ELSE
           IF A-50 > B-50 DISPLAY 'ORD0151 >' ELSE
           DISPLAY 'ORD0151 =' END-IF END-IF.
      *TEST ORD0152
           IF A-51 < B-51 DISPLAY 'ORD0152 <' ELSE
           IF A-51 > B-51 DISPLAY 'ORD0152 >' ELSE
           DISPLAY 'ORD0152 =' END-IF END-IF.
      *TEST ORD0153
           IF A-52 < B-52 DISPLAY 'ORD0153 <' ELSE
           IF A-52 > B-52 DISPLAY 'ORD0153 >' ELSE
           DISPLAY 'ORD0153 =' END-IF END-IF.
      *TEST ORD0154
           IF A-53 < B-53 DISPLAY 'ORD0154 <' ELSE
           IF A-53 > B-53 DISPLAY 'ORD0154 >' ELSE
           DISPLAY 'ORD0154 =' END-IF END-IF.
      *TEST ORD0155
           IF A-54 < B-54 DISPLAY 'ORD0155 <' ELSE
           IF A-54 > B-54 DISPLAY 'ORD0155 >' ELSE
           DISPLAY 'ORD0155 =' END-IF END-IF.
      *TEST ORD0156
           IF A-55 < B-55 DISPLAY 'ORD0156 <' ELSE
           IF A-55 > B-55 DISPLAY 'ORD0156 >' ELSE
           DISPLAY 'ORD0156 =' END-IF END-IF.
      *TEST ORD0157
           IF A-56 < B-56 DISPLAY 'ORD0157 <' ELSE
           IF A-56 > B-56 DISPLAY 'ORD0157 >' ELSE
           DISPLAY 'ORD0157 =' END-IF END-IF.
      *TEST ORD0158
           IF A-57 < B-57 DISPLAY 'ORD0158 <' ELSE
           IF A-57 > B-57 DISPLAY 'ORD0158 >' ELSE
           DISPLAY 'ORD0158 =' END-IF END-IF.
      *TEST ORD0159
           IF A-58 < B-58 DISPLAY 'ORD0159 <' ELSE
           IF A-58 > B-58 DISPLAY 'ORD0159 >' ELSE
           DISPLAY 'ORD0159 =' END-IF END-IF.
      *TEST ORD0160
           IF A-59 < B-59 DISPLAY 'ORD0160 <' ELSE
           IF A-59 > B-59 DISPLAY 'ORD0160 >' ELSE
           DISPLAY 'ORD0160 =' END-IF END-IF.
      *TEST ORD0161
           IF A-60 < B-60 DISPLAY 'ORD0161 <' ELSE
           IF A-60 > B-60 DISPLAY 'ORD0161 >' ELSE
           DISPLAY 'ORD0161 =' END-IF END-IF.
      *TEST ORD0162
           IF A-61 < B-61 DISPLAY 'ORD0162 <' ELSE
           IF A-61 > B-61 DISPLAY 'ORD0162 >' ELSE
           DISPLAY 'ORD0162 =' END-IF END-IF.
      *TEST ORD0163
           IF A-62 < B-62 DISPLAY 'ORD0163 <' ELSE
           IF A-62 > B-62 DISPLAY 'ORD0163 >' ELSE
           DISPLAY 'ORD0163 =' END-IF END-IF.
      *TEST ORD0164
           IF A-63 < B-63 DISPLAY 'ORD0164 <' ELSE
           IF A-63 > B-63 DISPLAY 'ORD0164 >' ELSE
           DISPLAY 'ORD0164 =' END-IF END-IF.
      *TEST ORD0165
           IF A-64 < B-64 DISPLAY 'ORD0165 <' ELSE
           IF A-64 > B-64 DISPLAY 'ORD0165 >' ELSE
           DISPLAY 'ORD0165 =' END-IF END-IF.
      *TEST ORD0166
           IF A-65 < B-65 DISPLAY 'ORD0166 <' ELSE
           IF A-65 > B-65 DISPLAY 'ORD0166 >' ELSE
           DISPLAY 'ORD0166 =' END-IF END-IF.
      *TEST ORD0167
           IF A-66 < B-66 DISPLAY 'ORD0167 <' ELSE
           IF A-66 > B-66 DISPLAY 'ORD0167 >' ELSE
           DISPLAY 'ORD0167 =' END-IF END-IF.
      *TEST ORD0168
           IF A-67 < B-67 DISPLAY 'ORD0168 <' ELSE
           IF A-67 > B-67 DISPLAY 'ORD0168 >' ELSE
           DISPLAY 'ORD0168 =' END-IF END-IF.
      *TEST ORD0169
           IF A-68 < B-68 DISPLAY 'ORD0169 <' ELSE
           IF A-68 > B-68 DISPLAY 'ORD0169 >' ELSE
           DISPLAY 'ORD0169 =' END-IF END-IF.
      *TEST ORD0170
           IF A-69 < B-69 DISPLAY 'ORD0170 <' ELSE
           IF A-69 > B-69 DISPLAY 'ORD0170 >' ELSE
           DISPLAY 'ORD0170 =' END-IF END-IF.
      *TEST ORD0171
           IF A-70 < B-70 DISPLAY 'ORD0171 <' ELSE
           IF A-70 > B-70 DISPLAY 'ORD0171 >' ELSE
           DISPLAY 'ORD0171 =' END-IF END-IF.
      *TEST ORD0172
           IF A-71 < B-71 DISPLAY 'ORD0172 <' ELSE
           IF A-71 > B-71 DISPLAY 'ORD0172 >' ELSE
           DISPLAY 'ORD0172 =' END-IF END-IF.
      *TEST ORD0173
           IF A-72 < B-72 DISPLAY 'ORD0173 <' ELSE
           IF A-72 > B-72 DISPLAY 'ORD0173 >' ELSE
           DISPLAY 'ORD0173 =' END-IF END-IF.
      *TEST ORD0174
           IF A-73 < B-73 DISPLAY 'ORD0174 <' ELSE
           IF A-73 > B-73 DISPLAY 'ORD0174 >' ELSE
           DISPLAY 'ORD0174 =' END-IF END-IF.
      *TEST ORD0175
           IF A-74 < B-74 DISPLAY 'ORD0175 <' ELSE
           IF A-74 > B-74 DISPLAY 'ORD0175 >' ELSE
           DISPLAY 'ORD0175 =' END-IF END-IF.
      *TEST ORD0176
           IF A-75 < B-75 DISPLAY 'ORD0176 <' ELSE
           IF A-75 > B-75 DISPLAY 'ORD0176 >' ELSE
           DISPLAY 'ORD0176 =' END-IF END-IF.
      *TEST ORD0177
           IF A-76 < B-76 DISPLAY 'ORD0177 <' ELSE
           IF A-76 > B-76 DISPLAY 'ORD0177 >' ELSE
           DISPLAY 'ORD0177 =' END-IF END-IF.
      *TEST ORD0178
           IF A-77 < B-77 DISPLAY 'ORD0178 <' ELSE
           IF A-77 > B-77 DISPLAY 'ORD0178 >' ELSE
           DISPLAY 'ORD0178 =' END-IF END-IF.
      *TEST ORD0179
           IF A-78 < B-78 DISPLAY 'ORD0179 <' ELSE
           IF A-78 > B-78 DISPLAY 'ORD0179 >' ELSE
           DISPLAY 'ORD0179 =' END-IF END-IF.
      *TEST ORD0180
           IF A-79 < B-79 DISPLAY 'ORD0180 <' ELSE
           IF A-79 > B-79 DISPLAY 'ORD0180 >' ELSE
           DISPLAY 'ORD0180 =' END-IF END-IF.
      *TEST ORD0181
           IF A-80 < B-80 DISPLAY 'ORD0181 <' ELSE
           IF A-80 > B-80 DISPLAY 'ORD0181 >' ELSE
           DISPLAY 'ORD0181 =' END-IF END-IF.
      *TEST ORD0182
           IF A-81 < B-81 DISPLAY 'ORD0182 <' ELSE
           IF A-81 > B-81 DISPLAY 'ORD0182 >' ELSE
           DISPLAY 'ORD0182 =' END-IF END-IF.
      *TEST ORD0183
           IF A-82 < B-82 DISPLAY 'ORD0183 <' ELSE
           IF A-82 > B-82 DISPLAY 'ORD0183 >' ELSE
           DISPLAY 'ORD0183 =' END-IF END-IF.
      *TEST ORD0184
           IF A-83 < B-83 DISPLAY 'ORD0184 <' ELSE
           IF A-83 > B-83 DISPLAY 'ORD0184 >' ELSE
           DISPLAY 'ORD0184 =' END-IF END-IF.
      *TEST ORD0185
           IF A-84 < B-84 DISPLAY 'ORD0185 <' ELSE
           IF A-84 > B-84 DISPLAY 'ORD0185 >' ELSE
           DISPLAY 'ORD0185 =' END-IF END-IF.
      *TEST ORD0186
           IF A-85 < B-85 DISPLAY 'ORD0186 <' ELSE
           IF A-85 > B-85 DISPLAY 'ORD0186 >' ELSE
           DISPLAY 'ORD0186 =' END-IF END-IF.
      *TEST ORD0187
           IF A-86 < B-86 DISPLAY 'ORD0187 <' ELSE
           IF A-86 > B-86 DISPLAY 'ORD0187 >' ELSE
           DISPLAY 'ORD0187 =' END-IF END-IF.
      *TEST ORD0188
           IF A-87 < B-87 DISPLAY 'ORD0188 <' ELSE
           IF A-87 > B-87 DISPLAY 'ORD0188 >' ELSE
           DISPLAY 'ORD0188 =' END-IF END-IF.
      *TEST ORD0189
           IF A-88 < B-88 DISPLAY 'ORD0189 <' ELSE
           IF A-88 > B-88 DISPLAY 'ORD0189 >' ELSE
           DISPLAY 'ORD0189 =' END-IF END-IF.
      *TEST ORD0190
           IF A-89 < B-89 DISPLAY 'ORD0190 <' ELSE
           IF A-89 > B-89 DISPLAY 'ORD0190 >' ELSE
           DISPLAY 'ORD0190 =' END-IF END-IF.
      *TEST ORD0191
           IF A-90 < B-90 DISPLAY 'ORD0191 <' ELSE
           IF A-90 > B-90 DISPLAY 'ORD0191 >' ELSE
           DISPLAY 'ORD0191 =' END-IF END-IF.
      *TEST ORD0192
           IF A-91 < B-91 DISPLAY 'ORD0192 <' ELSE
           IF A-91 > B-91 DISPLAY 'ORD0192 >' ELSE
           DISPLAY 'ORD0192 =' END-IF END-IF.
      *TEST ORD0193
           IF A-92 < B-92 DISPLAY 'ORD0193 <' ELSE
           IF A-92 > B-92 DISPLAY 'ORD0193 >' ELSE
           DISPLAY 'ORD0193 =' END-IF END-IF.
      *TEST ORD0194
           IF A-93 < B-93 DISPLAY 'ORD0194 <' ELSE
           IF A-93 > B-93 DISPLAY 'ORD0194 >' ELSE
           DISPLAY 'ORD0194 =' END-IF END-IF.
      *TEST ORD0195
           IF A-94 < B-94 DISPLAY 'ORD0195 <' ELSE
           IF A-94 > B-94 DISPLAY 'ORD0195 >' ELSE
           DISPLAY 'ORD0195 =' END-IF END-IF.
      *TEST ORD0196
           IF A-95 < B-95 DISPLAY 'ORD0196 <' ELSE
           IF A-95 > B-95 DISPLAY 'ORD0196 >' ELSE
           DISPLAY 'ORD0196 =' END-IF END-IF.
      *TEST ORD0197
           IF A-96 < B-96 DISPLAY 'ORD0197 <' ELSE
           IF A-96 > B-96 DISPLAY 'ORD0197 >' ELSE
           DISPLAY 'ORD0197 =' END-IF END-IF.
      *TEST ORD0198
           IF A-97 < B-97 DISPLAY 'ORD0198 <' ELSE
           IF A-97 > B-97 DISPLAY 'ORD0198 >' ELSE
           DISPLAY 'ORD0198 =' END-IF END-IF.
      *TEST ORD0199
           IF A-98 < B-98 DISPLAY 'ORD0199 <' ELSE
           IF A-98 > B-98 DISPLAY 'ORD0199 >' ELSE
           DISPLAY 'ORD0199 =' END-IF END-IF.
      *TEST ORD0200
           IF A-99 < B-99 DISPLAY 'ORD0200 <' ELSE
           IF A-99 > B-99 DISPLAY 'ORD0200 >' ELSE
           DISPLAY 'ORD0200 =' END-IF END-IF.
      *ENDTESTS
           DISPLAY '*END KORD02'
           STOP RUN.
