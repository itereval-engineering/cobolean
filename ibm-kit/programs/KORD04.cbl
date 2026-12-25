       IDENTIFICATION DIVISION.
       PROGRAM-ID. KORD04.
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
       01 A-0 PIC X(2) VALUE '<p'.
       01 B-0 PIC X(2) VALUE '<p'.
       01 A-1 PIC X(3) VALUE 'Ru='.
       01 B-1 PIC X(1) VALUE 'R'.
       01 A-2 PIC X(3) VALUE 'Ha.'.
       01 B-2 PIC X(4) VALUE '?Z+O'.
       01 A-3 PIC X(3) VALUE '=12'.
       01 B-3 PIC X(3) VALUE 'kuz'.
       01 A-4 PIC X(2) VALUE 'R2'.
       01 B-4 PIC X(4) VALUE 'SNlg'.
       01 A-5 PIC X(4) VALUE '-4wp'.
       01 B-5 PIC X(1) VALUE '+'.
       01 A-6 PIC X(4) VALUE 'BNG0'.
       01 B-6 PIC X(3) VALUE 'BNG'.
       01 A-7 PIC X(4) VALUE 'x-m='.
       01 B-7 PIC X(2) VALUE 'a.'.
       01 A-8 PIC X(4) VALUE 'G0GI'.
       01 B-8 PIC X(4) VALUE 'G0GI'.
       01 A-9 PIC X(3) VALUE '79/'.
       01 B-9 PIC X(4) VALUE 'U+li'.
       01 A-10 PIC X(1) VALUE '%'.
       01 B-10 PIC X(1) VALUE '%'.
       01 A-11 PIC X(1) VALUE '%'.
       01 B-11 PIC X(3) VALUE '%?5'.
       01 A-12 PIC X(2) VALUE 'qi'.
       01 B-12 PIC X(1) VALUE 'j'.
       01 A-13 PIC X(4) VALUE '7 5T'.
       01 B-13 PIC X(2) VALUE '7 '.
       01 A-14 PIC X(2) VALUE 'tF'.
       01 B-14 PIC X(4) VALUE 'm9zb'.
       01 A-15 PIC X(3) VALUE 'E;Z'.
       01 B-15 PIC X(1) VALUE 'E'.
       01 A-16 PIC X(3) VALUE 'LA.'.
       01 B-16 PIC X(4) VALUE ';:df'.
       01 A-17 PIC X(4) VALUE 'ui*K'.
       01 B-17 PIC X(1) VALUE 't'.
       01 A-18 PIC X(2) VALUE '0r'.
       01 B-18 PIC X(4) VALUE '0rnL'.
       01 A-19 PIC X(3) VALUE 'c/q'.
       01 B-19 PIC X(2) VALUE 'x '.
       01 A-20 PIC X(3) VALUE 'aa,'.
       01 B-20 PIC X(1) VALUE 'Y'.
       01 A-21 PIC X(4) VALUE '>>h7'.
       01 B-21 PIC X(3) VALUE '>>h'.
       01 A-22 PIC X(2) VALUE 'uZ'.
       01 B-22 PIC X(4) VALUE 'iW?S'.
       01 A-23 PIC X(1) VALUE '3'.
       01 B-23 PIC X(2) VALUE '3c'.
       01 A-24 PIC X(4) VALUE '>Qgw'.
       01 B-24 PIC X(4) VALUE '>Qgw'.
       01 A-25 PIC X(1) VALUE 'f'.
       01 B-25 PIC X(3) VALUE 'faU'.
       01 A-26 PIC X(2) VALUE 'fn'.
       01 B-26 PIC X(1) VALUE '4'.
       01 A-27 PIC X(2) VALUE 'hE'.
       01 B-27 PIC X(1) VALUE '?'.
       01 A-28 PIC X(4) VALUE '44Q%'.
       01 B-28 PIC X(1) VALUE '4'.
       01 A-29 PIC X(3) VALUE '/fj'.
       01 B-29 PIC X(4) VALUE '2NC%'.
       01 A-30 PIC X(4) VALUE 'iZ6f'.
       01 B-30 PIC X(4) VALUE 'iZ6f'.
       01 A-31 PIC X(4) VALUE 'jZ<k'.
       01 B-31 PIC X(2) VALUE 'x='.
       01 A-32 PIC X(4) VALUE ') O<'.
       01 B-32 PIC X(4) VALUE ') O<'.
       01 A-33 PIC X(1) VALUE 'F'.
       01 B-33 PIC X(3) VALUE 'F L'.
       01 A-34 PIC X(4) VALUE '6.>K'.
       01 B-34 PIC X(2) VALUE '6.'.
       01 A-35 PIC X(2) VALUE 'Xn'.
       01 B-35 PIC X(4) VALUE 'Xn*T'.
       01 A-36 PIC X(4) VALUE 'lf1)'.
       01 B-36 PIC X(3) VALUE 'lf1'.
       01 A-37 PIC X(4) VALUE 'fN2;'.
       01 B-37 PIC X(1) VALUE 'f'.
       01 A-38 PIC X(3) VALUE 'i,%'.
       01 B-38 PIC X(1) VALUE 'i'.
       01 A-39 PIC X(4) VALUE '9Oxe'.
       01 B-39 PIC X(3) VALUE '9Ox'.
       01 A-40 PIC X(4) VALUE 'HRzB'.
       01 B-40 PIC X(1) VALUE 'H'.
       01 A-41 PIC X(4) VALUE 'Shdg'.
       01 B-41 PIC X(4) VALUE 'Shdg'.
       01 A-42 PIC X(3) VALUE 'IQd'.
       01 B-42 PIC X(3) VALUE '6Ge'.
       01 A-43 PIC X(2) VALUE ';Z'.
       01 B-43 PIC X(3) VALUE '(q;'.
       01 A-44 PIC X(4) VALUE 'e.4w'.
       01 B-44 PIC X(3) VALUE 'e.4'.
       01 A-45 PIC X(4) VALUE ' XXo'.
       01 B-45 PIC X(4) VALUE ' XXo'.
       01 A-46 PIC X(3) VALUE 'pU,'.
       01 B-46 PIC X(2) VALUE 'LN'.
       01 A-47 PIC X(4) VALUE '9H6d'.
       01 B-47 PIC X(4) VALUE 'yDJ*'.
       01 A-48 PIC X(2) VALUE 'H>'.
       01 B-48 PIC X(2) VALUE 'H>'.
       01 A-49 PIC X(1) VALUE '6'.
       01 B-49 PIC X(3) VALUE '69Q'.
       01 A-50 PIC X(1) VALUE '6'.
       01 B-50 PIC X(4) VALUE '6Wsf'.
       01 A-51 PIC X(2) VALUE 'r0'.
       01 B-51 PIC X(4) VALUE 'r0Ij'.
       01 A-52 PIC X(2) VALUE 'E9'.
       01 B-52 PIC X(3) VALUE 'k7_'.
       01 A-53 PIC X(2) VALUE 'w:'.
       01 B-53 PIC X(3) VALUE 'w:r'.
       01 A-54 PIC X(2) VALUE 'y8'.
       01 B-54 PIC X(1) VALUE '_'.
       01 A-55 PIC X(4) VALUE 'O0Gb'.
       01 B-55 PIC X(4) VALUE 'O0Gb'.
       01 A-56 PIC X(2) VALUE 'h1'.
       01 B-56 PIC X(4) VALUE 'wf4W'.
       01 A-57 PIC X(1) VALUE '-'.
       01 B-57 PIC X(4) VALUE '-H&w'.
       01 A-58 PIC X(4) VALUE 'xZWR'.
       01 B-58 PIC X(4) VALUE 'AxpR'.
       01 A-59 PIC X(4) VALUE 'i+aw'.
       01 B-59 PIC X(1) VALUE 'E'.
       01 A-60 PIC X(1) VALUE '?'.
       01 B-60 PIC X(1) VALUE 't'.
       01 A-61 PIC X(2) VALUE 'GQ'.
       01 B-61 PIC X(3) VALUE 'GQ?'.
       01 A-62 PIC X(4) VALUE 'd4RG'.
       01 B-62 PIC X(3) VALUE ',v_'.
       01 A-63 PIC X(3) VALUE 'Hg5'.
       01 B-63 PIC X(2) VALUE 'Hg'.
       01 A-64 PIC X(4) VALUE ':qr/'.
       01 B-64 PIC X(1) VALUE '-'.
       01 A-65 PIC X(1) VALUE ';'.
       01 B-65 PIC X(2) VALUE '7%'.
       01 A-66 PIC X(3) VALUE '8K0'.
       01 B-66 PIC X(2) VALUE 'a9'.
       01 A-67 PIC X(1) VALUE 'Y'.
       01 B-67 PIC X(2) VALUE 'Y.'.
       01 A-68 PIC X(3) VALUE 'n7k'.
       01 B-68 PIC X(4) VALUE 'Svwl'.
       01 A-69 PIC X(4) VALUE 'Ms+w'.
       01 B-69 PIC X(3) VALUE 'Kbe'.
       01 A-70 PIC X(3) VALUE 'W2:'.
       01 B-70 PIC X(2) VALUE '.='.
       01 A-71 PIC X(2) VALUE 'r*'.
       01 B-71 PIC X(4) VALUE ' 83P'.
       01 A-72 PIC X(3) VALUE '8y?'.
       01 B-72 PIC X(1) VALUE 'o'.
       01 A-73 PIC X(4) VALUE 'aA.9'.
       01 B-73 PIC X(3) VALUE 'aA.'.
       01 A-74 PIC X(2) VALUE 'e9'.
       01 B-74 PIC X(2) VALUE '()'.
       01 A-75 PIC X(3) VALUE '_D6'.
       01 B-75 PIC X(1) VALUE '_'.
       01 A-76 PIC X(2) VALUE 'a.'.
       01 B-76 PIC X(1) VALUE '/'.
       01 A-77 PIC X(4) VALUE 'Vf&H'.
       01 B-77 PIC X(2) VALUE 'Vf'.
       01 A-78 PIC X(4) VALUE 'p4UU'.
       01 B-78 PIC X(3) VALUE 'i=W'.
       01 A-79 PIC X(1) VALUE '?'.
       01 B-79 PIC X(4) VALUE 'gOjv'.
       01 A-80 PIC X(3) VALUE 'bsE'.
       01 B-80 PIC X(1) VALUE 'r'.
       01 A-81 PIC X(3) VALUE ' sZ'.
       01 B-81 PIC X(4) VALUE 'XD/R'.
       01 A-82 PIC X(3) VALUE 'nKx'.
       01 B-82 PIC X(1) VALUE 'n'.
       01 A-83 PIC X(2) VALUE 'w5'.
       01 B-83 PIC X(4) VALUE 'w59V'.
       01 A-84 PIC X(2) VALUE 'KN'.
       01 B-84 PIC X(4) VALUE 'vT/s'.
       01 A-85 PIC X(4) VALUE '<<z9'.
       01 B-85 PIC X(2) VALUE '<<'.
       01 A-86 PIC X(4) VALUE 'nvMw'.
       01 B-86 PIC X(4) VALUE 'RH)k'.
       01 A-87 PIC X(2) VALUE '/F'.
       01 B-87 PIC X(4) VALUE 'w5aw'.
       01 A-88 PIC X(4) VALUE '=eof'.
       01 B-88 PIC X(4) VALUE '=eof'.
       01 A-89 PIC X(3) VALUE 'wb&'.
       01 B-89 PIC X(1) VALUE 'w'.
       01 A-90 PIC X(4) VALUE 'T1GO'.
       01 B-90 PIC X(3) VALUE 'oXv'.
       01 A-91 PIC X(3) VALUE 'e&M'.
       01 B-91 PIC X(1) VALUE 'e'.
       01 A-92 PIC X(3) VALUE 'Rt.'.
       01 B-92 PIC X(3) VALUE 'JE '.
       01 A-93 PIC X(1) VALUE '/'.
       01 B-93 PIC X(3) VALUE 'Xyc'.
       01 A-94 PIC X(1) VALUE '='.
       01 B-94 PIC X(4) VALUE '=4 e'.
       01 A-95 PIC X(1) VALUE 'B'.
       01 B-95 PIC X(4) VALUE '0m;o'.
       01 A-96 PIC X(1) VALUE ')'.
       01 B-96 PIC X(2) VALUE 'yi'.
       01 A-97 PIC X(3) VALUE '<1s'.
       01 B-97 PIC X(1) VALUE 'e'.
       01 A-98 PIC X(1) VALUE '<'.
       01 B-98 PIC X(1) VALUE '<'.
       01 A-99 PIC X(4) VALUE '+uQ%'.
       01 B-99 PIC X(2) VALUE ')g'.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KORD04'.
      *TEST ORD0301
           IF A-0 < B-0 DISPLAY 'ORD0301 <' ELSE
           IF A-0 > B-0 DISPLAY 'ORD0301 >' ELSE
           DISPLAY 'ORD0301 =' END-IF END-IF.
      *TEST ORD0302
           IF A-1 < B-1 DISPLAY 'ORD0302 <' ELSE
           IF A-1 > B-1 DISPLAY 'ORD0302 >' ELSE
           DISPLAY 'ORD0302 =' END-IF END-IF.
      *TEST ORD0303
           IF A-2 < B-2 DISPLAY 'ORD0303 <' ELSE
           IF A-2 > B-2 DISPLAY 'ORD0303 >' ELSE
           DISPLAY 'ORD0303 =' END-IF END-IF.
      *TEST ORD0304
           IF A-3 < B-3 DISPLAY 'ORD0304 <' ELSE
           IF A-3 > B-3 DISPLAY 'ORD0304 >' ELSE
           DISPLAY 'ORD0304 =' END-IF END-IF.
      *TEST ORD0305
           IF A-4 < B-4 DISPLAY 'ORD0305 <' ELSE
           IF A-4 > B-4 DISPLAY 'ORD0305 >' ELSE
           DISPLAY 'ORD0305 =' END-IF END-IF.
      *TEST ORD0306
           IF A-5 < B-5 DISPLAY 'ORD0306 <' ELSE
           IF A-5 > B-5 DISPLAY 'ORD0306 >' ELSE
           DISPLAY 'ORD0306 =' END-IF END-IF.
      *TEST ORD0307
           IF A-6 < B-6 DISPLAY 'ORD0307 <' ELSE
           IF A-6 > B-6 DISPLAY 'ORD0307 >' ELSE
           DISPLAY 'ORD0307 =' END-IF END-IF.
      *TEST ORD0308
           IF A-7 < B-7 DISPLAY 'ORD0308 <' ELSE
           IF A-7 > B-7 DISPLAY 'ORD0308 >' ELSE
           DISPLAY 'ORD0308 =' END-IF END-IF.
      *TEST ORD0309
           IF A-8 < B-8 DISPLAY 'ORD0309 <' ELSE
           IF A-8 > B-8 DISPLAY 'ORD0309 >' ELSE
           DISPLAY 'ORD0309 =' END-IF END-IF.
      *TEST ORD0310
           IF A-9 < B-9 DISPLAY 'ORD0310 <' ELSE
           IF A-9 > B-9 DISPLAY 'ORD0310 >' ELSE
           DISPLAY 'ORD0310 =' END-IF END-IF.
      *TEST ORD0311
           IF A-10 < B-10 DISPLAY 'ORD0311 <' ELSE
           IF A-10 > B-10 DISPLAY 'ORD0311 >' ELSE
           DISPLAY 'ORD0311 =' END-IF END-IF.
      *TEST ORD0312
           IF A-11 < B-11 DISPLAY 'ORD0312 <' ELSE
           IF A-11 > B-11 DISPLAY 'ORD0312 >' ELSE
           DISPLAY 'ORD0312 =' END-IF END-IF.
      *TEST ORD0313
           IF A-12 < B-12 DISPLAY 'ORD0313 <' ELSE
           IF A-12 > B-12 DISPLAY 'ORD0313 >' ELSE
           DISPLAY 'ORD0313 =' END-IF END-IF.
      *TEST ORD0314
           IF A-13 < B-13 DISPLAY 'ORD0314 <' ELSE
           IF A-13 > B-13 DISPLAY 'ORD0314 >' ELSE
           DISPLAY 'ORD0314 =' END-IF END-IF.
      *TEST ORD0315
           IF A-14 < B-14 DISPLAY 'ORD0315 <' ELSE
           IF A-14 > B-14 DISPLAY 'ORD0315 >' ELSE
           DISPLAY 'ORD0315 =' END-IF END-IF.
      *TEST ORD0316
           IF A-15 < B-15 DISPLAY 'ORD0316 <' ELSE
           IF A-15 > B-15 DISPLAY 'ORD0316 >' ELSE
           DISPLAY 'ORD0316 =' END-IF END-IF.
      *TEST ORD0317
           IF A-16 < B-16 DISPLAY 'ORD0317 <' ELSE
           IF A-16 > B-16 DISPLAY 'ORD0317 >' ELSE
           DISPLAY 'ORD0317 =' END-IF END-IF.
      *TEST ORD0318
           IF A-17 < B-17 DISPLAY 'ORD0318 <' ELSE
           IF A-17 > B-17 DISPLAY 'ORD0318 >' ELSE
           DISPLAY 'ORD0318 =' END-IF END-IF.
      *TEST ORD0319
           IF A-18 < B-18 DISPLAY 'ORD0319 <' ELSE
           IF A-18 > B-18 DISPLAY 'ORD0319 >' ELSE
           DISPLAY 'ORD0319 =' END-IF END-IF.
      *TEST ORD0320
           IF A-19 < B-19 DISPLAY 'ORD0320 <' ELSE
           IF A-19 > B-19 DISPLAY 'ORD0320 >' ELSE
           DISPLAY 'ORD0320 =' END-IF END-IF.
      *TEST ORD0321
           IF A-20 < B-20 DISPLAY 'ORD0321 <' ELSE
           IF A-20 > B-20 DISPLAY 'ORD0321 >' ELSE
           DISPLAY 'ORD0321 =' END-IF END-IF.
      *TEST ORD0322
           IF A-21 < B-21 DISPLAY 'ORD0322 <' ELSE
           IF A-21 > B-21 DISPLAY 'ORD0322 >' ELSE
           DISPLAY 'ORD0322 =' END-IF END-IF.
      *TEST ORD0323
           IF A-22 < B-22 DISPLAY 'ORD0323 <' ELSE
           IF A-22 > B-22 DISPLAY 'ORD0323 >' ELSE
           DISPLAY 'ORD0323 =' END-IF END-IF.
      *TEST ORD0324
           IF A-23 < B-23 DISPLAY 'ORD0324 <' ELSE
           IF A-23 > B-23 DISPLAY 'ORD0324 >' ELSE
           DISPLAY 'ORD0324 =' END-IF END-IF.
      *TEST ORD0325
           IF A-24 < B-24 DISPLAY 'ORD0325 <' ELSE
           IF A-24 > B-24 DISPLAY 'ORD0325 >' ELSE
           DISPLAY 'ORD0325 =' END-IF END-IF.
      *TEST ORD0326
           IF A-25 < B-25 DISPLAY 'ORD0326 <' ELSE
           IF A-25 > B-25 DISPLAY 'ORD0326 >' ELSE
           DISPLAY 'ORD0326 =' END-IF END-IF.
      *TEST ORD0327
           IF A-26 < B-26 DISPLAY 'ORD0327 <' ELSE
           IF A-26 > B-26 DISPLAY 'ORD0327 >' ELSE
           DISPLAY 'ORD0327 =' END-IF END-IF.
      *TEST ORD0328
           IF A-27 < B-27 DISPLAY 'ORD0328 <' ELSE
           IF A-27 > B-27 DISPLAY 'ORD0328 >' ELSE
           DISPLAY 'ORD0328 =' END-IF END-IF.
      *TEST ORD0329
           IF A-28 < B-28 DISPLAY 'ORD0329 <' ELSE
           IF A-28 > B-28 DISPLAY 'ORD0329 >' ELSE
           DISPLAY 'ORD0329 =' END-IF END-IF.
      *TEST ORD0330
           IF A-29 < B-29 DISPLAY 'ORD0330 <' ELSE
           IF A-29 > B-29 DISPLAY 'ORD0330 >' ELSE
           DISPLAY 'ORD0330 =' END-IF END-IF.
      *TEST ORD0331
           IF A-30 < B-30 DISPLAY 'ORD0331 <' ELSE
           IF A-30 > B-30 DISPLAY 'ORD0331 >' ELSE
           DISPLAY 'ORD0331 =' END-IF END-IF.
      *TEST ORD0332
           IF A-31 < B-31 DISPLAY 'ORD0332 <' ELSE
           IF A-31 > B-31 DISPLAY 'ORD0332 >' ELSE
           DISPLAY 'ORD0332 =' END-IF END-IF.
      *TEST ORD0333
           IF A-32 < B-32 DISPLAY 'ORD0333 <' ELSE
           IF A-32 > B-32 DISPLAY 'ORD0333 >' ELSE
           DISPLAY 'ORD0333 =' END-IF END-IF.
      *TEST ORD0334
           IF A-33 < B-33 DISPLAY 'ORD0334 <' ELSE
           IF A-33 > B-33 DISPLAY 'ORD0334 >' ELSE
           DISPLAY 'ORD0334 =' END-IF END-IF.
      *TEST ORD0335
           IF A-34 < B-34 DISPLAY 'ORD0335 <' ELSE
           IF A-34 > B-34 DISPLAY 'ORD0335 >' ELSE
           DISPLAY 'ORD0335 =' END-IF END-IF.
      *TEST ORD0336
           IF A-35 < B-35 DISPLAY 'ORD0336 <' ELSE
           IF A-35 > B-35 DISPLAY 'ORD0336 >' ELSE
           DISPLAY 'ORD0336 =' END-IF END-IF.
      *TEST ORD0337
           IF A-36 < B-36 DISPLAY 'ORD0337 <' ELSE
           IF A-36 > B-36 DISPLAY 'ORD0337 >' ELSE
           DISPLAY 'ORD0337 =' END-IF END-IF.
      *TEST ORD0338
           IF A-37 < B-37 DISPLAY 'ORD0338 <' ELSE
           IF A-37 > B-37 DISPLAY 'ORD0338 >' ELSE
           DISPLAY 'ORD0338 =' END-IF END-IF.
      *TEST ORD0339
           IF A-38 < B-38 DISPLAY 'ORD0339 <' ELSE
           IF A-38 > B-38 DISPLAY 'ORD0339 >' ELSE
           DISPLAY 'ORD0339 =' END-IF END-IF.
      *TEST ORD0340
           IF A-39 < B-39 DISPLAY 'ORD0340 <' ELSE
           IF A-39 > B-39 DISPLAY 'ORD0340 >' ELSE
           DISPLAY 'ORD0340 =' END-IF END-IF.
      *TEST ORD0341
           IF A-40 < B-40 DISPLAY 'ORD0341 <' ELSE
           IF A-40 > B-40 DISPLAY 'ORD0341 >' ELSE
           DISPLAY 'ORD0341 =' END-IF END-IF.
      *TEST ORD0342
           IF A-41 < B-41 DISPLAY 'ORD0342 <' ELSE
           IF A-41 > B-41 DISPLAY 'ORD0342 >' ELSE
           DISPLAY 'ORD0342 =' END-IF END-IF.
      *TEST ORD0343
           IF A-42 < B-42 DISPLAY 'ORD0343 <' ELSE
           IF A-42 > B-42 DISPLAY 'ORD0343 >' ELSE
           DISPLAY 'ORD0343 =' END-IF END-IF.
      *TEST ORD0344
           IF A-43 < B-43 DISPLAY 'ORD0344 <' ELSE
           IF A-43 > B-43 DISPLAY 'ORD0344 >' ELSE
           DISPLAY 'ORD0344 =' END-IF END-IF.
      *TEST ORD0345
           IF A-44 < B-44 DISPLAY 'ORD0345 <' ELSE
           IF A-44 > B-44 DISPLAY 'ORD0345 >' ELSE
           DISPLAY 'ORD0345 =' END-IF END-IF.
      *TEST ORD0346
           IF A-45 < B-45 DISPLAY 'ORD0346 <' ELSE
           IF A-45 > B-45 DISPLAY 'ORD0346 >' ELSE
           DISPLAY 'ORD0346 =' END-IF END-IF.
      *TEST ORD0347
           IF A-46 < B-46 DISPLAY 'ORD0347 <' ELSE
           IF A-46 > B-46 DISPLAY 'ORD0347 >' ELSE
           DISPLAY 'ORD0347 =' END-IF END-IF.
      *TEST ORD0348
           IF A-47 < B-47 DISPLAY 'ORD0348 <' ELSE
           IF A-47 > B-47 DISPLAY 'ORD0348 >' ELSE
           DISPLAY 'ORD0348 =' END-IF END-IF.
      *TEST ORD0349
           IF A-48 < B-48 DISPLAY 'ORD0349 <' ELSE
           IF A-48 > B-48 DISPLAY 'ORD0349 >' ELSE
           DISPLAY 'ORD0349 =' END-IF END-IF.
      *TEST ORD0350
           IF A-49 < B-49 DISPLAY 'ORD0350 <' ELSE
           IF A-49 > B-49 DISPLAY 'ORD0350 >' ELSE
           DISPLAY 'ORD0350 =' END-IF END-IF.
      *TEST ORD0351
           IF A-50 < B-50 DISPLAY 'ORD0351 <' ELSE
           IF A-50 > B-50 DISPLAY 'ORD0351 >' ELSE
           DISPLAY 'ORD0351 =' END-IF END-IF.
      *TEST ORD0352
           IF A-51 < B-51 DISPLAY 'ORD0352 <' ELSE
           IF A-51 > B-51 DISPLAY 'ORD0352 >' ELSE
           DISPLAY 'ORD0352 =' END-IF END-IF.
      *TEST ORD0353
           IF A-52 < B-52 DISPLAY 'ORD0353 <' ELSE
           IF A-52 > B-52 DISPLAY 'ORD0353 >' ELSE
           DISPLAY 'ORD0353 =' END-IF END-IF.
      *TEST ORD0354
           IF A-53 < B-53 DISPLAY 'ORD0354 <' ELSE
           IF A-53 > B-53 DISPLAY 'ORD0354 >' ELSE
           DISPLAY 'ORD0354 =' END-IF END-IF.
      *TEST ORD0355
           IF A-54 < B-54 DISPLAY 'ORD0355 <' ELSE
           IF A-54 > B-54 DISPLAY 'ORD0355 >' ELSE
           DISPLAY 'ORD0355 =' END-IF END-IF.
      *TEST ORD0356
           IF A-55 < B-55 DISPLAY 'ORD0356 <' ELSE
           IF A-55 > B-55 DISPLAY 'ORD0356 >' ELSE
           DISPLAY 'ORD0356 =' END-IF END-IF.
      *TEST ORD0357
           IF A-56 < B-56 DISPLAY 'ORD0357 <' ELSE
           IF A-56 > B-56 DISPLAY 'ORD0357 >' ELSE
           DISPLAY 'ORD0357 =' END-IF END-IF.
      *TEST ORD0358
           IF A-57 < B-57 DISPLAY 'ORD0358 <' ELSE
           IF A-57 > B-57 DISPLAY 'ORD0358 >' ELSE
           DISPLAY 'ORD0358 =' END-IF END-IF.
      *TEST ORD0359
           IF A-58 < B-58 DISPLAY 'ORD0359 <' ELSE
           IF A-58 > B-58 DISPLAY 'ORD0359 >' ELSE
           DISPLAY 'ORD0359 =' END-IF END-IF.
      *TEST ORD0360
           IF A-59 < B-59 DISPLAY 'ORD0360 <' ELSE
           IF A-59 > B-59 DISPLAY 'ORD0360 >' ELSE
           DISPLAY 'ORD0360 =' END-IF END-IF.
      *TEST ORD0361
           IF A-60 < B-60 DISPLAY 'ORD0361 <' ELSE
           IF A-60 > B-60 DISPLAY 'ORD0361 >' ELSE
           DISPLAY 'ORD0361 =' END-IF END-IF.
      *TEST ORD0362
           IF A-61 < B-61 DISPLAY 'ORD0362 <' ELSE
           IF A-61 > B-61 DISPLAY 'ORD0362 >' ELSE
           DISPLAY 'ORD0362 =' END-IF END-IF.
      *TEST ORD0363
           IF A-62 < B-62 DISPLAY 'ORD0363 <' ELSE
           IF A-62 > B-62 DISPLAY 'ORD0363 >' ELSE
           DISPLAY 'ORD0363 =' END-IF END-IF.
      *TEST ORD0364
           IF A-63 < B-63 DISPLAY 'ORD0364 <' ELSE
           IF A-63 > B-63 DISPLAY 'ORD0364 >' ELSE
           DISPLAY 'ORD0364 =' END-IF END-IF.
      *TEST ORD0365
           IF A-64 < B-64 DISPLAY 'ORD0365 <' ELSE
           IF A-64 > B-64 DISPLAY 'ORD0365 >' ELSE
           DISPLAY 'ORD0365 =' END-IF END-IF.
      *TEST ORD0366
           IF A-65 < B-65 DISPLAY 'ORD0366 <' ELSE
           IF A-65 > B-65 DISPLAY 'ORD0366 >' ELSE
           DISPLAY 'ORD0366 =' END-IF END-IF.
      *TEST ORD0367
           IF A-66 < B-66 DISPLAY 'ORD0367 <' ELSE
           IF A-66 > B-66 DISPLAY 'ORD0367 >' ELSE
           DISPLAY 'ORD0367 =' END-IF END-IF.
      *TEST ORD0368
           IF A-67 < B-67 DISPLAY 'ORD0368 <' ELSE
           IF A-67 > B-67 DISPLAY 'ORD0368 >' ELSE
           DISPLAY 'ORD0368 =' END-IF END-IF.
      *TEST ORD0369
           IF A-68 < B-68 DISPLAY 'ORD0369 <' ELSE
           IF A-68 > B-68 DISPLAY 'ORD0369 >' ELSE
           DISPLAY 'ORD0369 =' END-IF END-IF.
      *TEST ORD0370
           IF A-69 < B-69 DISPLAY 'ORD0370 <' ELSE
           IF A-69 > B-69 DISPLAY 'ORD0370 >' ELSE
           DISPLAY 'ORD0370 =' END-IF END-IF.
      *TEST ORD0371
           IF A-70 < B-70 DISPLAY 'ORD0371 <' ELSE
           IF A-70 > B-70 DISPLAY 'ORD0371 >' ELSE
           DISPLAY 'ORD0371 =' END-IF END-IF.
      *TEST ORD0372
           IF A-71 < B-71 DISPLAY 'ORD0372 <' ELSE
           IF A-71 > B-71 DISPLAY 'ORD0372 >' ELSE
           DISPLAY 'ORD0372 =' END-IF END-IF.
      *TEST ORD0373
           IF A-72 < B-72 DISPLAY 'ORD0373 <' ELSE
           IF A-72 > B-72 DISPLAY 'ORD0373 >' ELSE
           DISPLAY 'ORD0373 =' END-IF END-IF.
      *TEST ORD0374
           IF A-73 < B-73 DISPLAY 'ORD0374 <' ELSE
           IF A-73 > B-73 DISPLAY 'ORD0374 >' ELSE
           DISPLAY 'ORD0374 =' END-IF END-IF.
      *TEST ORD0375
           IF A-74 < B-74 DISPLAY 'ORD0375 <' ELSE
           IF A-74 > B-74 DISPLAY 'ORD0375 >' ELSE
           DISPLAY 'ORD0375 =' END-IF END-IF.
      *TEST ORD0376
           IF A-75 < B-75 DISPLAY 'ORD0376 <' ELSE
           IF A-75 > B-75 DISPLAY 'ORD0376 >' ELSE
           DISPLAY 'ORD0376 =' END-IF END-IF.
      *TEST ORD0377
           IF A-76 < B-76 DISPLAY 'ORD0377 <' ELSE
           IF A-76 > B-76 DISPLAY 'ORD0377 >' ELSE
           DISPLAY 'ORD0377 =' END-IF END-IF.
      *TEST ORD0378
           IF A-77 < B-77 DISPLAY 'ORD0378 <' ELSE
           IF A-77 > B-77 DISPLAY 'ORD0378 >' ELSE
           DISPLAY 'ORD0378 =' END-IF END-IF.
      *TEST ORD0379
           IF A-78 < B-78 DISPLAY 'ORD0379 <' ELSE
           IF A-78 > B-78 DISPLAY 'ORD0379 >' ELSE
           DISPLAY 'ORD0379 =' END-IF END-IF.
      *TEST ORD0380
           IF A-79 < B-79 DISPLAY 'ORD0380 <' ELSE
           IF A-79 > B-79 DISPLAY 'ORD0380 >' ELSE
           DISPLAY 'ORD0380 =' END-IF END-IF.
      *TEST ORD0381
           IF A-80 < B-80 DISPLAY 'ORD0381 <' ELSE
           IF A-80 > B-80 DISPLAY 'ORD0381 >' ELSE
           DISPLAY 'ORD0381 =' END-IF END-IF.
      *TEST ORD0382
           IF A-81 < B-81 DISPLAY 'ORD0382 <' ELSE
           IF A-81 > B-81 DISPLAY 'ORD0382 >' ELSE
           DISPLAY 'ORD0382 =' END-IF END-IF.
      *TEST ORD0383
           IF A-82 < B-82 DISPLAY 'ORD0383 <' ELSE
           IF A-82 > B-82 DISPLAY 'ORD0383 >' ELSE
           DISPLAY 'ORD0383 =' END-IF END-IF.
      *TEST ORD0384
           IF A-83 < B-83 DISPLAY 'ORD0384 <' ELSE
           IF A-83 > B-83 DISPLAY 'ORD0384 >' ELSE
           DISPLAY 'ORD0384 =' END-IF END-IF.
      *TEST ORD0385
           IF A-84 < B-84 DISPLAY 'ORD0385 <' ELSE
           IF A-84 > B-84 DISPLAY 'ORD0385 >' ELSE
           DISPLAY 'ORD0385 =' END-IF END-IF.
      *TEST ORD0386
           IF A-85 < B-85 DISPLAY 'ORD0386 <' ELSE
           IF A-85 > B-85 DISPLAY 'ORD0386 >' ELSE
           DISPLAY 'ORD0386 =' END-IF END-IF.
      *TEST ORD0387
           IF A-86 < B-86 DISPLAY 'ORD0387 <' ELSE
           IF A-86 > B-86 DISPLAY 'ORD0387 >' ELSE
           DISPLAY 'ORD0387 =' END-IF END-IF.
      *TEST ORD0388
           IF A-87 < B-87 DISPLAY 'ORD0388 <' ELSE
           IF A-87 > B-87 DISPLAY 'ORD0388 >' ELSE
           DISPLAY 'ORD0388 =' END-IF END-IF.
      *TEST ORD0389
           IF A-88 < B-88 DISPLAY 'ORD0389 <' ELSE
           IF A-88 > B-88 DISPLAY 'ORD0389 >' ELSE
           DISPLAY 'ORD0389 =' END-IF END-IF.
      *TEST ORD0390
           IF A-89 < B-89 DISPLAY 'ORD0390 <' ELSE
           IF A-89 > B-89 DISPLAY 'ORD0390 >' ELSE
           DISPLAY 'ORD0390 =' END-IF END-IF.
      *TEST ORD0391
           IF A-90 < B-90 DISPLAY 'ORD0391 <' ELSE
           IF A-90 > B-90 DISPLAY 'ORD0391 >' ELSE
           DISPLAY 'ORD0391 =' END-IF END-IF.
      *TEST ORD0392
           IF A-91 < B-91 DISPLAY 'ORD0392 <' ELSE
           IF A-91 > B-91 DISPLAY 'ORD0392 >' ELSE
           DISPLAY 'ORD0392 =' END-IF END-IF.
      *TEST ORD0393
           IF A-92 < B-92 DISPLAY 'ORD0393 <' ELSE
           IF A-92 > B-92 DISPLAY 'ORD0393 >' ELSE
           DISPLAY 'ORD0393 =' END-IF END-IF.
      *TEST ORD0394
           IF A-93 < B-93 DISPLAY 'ORD0394 <' ELSE
           IF A-93 > B-93 DISPLAY 'ORD0394 >' ELSE
           DISPLAY 'ORD0394 =' END-IF END-IF.
      *TEST ORD0395
           IF A-94 < B-94 DISPLAY 'ORD0395 <' ELSE
           IF A-94 > B-94 DISPLAY 'ORD0395 >' ELSE
           DISPLAY 'ORD0395 =' END-IF END-IF.
      *TEST ORD0396
           IF A-95 < B-95 DISPLAY 'ORD0396 <' ELSE
           IF A-95 > B-95 DISPLAY 'ORD0396 >' ELSE
           DISPLAY 'ORD0396 =' END-IF END-IF.
      *TEST ORD0397
           IF A-96 < B-96 DISPLAY 'ORD0397 <' ELSE
           IF A-96 > B-96 DISPLAY 'ORD0397 >' ELSE
           DISPLAY 'ORD0397 =' END-IF END-IF.
      *TEST ORD0398
           IF A-97 < B-97 DISPLAY 'ORD0398 <' ELSE
           IF A-97 > B-97 DISPLAY 'ORD0398 >' ELSE
           DISPLAY 'ORD0398 =' END-IF END-IF.
      *TEST ORD0399
           IF A-98 < B-98 DISPLAY 'ORD0399 <' ELSE
           IF A-98 > B-98 DISPLAY 'ORD0399 >' ELSE
           DISPLAY 'ORD0399 =' END-IF END-IF.
      *TEST ORD0400
           IF A-99 < B-99 DISPLAY 'ORD0400 <' ELSE
           IF A-99 > B-99 DISPLAY 'ORD0400 >' ELSE
           DISPLAY 'ORD0400 =' END-IF END-IF.
      *ENDTESTS
           DISPLAY '*END KORD04'
           STOP RUN.
