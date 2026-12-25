       IDENTIFICATION DIVISION.
       PROGRAM-ID. KVSM01.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FV ASSIGN TO FICV1 ORGANIZATION IS INDEXED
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
           DISPLAY '*START KVSM01'.
           OPEN OUTPUT FV.
           DISPLAY 'VSM0001 ' SV.
           CLOSE FV.
           OPEN I-O FV.
           DISPLAY 'VSM0002 ' SV.
           MOVE 'YYA' TO CV.
           MOVE 31440.80 TO MV.
           MOVE 'H;K2;5' TO TV.
           WRITE EV.
           DISPLAY 'VSM0003 ' SV.
           MOVE 'DYA' TO CV.
           MOVE 0.00 TO MV.
           MOVE 'YAaUZy' TO TV.
           WRITE EV.
           DISPLAY 'VSM0004 ' SV.
           MOVE 'XZY' TO CV.
           MOVE 24419.29 TO MV.
           MOVE 'g71X U' TO TV.
           WRITE EV.
           DISPLAY 'VSM0005 ' SV.
           MOVE 'DYA' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0006 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0006 ' SV END-IF.
           MOVE 'DWE' TO CV.
           MOVE 673.48 TO MV.
           MOVE 'MF2Ifg' TO TV.
           WRITE EV.
           DISPLAY 'VSM0007 ' SV.
           MOVE 'BYZ' TO CV.
           MOVE -74378.63 TO MV.
           MOVE 'oZ7aY1' TO TV.
           WRITE EV.
           DISPLAY 'VSM0008 ' SV.
           MOVE 'XZY' TO CV.
           DELETE FV.
           DISPLAY 'VSM0009 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0010 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0010 ' SV END-IF.
           MOVE 'XAF' TO CV.
           START FV KEY IS > CV.
           DISPLAY 'VSM0011 ' SV.
           MOVE 'XCA' TO CV.
           DELETE FV.
           DISPLAY 'VSM0012 ' SV.
           MOVE 'FBA' TO CV.
           MOVE -99163.91 TO MV.
           MOVE '..?(sK' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0013 ' SV.
           MOVE 'FXF' TO CV.
           START FV KEY IS = CV.
           DISPLAY 'VSM0014 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0015 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0015 ' SV END-IF.
           MOVE 'YYA' TO CV.
           MOVE -71706.03 TO MV.
           MOVE 'I9?_0n' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0016 ' SV.
           MOVE 'BYZ' TO CV.
           MOVE -99999.99 TO MV.
           MOVE 'EF.) -' TO TV.
           WRITE EV.
           DISPLAY 'VSM0017 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0018 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0018 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0019 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0019 ' SV END-IF.
           MOVE 'FBA' TO CV.
           DELETE FV.
           DISPLAY 'VSM0020 ' SV.
           MOVE 'FYF' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0021 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0021 ' SV END-IF.
           MOVE 'FBA' TO CV.
           MOVE 32677.75 TO MV.
           MOVE 'l5vFvL' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0022 ' SV.
           MOVE 'XZY' TO CV.
           MOVE -25734.02 TO MV.
           MOVE 'y ZCB+' TO TV.
           WRITE EV.
           DISPLAY 'VSM0023 ' SV.
           MOVE 'FBA' TO CV.
           DELETE FV.
           DISPLAY 'VSM0024 ' SV.
           MOVE 'XCA' TO CV.
           MOVE 0.01 TO MV.
           MOVE 'rd)1tk' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0025 ' SV.
           MOVE 'FYF' TO CV.
           START FV KEY IS NOT < CV.
           DISPLAY 'VSM0026 ' SV.
           MOVE 'FBA' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0027 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0027 ' SV END-IF.
           MOVE 'FBA' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0028 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0028 ' SV END-IF.
           MOVE 'DYA' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0029 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0029 ' SV END-IF.
           MOVE 'XBB' TO CV.
           START FV KEY IS = CV.
           DISPLAY 'VSM0030 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0031 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0031 ' SV END-IF.
           MOVE 'XZY' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0032 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0032 ' SV END-IF.
           MOVE 'EXW' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0033 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0033 ' SV END-IF.
           MOVE 'EYE' TO CV.
           START FV KEY IS NOT < CV.
           DISPLAY 'VSM0034 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0035 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0035 ' SV END-IF.
           MOVE 'FXF' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0036 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0036 ' SV END-IF.
           CLOSE FV.
           OPEN INPUT FV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0037 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0037 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0038 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0038 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0039 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0039 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0040 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0040 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0041 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0041 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0042 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0042 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0043 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0043 ' SV END-IF.
           CLOSE FV.
           DISPLAY 'VSM0044 ' SV.
           DISPLAY '*END KVSM01'
           STOP RUN.
