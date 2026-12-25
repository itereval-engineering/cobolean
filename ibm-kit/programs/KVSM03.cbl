       IDENTIFICATION DIVISION.
       PROGRAM-ID. KVSM03.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FV ASSIGN TO FICV3 ORGANIZATION IS INDEXED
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
           DISPLAY '*START KVSM03'.
           OPEN OUTPUT FV.
           DISPLAY 'VSM0087 ' SV.
           MOVE 'WAZ' TO CV.
           MOVE 0.00 TO MV.
           MOVE '=Kh)Q<' TO TV.
           WRITE EV.
           DISPLAY 'VSM0088 ' SV.
           MOVE 'WXF' TO CV.
           MOVE -95359.14 TO MV.
           MOVE 'Z.T&b.' TO TV.
           WRITE EV.
           DISPLAY 'VSM0089 ' SV.
           MOVE 'WDX' TO CV.
           MOVE 10000.00 TO MV.
           MOVE '9M>?Ya' TO TV.
           WRITE EV.
           DISPLAY 'VSM0090 ' SV.
           CLOSE FV.
           OPEN I-O FV.
           DISPLAY 'VSM0091 ' SV.
           MOVE 'YEX' TO CV.
           MOVE -79.77 TO MV.
           MOVE '?N%O+B' TO TV.
           WRITE EV.
           DISPLAY 'VSM0092 ' SV.
           MOVE 'XAB' TO CV.
           MOVE 89118.79 TO MV.
           MOVE 'LW%DE+' TO TV.
           WRITE EV.
           DISPLAY 'VSM0093 ' SV.
           MOVE 'FXD' TO CV.
           MOVE 90018.27 TO MV.
           MOVE '.DA7 V' TO TV.
           WRITE EV.
           DISPLAY 'VSM0094 ' SV.
           MOVE 'ADC' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0095 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0095 ' SV END-IF.
           MOVE 'ADC' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0096 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0096 ' SV END-IF.
           MOVE 'YBA' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0097 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0097 ' SV END-IF.
           MOVE 'EZA' TO CV.
           START FV KEY IS = CV.
           DISPLAY 'VSM0098 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0099 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0099 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0100 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0100 ' SV END-IF.
           MOVE 'WDX' TO CV.
           MOVE 34763.00 TO MV.
           MOVE '6tj6CH' TO TV.
           WRITE EV.
           DISPLAY 'VSM0101 ' SV.
           MOVE 'YEX' TO CV.
           MOVE 35091.92 TO MV.
           MOVE 'aMk70j' TO TV.
           WRITE EV.
           DISPLAY 'VSM0102 ' SV.
           MOVE 'DAF' TO CV.
           START FV KEY IS NOT < CV.
           DISPLAY 'VSM0103 ' SV.
           MOVE 'DAF' TO CV.
           MOVE -0.04 TO MV.
           MOVE 'd>mEbE' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0104 ' SV.
           MOVE 'XCE' TO CV.
           MOVE -10000.00 TO MV.
           MOVE '<p>avz' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0105 ' SV.
           MOVE 'WDX' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0106 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0106 ' SV END-IF.
           MOVE 'DAF' TO CV.
           DELETE FV.
           DISPLAY 'VSM0107 ' SV.
           MOVE 'EZA' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0108 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0108 ' SV END-IF.
           MOVE 'EZA' TO CV.
           DELETE FV.
           DISPLAY 'VSM0109 ' SV.
           MOVE 'XAB' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0110 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0110 ' SV END-IF.
           MOVE 'YBA' TO CV.
           DELETE FV.
           DISPLAY 'VSM0111 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0112 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0112 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0113 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0113 ' SV END-IF.
           MOVE 'XAY' TO CV.
           DELETE FV.
           DISPLAY 'VSM0114 ' SV.
           MOVE 'WXF' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0115 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0115 ' SV END-IF.
           MOVE 'WDX' TO CV.
           MOVE -0.01 TO MV.
           MOVE 'R/LM49' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0116 ' SV.
           MOVE 'FXD' TO CV.
           MOVE 374.35 TO MV.
           MOVE 'G4qt>b' TO TV.
           WRITE EV.
           DISPLAY 'VSM0117 ' SV.
           MOVE 'FXD' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0118 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0118 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0119 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0119 ' SV END-IF.
           MOVE 'XCE' TO CV.
           DELETE FV.
           DISPLAY 'VSM0120 ' SV.
           MOVE 'ADC' TO CV.
           MOVE 64689.03 TO MV.
           MOVE 'w%qW43' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0121 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0122 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0122 ' SV END-IF.
           MOVE 'YXB' TO CV.
           START FV KEY IS = CV.
           DISPLAY 'VSM0123 ' SV.
           MOVE 'WAZ' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0124 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0124 ' SV END-IF.
           MOVE 'XCE' TO CV.
           DELETE FV.
           DISPLAY 'VSM0125 ' SV.
           MOVE 'WDX' TO CV.
           START FV KEY IS NOT < CV.
           DISPLAY 'VSM0126 ' SV.
           CLOSE FV.
           OPEN INPUT FV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0127 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0127 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0128 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0128 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0129 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0129 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0130 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0130 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0131 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0131 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0132 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0132 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0133 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0133 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0134 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0134 ' SV END-IF.
           CLOSE FV.
           DISPLAY 'VSM0135 ' SV.
           DISPLAY '*END KVSM03'
           STOP RUN.
