       IDENTIFICATION DIVISION.
       PROGRAM-ID. KVSM06.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FV ASSIGN TO FICV6 ORGANIZATION IS INDEXED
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
           DISPLAY '*START KVSM06'.
           OPEN OUTPUT FV.
           DISPLAY 'VSM0236 ' SV.
           MOVE 'xbY' TO CV.
           MOVE -21732.87 TO MV.
           MOVE '_P4gQa' TO TV.
           WRITE EV.
           DISPLAY 'VSM0237 ' SV.
           MOVE 'X8A' TO CV.
           MOVE 3008.13 TO MV.
           MOVE '3FAd_<' TO TV.
           WRITE EV.
           DISPLAY 'VSM0238 ' SV.
           MOVE '-Ax' TO CV.
           MOVE -80463.88 TO MV.
           MOVE 'h /8(M' TO TV.
           WRITE EV.
           DISPLAY 'VSM0239 ' SV.
           CLOSE FV.
           OPEN I-O FV.
           DISPLAY 'VSM0240 ' SV.
           MOVE 'CC-' TO CV.
           MOVE -99999.99 TO MV.
           MOVE 'Qrj1o0' TO TV.
           WRITE EV.
           DISPLAY 'VSM0241 ' SV.
           MOVE 'Z*z' TO CV.
           MOVE 0.00 TO MV.
           MOVE 'hY<?U?' TO TV.
           WRITE EV.
           DISPLAY 'VSM0242 ' SV.
           MOVE 'aa0' TO CV.
           MOVE -50279.29 TO MV.
           MOVE '7BoKp_' TO TV.
           WRITE EV.
           DISPLAY 'VSM0243 ' SV.
           MOVE '-X8' TO CV.
           MOVE 22097.67 TO MV.
           MOVE '*)4)>d' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0244 ' SV.
           MOVE 'aCZ' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0245 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0245 ' SV END-IF.
           MOVE 'Z*z' TO CV.
           MOVE -87160.03 TO MV.
           MOVE ' H_ELA' TO TV.
           WRITE EV.
           DISPLAY 'VSM0246 ' SV.
           MOVE 'X8A' TO CV.
           MOVE 373.04 TO MV.
           MOVE 'Vf pv%' TO TV.
           WRITE EV.
           DISPLAY 'VSM0247 ' SV.
           MOVE 'aa0' TO CV.
           MOVE 17984.78 TO MV.
           MOVE 'zLt7;3' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0248 ' SV.
           MOVE '-X8' TO CV.
           MOVE 99999.99 TO MV.
           MOVE '=DrW;N' TO TV.
           WRITE EV.
           DISPLAY 'VSM0249 ' SV.
           MOVE 'Yca' TO CV.
           DELETE FV.
           DISPLAY 'VSM0250 ' SV.
           MOVE '*B0' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0251 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0251 ' SV END-IF.
           MOVE 'Z*z' TO CV.
           DELETE FV.
           DISPLAY 'VSM0252 ' SV.
           MOVE '8*b' TO CV.
           MOVE -17904.76 TO MV.
           MOVE '%T>687' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0253 ' SV.
           MOVE 'xbB' TO CV.
           DELETE FV.
           DISPLAY 'VSM0254 ' SV.
           MOVE '1yy' TO CV.
           MOVE -14094.39 TO MV.
           MOVE 'YBq5T>' TO TV.
           WRITE EV.
           DISPLAY 'VSM0255 ' SV.
           MOVE 'aa0' TO CV.
           DELETE FV.
           DISPLAY 'VSM0256 ' SV.
           MOVE 'Z*z' TO CV.
           MOVE 10000.00 TO MV.
           MOVE '>jn=&q' TO TV.
           WRITE EV.
           DISPLAY 'VSM0257 ' SV.
           MOVE '1yy' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0258 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0258 ' SV END-IF.
           MOVE 'aCZ' TO CV.
           MOVE 99999.99 TO MV.
           MOVE '+:PGu ' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0259 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0260 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0260 ' SV END-IF.
           MOVE 'Z*z' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0261 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0261 ' SV END-IF.
           CLOSE FV.
           OPEN INPUT FV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0262 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0262 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0263 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0263 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0264 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0264 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0265 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0265 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0266 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0266 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0267 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0267 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0268 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0268 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0269 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0269 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0270 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0270 ' SV END-IF.
           CLOSE FV.
           DISPLAY 'VSM0271 ' SV.
           DISPLAY '*END KVSM06'
           STOP RUN.
