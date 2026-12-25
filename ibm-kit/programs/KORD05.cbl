       IDENTIFICATION DIVISION.
       PROGRAM-ID. KORD05.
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
       01 A-0 PIC X(2) VALUE '2_'.
       01 B-0 PIC X(1) VALUE '2'.
       01 A-1 PIC X(4) VALUE 'i(1n'.
       01 B-1 PIC X(3) VALUE 'i(1'.
       01 A-2 PIC X(3) VALUE 'og7'.
       01 B-2 PIC X(3) VALUE '3IL'.
       01 A-3 PIC X(4) VALUE 'Azh.'.
       01 B-3 PIC X(1) VALUE 'b'.
       01 A-4 PIC X(4) VALUE ';2,O'.
       01 B-4 PIC X(2) VALUE ';2'.
       01 A-5 PIC X(4) VALUE '/.,?'.
       01 B-5 PIC X(4) VALUE '/.,?'.
       01 A-6 PIC X(1) VALUE 'x'.
       01 B-6 PIC X(3) VALUE ':- '.
       01 A-7 PIC X(1) VALUE 'p'.
       01 B-7 PIC X(2) VALUE 'Gv'.
       01 A-8 PIC X(4) VALUE 'sfzC'.
       01 B-8 PIC X(2) VALUE 'QA'.
       01 A-9 PIC X(3) VALUE '<,q'.
       01 B-9 PIC X(3) VALUE 'XJc'.
       01 A-10 PIC X(4) VALUE 'Avvj'.
       01 B-10 PIC X(1) VALUE '_'.
       01 A-11 PIC X(3) VALUE '9CJ'.
       01 B-11 PIC X(3) VALUE 'aT*'.
       01 A-12 PIC X(2) VALUE 'hY'.
       01 B-12 PIC X(3) VALUE 'hY4'.
       01 A-13 PIC X(3) VALUE '=52'.
       01 B-13 PIC X(4) VALUE 'zofq'.
       01 A-14 PIC X(2) VALUE 'O%'.
       01 B-14 PIC X(2) VALUE ',b'.
       01 A-15 PIC X(2) VALUE 'V_'.
       01 B-15 PIC X(1) VALUE 'j'.
       01 A-16 PIC X(1) VALUE 'H'.
       01 B-16 PIC X(1) VALUE 'H'.
       01 A-17 PIC X(2) VALUE 'M;'.
       01 B-17 PIC X(3) VALUE 'M;g'.
       01 A-18 PIC X(3) VALUE 'HhR'.
       01 B-18 PIC X(1) VALUE 'w'.
       01 A-19 PIC X(1) VALUE '3'.
       01 B-19 PIC X(3) VALUE 'Khr'.
       01 A-20 PIC X(1) VALUE 'U'.
       01 B-20 PIC X(4) VALUE 'oID<'.
       01 A-21 PIC X(1) VALUE 'e'.
       01 B-21 PIC X(2) VALUE 'P,'.
       01 A-22 PIC X(4) VALUE '?t>;'.
       01 B-22 PIC X(2) VALUE 'Zx'.
       01 A-23 PIC X(2) VALUE 'ZL'.
       01 B-23 PIC X(1) VALUE '4'.
       01 A-24 PIC X(1) VALUE 'f'.
       01 B-24 PIC X(1) VALUE 'A'.
       01 A-25 PIC X(1) VALUE 'l'.
       01 B-25 PIC X(3) VALUE '?q;'.
       01 A-26 PIC X(4) VALUE '6niL'.
       01 B-26 PIC X(2) VALUE '6n'.
       01 A-27 PIC X(3) VALUE 'Z=&'.
       01 B-27 PIC X(4) VALUE 'Z=&='.
       01 A-28 PIC X(2) VALUE 'EJ'.
       01 B-28 PIC X(2) VALUE 'EJ'.
       01 A-29 PIC X(4) VALUE 'Ie7>'.
       01 B-29 PIC X(4) VALUE 'Ie7>'.
       01 A-30 PIC X(3) VALUE '%-D'.
       01 B-30 PIC X(4) VALUE '39cg'.
       01 A-31 PIC X(3) VALUE 'tGi'.
       01 B-31 PIC X(1) VALUE 't'.
       01 A-32 PIC X(1) VALUE 's'.
       01 B-32 PIC X(2) VALUE 'sU'.
       01 A-33 PIC X(3) VALUE 'cvK'.
       01 B-33 PIC X(3) VALUE 'Nh<'.
       01 A-34 PIC X(1) VALUE 't'.
       01 B-34 PIC X(3) VALUE '%G:'.
       01 A-35 PIC X(1) VALUE 'D'.
       01 B-35 PIC X(4) VALUE 'DGf.'.
       01 A-36 PIC X(4) VALUE 'oju%'.
       01 B-36 PIC X(3) VALUE 'V<E'.
       01 A-37 PIC X(3) VALUE 'TFS'.
       01 B-37 PIC X(1) VALUE '0'.
       01 A-38 PIC X(3) VALUE 'cMr'.
       01 B-38 PIC X(3) VALUE 'cMr'.
       01 A-39 PIC X(2) VALUE 'oj'.
       01 B-39 PIC X(4) VALUE 'ojlJ'.
       01 A-40 PIC X(3) VALUE 'UGI'.
       01 B-40 PIC X(2) VALUE 'aD'.
       01 A-41 PIC X(4) VALUE '.d7q'.
       01 B-41 PIC X(2) VALUE '?N'.
       01 A-42 PIC X(2) VALUE 'eB'.
       01 B-42 PIC X(3) VALUE 'eBM'.
       01 A-43 PIC X(2) VALUE 'Uk'.
       01 B-43 PIC X(4) VALUE 'Uks8'.
       01 A-44 PIC X(4) VALUE 'E H_'.
       01 B-44 PIC X(3) VALUE 'E H'.
       01 A-45 PIC X(4) VALUE 'f=tn'.
       01 B-45 PIC X(1) VALUE 'B'.
       01 A-46 PIC X(3) VALUE 'sC7'.
       01 B-46 PIC X(1) VALUE 's'.
       01 A-47 PIC X(3) VALUE 'M0P'.
       01 B-47 PIC X(2) VALUE 'j_'.
       01 A-48 PIC X(4) VALUE 'cd=='.
       01 B-48 PIC X(4) VALUE 'cd=='.
       01 A-49 PIC X(3) VALUE 'E6;'.
       01 B-49 PIC X(3) VALUE 'E6;'.
       01 A-50 PIC X(3) VALUE 'qfS'.
       01 B-50 PIC X(2) VALUE '/f'.
       01 A-51 PIC X(4) VALUE 'm;c<'.
       01 B-51 PIC X(3) VALUE '/wY'.
       01 A-52 PIC X(4) VALUE 'kt5E'.
       01 B-52 PIC X(4) VALUE '*ONL'.
       01 A-53 PIC X(3) VALUE '&E/'.
       01 B-53 PIC X(3) VALUE '&E/'.
       01 A-54 PIC X(2) VALUE 'M+'.
       01 B-54 PIC X(4) VALUE 'KKjz'.
       01 A-55 PIC X(4) VALUE 'kRG5'.
       01 B-55 PIC X(2) VALUE 'kR'.
       01 A-56 PIC X(4) VALUE 'COdl'.
       01 B-56 PIC X(3) VALUE 'COd'.
       01 A-57 PIC X(4) VALUE 'XP2&'.
       01 B-57 PIC X(3) VALUE 'XP2'.
       01 A-58 PIC X(3) VALUE '7&9'.
       01 B-58 PIC X(4) VALUE 'eR9C'.
       01 A-59 PIC X(4) VALUE '2XwI'.
       01 B-59 PIC X(1) VALUE '<'.
       01 A-60 PIC X(1) VALUE 'T'.
       01 B-60 PIC X(2) VALUE 'Kl'.
       01 A-61 PIC X(3) VALUE 'he0'.
       01 B-61 PIC X(4) VALUE 'he0r'.
       01 A-62 PIC X(4) VALUE 'L>W1'.
       01 B-62 PIC X(2) VALUE 'd-'.
       01 A-63 PIC X(3) VALUE 'mLf'.
       01 B-63 PIC X(4) VALUE ',xWu'.
       01 A-64 PIC X(4) VALUE 'h%Gx'.
       01 B-64 PIC X(3) VALUE 'Fz?'.
       01 A-65 PIC X(2) VALUE 'bG'.
       01 B-65 PIC X(2) VALUE '&0'.
       01 A-66 PIC X(1) VALUE 'A'.
       01 B-66 PIC X(3) VALUE 'MYF'.
       01 A-67 PIC X(2) VALUE 'JM'.
       01 B-67 PIC X(2) VALUE 'JM'.
       01 A-68 PIC X(4) VALUE 'M%d5'.
       01 B-68 PIC X(4) VALUE 'mK7c'.
       01 A-69 PIC X(2) VALUE '%t'.
       01 B-69 PIC X(2) VALUE 'yd'.
       01 A-70 PIC X(4) VALUE ';qV<'.
       01 B-70 PIC X(4) VALUE 'OwHX'.
       01 A-71 PIC X(1) VALUE '%'.
       01 B-71 PIC X(1) VALUE 'P'.
       01 A-72 PIC X(4) VALUE '&(Oj'.
       01 B-72 PIC X(1) VALUE '&'.
       01 A-73 PIC X(1) VALUE '='.
       01 B-73 PIC X(1) VALUE '='.
       01 A-74 PIC X(4) VALUE '2q+s'.
       01 B-74 PIC X(1) VALUE '2'.
       01 A-75 PIC X(3) VALUE 'Tu('.
       01 B-75 PIC X(2) VALUE ':E'.
       01 A-76 PIC X(1) VALUE 'I'.
       01 B-76 PIC X(3) VALUE 'eqi'.
       01 A-77 PIC X(3) VALUE '8v,'.
       01 B-77 PIC X(2) VALUE '8v'.
       01 A-78 PIC X(1) VALUE 'A'.
       01 B-78 PIC X(4) VALUE 'AgQU'.
       01 A-79 PIC X(4) VALUE '&-u7'.
       01 B-79 PIC X(1) VALUE '&'.
       01 A-80 PIC X(4) VALUE 'mvFF'.
       01 B-80 PIC X(1) VALUE 'm'.
       01 A-81 PIC X(4) VALUE '6p_2'.
       01 B-81 PIC X(4) VALUE '6p_2'.
       01 A-82 PIC X(1) VALUE '('.
       01 B-82 PIC X(4) VALUE ':Z? '.
       01 A-83 PIC X(1) VALUE 'N'.
       01 B-83 PIC X(4) VALUE 'N7g7'.
       01 A-84 PIC X(4) VALUE 'LBy/'.
       01 B-84 PIC X(1) VALUE 'L'.
       01 A-85 PIC X(3) VALUE ';.C'.
       01 B-85 PIC X(2) VALUE ';.'.
       01 A-86 PIC X(1) VALUE '-'.
       01 B-86 PIC X(1) VALUE '-'.
       01 A-87 PIC X(3) VALUE 'Q<>'.
       01 B-87 PIC X(4) VALUE '0BB_'.
       01 A-88 PIC X(4) VALUE '9 lC'.
       01 B-88 PIC X(2) VALUE '.c'.
       01 A-89 PIC X(1) VALUE 'X'.
       01 B-89 PIC X(4) VALUE 'XCv9'.
       01 A-90 PIC X(4) VALUE 'b+bB'.
       01 B-90 PIC X(1) VALUE '8'.
       01 A-91 PIC X(2) VALUE 'mu'.
       01 B-91 PIC X(2) VALUE 'mu'.
       01 A-92 PIC X(1) VALUE 'E'.
       01 B-92 PIC X(4) VALUE 'TY6_'.
       01 A-93 PIC X(1) VALUE ' '.
       01 B-93 PIC X(3) VALUE ' Sa'.
       01 A-94 PIC X(3) VALUE '-=)'.
       01 B-94 PIC X(3) VALUE 'M+v'.
       01 A-95 PIC X(1) VALUE 'P'.
       01 B-95 PIC X(2) VALUE 'PR'.
       01 A-96 PIC X(1) VALUE ':'.
       01 B-96 PIC X(4) VALUE ':PU,'.
       01 A-97 PIC X(2) VALUE 'C/'.
       01 B-97 PIC X(1) VALUE '<'.
       01 A-98 PIC X(2) VALUE 'Cf'.
       01 B-98 PIC X(1) VALUE '0'.
       01 A-99 PIC X(2) VALUE 'gU'.
       01 B-99 PIC X(4) VALUE '-k_r'.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KORD05'.
      *TEST ORD0401
           IF A-0 < B-0 DISPLAY 'ORD0401 <' ELSE
           IF A-0 > B-0 DISPLAY 'ORD0401 >' ELSE
           DISPLAY 'ORD0401 =' END-IF END-IF.
      *TEST ORD0402
           IF A-1 < B-1 DISPLAY 'ORD0402 <' ELSE
           IF A-1 > B-1 DISPLAY 'ORD0402 >' ELSE
           DISPLAY 'ORD0402 =' END-IF END-IF.
      *TEST ORD0403
           IF A-2 < B-2 DISPLAY 'ORD0403 <' ELSE
           IF A-2 > B-2 DISPLAY 'ORD0403 >' ELSE
           DISPLAY 'ORD0403 =' END-IF END-IF.
      *TEST ORD0404
           IF A-3 < B-3 DISPLAY 'ORD0404 <' ELSE
           IF A-3 > B-3 DISPLAY 'ORD0404 >' ELSE
           DISPLAY 'ORD0404 =' END-IF END-IF.
      *TEST ORD0405
           IF A-4 < B-4 DISPLAY 'ORD0405 <' ELSE
           IF A-4 > B-4 DISPLAY 'ORD0405 >' ELSE
           DISPLAY 'ORD0405 =' END-IF END-IF.
      *TEST ORD0406
           IF A-5 < B-5 DISPLAY 'ORD0406 <' ELSE
           IF A-5 > B-5 DISPLAY 'ORD0406 >' ELSE
           DISPLAY 'ORD0406 =' END-IF END-IF.
      *TEST ORD0407
           IF A-6 < B-6 DISPLAY 'ORD0407 <' ELSE
           IF A-6 > B-6 DISPLAY 'ORD0407 >' ELSE
           DISPLAY 'ORD0407 =' END-IF END-IF.
      *TEST ORD0408
           IF A-7 < B-7 DISPLAY 'ORD0408 <' ELSE
           IF A-7 > B-7 DISPLAY 'ORD0408 >' ELSE
           DISPLAY 'ORD0408 =' END-IF END-IF.
      *TEST ORD0409
           IF A-8 < B-8 DISPLAY 'ORD0409 <' ELSE
           IF A-8 > B-8 DISPLAY 'ORD0409 >' ELSE
           DISPLAY 'ORD0409 =' END-IF END-IF.
      *TEST ORD0410
           IF A-9 < B-9 DISPLAY 'ORD0410 <' ELSE
           IF A-9 > B-9 DISPLAY 'ORD0410 >' ELSE
           DISPLAY 'ORD0410 =' END-IF END-IF.
      *TEST ORD0411
           IF A-10 < B-10 DISPLAY 'ORD0411 <' ELSE
           IF A-10 > B-10 DISPLAY 'ORD0411 >' ELSE
           DISPLAY 'ORD0411 =' END-IF END-IF.
      *TEST ORD0412
           IF A-11 < B-11 DISPLAY 'ORD0412 <' ELSE
           IF A-11 > B-11 DISPLAY 'ORD0412 >' ELSE
           DISPLAY 'ORD0412 =' END-IF END-IF.
      *TEST ORD0413
           IF A-12 < B-12 DISPLAY 'ORD0413 <' ELSE
           IF A-12 > B-12 DISPLAY 'ORD0413 >' ELSE
           DISPLAY 'ORD0413 =' END-IF END-IF.
      *TEST ORD0414
           IF A-13 < B-13 DISPLAY 'ORD0414 <' ELSE
           IF A-13 > B-13 DISPLAY 'ORD0414 >' ELSE
           DISPLAY 'ORD0414 =' END-IF END-IF.
      *TEST ORD0415
           IF A-14 < B-14 DISPLAY 'ORD0415 <' ELSE
           IF A-14 > B-14 DISPLAY 'ORD0415 >' ELSE
           DISPLAY 'ORD0415 =' END-IF END-IF.
      *TEST ORD0416
           IF A-15 < B-15 DISPLAY 'ORD0416 <' ELSE
           IF A-15 > B-15 DISPLAY 'ORD0416 >' ELSE
           DISPLAY 'ORD0416 =' END-IF END-IF.
      *TEST ORD0417
           IF A-16 < B-16 DISPLAY 'ORD0417 <' ELSE
           IF A-16 > B-16 DISPLAY 'ORD0417 >' ELSE
           DISPLAY 'ORD0417 =' END-IF END-IF.
      *TEST ORD0418
           IF A-17 < B-17 DISPLAY 'ORD0418 <' ELSE
           IF A-17 > B-17 DISPLAY 'ORD0418 >' ELSE
           DISPLAY 'ORD0418 =' END-IF END-IF.
      *TEST ORD0419
           IF A-18 < B-18 DISPLAY 'ORD0419 <' ELSE
           IF A-18 > B-18 DISPLAY 'ORD0419 >' ELSE
           DISPLAY 'ORD0419 =' END-IF END-IF.
      *TEST ORD0420
           IF A-19 < B-19 DISPLAY 'ORD0420 <' ELSE
           IF A-19 > B-19 DISPLAY 'ORD0420 >' ELSE
           DISPLAY 'ORD0420 =' END-IF END-IF.
      *TEST ORD0421
           IF A-20 < B-20 DISPLAY 'ORD0421 <' ELSE
           IF A-20 > B-20 DISPLAY 'ORD0421 >' ELSE
           DISPLAY 'ORD0421 =' END-IF END-IF.
      *TEST ORD0422
           IF A-21 < B-21 DISPLAY 'ORD0422 <' ELSE
           IF A-21 > B-21 DISPLAY 'ORD0422 >' ELSE
           DISPLAY 'ORD0422 =' END-IF END-IF.
      *TEST ORD0423
           IF A-22 < B-22 DISPLAY 'ORD0423 <' ELSE
           IF A-22 > B-22 DISPLAY 'ORD0423 >' ELSE
           DISPLAY 'ORD0423 =' END-IF END-IF.
      *TEST ORD0424
           IF A-23 < B-23 DISPLAY 'ORD0424 <' ELSE
           IF A-23 > B-23 DISPLAY 'ORD0424 >' ELSE
           DISPLAY 'ORD0424 =' END-IF END-IF.
      *TEST ORD0425
           IF A-24 < B-24 DISPLAY 'ORD0425 <' ELSE
           IF A-24 > B-24 DISPLAY 'ORD0425 >' ELSE
           DISPLAY 'ORD0425 =' END-IF END-IF.
      *TEST ORD0426
           IF A-25 < B-25 DISPLAY 'ORD0426 <' ELSE
           IF A-25 > B-25 DISPLAY 'ORD0426 >' ELSE
           DISPLAY 'ORD0426 =' END-IF END-IF.
      *TEST ORD0427
           IF A-26 < B-26 DISPLAY 'ORD0427 <' ELSE
           IF A-26 > B-26 DISPLAY 'ORD0427 >' ELSE
           DISPLAY 'ORD0427 =' END-IF END-IF.
      *TEST ORD0428
           IF A-27 < B-27 DISPLAY 'ORD0428 <' ELSE
           IF A-27 > B-27 DISPLAY 'ORD0428 >' ELSE
           DISPLAY 'ORD0428 =' END-IF END-IF.
      *TEST ORD0429
           IF A-28 < B-28 DISPLAY 'ORD0429 <' ELSE
           IF A-28 > B-28 DISPLAY 'ORD0429 >' ELSE
           DISPLAY 'ORD0429 =' END-IF END-IF.
      *TEST ORD0430
           IF A-29 < B-29 DISPLAY 'ORD0430 <' ELSE
           IF A-29 > B-29 DISPLAY 'ORD0430 >' ELSE
           DISPLAY 'ORD0430 =' END-IF END-IF.
      *TEST ORD0431
           IF A-30 < B-30 DISPLAY 'ORD0431 <' ELSE
           IF A-30 > B-30 DISPLAY 'ORD0431 >' ELSE
           DISPLAY 'ORD0431 =' END-IF END-IF.
      *TEST ORD0432
           IF A-31 < B-31 DISPLAY 'ORD0432 <' ELSE
           IF A-31 > B-31 DISPLAY 'ORD0432 >' ELSE
           DISPLAY 'ORD0432 =' END-IF END-IF.
      *TEST ORD0433
           IF A-32 < B-32 DISPLAY 'ORD0433 <' ELSE
           IF A-32 > B-32 DISPLAY 'ORD0433 >' ELSE
           DISPLAY 'ORD0433 =' END-IF END-IF.
      *TEST ORD0434
           IF A-33 < B-33 DISPLAY 'ORD0434 <' ELSE
           IF A-33 > B-33 DISPLAY 'ORD0434 >' ELSE
           DISPLAY 'ORD0434 =' END-IF END-IF.
      *TEST ORD0435
           IF A-34 < B-34 DISPLAY 'ORD0435 <' ELSE
           IF A-34 > B-34 DISPLAY 'ORD0435 >' ELSE
           DISPLAY 'ORD0435 =' END-IF END-IF.
      *TEST ORD0436
           IF A-35 < B-35 DISPLAY 'ORD0436 <' ELSE
           IF A-35 > B-35 DISPLAY 'ORD0436 >' ELSE
           DISPLAY 'ORD0436 =' END-IF END-IF.
      *TEST ORD0437
           IF A-36 < B-36 DISPLAY 'ORD0437 <' ELSE
           IF A-36 > B-36 DISPLAY 'ORD0437 >' ELSE
           DISPLAY 'ORD0437 =' END-IF END-IF.
      *TEST ORD0438
           IF A-37 < B-37 DISPLAY 'ORD0438 <' ELSE
           IF A-37 > B-37 DISPLAY 'ORD0438 >' ELSE
           DISPLAY 'ORD0438 =' END-IF END-IF.
      *TEST ORD0439
           IF A-38 < B-38 DISPLAY 'ORD0439 <' ELSE
           IF A-38 > B-38 DISPLAY 'ORD0439 >' ELSE
           DISPLAY 'ORD0439 =' END-IF END-IF.
      *TEST ORD0440
           IF A-39 < B-39 DISPLAY 'ORD0440 <' ELSE
           IF A-39 > B-39 DISPLAY 'ORD0440 >' ELSE
           DISPLAY 'ORD0440 =' END-IF END-IF.
      *TEST ORD0441
           IF A-40 < B-40 DISPLAY 'ORD0441 <' ELSE
           IF A-40 > B-40 DISPLAY 'ORD0441 >' ELSE
           DISPLAY 'ORD0441 =' END-IF END-IF.
      *TEST ORD0442
           IF A-41 < B-41 DISPLAY 'ORD0442 <' ELSE
           IF A-41 > B-41 DISPLAY 'ORD0442 >' ELSE
           DISPLAY 'ORD0442 =' END-IF END-IF.
      *TEST ORD0443
           IF A-42 < B-42 DISPLAY 'ORD0443 <' ELSE
           IF A-42 > B-42 DISPLAY 'ORD0443 >' ELSE
           DISPLAY 'ORD0443 =' END-IF END-IF.
      *TEST ORD0444
           IF A-43 < B-43 DISPLAY 'ORD0444 <' ELSE
           IF A-43 > B-43 DISPLAY 'ORD0444 >' ELSE
           DISPLAY 'ORD0444 =' END-IF END-IF.
      *TEST ORD0445
           IF A-44 < B-44 DISPLAY 'ORD0445 <' ELSE
           IF A-44 > B-44 DISPLAY 'ORD0445 >' ELSE
           DISPLAY 'ORD0445 =' END-IF END-IF.
      *TEST ORD0446
           IF A-45 < B-45 DISPLAY 'ORD0446 <' ELSE
           IF A-45 > B-45 DISPLAY 'ORD0446 >' ELSE
           DISPLAY 'ORD0446 =' END-IF END-IF.
      *TEST ORD0447
           IF A-46 < B-46 DISPLAY 'ORD0447 <' ELSE
           IF A-46 > B-46 DISPLAY 'ORD0447 >' ELSE
           DISPLAY 'ORD0447 =' END-IF END-IF.
      *TEST ORD0448
           IF A-47 < B-47 DISPLAY 'ORD0448 <' ELSE
           IF A-47 > B-47 DISPLAY 'ORD0448 >' ELSE
           DISPLAY 'ORD0448 =' END-IF END-IF.
      *TEST ORD0449
           IF A-48 < B-48 DISPLAY 'ORD0449 <' ELSE
           IF A-48 > B-48 DISPLAY 'ORD0449 >' ELSE
           DISPLAY 'ORD0449 =' END-IF END-IF.
      *TEST ORD0450
           IF A-49 < B-49 DISPLAY 'ORD0450 <' ELSE
           IF A-49 > B-49 DISPLAY 'ORD0450 >' ELSE
           DISPLAY 'ORD0450 =' END-IF END-IF.
      *TEST ORD0451
           IF A-50 < B-50 DISPLAY 'ORD0451 <' ELSE
           IF A-50 > B-50 DISPLAY 'ORD0451 >' ELSE
           DISPLAY 'ORD0451 =' END-IF END-IF.
      *TEST ORD0452
           IF A-51 < B-51 DISPLAY 'ORD0452 <' ELSE
           IF A-51 > B-51 DISPLAY 'ORD0452 >' ELSE
           DISPLAY 'ORD0452 =' END-IF END-IF.
      *TEST ORD0453
           IF A-52 < B-52 DISPLAY 'ORD0453 <' ELSE
           IF A-52 > B-52 DISPLAY 'ORD0453 >' ELSE
           DISPLAY 'ORD0453 =' END-IF END-IF.
      *TEST ORD0454
           IF A-53 < B-53 DISPLAY 'ORD0454 <' ELSE
           IF A-53 > B-53 DISPLAY 'ORD0454 >' ELSE
           DISPLAY 'ORD0454 =' END-IF END-IF.
      *TEST ORD0455
           IF A-54 < B-54 DISPLAY 'ORD0455 <' ELSE
           IF A-54 > B-54 DISPLAY 'ORD0455 >' ELSE
           DISPLAY 'ORD0455 =' END-IF END-IF.
      *TEST ORD0456
           IF A-55 < B-55 DISPLAY 'ORD0456 <' ELSE
           IF A-55 > B-55 DISPLAY 'ORD0456 >' ELSE
           DISPLAY 'ORD0456 =' END-IF END-IF.
      *TEST ORD0457
           IF A-56 < B-56 DISPLAY 'ORD0457 <' ELSE
           IF A-56 > B-56 DISPLAY 'ORD0457 >' ELSE
           DISPLAY 'ORD0457 =' END-IF END-IF.
      *TEST ORD0458
           IF A-57 < B-57 DISPLAY 'ORD0458 <' ELSE
           IF A-57 > B-57 DISPLAY 'ORD0458 >' ELSE
           DISPLAY 'ORD0458 =' END-IF END-IF.
      *TEST ORD0459
           IF A-58 < B-58 DISPLAY 'ORD0459 <' ELSE
           IF A-58 > B-58 DISPLAY 'ORD0459 >' ELSE
           DISPLAY 'ORD0459 =' END-IF END-IF.
      *TEST ORD0460
           IF A-59 < B-59 DISPLAY 'ORD0460 <' ELSE
           IF A-59 > B-59 DISPLAY 'ORD0460 >' ELSE
           DISPLAY 'ORD0460 =' END-IF END-IF.
      *TEST ORD0461
           IF A-60 < B-60 DISPLAY 'ORD0461 <' ELSE
           IF A-60 > B-60 DISPLAY 'ORD0461 >' ELSE
           DISPLAY 'ORD0461 =' END-IF END-IF.
      *TEST ORD0462
           IF A-61 < B-61 DISPLAY 'ORD0462 <' ELSE
           IF A-61 > B-61 DISPLAY 'ORD0462 >' ELSE
           DISPLAY 'ORD0462 =' END-IF END-IF.
      *TEST ORD0463
           IF A-62 < B-62 DISPLAY 'ORD0463 <' ELSE
           IF A-62 > B-62 DISPLAY 'ORD0463 >' ELSE
           DISPLAY 'ORD0463 =' END-IF END-IF.
      *TEST ORD0464
           IF A-63 < B-63 DISPLAY 'ORD0464 <' ELSE
           IF A-63 > B-63 DISPLAY 'ORD0464 >' ELSE
           DISPLAY 'ORD0464 =' END-IF END-IF.
      *TEST ORD0465
           IF A-64 < B-64 DISPLAY 'ORD0465 <' ELSE
           IF A-64 > B-64 DISPLAY 'ORD0465 >' ELSE
           DISPLAY 'ORD0465 =' END-IF END-IF.
      *TEST ORD0466
           IF A-65 < B-65 DISPLAY 'ORD0466 <' ELSE
           IF A-65 > B-65 DISPLAY 'ORD0466 >' ELSE
           DISPLAY 'ORD0466 =' END-IF END-IF.
      *TEST ORD0467
           IF A-66 < B-66 DISPLAY 'ORD0467 <' ELSE
           IF A-66 > B-66 DISPLAY 'ORD0467 >' ELSE
           DISPLAY 'ORD0467 =' END-IF END-IF.
      *TEST ORD0468
           IF A-67 < B-67 DISPLAY 'ORD0468 <' ELSE
           IF A-67 > B-67 DISPLAY 'ORD0468 >' ELSE
           DISPLAY 'ORD0468 =' END-IF END-IF.
      *TEST ORD0469
           IF A-68 < B-68 DISPLAY 'ORD0469 <' ELSE
           IF A-68 > B-68 DISPLAY 'ORD0469 >' ELSE
           DISPLAY 'ORD0469 =' END-IF END-IF.
      *TEST ORD0470
           IF A-69 < B-69 DISPLAY 'ORD0470 <' ELSE
           IF A-69 > B-69 DISPLAY 'ORD0470 >' ELSE
           DISPLAY 'ORD0470 =' END-IF END-IF.
      *TEST ORD0471
           IF A-70 < B-70 DISPLAY 'ORD0471 <' ELSE
           IF A-70 > B-70 DISPLAY 'ORD0471 >' ELSE
           DISPLAY 'ORD0471 =' END-IF END-IF.
      *TEST ORD0472
           IF A-71 < B-71 DISPLAY 'ORD0472 <' ELSE
           IF A-71 > B-71 DISPLAY 'ORD0472 >' ELSE
           DISPLAY 'ORD0472 =' END-IF END-IF.
      *TEST ORD0473
           IF A-72 < B-72 DISPLAY 'ORD0473 <' ELSE
           IF A-72 > B-72 DISPLAY 'ORD0473 >' ELSE
           DISPLAY 'ORD0473 =' END-IF END-IF.
      *TEST ORD0474
           IF A-73 < B-73 DISPLAY 'ORD0474 <' ELSE
           IF A-73 > B-73 DISPLAY 'ORD0474 >' ELSE
           DISPLAY 'ORD0474 =' END-IF END-IF.
      *TEST ORD0475
           IF A-74 < B-74 DISPLAY 'ORD0475 <' ELSE
           IF A-74 > B-74 DISPLAY 'ORD0475 >' ELSE
           DISPLAY 'ORD0475 =' END-IF END-IF.
      *TEST ORD0476
           IF A-75 < B-75 DISPLAY 'ORD0476 <' ELSE
           IF A-75 > B-75 DISPLAY 'ORD0476 >' ELSE
           DISPLAY 'ORD0476 =' END-IF END-IF.
      *TEST ORD0477
           IF A-76 < B-76 DISPLAY 'ORD0477 <' ELSE
           IF A-76 > B-76 DISPLAY 'ORD0477 >' ELSE
           DISPLAY 'ORD0477 =' END-IF END-IF.
      *TEST ORD0478
           IF A-77 < B-77 DISPLAY 'ORD0478 <' ELSE
           IF A-77 > B-77 DISPLAY 'ORD0478 >' ELSE
           DISPLAY 'ORD0478 =' END-IF END-IF.
      *TEST ORD0479
           IF A-78 < B-78 DISPLAY 'ORD0479 <' ELSE
           IF A-78 > B-78 DISPLAY 'ORD0479 >' ELSE
           DISPLAY 'ORD0479 =' END-IF END-IF.
      *TEST ORD0480
           IF A-79 < B-79 DISPLAY 'ORD0480 <' ELSE
           IF A-79 > B-79 DISPLAY 'ORD0480 >' ELSE
           DISPLAY 'ORD0480 =' END-IF END-IF.
      *TEST ORD0481
           IF A-80 < B-80 DISPLAY 'ORD0481 <' ELSE
           IF A-80 > B-80 DISPLAY 'ORD0481 >' ELSE
           DISPLAY 'ORD0481 =' END-IF END-IF.
      *TEST ORD0482
           IF A-81 < B-81 DISPLAY 'ORD0482 <' ELSE
           IF A-81 > B-81 DISPLAY 'ORD0482 >' ELSE
           DISPLAY 'ORD0482 =' END-IF END-IF.
      *TEST ORD0483
           IF A-82 < B-82 DISPLAY 'ORD0483 <' ELSE
           IF A-82 > B-82 DISPLAY 'ORD0483 >' ELSE
           DISPLAY 'ORD0483 =' END-IF END-IF.
      *TEST ORD0484
           IF A-83 < B-83 DISPLAY 'ORD0484 <' ELSE
           IF A-83 > B-83 DISPLAY 'ORD0484 >' ELSE
           DISPLAY 'ORD0484 =' END-IF END-IF.
      *TEST ORD0485
           IF A-84 < B-84 DISPLAY 'ORD0485 <' ELSE
           IF A-84 > B-84 DISPLAY 'ORD0485 >' ELSE
           DISPLAY 'ORD0485 =' END-IF END-IF.
      *TEST ORD0486
           IF A-85 < B-85 DISPLAY 'ORD0486 <' ELSE
           IF A-85 > B-85 DISPLAY 'ORD0486 >' ELSE
           DISPLAY 'ORD0486 =' END-IF END-IF.
      *TEST ORD0487
           IF A-86 < B-86 DISPLAY 'ORD0487 <' ELSE
           IF A-86 > B-86 DISPLAY 'ORD0487 >' ELSE
           DISPLAY 'ORD0487 =' END-IF END-IF.
      *TEST ORD0488
           IF A-87 < B-87 DISPLAY 'ORD0488 <' ELSE
           IF A-87 > B-87 DISPLAY 'ORD0488 >' ELSE
           DISPLAY 'ORD0488 =' END-IF END-IF.
      *TEST ORD0489
           IF A-88 < B-88 DISPLAY 'ORD0489 <' ELSE
           IF A-88 > B-88 DISPLAY 'ORD0489 >' ELSE
           DISPLAY 'ORD0489 =' END-IF END-IF.
      *TEST ORD0490
           IF A-89 < B-89 DISPLAY 'ORD0490 <' ELSE
           IF A-89 > B-89 DISPLAY 'ORD0490 >' ELSE
           DISPLAY 'ORD0490 =' END-IF END-IF.
      *TEST ORD0491
           IF A-90 < B-90 DISPLAY 'ORD0491 <' ELSE
           IF A-90 > B-90 DISPLAY 'ORD0491 >' ELSE
           DISPLAY 'ORD0491 =' END-IF END-IF.
      *TEST ORD0492
           IF A-91 < B-91 DISPLAY 'ORD0492 <' ELSE
           IF A-91 > B-91 DISPLAY 'ORD0492 >' ELSE
           DISPLAY 'ORD0492 =' END-IF END-IF.
      *TEST ORD0493
           IF A-92 < B-92 DISPLAY 'ORD0493 <' ELSE
           IF A-92 > B-92 DISPLAY 'ORD0493 >' ELSE
           DISPLAY 'ORD0493 =' END-IF END-IF.
      *TEST ORD0494
           IF A-93 < B-93 DISPLAY 'ORD0494 <' ELSE
           IF A-93 > B-93 DISPLAY 'ORD0494 >' ELSE
           DISPLAY 'ORD0494 =' END-IF END-IF.
      *TEST ORD0495
           IF A-94 < B-94 DISPLAY 'ORD0495 <' ELSE
           IF A-94 > B-94 DISPLAY 'ORD0495 >' ELSE
           DISPLAY 'ORD0495 =' END-IF END-IF.
      *TEST ORD0496
           IF A-95 < B-95 DISPLAY 'ORD0496 <' ELSE
           IF A-95 > B-95 DISPLAY 'ORD0496 >' ELSE
           DISPLAY 'ORD0496 =' END-IF END-IF.
      *TEST ORD0497
           IF A-96 < B-96 DISPLAY 'ORD0497 <' ELSE
           IF A-96 > B-96 DISPLAY 'ORD0497 >' ELSE
           DISPLAY 'ORD0497 =' END-IF END-IF.
      *TEST ORD0498
           IF A-97 < B-97 DISPLAY 'ORD0498 <' ELSE
           IF A-97 > B-97 DISPLAY 'ORD0498 >' ELSE
           DISPLAY 'ORD0498 =' END-IF END-IF.
      *TEST ORD0499
           IF A-98 < B-98 DISPLAY 'ORD0499 <' ELSE
           IF A-98 > B-98 DISPLAY 'ORD0499 >' ELSE
           DISPLAY 'ORD0499 =' END-IF END-IF.
      *TEST ORD0500
           IF A-99 < B-99 DISPLAY 'ORD0500 <' ELSE
           IF A-99 > B-99 DISPLAY 'ORD0500 >' ELSE
           DISPLAY 'ORD0500 =' END-IF END-IF.
      *ENDTESTS
           DISPLAY '*END KORD05'
           STOP RUN.
