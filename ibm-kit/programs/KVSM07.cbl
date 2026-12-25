       IDENTIFICATION DIVISION.
       PROGRAM-ID. KVSM07.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FV ASSIGN TO FICV7 ORGANIZATION IS INDEXED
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
           DISPLAY '*START KVSM07'.
           OPEN OUTPUT FV.
           DISPLAY 'VSM0272 ' SV.
           MOVE '9a0' TO CV.
           MOVE -62495.45 TO MV.
           MOVE '(WdF9c' TO TV.
           WRITE EV.
           DISPLAY 'VSM0273 ' SV.
           MOVE 'Ya-' TO CV.
           MOVE 82761.21 TO MV.
           MOVE 'aRXUVO' TO TV.
           WRITE EV.
           DISPLAY 'VSM0274 ' SV.
           MOVE 'ZCZ' TO CV.
           MOVE 10000.00 TO MV.
           MOVE 'QrKo4Z' TO TV.
           WRITE EV.
           DISPLAY 'VSM0275 ' SV.
           CLOSE FV.
           OPEN I-O FV.
           DISPLAY 'VSM0276 ' SV.
           MOVE 'y11' TO CV.
           MOVE 18407.95 TO MV.
           MOVE 'Nm2-_5' TO TV.
           WRITE EV.
           DISPLAY 'VSM0277 ' SV.
           MOVE 'X89' TO CV.
           MOVE 70043.98 TO MV.
           MOVE 'p=B12f' TO TV.
           WRITE EV.
           DISPLAY 'VSM0278 ' SV.
           MOVE 'xXC' TO CV.
           MOVE 94193.64 TO MV.
           MOVE ',qvRiI' TO TV.
           WRITE EV.
           DISPLAY 'VSM0279 ' SV.
           MOVE 'cb0' TO CV.
           DELETE FV.
           DISPLAY 'VSM0280 ' SV.
           MOVE 'X89' TO CV.
           MOVE 59807.87 TO MV.
           MOVE '4KmPwW' TO TV.
           WRITE EV.
           DISPLAY 'VSM0281 ' SV.
           MOVE 'xXC' TO CV.
           MOVE 0.00 TO MV.
           MOVE 'Zhl*K<' TO TV.
           WRITE EV.
           DISPLAY 'VSM0282 ' SV.
           MOVE 'cb0' TO CV.
           DELETE FV.
           DISPLAY 'VSM0283 ' SV.
           MOVE 'c*8' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0284 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0284 ' SV END-IF.
           MOVE 'xXC' TO CV.
           START FV KEY IS >= CV.
           DISPLAY 'VSM0285 ' SV.
           MOVE 'z-Z' TO CV.
           START FV KEY IS >= CV.
           DISPLAY 'VSM0286 ' SV.
           MOVE 'X89' TO CV.
           DELETE FV.
           DISPLAY 'VSM0287 ' SV.
           MOVE 'y11' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0288 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0288 ' SV END-IF.
           MOVE '108' TO CV.
           MOVE 11289.69 TO MV.
           MOVE '6OWO:z' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0289 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0290 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0290 ' SV END-IF.
           MOVE 'B91' TO CV.
           DELETE FV.
           DISPLAY 'VSM0291 ' SV.
           MOVE 'B91' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0292 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0292 ' SV END-IF.
           MOVE '108' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0293 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0293 ' SV END-IF.
           MOVE 'ZCZ' TO CV.
           START FV KEY IS > CV.
           DISPLAY 'VSM0294 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0295 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0295 ' SV END-IF.
           MOVE '108' TO CV.
           DELETE FV.
           DISPLAY 'VSM0296 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0297 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0297 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0298 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0298 ' SV END-IF.
           MOVE 'c*8' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0299 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0299 ' SV END-IF.
           MOVE 'c*8' TO CV.
           DELETE FV.
           DISPLAY 'VSM0300 ' SV.
           MOVE '-A0' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0301 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0301 ' SV END-IF.
           MOVE 'z-Z' TO CV.
           MOVE 96437.65 TO MV.
           MOVE 'K0i8Yq' TO TV.
           WRITE EV.
           DISPLAY 'VSM0302 ' SV.
           MOVE 'B91' TO CV.
           MOVE 0.08 TO MV.
           MOVE '9rU*Y)' TO TV.
           WRITE EV.
           DISPLAY 'VSM0303 ' SV.
           MOVE '8Yb' TO CV.
           START FV KEY IS = CV.
           DISPLAY 'VSM0304 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0305 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0305 ' SV END-IF.
           MOVE '9a0' TO CV.
           START FV KEY IS > CV.
           DISPLAY 'VSM0306 ' SV.
           MOVE 'c*8' TO CV.
           MOVE -99999.99 TO MV.
           MOVE 'gs%<%d' TO TV.
           WRITE EV.
           DISPLAY 'VSM0307 ' SV.
           MOVE 'Ya-' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0308 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0308 ' SV END-IF.
           CLOSE FV.
           OPEN INPUT FV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0309 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0309 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0310 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0310 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0311 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0311 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0312 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0312 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0313 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0313 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0314 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0314 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0315 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0315 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0316 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0316 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0317 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0317 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0318 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0318 ' SV END-IF.
           CLOSE FV.
           DISPLAY 'VSM0319 ' SV.
           DISPLAY '*END KVSM07'
           STOP RUN.
