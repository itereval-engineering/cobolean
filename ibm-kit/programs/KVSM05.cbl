       IDENTIFICATION DIVISION.
       PROGRAM-ID. KVSM05.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT FV ASSIGN TO FICV5 ORGANIZATION IS INDEXED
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
           DISPLAY '*START KVSM05'.
           OPEN OUTPUT FV.
           DISPLAY 'VSM0186 ' SV.
           MOVE 'b19' TO CV.
           MOVE 10000.00 TO MV.
           MOVE ';UNEaa' TO TV.
           WRITE EV.
           DISPLAY 'VSM0187 ' SV.
           MOVE '1y*' TO CV.
           MOVE -37966.77 TO MV.
           MOVE '?tAvjP' TO TV.
           WRITE EV.
           DISPLAY 'VSM0188 ' SV.
           MOVE '9x*' TO CV.
           MOVE 39999.00 TO MV.
           MOVE 'mMw63a' TO TV.
           WRITE EV.
           DISPLAY 'VSM0189 ' SV.
           CLOSE FV.
           OPEN I-O FV.
           DISPLAY 'VSM0190 ' SV.
           MOVE '1y0' TO CV.
           MOVE 10000.00 TO MV.
           MOVE 'mX<d- ' TO TV.
           WRITE EV.
           DISPLAY 'VSM0191 ' SV.
           MOVE '0Y0' TO CV.
           MOVE 31580.61 TO MV.
           MOVE '>swfjj' TO TV.
           WRITE EV.
           DISPLAY 'VSM0192 ' SV.
           MOVE 'BAy' TO CV.
           MOVE -1853.80 TO MV.
           MOVE '+Yk.fr' TO TV.
           WRITE EV.
           DISPLAY 'VSM0193 ' SV.
           MOVE 'BAy' TO CV.
           DELETE FV.
           DISPLAY 'VSM0194 ' SV.
           MOVE 'ABA' TO CV.
           DELETE FV.
           DISPLAY 'VSM0195 ' SV.
           MOVE 'ABA' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0196 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0196 ' SV END-IF.
           MOVE '9x*' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0197 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0197 ' SV END-IF.
           MOVE '1y0' TO CV.
           MOVE 10000.00 TO MV.
           MOVE ' S*GZ+' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0198 ' SV.
           MOVE '1y*' TO CV.
           MOVE 0.04 TO MV.
           MOVE 'AcfG 0' TO TV.
           WRITE EV.
           DISPLAY 'VSM0199 ' SV.
           MOVE '1y*' TO CV.
           DELETE FV.
           DISPLAY 'VSM0200 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0201 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0201 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0202 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0202 ' SV END-IF.
           MOVE '1y*' TO CV.
           MOVE -84549.58 TO MV.
           MOVE 'Xtuc_.' TO TV.
           WRITE EV.
           DISPLAY 'VSM0203 ' SV.
           MOVE 'c8x' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0204 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0204 ' SV END-IF.
           MOVE 'zyz' TO CV.
           MOVE 99999.99 TO MV.
           MOVE 'ImXiOe' TO TV.
           WRITE EV.
           DISPLAY 'VSM0205 ' SV.
           MOVE '0Y0' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0206 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0206 ' SV END-IF.
           MOVE '1y*' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0207 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0207 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0208 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0208 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0209 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0209 ' SV END-IF.
           MOVE 'BAy' TO CV.
           MOVE 0.02 TO MV.
           MOVE ';K)aCS' TO TV.
           WRITE EV.
           DISPLAY 'VSM0210 ' SV.
           MOVE 'zyz' TO CV.
           START FV KEY IS >= CV.
           DISPLAY 'VSM0211 ' SV.
           MOVE 'ABA' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0212 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0212 ' SV END-IF.
           MOVE 'AZ-' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0213 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0213 ' SV END-IF.
           MOVE '9x*' TO CV.
           DELETE FV.
           DISPLAY 'VSM0214 ' SV.
           MOVE '9x*' TO CV.
           START FV KEY IS NOT < CV.
           DISPLAY 'VSM0215 ' SV.
           MOVE '9x*' TO CV.
           READ FV.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0216 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0216 ' SV END-IF.
           MOVE '9x*' TO CV.
           START FV KEY IS > CV.
           DISPLAY 'VSM0217 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0218 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0218 ' SV END-IF.
           MOVE 'yb-' TO CV.
           MOVE -8.86 TO MV.
           MOVE 'Cq)6oA' TO TV.
           WRITE EV.
           DISPLAY 'VSM0219 ' SV.
           MOVE 'ABA' TO CV.
           MOVE 70937.56 TO MV.
           MOVE 'D*fEd<' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0220 ' SV.
           MOVE '1y0' TO CV.
           DELETE FV.
           DISPLAY 'VSM0221 ' SV.
           MOVE 'AZ-' TO CV.
           DELETE FV.
           DISPLAY 'VSM0222 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0223 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0223 ' SV END-IF.
           MOVE 'zyz' TO CV.
           MOVE 84399.80 TO MV.
           MOVE 'woagMF' TO TV.
           REWRITE EV.
           DISPLAY 'VSM0224 ' SV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0225 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0225 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0226 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0226 ' SV END-IF.
           CLOSE FV.
           OPEN INPUT FV.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0227 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0227 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0228 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0228 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0229 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0229 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0230 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0230 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0231 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0231 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0232 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0232 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0233 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0233 ' SV END-IF.
           READ FV NEXT.
           IF SV = '00' MOVE MV TO ZV DISPLAY 'VSM0234 ' SV ' ' CV ' '
               ZV ' ' TV ELSE DISPLAY 'VSM0234 ' SV END-IF.
           CLOSE FV.
           DISPLAY 'VSM0235 ' SV.
           DISPLAY '*END KVSM05'
           STOP RUN.
