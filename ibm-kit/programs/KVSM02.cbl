       IDENTIFICATION DIVISION.
       PROGRAM-ID. KVSM02.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FV ASSIGN TO FICV2 ORGANIZATION IS INDEXED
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
           DISPLAY '*START KVSM02'.
           OPEN OUTPUT FV.
           DISPLAY 'VSM0045 ' SV.
           MOVE 'CYZ' TO CV.
           MOVE -15301.04 TO MV.
           MOVE ':GS<ya' TO TV.
           WRITE EV.
           DISPLAY 'VSM0046 ' SV.
           MOVE 'AAE' TO CV.
           MOVE 72416.92 TO MV.
           MOVE '48PafJ' TO TV.
           WRITE EV.
           DISPLAY 'VSM0047 ' SV.
           MOVE 'CYC' TO CV.
           MOVE 23547.08 TO MV.
           MOVE 'Mb=8f;' TO TV.
           WRITE EV.
           DISPLAY 'VSM0048 ' SV.
           CLOSE FV.
           OPEN I-O FV.
           DISPLAY 'VSM0049 ' SV.
           MOVE 'BWF' TO CV.
           MOVE 20626.36 TO MV.
           MOVE 'p6467%' TO TV.
           WRITE EV.
           DISPLAY 'VSM0050 ' SV.
           MOVE 'FEW' TO CV.
           MOVE -94190.15 TO MV.
           MOVE ')c2S9d' TO TV.
           WRITE EV.
           DISPLAY 'VSM0051 ' SV.
           MOVE 'EXB' TO CV.
           MOVE 1.28 TO MV.
           MOVE '5zXRBh' TO TV.
           WRITE EV.
           DISPLAY 'VSM0052 ' SV.
           MOVE 'ZEZ' TO CV.
           START FV KEY IS = CV.
           DISPLAY 'VSM0053 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0054 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0054 ' SV END-IF.
           MOVE 'FYZ' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0055 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0055 ' SV END-IF.
           MOVE 'WZB' TO CV.
           MOVE -61628.79 TO MV.
           MOVE 'resrNt' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0056 ' SV.
           MOVE 'WZB' TO CV.
           MOVE 9672.71 TO MV.
           MOVE 'S0IzPs' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0057 ' SV.
           MOVE 'CYZ' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0058 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0058 ' SV END-IF.
           MOVE 'WZB' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0059 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0059 ' SV END-IF.
           MOVE 'WZB' TO CV.
           MOVE 54023.07 TO MV.
           MOVE '8AH9 B' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0060 ' SV.
           MOVE 'XYA' TO CV.
           START FV KEY IS NOT < CV.
           DISPLAY 'VSM0061 ' SV.
           MOVE 'XYA' TO CV.
           START FV KEY IS > CV.
           DISPLAY 'VSM0062 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0063 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0063 ' SV END-IF.
           MOVE 'AAE' TO CV.
           DELETE FV.
           DISPLAY 'VSM0064 ' SV.
           MOVE 'XDZ' TO CV.
           START FV KEY IS > CV.
           DISPLAY 'VSM0065 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0066 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0066 ' SV END-IF.
           MOVE 'DBX' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0067 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0067 ' SV END-IF.
           MOVE 'FYZ' TO CV.
           DELETE FV.
           DISPLAY 'VSM0068 ' SV.
           MOVE 'EAY' TO CV.
           MOVE -31747.65 TO MV.
           MOVE 'q/6U3v' TO TV.
           WRITE EV.
           DISPLAY 'VSM0069 ' SV.
           MOVE 'WZB' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0070 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0070 ' SV END-IF.
           MOVE 'FEW' TO CV.
           MOVE -10000.00 TO MV.
           MOVE 'wZDbvj' TO TV.
           WRITE EV.
           DISPLAY 'VSM0071 ' SV.
           MOVE 'XDZ' TO CV.
           MOVE 99999.99 TO MV.
           MOVE 'Q OkSe' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0072 ' SV.
           MOVE 'AAE' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0073 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0073 ' SV END-IF.
           MOVE 'AEA' TO CV.
           START FV KEY IS >= CV.
           DISPLAY 'VSM0074 ' SV.
           MOVE 'BWF' TO CV.
           DELETE FV.
           DISPLAY 'VSM0075 ' SV.
           MOVE 'AAE' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0076 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0076 ' SV END-IF.
           MOVE 'WZB' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0077 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0077 ' SV END-IF.
           MOVE 'FEW' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0078 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0078 ' SV END-IF.
           CLOSE FV.
           OPEN INPUT FV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0079 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0079 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0080 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0080 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0081 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0081 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0082 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0082 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0083 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0083 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0084 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0084 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0085 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0085 ' SV END-IF.
           CLOSE FV.
           DISPLAY 'VSM0086 ' SV.
           DISPLAY '*END KVSM02'
           STOP RUN.
