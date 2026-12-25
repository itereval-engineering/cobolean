       IDENTIFICATION DIVISION.
       PROGRAM-ID. KVSM08.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FV ASSIGN TO FICV8 ORGANIZATION IS INDEXED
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
           DISPLAY '*START KVSM08'.
           OPEN OUTPUT FV.
           DISPLAY 'VSM0320 ' SV.
           MOVE 'bZz' TO CV.
           MOVE 99999.99 TO MV.
           MOVE '=DAqsI' TO TV.
           WRITE EV.
           DISPLAY 'VSM0321 ' SV.
           MOVE 'x*8' TO CV.
           MOVE 31214.16 TO MV.
           MOVE 'y;lt6J' TO TV.
           WRITE EV.
           DISPLAY 'VSM0322 ' SV.
           MOVE '1Yz' TO CV.
           MOVE 0.00 TO MV.
           MOVE 'y4chT>' TO TV.
           WRITE EV.
           DISPLAY 'VSM0323 ' SV.
           CLOSE FV.
           OPEN I-O FV.
           DISPLAY 'VSM0324 ' SV.
           MOVE 'C9A' TO CV.
           MOVE -18847.02 TO MV.
           MOVE ':rO_8p' TO TV.
           WRITE EV.
           DISPLAY 'VSM0325 ' SV.
           MOVE 'Y*c' TO CV.
           MOVE -99999.99 TO MV.
           MOVE '_s(IL;' TO TV.
           WRITE EV.
           DISPLAY 'VSM0326 ' SV.
           MOVE '9Xc' TO CV.
           MOVE 99999.99 TO MV.
           MOVE 'gnVJtj' TO TV.
           WRITE EV.
           DISPLAY 'VSM0327 ' SV.
           MOVE '8bC' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0328 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0328 ' SV END-IF.
           MOVE 'Y*c' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0329 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0329 ' SV END-IF.
           MOVE '9Xc' TO CV.
           START FV KEY IS = CV.
           DISPLAY 'VSM0330 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0331 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0331 ' SV END-IF.
           MOVE 'xc8' TO CV.
           START FV KEY IS NOT < CV.
           DISPLAY 'VSM0332 ' SV.
           MOVE '*Xx' TO CV.
           MOVE 43537.51 TO MV.
           MOVE '4hXB%r' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0333 ' SV.
           MOVE '1x0' TO CV.
           DELETE FV.
           DISPLAY 'VSM0334 ' SV.
           MOVE 'cC*' TO CV.
           MOVE 2149.32 TO MV.
           MOVE '1_g,(c' TO TV.
           WRITE EV.
           DISPLAY 'VSM0335 ' SV.
           MOVE '1x0' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0336 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0336 ' SV END-IF.
           MOVE 'Y*c' TO CV.
           START FV KEY IS >= CV.
           DISPLAY 'VSM0337 ' SV.
           MOVE 'yZc' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0338 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0338 ' SV END-IF.
           MOVE 'Z-1' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0339 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0339 ' SV END-IF.
           MOVE 'cC*' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0340 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0340 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0341 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0341 ' SV END-IF.
           MOVE '1Yz' TO CV.
           MOVE 99999.99 TO MV.
           MOVE 'E5rQAq' TO TV.
           WRITE EV.
           DISPLAY 'VSM0342 ' SV.
           MOVE 'C9A' TO CV.
           MOVE 0.01 TO MV.
           MOVE 'ljq7ti' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0343 ' SV.
           MOVE 'Y*c' TO CV.
           MOVE 64738.27 TO MV.
           MOVE 'WXAN6F' TO TV.
           WRITE EV.
           DISPLAY 'VSM0344 ' SV.
           MOVE '9Xc' TO CV.
           MOVE 10000.00 TO MV.
           MOVE 'bmyX> ' TO TV.
           WRITE EV.
           DISPLAY 'VSM0345 ' SV.
           MOVE 'Y*c' TO CV.
           MOVE 67280.03 TO MV.
           MOVE 'RN4DFZ' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0346 ' SV.
           MOVE 'yZc' TO CV.
           MOVE 71064.91 TO MV.
           MOVE 'nqKPK5' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0347 ' SV.
           MOVE 'x01' TO CV.
           MOVE -49305.82 TO MV.
           MOVE 'b9</7p' TO TV.
           WRITE EV.
           DISPLAY 'VSM0348 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0349 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0349 ' SV END-IF.
           MOVE 'Z-1' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0350 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0350 ' SV END-IF.
           MOVE 'xc8' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0351 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0351 ' SV END-IF.
           MOVE 'bZz' TO CV.
           START FV KEY IS >= CV.
           DISPLAY 'VSM0352 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0353 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0353 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0354 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0354 ' SV END-IF.
           MOVE '9Xc' TO CV.
           START FV KEY IS >= CV.
           DISPLAY 'VSM0355 ' SV.
           MOVE 'x*8' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0356 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0356 ' SV END-IF.
           MOVE 'cC*' TO CV.
           DELETE FV.
           DISPLAY 'VSM0357 ' SV.
           CLOSE FV.
           OPEN INPUT FV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0358 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0358 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0359 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0359 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0360 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0360 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0361 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0361 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0362 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0362 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0363 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0363 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0364 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0364 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0365 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0365 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0366 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0366 ' SV END-IF.
           CLOSE FV.
           DISPLAY 'VSM0367 ' SV.
           DISPLAY '*END KVSM08'
           STOP RUN.
