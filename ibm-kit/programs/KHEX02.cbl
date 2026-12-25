       IDENTIFICATION DIVISION.
       PROGRAM-ID. KHEX02.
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
       01 A-0 PIC X VALUE 's'.
       01 G-0 PIC X.
       01 A-1 PIC X VALUE 'h'.
       01 G-1 PIC X.
       01 A-2 PIC X VALUE 'f'.
       01 G-2 PIC X.
       01 A-3 PIC X VALUE X'E4'.
       01 A-4 PIC X VALUE X'84'.
       01 A-5 PIC X VALUE X'C7'.
       01 A-6 PIC X VALUE X'A8'.
       01 A-7 PIC X VALUE X'95'.
       01 A-8 PIC X VALUE X'A3'.
       01 A-9 PIC X VALUE X'F5'.
       01 A-10 PIC X VALUE X'F5'.
       01 A-11 PIC X VALUE X'C4'.
       01 A-12 PIC X VALUE X'E4'.
       01 A-13 PIC X VALUE 'V'.
       01 G-13 PIC X.
       01 A-14 PIC X VALUE X'D5'.
       01 A-15 PIC X VALUE X'F4'.
       01 A-16 PIC X VALUE 'l'.
       01 G-16 PIC X.
       01 A-17 PIC X VALUE ';'.
       01 G-17 PIC X.
       01 A-18 PIC X VALUE X'E3'.
       01 A-19 PIC X VALUE X'C7'.
       01 A-20 PIC X VALUE 'K'.
       01 G-20 PIC X.
       01 A-21 PIC X VALUE X'F5'.
       01 A-22 PIC X VALUE X'E2'.
       01 A-23 PIC X VALUE X'C3'.
       01 A-24 PIC X VALUE X'E5'.
       01 A-25 PIC X VALUE ' '.
       01 G-25 PIC X.
       01 A-26 PIC X VALUE X'89'.
       01 A-27 PIC X VALUE X'A3'.
       01 A-28 PIC X VALUE X'97'.
       01 A-29 PIC X VALUE X'E5'.
       01 A-30 PIC X VALUE X'97'.
       01 A-31 PIC X VALUE X'86'.
       01 A-32 PIC X VALUE 'y'.
       01 G-32 PIC X.
       01 A-33 PIC X VALUE X'C6'.
       01 A-34 PIC X VALUE 'n'.
       01 G-34 PIC X.
       01 A-35 PIC X VALUE '<'.
       01 G-35 PIC X.
       01 A-36 PIC X VALUE '.'.
       01 G-36 PIC X.
       01 A-37 PIC X VALUE X'C3'.
       01 A-38 PIC X VALUE ','.
       01 G-38 PIC X.
       01 A-39 PIC X VALUE '4'.
       01 G-39 PIC X.
       01 A-40 PIC X VALUE 'c'.
       01 G-40 PIC X.
       01 A-41 PIC X VALUE X'89'.
       01 A-42 PIC X VALUE X'F8'.
       01 A-43 PIC X VALUE 'W'.
       01 G-43 PIC X.
       01 A-44 PIC X VALUE X'D2'.
       01 A-45 PIC X VALUE X'E2'.
       01 A-46 PIC X VALUE X'F1'.
       01 A-47 PIC X VALUE X'E4'.
       01 A-48 PIC X VALUE X'C1'.
       01 A-49 PIC X VALUE '-'.
       01 G-49 PIC X.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KHEX02'.
      *TEST HEX0101
           MOVE A-0 TO G-0
           MOVE G-0 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0101' TO HXT
           PERFORM HEXA.
      *TEST HEX0102
           MOVE A-1 TO G-1
           MOVE G-1 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0102' TO HXT
           PERFORM HEXA.
      *TEST HEX0103
           MOVE A-2 TO G-2
           MOVE G-2 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0103' TO HXT
           PERFORM HEXA.
      *TEST HEX0104
           IF A-3 = 'm'
           DISPLAY 'HEX0104 =' ELSE DISPLAY 'HEX0104 N' END-IF
           DISPLAY 'HEX0104 ' A-3.
      *TEST HEX0105
           IF A-4 = 'd'
           DISPLAY 'HEX0105 =' ELSE DISPLAY 'HEX0105 N' END-IF
           DISPLAY 'HEX0105 ' A-4.
      *TEST HEX0106
           IF A-5 = 'D'
           DISPLAY 'HEX0106 =' ELSE DISPLAY 'HEX0106 N' END-IF
           DISPLAY 'HEX0106 ' A-5.
      *TEST HEX0107
           IF A-6 = 'y'
           DISPLAY 'HEX0107 =' ELSE DISPLAY 'HEX0107 N' END-IF
           DISPLAY 'HEX0107 ' A-6.
      *TEST HEX0108
           IF A-7 = 'r'
           DISPLAY 'HEX0108 =' ELSE DISPLAY 'HEX0108 N' END-IF
           DISPLAY 'HEX0108 ' A-7.
      *TEST HEX0109
           IF A-8 = 'q'
           DISPLAY 'HEX0109 =' ELSE DISPLAY 'HEX0109 N' END-IF
           DISPLAY 'HEX0109 ' A-8.
      *TEST HEX0110
           IF A-9 = '5'
           DISPLAY 'HEX0110 =' ELSE DISPLAY 'HEX0110 N' END-IF
           DISPLAY 'HEX0110 ' A-9.
      *TEST HEX0111
           IF A-10 = 'l'
           DISPLAY 'HEX0111 =' ELSE DISPLAY 'HEX0111 N' END-IF
           DISPLAY 'HEX0111 ' A-10.
      *TEST HEX0112
           IF A-11 = 'k'
           DISPLAY 'HEX0112 =' ELSE DISPLAY 'HEX0112 N' END-IF
           DISPLAY 'HEX0112 ' A-11.
      *TEST HEX0113
           IF A-12 = 'd'
           DISPLAY 'HEX0113 =' ELSE DISPLAY 'HEX0113 N' END-IF
           DISPLAY 'HEX0113 ' A-12.
      *TEST HEX0114
           MOVE A-13 TO G-13
           MOVE G-13 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0114' TO HXT
           PERFORM HEXA.
      *TEST HEX0115
           IF A-14 = 'N'
           DISPLAY 'HEX0115 =' ELSE DISPLAY 'HEX0115 N' END-IF
           DISPLAY 'HEX0115 ' A-14.
      *TEST HEX0116
           IF A-15 = '4'
           DISPLAY 'HEX0116 =' ELSE DISPLAY 'HEX0116 N' END-IF
           DISPLAY 'HEX0116 ' A-15.
      *TEST HEX0117
           MOVE A-16 TO G-16
           MOVE G-16 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0117' TO HXT
           PERFORM HEXA.
      *TEST HEX0118
           MOVE A-17 TO G-17
           MOVE G-17 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0118' TO HXT
           PERFORM HEXA.
      *TEST HEX0119
           IF A-18 = 'T'
           DISPLAY 'HEX0119 =' ELSE DISPLAY 'HEX0119 N' END-IF
           DISPLAY 'HEX0119 ' A-18.
      *TEST HEX0120
           IF A-19 = 'G'
           DISPLAY 'HEX0120 =' ELSE DISPLAY 'HEX0120 N' END-IF
           DISPLAY 'HEX0120 ' A-19.
      *TEST HEX0121
           MOVE A-20 TO G-20
           MOVE G-20 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0121' TO HXT
           PERFORM HEXA.
      *TEST HEX0122
           IF A-21 = 'j'
           DISPLAY 'HEX0122 =' ELSE DISPLAY 'HEX0122 N' END-IF
           DISPLAY 'HEX0122 ' A-21.
      *TEST HEX0123
           IF A-22 = '4'
           DISPLAY 'HEX0123 =' ELSE DISPLAY 'HEX0123 N' END-IF
           DISPLAY 'HEX0123 ' A-22.
      *TEST HEX0124
           IF A-23 = 'C'
           DISPLAY 'HEX0124 =' ELSE DISPLAY 'HEX0124 N' END-IF
           DISPLAY 'HEX0124 ' A-23.
      *TEST HEX0125
           IF A-24 = 'k'
           DISPLAY 'HEX0125 =' ELSE DISPLAY 'HEX0125 N' END-IF
           DISPLAY 'HEX0125 ' A-24.
      *TEST HEX0126
           MOVE A-25 TO G-25
           MOVE G-25 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0126' TO HXT
           PERFORM HEXA.
      *TEST HEX0127
           IF A-26 = 'i'
           DISPLAY 'HEX0127 =' ELSE DISPLAY 'HEX0127 N' END-IF
           DISPLAY 'HEX0127 ' A-26.
      *TEST HEX0128
           IF A-27 = 't'
           DISPLAY 'HEX0128 =' ELSE DISPLAY 'HEX0128 N' END-IF
           DISPLAY 'HEX0128 ' A-27.
      *TEST HEX0129
           IF A-28 = 'p'
           DISPLAY 'HEX0129 =' ELSE DISPLAY 'HEX0129 N' END-IF
           DISPLAY 'HEX0129 ' A-28.
      *TEST HEX0130
           IF A-29 = 'i'
           DISPLAY 'HEX0130 =' ELSE DISPLAY 'HEX0130 N' END-IF
           DISPLAY 'HEX0130 ' A-29.
      *TEST HEX0131
           IF A-30 = 'W'
           DISPLAY 'HEX0131 =' ELSE DISPLAY 'HEX0131 N' END-IF
           DISPLAY 'HEX0131 ' A-30.
      *TEST HEX0132
           IF A-31 = 'D'
           DISPLAY 'HEX0132 =' ELSE DISPLAY 'HEX0132 N' END-IF
           DISPLAY 'HEX0132 ' A-31.
      *TEST HEX0133
           MOVE A-32 TO G-32
           MOVE G-32 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0133' TO HXT
           PERFORM HEXA.
      *TEST HEX0134
           IF A-33 = '9'
           DISPLAY 'HEX0134 =' ELSE DISPLAY 'HEX0134 N' END-IF
           DISPLAY 'HEX0134 ' A-33.
      *TEST HEX0135
           MOVE A-34 TO G-34
           MOVE G-34 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0135' TO HXT
           PERFORM HEXA.
      *TEST HEX0136
           MOVE A-35 TO G-35
           MOVE G-35 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0136' TO HXT
           PERFORM HEXA.
      *TEST HEX0137
           MOVE A-36 TO G-36
           MOVE G-36 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0137' TO HXT
           PERFORM HEXA.
      *TEST HEX0138
           IF A-37 = '7'
           DISPLAY 'HEX0138 =' ELSE DISPLAY 'HEX0138 N' END-IF
           DISPLAY 'HEX0138 ' A-37.
      *TEST HEX0139
           MOVE A-38 TO G-38
           MOVE G-38 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0139' TO HXT
           PERFORM HEXA.
      *TEST HEX0140
           MOVE A-39 TO G-39
           MOVE G-39 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0140' TO HXT
           PERFORM HEXA.
      *TEST HEX0141
           MOVE A-40 TO G-40
           MOVE G-40 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0141' TO HXT
           PERFORM HEXA.
      *TEST HEX0142
           IF A-41 = 'v'
           DISPLAY 'HEX0142 =' ELSE DISPLAY 'HEX0142 N' END-IF
           DISPLAY 'HEX0142 ' A-41.
      *TEST HEX0143
           IF A-42 = '8'
           DISPLAY 'HEX0143 =' ELSE DISPLAY 'HEX0143 N' END-IF
           DISPLAY 'HEX0143 ' A-42.
      *TEST HEX0144
           MOVE A-43 TO G-43
           MOVE G-43 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0144' TO HXT
           PERFORM HEXA.
      *TEST HEX0145
           IF A-44 = 'Q'
           DISPLAY 'HEX0145 =' ELSE DISPLAY 'HEX0145 N' END-IF
           DISPLAY 'HEX0145 ' A-44.
      *TEST HEX0146
           IF A-45 = 'q'
           DISPLAY 'HEX0146 =' ELSE DISPLAY 'HEX0146 N' END-IF
           DISPLAY 'HEX0146 ' A-45.
      *TEST HEX0147
           IF A-46 = '1'
           DISPLAY 'HEX0147 =' ELSE DISPLAY 'HEX0147 N' END-IF
           DISPLAY 'HEX0147 ' A-46.
      *TEST HEX0148
           IF A-47 = 'U'
           DISPLAY 'HEX0148 =' ELSE DISPLAY 'HEX0148 N' END-IF
           DISPLAY 'HEX0148 ' A-47.
      *TEST HEX0149
           IF A-48 = 'q'
           DISPLAY 'HEX0149 =' ELSE DISPLAY 'HEX0149 N' END-IF
           DISPLAY 'HEX0149 ' A-48.
      *TEST HEX0150
           MOVE A-49 TO G-49
           MOVE G-49 TO HXI
           MOVE 1 TO HXN
           MOVE 'HEX0150' TO HXT
           PERFORM HEXA.
      *ENDTESTS
           DISPLAY '*END KHEX02'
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
