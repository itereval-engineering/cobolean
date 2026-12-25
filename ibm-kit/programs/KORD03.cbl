       IDENTIFICATION DIVISION.
       PROGRAM-ID. KORD03.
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
       01 A-0 PIC X(4) VALUE 'ONb('.
       01 B-0 PIC X(3) VALUE 'txY'.
       01 A-1 PIC X(2) VALUE 'eT'.
       01 B-1 PIC X(4) VALUE 'eTep'.
       01 A-2 PIC X(4) VALUE 'DvGj'.
       01 B-2 PIC X(4) VALUE 'N4Kl'.
       01 A-3 PIC X(1) VALUE ' '.
       01 B-3 PIC X(1) VALUE ' '.
       01 A-4 PIC X(2) VALUE 'Q-'.
       01 B-4 PIC X(1) VALUE '_'.
       01 A-5 PIC X(2) VALUE 'T5'.
       01 B-5 PIC X(4) VALUE 'Hnr5'.
       01 A-6 PIC X(2) VALUE '20'.
       01 B-6 PIC X(3) VALUE 'CGs'.
       01 A-7 PIC X(1) VALUE 'O'.
       01 B-7 PIC X(1) VALUE 'O'.
       01 A-8 PIC X(4) VALUE 'SSw-'.
       01 B-8 PIC X(1) VALUE 'j'.
       01 A-9 PIC X(3) VALUE '5Rd'.
       01 B-9 PIC X(4) VALUE 'Uh57'.
       01 A-10 PIC X(2) VALUE '<k'.
       01 B-10 PIC X(3) VALUE 'vd.'.
       01 A-11 PIC X(2) VALUE 'ul'.
       01 B-11 PIC X(4) VALUE 'YLNE'.
       01 A-12 PIC X(2) VALUE 'g9'.
       01 B-12 PIC X(1) VALUE ':'.
       01 A-13 PIC X(2) VALUE ' X'.
       01 B-13 PIC X(3) VALUE 'G;J'.
       01 A-14 PIC X(4) VALUE '<>+N'.
       01 B-14 PIC X(2) VALUE 's8'.
       01 A-15 PIC X(1) VALUE '5'.
       01 B-15 PIC X(2) VALUE 'e('.
       01 A-16 PIC X(4) VALUE '6C5X'.
       01 B-16 PIC X(1) VALUE '7'.
       01 A-17 PIC X(4) VALUE '*>:l'.
       01 B-17 PIC X(3) VALUE 'ats'.
       01 A-18 PIC X(2) VALUE 'Yy'.
       01 B-18 PIC X(4) VALUE 'KqJ6'.
       01 A-19 PIC X(1) VALUE 'K'.
       01 B-19 PIC X(1) VALUE 'f'.
       01 A-20 PIC X(3) VALUE 'W)g'.
       01 B-20 PIC X(3) VALUE 'W)g'.
       01 A-21 PIC X(3) VALUE 'UXX'.
       01 B-21 PIC X(2) VALUE '3a'.
       01 A-22 PIC X(3) VALUE 'pE?'.
       01 B-22 PIC X(4) VALUE 'pE?6'.
       01 A-23 PIC X(4) VALUE 'E*_w'.
       01 B-23 PIC X(4) VALUE 'U-D/'.
       01 A-24 PIC X(2) VALUE '(:'.
       01 B-24 PIC X(4) VALUE 'Ztvk'.
       01 A-25 PIC X(1) VALUE 'v'.
       01 B-25 PIC X(1) VALUE '('.
       01 A-26 PIC X(2) VALUE '8V'.
       01 B-26 PIC X(1) VALUE '8'.
       01 A-27 PIC X(3) VALUE '1Z&'.
       01 B-27 PIC X(3) VALUE '1Z&'.
       01 A-28 PIC X(1) VALUE '7'.
       01 B-28 PIC X(4) VALUE 'lIo5'.
       01 A-29 PIC X(3) VALUE '/7i'.
       01 B-29 PIC X(3) VALUE 'Q*L'.
       01 A-30 PIC X(1) VALUE '>'.
       01 B-30 PIC X(3) VALUE 'O6r'.
       01 A-31 PIC X(4) VALUE '>Fb9'.
       01 B-31 PIC X(4) VALUE 'cnX)'.
       01 A-32 PIC X(3) VALUE '>y,'.
       01 B-32 PIC X(1) VALUE 'X'.
       01 A-33 PIC X(4) VALUE 'XG=3'.
       01 B-33 PIC X(1) VALUE 'B'.
       01 A-34 PIC X(3) VALUE 'Y>5'.
       01 B-34 PIC X(2) VALUE 'oH'.
       01 A-35 PIC X(2) VALUE '19'.
       01 B-35 PIC X(3) VALUE '9jG'.
       01 A-36 PIC X(4) VALUE 'ke/T'.
       01 B-36 PIC X(1) VALUE 'Y'.
       01 A-37 PIC X(3) VALUE 'wNP'.
       01 B-37 PIC X(1) VALUE 'w'.
       01 A-38 PIC X(2) VALUE 'Np'.
       01 B-38 PIC X(4) VALUE 'KmTg'.
       01 A-39 PIC X(3) VALUE ',lM'.
       01 B-39 PIC X(3) VALUE ',lM'.
       01 A-40 PIC X(4) VALUE '.I.f'.
       01 B-40 PIC X(4) VALUE 'a:q&'.
       01 A-41 PIC X(3) VALUE 'YZ7'.
       01 B-41 PIC X(2) VALUE 'SE'.
       01 A-42 PIC X(4) VALUE 'ks5p'.
       01 B-42 PIC X(2) VALUE 'BO'.
       01 A-43 PIC X(2) VALUE 'F+'.
       01 B-43 PIC X(2) VALUE 'F+'.
       01 A-44 PIC X(4) VALUE 'E.P>'.
       01 B-44 PIC X(1) VALUE ','.
       01 A-45 PIC X(3) VALUE 'L;Z'.
       01 B-45 PIC X(3) VALUE 'T=G'.
       01 A-46 PIC X(4) VALUE 'oZH,'.
       01 B-46 PIC X(3) VALUE 'u__'.
       01 A-47 PIC X(2) VALUE 'R,'.
       01 B-47 PIC X(3) VALUE 'R,1'.
       01 A-48 PIC X(1) VALUE 'S'.
       01 B-48 PIC X(1) VALUE '6'.
       01 A-49 PIC X(1) VALUE '='.
       01 B-49 PIC X(3) VALUE 'uob'.
       01 A-50 PIC X(1) VALUE 'h'.
       01 B-50 PIC X(2) VALUE 'r6'.
       01 A-51 PIC X(3) VALUE '=N0'.
       01 B-51 PIC X(2) VALUE '=N'.
       01 A-52 PIC X(3) VALUE ':Bm'.
       01 B-52 PIC X(4) VALUE ':Bma'.
       01 A-53 PIC X(1) VALUE 'P'.
       01 B-53 PIC X(3) VALUE '>?R'.
       01 A-54 PIC X(2) VALUE 'zQ'.
       01 B-54 PIC X(3) VALUE '<mX'.
       01 A-55 PIC X(1) VALUE 'E'.
       01 B-55 PIC X(3) VALUE 'iAv'.
       01 A-56 PIC X(2) VALUE 'aw'.
       01 B-56 PIC X(1) VALUE 'a'.
       01 A-57 PIC X(3) VALUE 'yz<'.
       01 B-57 PIC X(3) VALUE 'yz<'.
       01 A-58 PIC X(4) VALUE '&*)i'.
       01 B-58 PIC X(1) VALUE 'h'.
       01 A-59 PIC X(1) VALUE '6'.
       01 B-59 PIC X(4) VALUE '6Phb'.
       01 A-60 PIC X(3) VALUE 'vE1'.
       01 B-60 PIC X(4) VALUE 'vE16'.
       01 A-61 PIC X(2) VALUE ')U'.
       01 B-61 PIC X(1) VALUE ','.
       01 A-62 PIC X(3) VALUE '>c<'.
       01 B-62 PIC X(3) VALUE 'jFI'.
       01 A-63 PIC X(3) VALUE 'eOa'.
       01 B-63 PIC X(3) VALUE 'eOa'.
       01 A-64 PIC X(4) VALUE 'Q+YQ'.
       01 B-64 PIC X(3) VALUE ';SR'.
       01 A-65 PIC X(2) VALUE '&N'.
       01 B-65 PIC X(3) VALUE '&N<'.
       01 A-66 PIC X(3) VALUE '5f('.
       01 B-66 PIC X(4) VALUE '5f(j'.
       01 A-67 PIC X(1) VALUE 'V'.
       01 B-67 PIC X(1) VALUE '4'.
       01 A-68 PIC X(3) VALUE 'M12'.
       01 B-68 PIC X(1) VALUE ';'.
       01 A-69 PIC X(2) VALUE 'ai'.
       01 B-69 PIC X(4) VALUE 'V;8n'.
       01 A-70 PIC X(4) VALUE '13w='.
       01 B-70 PIC X(2) VALUE '13'.
       01 A-71 PIC X(3) VALUE '=;h'.
       01 B-71 PIC X(1) VALUE '='.
       01 A-72 PIC X(1) VALUE '.'.
       01 B-72 PIC X(1) VALUE '.'.
       01 A-73 PIC X(4) VALUE '&fhS'.
       01 B-73 PIC X(1) VALUE '&'.
       01 A-74 PIC X(2) VALUE 'H:'.
       01 B-74 PIC X(1) VALUE 'H'.
       01 A-75 PIC X(3) VALUE 'VX/'.
       01 B-75 PIC X(4) VALUE '5-pn'.
       01 A-76 PIC X(1) VALUE 'p'.
       01 B-76 PIC X(2) VALUE '6W'.
       01 A-77 PIC X(3) VALUE 'WMF'.
       01 B-77 PIC X(3) VALUE 'MCe'.
       01 A-78 PIC X(1) VALUE '6'.
       01 B-78 PIC X(2) VALUE 'Hi'.
       01 A-79 PIC X(3) VALUE ';Vq'.
       01 B-79 PIC X(3) VALUE '23m'.
       01 A-80 PIC X(1) VALUE 'f'.
       01 B-80 PIC X(2) VALUE 'fI'.
       01 A-81 PIC X(4) VALUE 'ge5('.
       01 B-81 PIC X(3) VALUE 'w6B'.
       01 A-82 PIC X(4) VALUE '.XXb'.
       01 B-82 PIC X(3) VALUE '.XX'.
       01 A-83 PIC X(4) VALUE 'B _7'.
       01 B-83 PIC X(1) VALUE '5'.
       01 A-84 PIC X(1) VALUE 'D'.
       01 B-84 PIC X(1) VALUE 'D'.
       01 A-85 PIC X(1) VALUE 'G'.
       01 B-85 PIC X(2) VALUE 'vX'.
       01 A-86 PIC X(2) VALUE '9Q'.
       01 B-86 PIC X(4) VALUE 'hmb&'.
       01 A-87 PIC X(4) VALUE 'd_n3'.
       01 B-87 PIC X(3) VALUE 'cpV'.
       01 A-88 PIC X(2) VALUE 'mU'.
       01 B-88 PIC X(2) VALUE '+d'.
       01 A-89 PIC X(1) VALUE 'z'.
       01 B-89 PIC X(4) VALUE 'z-.<'.
       01 A-90 PIC X(2) VALUE 'Ro'.
       01 B-90 PIC X(1) VALUE 'R'.
       01 A-91 PIC X(3) VALUE ')Hs'.
       01 B-91 PIC X(1) VALUE 'Q'.
       01 A-92 PIC X(4) VALUE 'scZ0'.
       01 B-92 PIC X(2) VALUE 'y7'.
       01 A-93 PIC X(1) VALUE '2'.
       01 B-93 PIC X(3) VALUE ' aX'.
       01 A-94 PIC X(3) VALUE 'aEE'.
       01 B-94 PIC X(4) VALUE 'aEES'.
       01 A-95 PIC X(3) VALUE 'W7('.
       01 B-95 PIC X(4) VALUE 'W7(,'.
       01 A-96 PIC X(1) VALUE 'c'.
       01 B-96 PIC X(2) VALUE 'XH'.
       01 A-97 PIC X(1) VALUE 'u'.
       01 B-97 PIC X(2) VALUE '9O'.
       01 A-98 PIC X(4) VALUE 'sBQ:'.
       01 B-98 PIC X(2) VALUE 'sB'.
       01 A-99 PIC X(4) VALUE ',i9X'.
       01 B-99 PIC X(1) VALUE 't'.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KORD03'.
      *TEST ORD0201
           IF A-0 < B-0 DISPLAY 'ORD0201 <' ELSE
           IF A-0 > B-0 DISPLAY 'ORD0201 >' ELSE
           DISPLAY 'ORD0201 =' END-IF END-IF.
      *TEST ORD0202
           IF A-1 < B-1 DISPLAY 'ORD0202 <' ELSE
           IF A-1 > B-1 DISPLAY 'ORD0202 >' ELSE
           DISPLAY 'ORD0202 =' END-IF END-IF.
      *TEST ORD0203
           IF A-2 < B-2 DISPLAY 'ORD0203 <' ELSE
           IF A-2 > B-2 DISPLAY 'ORD0203 >' ELSE
           DISPLAY 'ORD0203 =' END-IF END-IF.
      *TEST ORD0204
           IF A-3 < B-3 DISPLAY 'ORD0204 <' ELSE
           IF A-3 > B-3 DISPLAY 'ORD0204 >' ELSE
           DISPLAY 'ORD0204 =' END-IF END-IF.
      *TEST ORD0205
           IF A-4 < B-4 DISPLAY 'ORD0205 <' ELSE
           IF A-4 > B-4 DISPLAY 'ORD0205 >' ELSE
           DISPLAY 'ORD0205 =' END-IF END-IF.
      *TEST ORD0206
           IF A-5 < B-5 DISPLAY 'ORD0206 <' ELSE
           IF A-5 > B-5 DISPLAY 'ORD0206 >' ELSE
           DISPLAY 'ORD0206 =' END-IF END-IF.
      *TEST ORD0207
           IF A-6 < B-6 DISPLAY 'ORD0207 <' ELSE
           IF A-6 > B-6 DISPLAY 'ORD0207 >' ELSE
           DISPLAY 'ORD0207 =' END-IF END-IF.
      *TEST ORD0208
           IF A-7 < B-7 DISPLAY 'ORD0208 <' ELSE
           IF A-7 > B-7 DISPLAY 'ORD0208 >' ELSE
           DISPLAY 'ORD0208 =' END-IF END-IF.
      *TEST ORD0209
           IF A-8 < B-8 DISPLAY 'ORD0209 <' ELSE
           IF A-8 > B-8 DISPLAY 'ORD0209 >' ELSE
           DISPLAY 'ORD0209 =' END-IF END-IF.
      *TEST ORD0210
           IF A-9 < B-9 DISPLAY 'ORD0210 <' ELSE
           IF A-9 > B-9 DISPLAY 'ORD0210 >' ELSE
           DISPLAY 'ORD0210 =' END-IF END-IF.
      *TEST ORD0211
           IF A-10 < B-10 DISPLAY 'ORD0211 <' ELSE
           IF A-10 > B-10 DISPLAY 'ORD0211 >' ELSE
           DISPLAY 'ORD0211 =' END-IF END-IF.
      *TEST ORD0212
           IF A-11 < B-11 DISPLAY 'ORD0212 <' ELSE
           IF A-11 > B-11 DISPLAY 'ORD0212 >' ELSE
           DISPLAY 'ORD0212 =' END-IF END-IF.
      *TEST ORD0213
           IF A-12 < B-12 DISPLAY 'ORD0213 <' ELSE
           IF A-12 > B-12 DISPLAY 'ORD0213 >' ELSE
           DISPLAY 'ORD0213 =' END-IF END-IF.
      *TEST ORD0214
           IF A-13 < B-13 DISPLAY 'ORD0214 <' ELSE
           IF A-13 > B-13 DISPLAY 'ORD0214 >' ELSE
           DISPLAY 'ORD0214 =' END-IF END-IF.
      *TEST ORD0215
           IF A-14 < B-14 DISPLAY 'ORD0215 <' ELSE
           IF A-14 > B-14 DISPLAY 'ORD0215 >' ELSE
           DISPLAY 'ORD0215 =' END-IF END-IF.
      *TEST ORD0216
           IF A-15 < B-15 DISPLAY 'ORD0216 <' ELSE
           IF A-15 > B-15 DISPLAY 'ORD0216 >' ELSE
           DISPLAY 'ORD0216 =' END-IF END-IF.
      *TEST ORD0217
           IF A-16 < B-16 DISPLAY 'ORD0217 <' ELSE
           IF A-16 > B-16 DISPLAY 'ORD0217 >' ELSE
           DISPLAY 'ORD0217 =' END-IF END-IF.
      *TEST ORD0218
           IF A-17 < B-17 DISPLAY 'ORD0218 <' ELSE
           IF A-17 > B-17 DISPLAY 'ORD0218 >' ELSE
           DISPLAY 'ORD0218 =' END-IF END-IF.
      *TEST ORD0219
           IF A-18 < B-18 DISPLAY 'ORD0219 <' ELSE
           IF A-18 > B-18 DISPLAY 'ORD0219 >' ELSE
           DISPLAY 'ORD0219 =' END-IF END-IF.
      *TEST ORD0220
           IF A-19 < B-19 DISPLAY 'ORD0220 <' ELSE
           IF A-19 > B-19 DISPLAY 'ORD0220 >' ELSE
           DISPLAY 'ORD0220 =' END-IF END-IF.
      *TEST ORD0221
           IF A-20 < B-20 DISPLAY 'ORD0221 <' ELSE
           IF A-20 > B-20 DISPLAY 'ORD0221 >' ELSE
           DISPLAY 'ORD0221 =' END-IF END-IF.
      *TEST ORD0222
           IF A-21 < B-21 DISPLAY 'ORD0222 <' ELSE
           IF A-21 > B-21 DISPLAY 'ORD0222 >' ELSE
           DISPLAY 'ORD0222 =' END-IF END-IF.
      *TEST ORD0223
           IF A-22 < B-22 DISPLAY 'ORD0223 <' ELSE
           IF A-22 > B-22 DISPLAY 'ORD0223 >' ELSE
           DISPLAY 'ORD0223 =' END-IF END-IF.
      *TEST ORD0224
           IF A-23 < B-23 DISPLAY 'ORD0224 <' ELSE
           IF A-23 > B-23 DISPLAY 'ORD0224 >' ELSE
           DISPLAY 'ORD0224 =' END-IF END-IF.
      *TEST ORD0225
           IF A-24 < B-24 DISPLAY 'ORD0225 <' ELSE
           IF A-24 > B-24 DISPLAY 'ORD0225 >' ELSE
           DISPLAY 'ORD0225 =' END-IF END-IF.
      *TEST ORD0226
           IF A-25 < B-25 DISPLAY 'ORD0226 <' ELSE
           IF A-25 > B-25 DISPLAY 'ORD0226 >' ELSE
           DISPLAY 'ORD0226 =' END-IF END-IF.
      *TEST ORD0227
           IF A-26 < B-26 DISPLAY 'ORD0227 <' ELSE
           IF A-26 > B-26 DISPLAY 'ORD0227 >' ELSE
           DISPLAY 'ORD0227 =' END-IF END-IF.
      *TEST ORD0228
           IF A-27 < B-27 DISPLAY 'ORD0228 <' ELSE
           IF A-27 > B-27 DISPLAY 'ORD0228 >' ELSE
           DISPLAY 'ORD0228 =' END-IF END-IF.
      *TEST ORD0229
           IF A-28 < B-28 DISPLAY 'ORD0229 <' ELSE
           IF A-28 > B-28 DISPLAY 'ORD0229 >' ELSE
           DISPLAY 'ORD0229 =' END-IF END-IF.
      *TEST ORD0230
           IF A-29 < B-29 DISPLAY 'ORD0230 <' ELSE
           IF A-29 > B-29 DISPLAY 'ORD0230 >' ELSE
           DISPLAY 'ORD0230 =' END-IF END-IF.
      *TEST ORD0231
           IF A-30 < B-30 DISPLAY 'ORD0231 <' ELSE
           IF A-30 > B-30 DISPLAY 'ORD0231 >' ELSE
           DISPLAY 'ORD0231 =' END-IF END-IF.
      *TEST ORD0232
           IF A-31 < B-31 DISPLAY 'ORD0232 <' ELSE
           IF A-31 > B-31 DISPLAY 'ORD0232 >' ELSE
           DISPLAY 'ORD0232 =' END-IF END-IF.
      *TEST ORD0233
           IF A-32 < B-32 DISPLAY 'ORD0233 <' ELSE
           IF A-32 > B-32 DISPLAY 'ORD0233 >' ELSE
           DISPLAY 'ORD0233 =' END-IF END-IF.
      *TEST ORD0234
           IF A-33 < B-33 DISPLAY 'ORD0234 <' ELSE
           IF A-33 > B-33 DISPLAY 'ORD0234 >' ELSE
           DISPLAY 'ORD0234 =' END-IF END-IF.
      *TEST ORD0235
           IF A-34 < B-34 DISPLAY 'ORD0235 <' ELSE
           IF A-34 > B-34 DISPLAY 'ORD0235 >' ELSE
           DISPLAY 'ORD0235 =' END-IF END-IF.
      *TEST ORD0236
           IF A-35 < B-35 DISPLAY 'ORD0236 <' ELSE
           IF A-35 > B-35 DISPLAY 'ORD0236 >' ELSE
           DISPLAY 'ORD0236 =' END-IF END-IF.
      *TEST ORD0237
           IF A-36 < B-36 DISPLAY 'ORD0237 <' ELSE
           IF A-36 > B-36 DISPLAY 'ORD0237 >' ELSE
           DISPLAY 'ORD0237 =' END-IF END-IF.
      *TEST ORD0238
           IF A-37 < B-37 DISPLAY 'ORD0238 <' ELSE
           IF A-37 > B-37 DISPLAY 'ORD0238 >' ELSE
           DISPLAY 'ORD0238 =' END-IF END-IF.
      *TEST ORD0239
           IF A-38 < B-38 DISPLAY 'ORD0239 <' ELSE
           IF A-38 > B-38 DISPLAY 'ORD0239 >' ELSE
           DISPLAY 'ORD0239 =' END-IF END-IF.
      *TEST ORD0240
           IF A-39 < B-39 DISPLAY 'ORD0240 <' ELSE
           IF A-39 > B-39 DISPLAY 'ORD0240 >' ELSE
           DISPLAY 'ORD0240 =' END-IF END-IF.
      *TEST ORD0241
           IF A-40 < B-40 DISPLAY 'ORD0241 <' ELSE
           IF A-40 > B-40 DISPLAY 'ORD0241 >' ELSE
           DISPLAY 'ORD0241 =' END-IF END-IF.
      *TEST ORD0242
           IF A-41 < B-41 DISPLAY 'ORD0242 <' ELSE
           IF A-41 > B-41 DISPLAY 'ORD0242 >' ELSE
           DISPLAY 'ORD0242 =' END-IF END-IF.
      *TEST ORD0243
           IF A-42 < B-42 DISPLAY 'ORD0243 <' ELSE
           IF A-42 > B-42 DISPLAY 'ORD0243 >' ELSE
           DISPLAY 'ORD0243 =' END-IF END-IF.
      *TEST ORD0244
           IF A-43 < B-43 DISPLAY 'ORD0244 <' ELSE
           IF A-43 > B-43 DISPLAY 'ORD0244 >' ELSE
           DISPLAY 'ORD0244 =' END-IF END-IF.
      *TEST ORD0245
           IF A-44 < B-44 DISPLAY 'ORD0245 <' ELSE
           IF A-44 > B-44 DISPLAY 'ORD0245 >' ELSE
           DISPLAY 'ORD0245 =' END-IF END-IF.
      *TEST ORD0246
           IF A-45 < B-45 DISPLAY 'ORD0246 <' ELSE
           IF A-45 > B-45 DISPLAY 'ORD0246 >' ELSE
           DISPLAY 'ORD0246 =' END-IF END-IF.
      *TEST ORD0247
           IF A-46 < B-46 DISPLAY 'ORD0247 <' ELSE
           IF A-46 > B-46 DISPLAY 'ORD0247 >' ELSE
           DISPLAY 'ORD0247 =' END-IF END-IF.
      *TEST ORD0248
           IF A-47 < B-47 DISPLAY 'ORD0248 <' ELSE
           IF A-47 > B-47 DISPLAY 'ORD0248 >' ELSE
           DISPLAY 'ORD0248 =' END-IF END-IF.
      *TEST ORD0249
           IF A-48 < B-48 DISPLAY 'ORD0249 <' ELSE
           IF A-48 > B-48 DISPLAY 'ORD0249 >' ELSE
           DISPLAY 'ORD0249 =' END-IF END-IF.
      *TEST ORD0250
           IF A-49 < B-49 DISPLAY 'ORD0250 <' ELSE
           IF A-49 > B-49 DISPLAY 'ORD0250 >' ELSE
           DISPLAY 'ORD0250 =' END-IF END-IF.
      *TEST ORD0251
           IF A-50 < B-50 DISPLAY 'ORD0251 <' ELSE
           IF A-50 > B-50 DISPLAY 'ORD0251 >' ELSE
           DISPLAY 'ORD0251 =' END-IF END-IF.
      *TEST ORD0252
           IF A-51 < B-51 DISPLAY 'ORD0252 <' ELSE
           IF A-51 > B-51 DISPLAY 'ORD0252 >' ELSE
           DISPLAY 'ORD0252 =' END-IF END-IF.
      *TEST ORD0253
           IF A-52 < B-52 DISPLAY 'ORD0253 <' ELSE
           IF A-52 > B-52 DISPLAY 'ORD0253 >' ELSE
           DISPLAY 'ORD0253 =' END-IF END-IF.
      *TEST ORD0254
           IF A-53 < B-53 DISPLAY 'ORD0254 <' ELSE
           IF A-53 > B-53 DISPLAY 'ORD0254 >' ELSE
           DISPLAY 'ORD0254 =' END-IF END-IF.
      *TEST ORD0255
           IF A-54 < B-54 DISPLAY 'ORD0255 <' ELSE
           IF A-54 > B-54 DISPLAY 'ORD0255 >' ELSE
           DISPLAY 'ORD0255 =' END-IF END-IF.
      *TEST ORD0256
           IF A-55 < B-55 DISPLAY 'ORD0256 <' ELSE
           IF A-55 > B-55 DISPLAY 'ORD0256 >' ELSE
           DISPLAY 'ORD0256 =' END-IF END-IF.
      *TEST ORD0257
           IF A-56 < B-56 DISPLAY 'ORD0257 <' ELSE
           IF A-56 > B-56 DISPLAY 'ORD0257 >' ELSE
           DISPLAY 'ORD0257 =' END-IF END-IF.
      *TEST ORD0258
           IF A-57 < B-57 DISPLAY 'ORD0258 <' ELSE
           IF A-57 > B-57 DISPLAY 'ORD0258 >' ELSE
           DISPLAY 'ORD0258 =' END-IF END-IF.
      *TEST ORD0259
           IF A-58 < B-58 DISPLAY 'ORD0259 <' ELSE
           IF A-58 > B-58 DISPLAY 'ORD0259 >' ELSE
           DISPLAY 'ORD0259 =' END-IF END-IF.
      *TEST ORD0260
           IF A-59 < B-59 DISPLAY 'ORD0260 <' ELSE
           IF A-59 > B-59 DISPLAY 'ORD0260 >' ELSE
           DISPLAY 'ORD0260 =' END-IF END-IF.
      *TEST ORD0261
           IF A-60 < B-60 DISPLAY 'ORD0261 <' ELSE
           IF A-60 > B-60 DISPLAY 'ORD0261 >' ELSE
           DISPLAY 'ORD0261 =' END-IF END-IF.
      *TEST ORD0262
           IF A-61 < B-61 DISPLAY 'ORD0262 <' ELSE
           IF A-61 > B-61 DISPLAY 'ORD0262 >' ELSE
           DISPLAY 'ORD0262 =' END-IF END-IF.
      *TEST ORD0263
           IF A-62 < B-62 DISPLAY 'ORD0263 <' ELSE
           IF A-62 > B-62 DISPLAY 'ORD0263 >' ELSE
           DISPLAY 'ORD0263 =' END-IF END-IF.
      *TEST ORD0264
           IF A-63 < B-63 DISPLAY 'ORD0264 <' ELSE
           IF A-63 > B-63 DISPLAY 'ORD0264 >' ELSE
           DISPLAY 'ORD0264 =' END-IF END-IF.
      *TEST ORD0265
           IF A-64 < B-64 DISPLAY 'ORD0265 <' ELSE
           IF A-64 > B-64 DISPLAY 'ORD0265 >' ELSE
           DISPLAY 'ORD0265 =' END-IF END-IF.
      *TEST ORD0266
           IF A-65 < B-65 DISPLAY 'ORD0266 <' ELSE
           IF A-65 > B-65 DISPLAY 'ORD0266 >' ELSE
           DISPLAY 'ORD0266 =' END-IF END-IF.
      *TEST ORD0267
           IF A-66 < B-66 DISPLAY 'ORD0267 <' ELSE
           IF A-66 > B-66 DISPLAY 'ORD0267 >' ELSE
           DISPLAY 'ORD0267 =' END-IF END-IF.
      *TEST ORD0268
           IF A-67 < B-67 DISPLAY 'ORD0268 <' ELSE
           IF A-67 > B-67 DISPLAY 'ORD0268 >' ELSE
           DISPLAY 'ORD0268 =' END-IF END-IF.
      *TEST ORD0269
           IF A-68 < B-68 DISPLAY 'ORD0269 <' ELSE
           IF A-68 > B-68 DISPLAY 'ORD0269 >' ELSE
           DISPLAY 'ORD0269 =' END-IF END-IF.
      *TEST ORD0270
           IF A-69 < B-69 DISPLAY 'ORD0270 <' ELSE
           IF A-69 > B-69 DISPLAY 'ORD0270 >' ELSE
           DISPLAY 'ORD0270 =' END-IF END-IF.
      *TEST ORD0271
           IF A-70 < B-70 DISPLAY 'ORD0271 <' ELSE
           IF A-70 > B-70 DISPLAY 'ORD0271 >' ELSE
           DISPLAY 'ORD0271 =' END-IF END-IF.
      *TEST ORD0272
           IF A-71 < B-71 DISPLAY 'ORD0272 <' ELSE
           IF A-71 > B-71 DISPLAY 'ORD0272 >' ELSE
           DISPLAY 'ORD0272 =' END-IF END-IF.
      *TEST ORD0273
           IF A-72 < B-72 DISPLAY 'ORD0273 <' ELSE
           IF A-72 > B-72 DISPLAY 'ORD0273 >' ELSE
           DISPLAY 'ORD0273 =' END-IF END-IF.
      *TEST ORD0274
           IF A-73 < B-73 DISPLAY 'ORD0274 <' ELSE
           IF A-73 > B-73 DISPLAY 'ORD0274 >' ELSE
           DISPLAY 'ORD0274 =' END-IF END-IF.
      *TEST ORD0275
           IF A-74 < B-74 DISPLAY 'ORD0275 <' ELSE
           IF A-74 > B-74 DISPLAY 'ORD0275 >' ELSE
           DISPLAY 'ORD0275 =' END-IF END-IF.
      *TEST ORD0276
           IF A-75 < B-75 DISPLAY 'ORD0276 <' ELSE
           IF A-75 > B-75 DISPLAY 'ORD0276 >' ELSE
           DISPLAY 'ORD0276 =' END-IF END-IF.
      *TEST ORD0277
           IF A-76 < B-76 DISPLAY 'ORD0277 <' ELSE
           IF A-76 > B-76 DISPLAY 'ORD0277 >' ELSE
           DISPLAY 'ORD0277 =' END-IF END-IF.
      *TEST ORD0278
           IF A-77 < B-77 DISPLAY 'ORD0278 <' ELSE
           IF A-77 > B-77 DISPLAY 'ORD0278 >' ELSE
           DISPLAY 'ORD0278 =' END-IF END-IF.
      *TEST ORD0279
           IF A-78 < B-78 DISPLAY 'ORD0279 <' ELSE
           IF A-78 > B-78 DISPLAY 'ORD0279 >' ELSE
           DISPLAY 'ORD0279 =' END-IF END-IF.
      *TEST ORD0280
           IF A-79 < B-79 DISPLAY 'ORD0280 <' ELSE
           IF A-79 > B-79 DISPLAY 'ORD0280 >' ELSE
           DISPLAY 'ORD0280 =' END-IF END-IF.
      *TEST ORD0281
           IF A-80 < B-80 DISPLAY 'ORD0281 <' ELSE
           IF A-80 > B-80 DISPLAY 'ORD0281 >' ELSE
           DISPLAY 'ORD0281 =' END-IF END-IF.
      *TEST ORD0282
           IF A-81 < B-81 DISPLAY 'ORD0282 <' ELSE
           IF A-81 > B-81 DISPLAY 'ORD0282 >' ELSE
           DISPLAY 'ORD0282 =' END-IF END-IF.
      *TEST ORD0283
           IF A-82 < B-82 DISPLAY 'ORD0283 <' ELSE
           IF A-82 > B-82 DISPLAY 'ORD0283 >' ELSE
           DISPLAY 'ORD0283 =' END-IF END-IF.
      *TEST ORD0284
           IF A-83 < B-83 DISPLAY 'ORD0284 <' ELSE
           IF A-83 > B-83 DISPLAY 'ORD0284 >' ELSE
           DISPLAY 'ORD0284 =' END-IF END-IF.
      *TEST ORD0285
           IF A-84 < B-84 DISPLAY 'ORD0285 <' ELSE
           IF A-84 > B-84 DISPLAY 'ORD0285 >' ELSE
           DISPLAY 'ORD0285 =' END-IF END-IF.
      *TEST ORD0286
           IF A-85 < B-85 DISPLAY 'ORD0286 <' ELSE
           IF A-85 > B-85 DISPLAY 'ORD0286 >' ELSE
           DISPLAY 'ORD0286 =' END-IF END-IF.
      *TEST ORD0287
           IF A-86 < B-86 DISPLAY 'ORD0287 <' ELSE
           IF A-86 > B-86 DISPLAY 'ORD0287 >' ELSE
           DISPLAY 'ORD0287 =' END-IF END-IF.
      *TEST ORD0288
           IF A-87 < B-87 DISPLAY 'ORD0288 <' ELSE
           IF A-87 > B-87 DISPLAY 'ORD0288 >' ELSE
           DISPLAY 'ORD0288 =' END-IF END-IF.
      *TEST ORD0289
           IF A-88 < B-88 DISPLAY 'ORD0289 <' ELSE
           IF A-88 > B-88 DISPLAY 'ORD0289 >' ELSE
           DISPLAY 'ORD0289 =' END-IF END-IF.
      *TEST ORD0290
           IF A-89 < B-89 DISPLAY 'ORD0290 <' ELSE
           IF A-89 > B-89 DISPLAY 'ORD0290 >' ELSE
           DISPLAY 'ORD0290 =' END-IF END-IF.
      *TEST ORD0291
           IF A-90 < B-90 DISPLAY 'ORD0291 <' ELSE
           IF A-90 > B-90 DISPLAY 'ORD0291 >' ELSE
           DISPLAY 'ORD0291 =' END-IF END-IF.
      *TEST ORD0292
           IF A-91 < B-91 DISPLAY 'ORD0292 <' ELSE
           IF A-91 > B-91 DISPLAY 'ORD0292 >' ELSE
           DISPLAY 'ORD0292 =' END-IF END-IF.
      *TEST ORD0293
           IF A-92 < B-92 DISPLAY 'ORD0293 <' ELSE
           IF A-92 > B-92 DISPLAY 'ORD0293 >' ELSE
           DISPLAY 'ORD0293 =' END-IF END-IF.
      *TEST ORD0294
           IF A-93 < B-93 DISPLAY 'ORD0294 <' ELSE
           IF A-93 > B-93 DISPLAY 'ORD0294 >' ELSE
           DISPLAY 'ORD0294 =' END-IF END-IF.
      *TEST ORD0295
           IF A-94 < B-94 DISPLAY 'ORD0295 <' ELSE
           IF A-94 > B-94 DISPLAY 'ORD0295 >' ELSE
           DISPLAY 'ORD0295 =' END-IF END-IF.
      *TEST ORD0296
           IF A-95 < B-95 DISPLAY 'ORD0296 <' ELSE
           IF A-95 > B-95 DISPLAY 'ORD0296 >' ELSE
           DISPLAY 'ORD0296 =' END-IF END-IF.
      *TEST ORD0297
           IF A-96 < B-96 DISPLAY 'ORD0297 <' ELSE
           IF A-96 > B-96 DISPLAY 'ORD0297 >' ELSE
           DISPLAY 'ORD0297 =' END-IF END-IF.
      *TEST ORD0298
           IF A-97 < B-97 DISPLAY 'ORD0298 <' ELSE
           IF A-97 > B-97 DISPLAY 'ORD0298 >' ELSE
           DISPLAY 'ORD0298 =' END-IF END-IF.
      *TEST ORD0299
           IF A-98 < B-98 DISPLAY 'ORD0299 <' ELSE
           IF A-98 > B-98 DISPLAY 'ORD0299 >' ELSE
           DISPLAY 'ORD0299 =' END-IF END-IF.
      *TEST ORD0300
           IF A-99 < B-99 DISPLAY 'ORD0300 <' ELSE
           IF A-99 > B-99 DISPLAY 'ORD0300 >' ELSE
           DISPLAY 'ORD0300 =' END-IF END-IF.
      *ENDTESTS
           DISPLAY '*END KORD03'
           STOP RUN.
