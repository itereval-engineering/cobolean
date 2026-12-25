       IDENTIFICATION DIVISION.
       PROGRAM-ID. KVSM04.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FV ASSIGN TO FICV4 ORGANIZATION IS INDEXED
           ACCESS IS DYNAMIC RECORD KEY IS CV FILE STATUS IS SV.
       DATA DIVISION.
       FILE SECTION.
       FD FV.
       01 EV.
           05 CV PIC X(3).
           05 MV PIC S9(5)V9(2) COMP-3.
           05 TV PIC X(6).
       WORKING-STORAGE SECTION.
       01 SV PIC XX.
       01 ZV PIC S9(5)V9(2) SIGN LEADING SEPARATE.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KVSM04'.
           OPEN OUTPUT FV.
           DISPLAY 'VSM0136 ' SV.
           MOVE 'WBW' TO CV.
           MOVE 85781.64 TO MV.
           MOVE ' en)BO' TO TV.
           WRITE EV.
           DISPLAY 'VSM0137 ' SV.
           MOVE 'BYW' TO CV.
           MOVE 88956.87 TO MV.
           MOVE '0.(Nv=' TO TV.
           WRITE EV.
           DISPLAY 'VSM0138 ' SV.
           MOVE 'ZFY' TO CV.
           MOVE 20964.47 TO MV.
           MOVE 'SCxhEK' TO TV.
           WRITE EV.
           DISPLAY 'VSM0139 ' SV.
           CLOSE FV.
           OPEN I-O FV.
           DISPLAY 'VSM0140 ' SV.
           MOVE 'WEW' TO CV.
           MOVE 5.19 TO MV.
           MOVE 'ePQ&%w' TO TV.
           WRITE EV.
           DISPLAY 'VSM0141 ' SV.
           MOVE 'XEE' TO CV.
           MOVE -97777.88 TO MV.
           MOVE 'N1yM%I' TO TV.
           WRITE EV.
           DISPLAY 'VSM0142 ' SV.
           MOVE 'ZBC' TO CV.
           MOVE 0.73 TO MV.
           MOVE 'Ffyeo*' TO TV.
           WRITE EV.
           DISPLAY 'VSM0143 ' SV.
           MOVE 'ZFY' TO CV.
           MOVE 0.05 TO MV.
           MOVE '?Wg,*F' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0144 ' SV.
           MOVE 'YEC' TO CV.
           DELETE FV.
           DISPLAY 'VSM0145 ' SV.
           MOVE 'ABC' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0146 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0146 ' SV END-IF.
           MOVE 'XXC' TO CV.
           MOVE 44463.53 TO MV.
           MOVE 'I>0h9L' TO TV.
           WRITE EV.
           DISPLAY 'VSM0147 ' SV.
           MOVE 'XEE' TO CV.
           MOVE -0.04 TO MV.
           MOVE 'QdSl.F' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0148 ' SV.
           MOVE 'ZFY' TO CV.
           MOVE -51447.42 TO MV.
           MOVE 'moohSW' TO TV.
           WRITE EV.
           DISPLAY 'VSM0149 ' SV.
           MOVE 'YEC' TO CV.
           START FV KEY IS >= CV.
           DISPLAY 'VSM0150 ' SV.
           MOVE 'WXC' TO CV.
           DELETE FV.
           DISPLAY 'VSM0151 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0152 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0152 ' SV END-IF.
           MOVE 'BYW' TO CV.
           START FV KEY IS NOT < CV.
           DISPLAY 'VSM0153 ' SV.
           MOVE 'WXC' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0154 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0154 ' SV END-IF.
           MOVE 'ABC' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0155 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0155 ' SV END-IF.
           MOVE 'XXC' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0156 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0156 ' SV END-IF.
           MOVE 'ZBC' TO CV.
           MOVE 49904.42 TO MV.
           MOVE 'i9P5QU' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0157 ' SV.
           MOVE 'CBW' TO CV.
           MOVE -491.45 TO MV.
           MOVE 'i4Pl6p' TO TV.
           WRITE EV.
           DISPLAY 'VSM0158 ' SV.
           MOVE 'YYB' TO CV.
           MOVE 42146.12 TO MV.
           MOVE 'BQ_<K2' TO TV.
           WRITE EV.
           DISPLAY 'VSM0159 ' SV.
           MOVE 'FCB' TO CV.
           DELETE FV.
           DISPLAY 'VSM0160 ' SV.
           MOVE 'ZFY' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0161 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0161 ' SV END-IF.
           MOVE 'BCD' TO CV.
           MOVE -21.82 TO MV.
           MOVE 'LRFxD&' TO TV.
           WRITE EV.
           DISPLAY 'VSM0162 ' SV.
           MOVE 'CBW' TO CV.
           START FV KEY IS = CV.
           DISPLAY 'VSM0163 ' SV.
           MOVE 'ZBC' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0164 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0164 ' SV END-IF.
           MOVE 'WEW' TO CV.
           MOVE 0.04 TO MV.
           MOVE '8E0/i&' TO TV.
           WRITE EV.
           DISPLAY 'VSM0165 ' SV.
           MOVE 'YEC' TO CV.
           MOVE 0.08 TO MV.
           MOVE 'c.W66,' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0166 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0167 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0167 ' SV END-IF.
           MOVE 'ABC' TO CV.
           MOVE 7.44 TO MV.
           MOVE 'F%+>KX' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0168 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0169 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0169 ' SV END-IF.
           MOVE 'XEE' TO CV.
           MOVE -10000.00 TO MV.
           MOVE 'toebk>' TO TV.
           WRITE EV.
           DISPLAY 'VSM0170 ' SV.
           MOVE 'FCB' TO CV.
           START FV KEY IS = CV.
           DISPLAY 'VSM0171 ' SV.
           MOVE 'CBW' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0172 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0172 ' SV END-IF.
           CLOSE FV.
           OPEN INPUT FV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0173 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0173 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0174 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0174 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0175 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0175 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0176 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0176 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0177 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0177 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0178 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0178 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0179 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0179 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0180 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0180 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0181 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0181 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0182 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0182 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0183 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0183 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0184 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0184 ' SV END-IF.
           CLOSE FV.
           DISPLAY 'VSM0185 ' SV.
           DISPLAY '*END KVSM04'
           STOP RUN.
