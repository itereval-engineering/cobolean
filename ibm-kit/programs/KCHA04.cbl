       IDENTIFICATION DIVISION.
       PROGRAM-ID. KCHA04.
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
       01 A-0 PIC X(9) VALUE 'AA ,ABA, '.
       01 B-0 PIC X(9) VALUE 'CBBA,CCA '.
       01 C-0 PIC X(12) VALUE ALL '-'.
       01 D-0 PIC X(12) VALUE ALL '-'.
       01 P-0 PIC 99 VALUE 1.
       01 N-0 PIC 99 VALUE 0.
       01 A-1 PIC X(10) VALUE ', B, ACAA,'.
       01 B-1 PIC X(5) VALUE 'AAACB'.
       01 C-1 PIC X(12) VALUE ALL '-'.
       01 D-1 PIC X(12) VALUE ALL '-'.
       01 P-1 PIC 99 VALUE 1.
       01 N-1 PIC 99 VALUE 0.
       01 A-2 PIC X(6) VALUE 'B, B,A'.
       01 B-2 PIC X(8) VALUE 'B AB,AB '.
       01 C-2 PIC X(12) VALUE ALL '-'.
       01 D-2 PIC X(12) VALUE ALL '-'.
       01 P-2 PIC 99 VALUE 1.
       01 N-2 PIC 99 VALUE 0.
       01 A-3 PIC X(7) VALUE ' ,C  BC'.
       01 B-3 PIC X(9) VALUE ' BCCA,,AB'.
       01 C-3 PIC X(12) VALUE ALL '-'.
       01 D-3 PIC X(12) VALUE ALL '-'.
       01 P-3 PIC 99 VALUE 1.
       01 N-3 PIC 99 VALUE 0.
       01 A-4 PIC X(8) VALUE 'C , AABA'.
       01 B-4 PIC X(7) VALUE '  ,C AB'.
       01 C-4 PIC X(12) VALUE ALL '-'.
       01 D-4 PIC X(12) VALUE ALL '-'.
       01 P-4 PIC 99 VALUE 1.
       01 N-4 PIC 99 VALUE 0.
       01 A-5 PIC X(5) VALUE 'C ,,A'.
       01 B-5 PIC X(6) VALUE 'CA,C C'.
       01 C-5 PIC X(12) VALUE ALL '-'.
       01 D-5 PIC X(12) VALUE ALL '-'.
       01 P-5 PIC 99 VALUE 1.
       01 N-5 PIC 99 VALUE 0.
       01 A-6 PIC X(4) VALUE 'C ,C'.
       01 B-6 PIC X(8) VALUE ' A,, C  '.
       01 C-6 PIC X(12) VALUE ALL '-'.
       01 D-6 PIC X(12) VALUE ALL '-'.
       01 P-6 PIC 99 VALUE 1.
       01 N-6 PIC 99 VALUE 0.
       01 A-7 PIC X(8) VALUE '  B,A  A'.
       01 B-7 PIC X(10) VALUE 'C A,AB,B,A'.
       01 C-7 PIC X(12) VALUE ALL '-'.
       01 D-7 PIC X(12) VALUE ALL '-'.
       01 P-7 PIC 99 VALUE 1.
       01 N-7 PIC 99 VALUE 0.
       01 A-8 PIC X(6) VALUE 'B C   '.
       01 B-8 PIC X(4) VALUE 'ACCC'.
       01 C-8 PIC X(12) VALUE ALL '-'.
       01 D-8 PIC X(12) VALUE ALL '-'.
       01 P-8 PIC 99 VALUE 1.
       01 N-8 PIC 99 VALUE 0.
       01 A-9 PIC X(4) VALUE 'B,AC'.
       01 B-9 PIC X(9) VALUE ',, AC,BAB'.
       01 C-9 PIC X(12) VALUE ALL '-'.
       01 D-9 PIC X(12) VALUE ALL '-'.
       01 P-9 PIC 99 VALUE 1.
       01 N-9 PIC 99 VALUE 0.
       01 A-10 PIC X(5) VALUE 'C,,BC'.
       01 B-10 PIC X(8) VALUE ', A,,CBB'.
       01 C-10 PIC X(12) VALUE ALL '-'.
       01 D-10 PIC X(12) VALUE ALL '-'.
       01 P-10 PIC 99 VALUE 1.
       01 N-10 PIC 99 VALUE 0.
       01 A-11 PIC X(10) VALUE 'B B A AC ,'.
       01 B-11 PIC X(4) VALUE 'CA A'.
       01 C-11 PIC X(12) VALUE ALL '-'.
       01 D-11 PIC X(12) VALUE ALL '-'.
       01 P-11 PIC 99 VALUE 1.
       01 N-11 PIC 99 VALUE 0.
       01 A-12 PIC X(6) VALUE ' B CCC'.
       01 B-12 PIC X(10) VALUE 'A CAA,B,CC'.
       01 C-12 PIC X(12) VALUE ALL '-'.
       01 D-12 PIC X(12) VALUE ALL '-'.
       01 P-12 PIC 99 VALUE 1.
       01 N-12 PIC 99 VALUE 0.
       01 A-13 PIC X(10) VALUE 'ABBBBBA AC'.
       01 B-13 PIC X(6) VALUE 'AAAB,C'.
       01 C-13 PIC X(12) VALUE ALL '-'.
       01 D-13 PIC X(12) VALUE ALL '-'.
       01 P-13 PIC 99 VALUE 1.
       01 N-13 PIC 99 VALUE 0.
       01 A-14 PIC X(8) VALUE 'A ,,A CC'.
       01 B-14 PIC X(6) VALUE ' AB AA'.
       01 C-14 PIC X(12) VALUE ALL '-'.
       01 D-14 PIC X(12) VALUE ALL '-'.
       01 P-14 PIC 99 VALUE 1.
       01 N-14 PIC 99 VALUE 0.
       01 A-15 PIC X(7) VALUE '  A ,CC'.
       01 B-15 PIC X(5) VALUE ' ,   '.
       01 C-15 PIC X(12) VALUE ALL '-'.
       01 D-15 PIC X(12) VALUE ALL '-'.
       01 P-15 PIC 99 VALUE 1.
       01 N-15 PIC 99 VALUE 0.
       01 A-16 PIC X(4) VALUE ' C B'.
       01 B-16 PIC X(7) VALUE ',BBB,AB'.
       01 C-16 PIC X(12) VALUE ALL '-'.
       01 D-16 PIC X(12) VALUE ALL '-'.
       01 P-16 PIC 99 VALUE 1.
       01 N-16 PIC 99 VALUE 0.
       01 A-17 PIC X(10) VALUE 'C AABBC, A'.
       01 B-17 PIC X(5) VALUE ',   B'.
       01 C-17 PIC X(12) VALUE ALL '-'.
       01 D-17 PIC X(12) VALUE ALL '-'.
       01 P-17 PIC 99 VALUE 1.
       01 N-17 PIC 99 VALUE 0.
       01 A-18 PIC X(8) VALUE ',CA CACA'.
       01 B-18 PIC X(10) VALUE 'AA C,AC BB'.
       01 C-18 PIC X(12) VALUE ALL '-'.
       01 D-18 PIC X(12) VALUE ALL '-'.
       01 P-18 PIC 99 VALUE 1.
       01 N-18 PIC 99 VALUE 0.
       01 A-19 PIC X(5) VALUE 'B  A '.
       01 B-19 PIC X(4) VALUE 'CCAB'.
       01 C-19 PIC X(12) VALUE ALL '-'.
       01 D-19 PIC X(12) VALUE ALL '-'.
       01 P-19 PIC 99 VALUE 1.
       01 N-19 PIC 99 VALUE 0.
       01 A-20 PIC X(6) VALUE 'C,B,BA'.
       01 B-20 PIC X(6) VALUE 'BBA ,A'.
       01 C-20 PIC X(12) VALUE ALL '-'.
       01 D-20 PIC X(12) VALUE ALL '-'.
       01 P-20 PIC 99 VALUE 1.
       01 N-20 PIC 99 VALUE 0.
       01 A-21 PIC X(10) VALUE ',CACBA,BAB'.
       01 B-21 PIC X(4) VALUE 'C,C '.
       01 C-21 PIC X(12) VALUE ALL '-'.
       01 D-21 PIC X(12) VALUE ALL '-'.
       01 P-21 PIC 99 VALUE 1.
       01 N-21 PIC 99 VALUE 0.
       01 A-22 PIC X(10) VALUE 'BBBAAB BBC'.
       01 B-22 PIC X(5) VALUE 'A  A '.
       01 C-22 PIC X(12) VALUE ALL '-'.
       01 D-22 PIC X(12) VALUE ALL '-'.
       01 P-22 PIC 99 VALUE 1.
       01 N-22 PIC 99 VALUE 0.
       01 A-23 PIC X(6) VALUE 'B ,CCB'.
       01 B-23 PIC X(7) VALUE 'AA  CB,'.
       01 C-23 PIC X(12) VALUE ALL '-'.
       01 D-23 PIC X(12) VALUE ALL '-'.
       01 P-23 PIC 99 VALUE 1.
       01 N-23 PIC 99 VALUE 0.
       01 A-24 PIC X(5) VALUE 'C,BB,'.
       01 B-24 PIC X(5) VALUE ',,  ,'.
       01 C-24 PIC X(12) VALUE ALL '-'.
       01 D-24 PIC X(12) VALUE ALL '-'.
       01 P-24 PIC 99 VALUE 1.
       01 N-24 PIC 99 VALUE 0.
       01 A-25 PIC X(10) VALUE 'AC,ABBA CB'.
       01 B-25 PIC X(7) VALUE 'BA B BC'.
       01 C-25 PIC X(12) VALUE ALL '-'.
       01 D-25 PIC X(12) VALUE ALL '-'.
       01 P-25 PIC 99 VALUE 1.
       01 N-25 PIC 99 VALUE 0.
       01 A-26 PIC X(10) VALUE ' C, ,B , B'.
       01 B-26 PIC X(6) VALUE 'C,A,B '.
       01 C-26 PIC X(12) VALUE ALL '-'.
       01 D-26 PIC X(12) VALUE ALL '-'.
       01 P-26 PIC 99 VALUE 1.
       01 N-26 PIC 99 VALUE 0.
       01 A-27 PIC X(6) VALUE ',A CB,'.
       01 B-27 PIC X(6) VALUE ' ABBA '.
       01 C-27 PIC X(12) VALUE ALL '-'.
       01 D-27 PIC X(12) VALUE ALL '-'.
       01 P-27 PIC 99 VALUE 1.
       01 N-27 PIC 99 VALUE 0.
       01 A-28 PIC X(6) VALUE ' ,C,A '.
       01 B-28 PIC X(6) VALUE 'B,ABB '.
       01 C-28 PIC X(12) VALUE ALL '-'.
       01 D-28 PIC X(12) VALUE ALL '-'.
       01 P-28 PIC 99 VALUE 1.
       01 N-28 PIC 99 VALUE 0.
       01 A-29 PIC X(4) VALUE 'B C,'.
       01 B-29 PIC X(7) VALUE 'A,A ,C '.
       01 C-29 PIC X(12) VALUE ALL '-'.
       01 D-29 PIC X(12) VALUE ALL '-'.
       01 P-29 PIC 99 VALUE 1.
       01 N-29 PIC 99 VALUE 0.
       01 A-30 PIC X(6) VALUE 'AACA C'.
       01 B-30 PIC X(8) VALUE 'CC CC CC'.
       01 C-30 PIC X(12) VALUE ALL '-'.
       01 D-30 PIC X(12) VALUE ALL '-'.
       01 P-30 PIC 99 VALUE 1.
       01 N-30 PIC 99 VALUE 0.
       01 A-31 PIC X(4) VALUE 'A ,,'.
       01 B-31 PIC X(5) VALUE ',CBB,'.
       01 C-31 PIC X(12) VALUE ALL '-'.
       01 D-31 PIC X(12) VALUE ALL '-'.
       01 P-31 PIC 99 VALUE 1.
       01 N-31 PIC 99 VALUE 0.
       01 A-32 PIC X(7) VALUE ',AABA ,'.
       01 B-32 PIC X(7) VALUE 'CCCBB, '.
       01 C-32 PIC X(12) VALUE ALL '-'.
       01 D-32 PIC X(12) VALUE ALL '-'.
       01 P-32 PIC 99 VALUE 1.
       01 N-32 PIC 99 VALUE 0.
       01 A-33 PIC X(4) VALUE '  ,A'.
       01 B-33 PIC X(9) VALUE 'ACABCA  C'.
       01 C-33 PIC X(12) VALUE ALL '-'.
       01 D-33 PIC X(12) VALUE ALL '-'.
       01 P-33 PIC 99 VALUE 1.
       01 N-33 PIC 99 VALUE 0.
       01 A-34 PIC X(4) VALUE ' A,A'.
       01 B-34 PIC X(8) VALUE 'C,A  C B'.
       01 C-34 PIC X(12) VALUE ALL '-'.
       01 D-34 PIC X(12) VALUE ALL '-'.
       01 P-34 PIC 99 VALUE 1.
       01 N-34 PIC 99 VALUE 0.
       01 A-35 PIC X(9) VALUE 'BCABBB,A '.
       01 B-35 PIC X(7) VALUE 'C,BBBAC'.
       01 C-35 PIC X(12) VALUE ALL '-'.
       01 D-35 PIC X(12) VALUE ALL '-'.
       01 P-35 PIC 99 VALUE 1.
       01 N-35 PIC 99 VALUE 0.
       01 A-36 PIC X(10) VALUE '  BC ,C, ,'.
       01 B-36 PIC X(6) VALUE 'CA, CB'.
       01 C-36 PIC X(12) VALUE ALL '-'.
       01 D-36 PIC X(12) VALUE ALL '-'.
       01 P-36 PIC 99 VALUE 1.
       01 N-36 PIC 99 VALUE 0.
       01 A-37 PIC X(9) VALUE 'A,,C B,A,'.
       01 B-37 PIC X(5) VALUE 'A,BCA'.
       01 C-37 PIC X(12) VALUE ALL '-'.
       01 D-37 PIC X(12) VALUE ALL '-'.
       01 P-37 PIC 99 VALUE 1.
       01 N-37 PIC 99 VALUE 0.
       01 A-38 PIC X(9) VALUE 'ACA,BCBCA'.
       01 B-38 PIC X(8) VALUE ',C BBBA,'.
       01 C-38 PIC X(12) VALUE ALL '-'.
       01 D-38 PIC X(12) VALUE ALL '-'.
       01 P-38 PIC 99 VALUE 1.
       01 N-38 PIC 99 VALUE 0.
       01 A-39 PIC X(9) VALUE 'A  A C ,,'.
       01 B-39 PIC X(4) VALUE 'ACAB'.
       01 C-39 PIC X(12) VALUE ALL '-'.
       01 D-39 PIC X(12) VALUE ALL '-'.
       01 P-39 PIC 99 VALUE 1.
       01 N-39 PIC 99 VALUE 0.
       01 A-40 PIC X(7) VALUE 'CBC C,,'.
       01 B-40 PIC X(4) VALUE 'CCAC'.
       01 C-40 PIC X(12) VALUE ALL '-'.
       01 D-40 PIC X(12) VALUE ALL '-'.
       01 P-40 PIC 99 VALUE 1.
       01 N-40 PIC 99 VALUE 0.
       01 A-41 PIC X(8) VALUE ',,B,ACC '.
       01 B-41 PIC X(10) VALUE 'BA B A,B B'.
       01 C-41 PIC X(12) VALUE ALL '-'.
       01 D-41 PIC X(12) VALUE ALL '-'.
       01 P-41 PIC 99 VALUE 1.
       01 N-41 PIC 99 VALUE 0.
       01 A-42 PIC X(9) VALUE 'BB ,A A  '.
       01 B-42 PIC X(9) VALUE 'ABC,  ,,B'.
       01 C-42 PIC X(12) VALUE ALL '-'.
       01 D-42 PIC X(12) VALUE ALL '-'.
       01 P-42 PIC 99 VALUE 1.
       01 N-42 PIC 99 VALUE 0.
       01 A-43 PIC X(7) VALUE 'BCC,,  '.
       01 B-43 PIC X(7) VALUE ',AB,,,,'.
       01 C-43 PIC X(12) VALUE ALL '-'.
       01 D-43 PIC X(12) VALUE ALL '-'.
       01 P-43 PIC 99 VALUE 1.
       01 N-43 PIC 99 VALUE 0.
       01 A-44 PIC X(9) VALUE 'BCC C BA,'.
       01 B-44 PIC X(7) VALUE 'CCC,, A'.
       01 C-44 PIC X(12) VALUE ALL '-'.
       01 D-44 PIC X(12) VALUE ALL '-'.
       01 P-44 PIC 99 VALUE 1.
       01 N-44 PIC 99 VALUE 0.
       01 A-45 PIC X(10) VALUE 'CA B A ,,B'.
       01 B-45 PIC X(5) VALUE 'C , B'.
       01 C-45 PIC X(12) VALUE ALL '-'.
       01 D-45 PIC X(12) VALUE ALL '-'.
       01 P-45 PIC 99 VALUE 1.
       01 N-45 PIC 99 VALUE 0.
       01 A-46 PIC X(6) VALUE 'CCC,,B'.
       01 B-46 PIC X(9) VALUE ' ,BA AB,B'.
       01 C-46 PIC X(12) VALUE ALL '-'.
       01 D-46 PIC X(12) VALUE ALL '-'.
       01 P-46 PIC 99 VALUE 1.
       01 N-46 PIC 99 VALUE 0.
       01 A-47 PIC X(8) VALUE 'CACA,C,B'.
       01 B-47 PIC X(8) VALUE ',CA, CCA'.
       01 C-47 PIC X(12) VALUE ALL '-'.
       01 D-47 PIC X(12) VALUE ALL '-'.
       01 P-47 PIC 99 VALUE 1.
       01 N-47 PIC 99 VALUE 0.
       01 A-48 PIC X(7) VALUE 'A,,AC,B'.
       01 B-48 PIC X(9) VALUE 'C B,ACA, '.
       01 C-48 PIC X(12) VALUE ALL '-'.
       01 D-48 PIC X(12) VALUE ALL '-'.
       01 P-48 PIC 99 VALUE 1.
       01 N-48 PIC 99 VALUE 0.
       01 A-49 PIC X(6) VALUE 'BAC,B '.
       01 B-49 PIC X(8) VALUE 'CC,,,BB,'.
       01 C-49 PIC X(12) VALUE ALL '-'.
       01 D-49 PIC X(12) VALUE ALL '-'.
       01 P-49 PIC 99 VALUE 1.
       01 N-49 PIC 99 VALUE 0.
       01 A-50 PIC X(4) VALUE ',CAB'.
       01 B-50 PIC X(10) VALUE 'C,A,  BABB'.
       01 C-50 PIC X(12) VALUE ALL '-'.
       01 D-50 PIC X(12) VALUE ALL '-'.
       01 P-50 PIC 99 VALUE 1.
       01 N-50 PIC 99 VALUE 0.
       01 A-51 PIC X(5) VALUE 'AAAA,'.
       01 B-51 PIC X(8) VALUE 'CC,,CC,,'.
       01 C-51 PIC X(12) VALUE ALL '-'.
       01 D-51 PIC X(12) VALUE ALL '-'.
       01 P-51 PIC 99 VALUE 1.
       01 N-51 PIC 99 VALUE 0.
       01 A-52 PIC X(9) VALUE 'AA,,AC,BA'.
       01 B-52 PIC X(6) VALUE ' C  AB'.
       01 C-52 PIC X(12) VALUE ALL '-'.
       01 D-52 PIC X(12) VALUE ALL '-'.
       01 P-52 PIC 99 VALUE 1.
       01 N-52 PIC 99 VALUE 0.
       01 A-53 PIC X(8) VALUE '  ,,CAA '.
       01 B-53 PIC X(8) VALUE '  A,, A '.
       01 C-53 PIC X(12) VALUE ALL '-'.
       01 D-53 PIC X(12) VALUE ALL '-'.
       01 P-53 PIC 99 VALUE 1.
       01 N-53 PIC 99 VALUE 0.
       01 A-54 PIC X(8) VALUE 'AA  CCC '.
       01 B-54 PIC X(10) VALUE 'BBCC A,BCB'.
       01 C-54 PIC X(12) VALUE ALL '-'.
       01 D-54 PIC X(12) VALUE ALL '-'.
       01 P-54 PIC 99 VALUE 1.
       01 N-54 PIC 99 VALUE 0.
       01 A-55 PIC X(4) VALUE ' ,, '.
       01 B-55 PIC X(8) VALUE 'B,CBAABC'.
       01 C-55 PIC X(12) VALUE ALL '-'.
       01 D-55 PIC X(12) VALUE ALL '-'.
       01 P-55 PIC 99 VALUE 1.
       01 N-55 PIC 99 VALUE 0.
       01 A-56 PIC X(5) VALUE 'C  BA'.
       01 B-56 PIC X(10) VALUE ',C,C  B, B'.
       01 C-56 PIC X(12) VALUE ALL '-'.
       01 D-56 PIC X(12) VALUE ALL '-'.
       01 P-56 PIC 99 VALUE 1.
       01 N-56 PIC 99 VALUE 0.
       01 A-57 PIC X(8) VALUE 'C,,C BC '.
       01 B-57 PIC X(9) VALUE ' AB ACBB,'.
       01 C-57 PIC X(12) VALUE ALL '-'.
       01 D-57 PIC X(12) VALUE ALL '-'.
       01 P-57 PIC 99 VALUE 1.
       01 N-57 PIC 99 VALUE 0.
       01 A-58 PIC X(7) VALUE 'BA  AA,'.
       01 B-58 PIC X(5) VALUE 'CB , '.
       01 C-58 PIC X(12) VALUE ALL '-'.
       01 D-58 PIC X(12) VALUE ALL '-'.
       01 P-58 PIC 99 VALUE 1.
       01 N-58 PIC 99 VALUE 0.
       01 A-59 PIC X(6) VALUE 'AC BA '.
       01 B-59 PIC X(4) VALUE 'CCB '.
       01 C-59 PIC X(12) VALUE ALL '-'.
       01 D-59 PIC X(12) VALUE ALL '-'.
       01 P-59 PIC 99 VALUE 1.
       01 N-59 PIC 99 VALUE 0.
       01 A-60 PIC X(10) VALUE '   C, BA,B'.
       01 B-60 PIC X(10) VALUE ',,BC, CCCC'.
       01 C-60 PIC X(12) VALUE ALL '-'.
       01 D-60 PIC X(12) VALUE ALL '-'.
       01 P-60 PIC 99 VALUE 1.
       01 N-60 PIC 99 VALUE 0.
       01 A-61 PIC X(8) VALUE 'BC C BAB'.
       01 B-61 PIC X(8) VALUE 'BA,BCACC'.
       01 C-61 PIC X(12) VALUE ALL '-'.
       01 D-61 PIC X(12) VALUE ALL '-'.
       01 P-61 PIC 99 VALUE 1.
       01 N-61 PIC 99 VALUE 0.
       01 A-62 PIC X(8) VALUE ', BC,, C'.
       01 B-62 PIC X(6) VALUE 'AAABBA'.
       01 C-62 PIC X(12) VALUE ALL '-'.
       01 D-62 PIC X(12) VALUE ALL '-'.
       01 P-62 PIC 99 VALUE 1.
       01 N-62 PIC 99 VALUE 0.
       01 A-63 PIC X(8) VALUE 'B C ,BA,'.
       01 B-63 PIC X(9) VALUE 'AA,,ACB,,'.
       01 C-63 PIC X(12) VALUE ALL '-'.
       01 D-63 PIC X(12) VALUE ALL '-'.
       01 P-63 PIC 99 VALUE 1.
       01 N-63 PIC 99 VALUE 0.
       01 A-64 PIC X(9) VALUE 'C,AA ,,, '.
       01 B-64 PIC X(8) VALUE ' CC, AA,'.
       01 C-64 PIC X(12) VALUE ALL '-'.
       01 D-64 PIC X(12) VALUE ALL '-'.
       01 P-64 PIC 99 VALUE 1.
       01 N-64 PIC 99 VALUE 0.
       01 A-65 PIC X(7) VALUE ' ,BA,B '.
       01 B-65 PIC X(8) VALUE ',CB  C, '.
       01 C-65 PIC X(12) VALUE ALL '-'.
       01 D-65 PIC X(12) VALUE ALL '-'.
       01 P-65 PIC 99 VALUE 1.
       01 N-65 PIC 99 VALUE 0.
       01 A-66 PIC X(6) VALUE 'CAA,CC'.
       01 B-66 PIC X(6) VALUE ',,AABA'.
       01 C-66 PIC X(12) VALUE ALL '-'.
       01 D-66 PIC X(12) VALUE ALL '-'.
       01 P-66 PIC 99 VALUE 1.
       01 N-66 PIC 99 VALUE 0.
       01 A-67 PIC X(8) VALUE 'AA, C,,A'.
       01 B-67 PIC X(9) VALUE 'A, C,,A, '.
       01 C-67 PIC X(12) VALUE ALL '-'.
       01 D-67 PIC X(12) VALUE ALL '-'.
       01 P-67 PIC 99 VALUE 1.
       01 N-67 PIC 99 VALUE 0.
       01 A-68 PIC X(4) VALUE 'B BC'.
       01 B-68 PIC X(6) VALUE ' A,CBC'.
       01 C-68 PIC X(12) VALUE ALL '-'.
       01 D-68 PIC X(12) VALUE ALL '-'.
       01 P-68 PIC 99 VALUE 1.
       01 N-68 PIC 99 VALUE 0.
       01 A-69 PIC X(10) VALUE 'A, C A,BB,'.
       01 B-69 PIC X(4) VALUE 'AAA '.
       01 C-69 PIC X(12) VALUE ALL '-'.
       01 D-69 PIC X(12) VALUE ALL '-'.
       01 P-69 PIC 99 VALUE 1.
       01 N-69 PIC 99 VALUE 0.
       01 A-70 PIC X(4) VALUE 'B C '.
       01 B-70 PIC X(9) VALUE 'AC  ,B,AB'.
       01 C-70 PIC X(12) VALUE ALL '-'.
       01 D-70 PIC X(12) VALUE ALL '-'.
       01 P-70 PIC 99 VALUE 1.
       01 N-70 PIC 99 VALUE 0.
       01 A-71 PIC X(8) VALUE ',  A , B'.
       01 B-71 PIC X(4) VALUE 'AAAC'.
       01 C-71 PIC X(12) VALUE ALL '-'.
       01 D-71 PIC X(12) VALUE ALL '-'.
       01 P-71 PIC 99 VALUE 1.
       01 N-71 PIC 99 VALUE 0.
       01 A-72 PIC X(4) VALUE ',ACA'.
       01 B-72 PIC X(6) VALUE 'B BA B'.
       01 C-72 PIC X(12) VALUE ALL '-'.
       01 D-72 PIC X(12) VALUE ALL '-'.
       01 P-72 PIC 99 VALUE 1.
       01 N-72 PIC 99 VALUE 0.
       01 A-73 PIC X(9) VALUE 'BC BBB AA'.
       01 B-73 PIC X(9) VALUE ',A AAACCC'.
       01 C-73 PIC X(12) VALUE ALL '-'.
       01 D-73 PIC X(12) VALUE ALL '-'.
       01 P-73 PIC 99 VALUE 1.
       01 N-73 PIC 99 VALUE 0.
       01 A-74 PIC X(7) VALUE 'BBC,,,,'.
       01 B-74 PIC X(9) VALUE 'B,, BAC, '.
       01 C-74 PIC X(12) VALUE ALL '-'.
       01 D-74 PIC X(12) VALUE ALL '-'.
       01 P-74 PIC 99 VALUE 1.
       01 N-74 PIC 99 VALUE 0.
       01 A-75 PIC X(6) VALUE 'A,CA,B'.
       01 B-75 PIC X(4) VALUE 'C,,A'.
       01 C-75 PIC X(12) VALUE ALL '-'.
       01 D-75 PIC X(12) VALUE ALL '-'.
       01 P-75 PIC 99 VALUE 1.
       01 N-75 PIC 99 VALUE 0.
       01 A-76 PIC X(6) VALUE 'A,B ,B'.
       01 B-76 PIC X(6) VALUE 'B,CCCC'.
       01 C-76 PIC X(12) VALUE ALL '-'.
       01 D-76 PIC X(12) VALUE ALL '-'.
       01 P-76 PIC 99 VALUE 1.
       01 N-76 PIC 99 VALUE 0.
       01 A-77 PIC X(9) VALUE 'B, C,AAA '.
       01 B-77 PIC X(8) VALUE 'AABB ,B,'.
       01 C-77 PIC X(12) VALUE ALL '-'.
       01 D-77 PIC X(12) VALUE ALL '-'.
       01 P-77 PIC 99 VALUE 1.
       01 N-77 PIC 99 VALUE 0.
       01 A-78 PIC X(5) VALUE ',A CB'.
       01 B-78 PIC X(7) VALUE ',,C ,BA'.
       01 C-78 PIC X(12) VALUE ALL '-'.
       01 D-78 PIC X(12) VALUE ALL '-'.
       01 P-78 PIC 99 VALUE 1.
       01 N-78 PIC 99 VALUE 0.
       01 A-79 PIC X(5) VALUE 'BC,C '.
       01 B-79 PIC X(8) VALUE 'BB  CC B'.
       01 C-79 PIC X(12) VALUE ALL '-'.
       01 D-79 PIC X(12) VALUE ALL '-'.
       01 P-79 PIC 99 VALUE 1.
       01 N-79 PIC 99 VALUE 0.
       01 A-80 PIC X(9) VALUE ' BAAABACB'.
       01 B-80 PIC X(6) VALUE 'C,,AC '.
       01 C-80 PIC X(12) VALUE ALL '-'.
       01 D-80 PIC X(12) VALUE ALL '-'.
       01 P-80 PIC 99 VALUE 1.
       01 N-80 PIC 99 VALUE 0.
       01 A-81 PIC X(8) VALUE ' C,CCB C'.
       01 B-81 PIC X(6) VALUE ' B,A ,'.
       01 C-81 PIC X(12) VALUE ALL '-'.
       01 D-81 PIC X(12) VALUE ALL '-'.
       01 P-81 PIC 99 VALUE 1.
       01 N-81 PIC 99 VALUE 0.
       01 A-82 PIC X(10) VALUE 'AC , C C,,'.
       01 B-82 PIC X(10) VALUE 'A,ABBCAAA,'.
       01 C-82 PIC X(12) VALUE ALL '-'.
       01 D-82 PIC X(12) VALUE ALL '-'.
       01 P-82 PIC 99 VALUE 1.
       01 N-82 PIC 99 VALUE 0.
       01 A-83 PIC X(7) VALUE 'BA C  B'.
       01 B-83 PIC X(4) VALUE 'AB ,'.
       01 C-83 PIC X(12) VALUE ALL '-'.
       01 D-83 PIC X(12) VALUE ALL '-'.
       01 P-83 PIC 99 VALUE 1.
       01 N-83 PIC 99 VALUE 0.
       01 A-84 PIC X(8) VALUE ',B,CA B,'.
       01 B-84 PIC X(9) VALUE '  ,CBAACC'.
       01 C-84 PIC X(12) VALUE ALL '-'.
       01 D-84 PIC X(12) VALUE ALL '-'.
       01 P-84 PIC 99 VALUE 1.
       01 N-84 PIC 99 VALUE 0.
       01 A-85 PIC X(8) VALUE ' , AB  A'.
       01 B-85 PIC X(6) VALUE 'A,  C '.
       01 C-85 PIC X(12) VALUE ALL '-'.
       01 D-85 PIC X(12) VALUE ALL '-'.
       01 P-85 PIC 99 VALUE 1.
       01 N-85 PIC 99 VALUE 0.
       01 A-86 PIC X(6) VALUE ' BABCB'.
       01 B-86 PIC X(10) VALUE 'AB,   CB,,'.
       01 C-86 PIC X(12) VALUE ALL '-'.
       01 D-86 PIC X(12) VALUE ALL '-'.
       01 P-86 PIC 99 VALUE 1.
       01 N-86 PIC 99 VALUE 0.
       01 A-87 PIC X(10) VALUE ' BCC B ABA'.
       01 B-87 PIC X(8) VALUE 'BB,  BBC'.
       01 C-87 PIC X(12) VALUE ALL '-'.
       01 D-87 PIC X(12) VALUE ALL '-'.
       01 P-87 PIC 99 VALUE 1.
       01 N-87 PIC 99 VALUE 0.
       01 A-88 PIC X(6) VALUE ' C,AA '.
       01 B-88 PIC X(10) VALUE ',   ,,B AB'.
       01 C-88 PIC X(12) VALUE ALL '-'.
       01 D-88 PIC X(12) VALUE ALL '-'.
       01 P-88 PIC 99 VALUE 1.
       01 N-88 PIC 99 VALUE 0.
       01 A-89 PIC X(4) VALUE 'AB A'.
       01 B-89 PIC X(8) VALUE 'A AB B A'.
       01 C-89 PIC X(12) VALUE ALL '-'.
       01 D-89 PIC X(12) VALUE ALL '-'.
       01 P-89 PIC 99 VALUE 1.
       01 N-89 PIC 99 VALUE 0.
       01 A-90 PIC X(5) VALUE 'AB ,B'.
       01 B-90 PIC X(5) VALUE 'ABCAC'.
       01 C-90 PIC X(12) VALUE ALL '-'.
       01 D-90 PIC X(12) VALUE ALL '-'.
       01 P-90 PIC 99 VALUE 1.
       01 N-90 PIC 99 VALUE 0.
       01 A-91 PIC X(8) VALUE ' BBBC,BC'.
       01 B-91 PIC X(5) VALUE 'CC CB'.
       01 C-91 PIC X(12) VALUE ALL '-'.
       01 D-91 PIC X(12) VALUE ALL '-'.
       01 P-91 PIC 99 VALUE 1.
       01 N-91 PIC 99 VALUE 0.
       01 A-92 PIC X(5) VALUE 'CA,CB'.
       01 B-92 PIC X(9) VALUE 'C,C CC B,'.
       01 C-92 PIC X(12) VALUE ALL '-'.
       01 D-92 PIC X(12) VALUE ALL '-'.
       01 P-92 PIC 99 VALUE 1.
       01 N-92 PIC 99 VALUE 0.
       01 A-93 PIC X(4) VALUE 'BBAA'.
       01 B-93 PIC X(10) VALUE ',,A,A,CA C'.
       01 C-93 PIC X(12) VALUE ALL '-'.
       01 D-93 PIC X(12) VALUE ALL '-'.
       01 P-93 PIC 99 VALUE 1.
       01 N-93 PIC 99 VALUE 0.
       01 A-94 PIC X(9) VALUE ' A,CA, AC'.
       01 B-94 PIC X(8) VALUE 'A,BABAA '.
       01 C-94 PIC X(12) VALUE ALL '-'.
       01 D-94 PIC X(12) VALUE ALL '-'.
       01 P-94 PIC 99 VALUE 1.
       01 N-94 PIC 99 VALUE 0.
       01 A-95 PIC X(8) VALUE ',BBAB CB'.
       01 B-95 PIC X(8) VALUE ', ABC AB'.
       01 C-95 PIC X(12) VALUE ALL '-'.
       01 D-95 PIC X(12) VALUE ALL '-'.
       01 P-95 PIC 99 VALUE 1.
       01 N-95 PIC 99 VALUE 0.
       01 A-96 PIC X(8) VALUE 'A B,  BA'.
       01 B-96 PIC X(6) VALUE 'BAAB ,'.
       01 C-96 PIC X(12) VALUE ALL '-'.
       01 D-96 PIC X(12) VALUE ALL '-'.
       01 P-96 PIC 99 VALUE 1.
       01 N-96 PIC 99 VALUE 0.
       01 A-97 PIC X(7) VALUE ' B, A C'.
       01 B-97 PIC X(4) VALUE ',A,C'.
       01 C-97 PIC X(12) VALUE ALL '-'.
       01 D-97 PIC X(12) VALUE ALL '-'.
       01 P-97 PIC 99 VALUE 1.
       01 N-97 PIC 99 VALUE 0.
       01 A-98 PIC X(9) VALUE 'ACCACB CA'.
       01 B-98 PIC X(5) VALUE ',C ,,'.
       01 C-98 PIC X(12) VALUE ALL '-'.
       01 D-98 PIC X(12) VALUE ALL '-'.
       01 P-98 PIC 99 VALUE 1.
       01 N-98 PIC 99 VALUE 0.
       01 A-99 PIC X(10) VALUE 'ABCCAAC B,'.
       01 B-99 PIC X(4) VALUE 'BABB'.
       01 C-99 PIC X(12) VALUE ALL '-'.
       01 D-99 PIC X(12) VALUE ALL '-'.
       01 P-99 PIC 99 VALUE 1.
       01 N-99 PIC 99 VALUE 0.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KCHA04'.
      *TEST CHA0301
           INSPECT A-0 REPLACING ALL 'C' BY 'Z'
           DISPLAY 'CHA0301 <' A-0 '>'.
      *TEST CHA0302
           INSPECT A-1 TALLYING N-1 FOR ALL 'C' BEFORE INITIAL 'B'
           DISPLAY 'CHA0302 ' N-1.
      *TEST CHA0303
           STRING A-2 DELIMITED BY 'A'
           B-2 DELIMITED BY SIZE
           INTO C-2 WITH POINTER P-2
           ON OVERFLOW DISPLAY 'CHA0303 OV'
           END-STRING
           DISPLAY 'CHA0303 <' C-2 '> ' P-2.
      *TEST CHA0304
           INSPECT A-3 TALLYING N-3 FOR LEADING 'A' BEFORE INITIAL 'B'
           DISPLAY 'CHA0304 ' N-3.
      *TEST CHA0305
           MOVE A-4(1:5) TO C-4(3:4)
           DISPLAY 'CHA0305 <' C-4 '>'.
      *TEST CHA0306
           UNSTRING A-5 DELIMITED BY ','
           INTO C-5 D-5 WITH POINTER P-5
           TALLYING IN N-5
           ON OVERFLOW DISPLAY 'CHA0306 OV'
           END-UNSTRING
           DISPLAY 'CHA0306 <' C-5 '><' D-5 '> ' P-5 N-5.
      *TEST CHA0307
           INSPECT A-6 TALLYING N-6 FOR LEADING 'B' AFTER INITIAL 'A'
           DISPLAY 'CHA0307 ' N-6.
      *TEST CHA0308
           INSPECT A-7 REPLACING FIRST 'C' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0308 <' A-7 '>'.
      *TEST CHA0309
           UNSTRING A-8 DELIMITED BY 'C'
           INTO C-8 D-8 WITH POINTER P-8
           TALLYING IN N-8
           ON OVERFLOW DISPLAY 'CHA0309 OV'
           END-UNSTRING
           DISPLAY 'CHA0309 <' C-8 '><' D-8 '> ' P-8 N-8.
      *TEST CHA0310
           STRING A-9 DELIMITED BY 'C'
           B-9 DELIMITED BY SPACE
           INTO C-9 WITH POINTER P-9
           ON OVERFLOW DISPLAY 'CHA0310 OV'
           END-STRING
           DISPLAY 'CHA0310 <' C-9 '> ' P-9.
      *TEST CHA0311
           UNSTRING A-10 DELIMITED BY ','
           INTO C-10 D-10 WITH POINTER P-10
           TALLYING IN N-10
           ON OVERFLOW DISPLAY 'CHA0311 OV'
           END-UNSTRING
           DISPLAY 'CHA0311 <' C-10 '><' D-10 '> ' P-10 N-10.
      *TEST CHA0312
           STRING A-11 DELIMITED BY 'C'
           B-11 DELIMITED BY SPACE
           INTO C-11 WITH POINTER P-11
           ON OVERFLOW DISPLAY 'CHA0312 OV'
           END-STRING
           DISPLAY 'CHA0312 <' C-11 '> ' P-11.
      *TEST CHA0313
           INSPECT A-12 TALLYING N-12 FOR LEADING 'C' BEFORE INITIAL 'B'
           DISPLAY 'CHA0313 ' N-12.
      *TEST CHA0314
           INSPECT A-13 REPLACING ALL 'A' BY 'Z'
           DISPLAY 'CHA0314 <' A-13 '>'.
      *TEST CHA0315
           STRING A-14 DELIMITED BY 'B'
           B-14 DELIMITED BY SIZE
           INTO C-14 WITH POINTER P-14
           ON OVERFLOW DISPLAY 'CHA0315 OV'
           END-STRING
           DISPLAY 'CHA0315 <' C-14 '> ' P-14.
      *TEST CHA0316
           INSPECT A-15 REPLACING FIRST 'C' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0316 <' A-15 '>'.
      *TEST CHA0317
           MOVE A-16(2:2) TO C-16(4:4)
           DISPLAY 'CHA0317 <' C-16 '>'.
      *TEST CHA0318
           MOVE A-17(6:3) TO C-17(3:2)
           DISPLAY 'CHA0318 <' C-17 '>'.
      *TEST CHA0319
           MOVE A-18(7:2) TO C-18(2:4)
           DISPLAY 'CHA0319 <' C-18 '>'.
      *TEST CHA0320
           INSPECT A-19 TALLYING N-19 FOR LEADING 'A' BEFORE INITIAL 'B'
           DISPLAY 'CHA0320 ' N-19.
      *TEST CHA0321
           UNSTRING A-20 DELIMITED BY ALL 'A'
           INTO C-20 D-20 WITH POINTER P-20
           TALLYING IN N-20
           ON OVERFLOW DISPLAY 'CHA0321 OV'
           END-UNSTRING
           DISPLAY 'CHA0321 <' C-20 '><' D-20 '> ' P-20 N-20.
      *TEST CHA0322
           INSPECT A-21 TALLYING N-21 FOR ALL 'A'
           DISPLAY 'CHA0322 ' N-21.
      *TEST CHA0323
           INSPECT A-22 TALLYING N-22 FOR LEADING 'C' AFTER INITIAL 'A'
           DISPLAY 'CHA0323 ' N-22.
      *TEST CHA0324
           STRING A-23 DELIMITED BY 'A'
           B-23 DELIMITED BY SIZE
           INTO C-23 WITH POINTER P-23
           ON OVERFLOW DISPLAY 'CHA0324 OV'
           END-STRING
           DISPLAY 'CHA0324 <' C-23 '> ' P-23.
      *TEST CHA0325
           INSPECT A-24 REPLACING ALL 'C' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0325 <' A-24 '>'.
      *TEST CHA0326
           INSPECT A-25 TALLYING N-25 FOR LEADING 'C' BEFORE INITIAL 'B'
           DISPLAY 'CHA0326 ' N-25.
      *TEST CHA0327
           INSPECT A-26 REPLACING LEADING 'A' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0327 <' A-26 '>'.
      *TEST CHA0328
           STRING A-27 DELIMITED BY 'A'
           B-27 DELIMITED BY SPACE
           INTO C-27 WITH POINTER P-27
           ON OVERFLOW DISPLAY 'CHA0328 OV'
           END-STRING
           DISPLAY 'CHA0328 <' C-27 '> ' P-27.
      *TEST CHA0329
           INSPECT A-28 REPLACING ALL 'A' BY 'Z'
           DISPLAY 'CHA0329 <' A-28 '>'.
      *TEST CHA0330
           INSPECT A-29 TALLYING N-29 FOR ALL 'B'
           DISPLAY 'CHA0330 ' N-29.
      *TEST CHA0331
           UNSTRING A-30 DELIMITED BY ALL 'C'
           INTO C-30 D-30 WITH POINTER P-30
           TALLYING IN N-30
           ON OVERFLOW DISPLAY 'CHA0331 OV'
           END-UNSTRING
           DISPLAY 'CHA0331 <' C-30 '><' D-30 '> ' P-30 N-30.
      *TEST CHA0332
           UNSTRING A-31 DELIMITED BY ','
           INTO C-31 D-31 WITH POINTER P-31
           TALLYING IN N-31
           ON OVERFLOW DISPLAY 'CHA0332 OV'
           END-UNSTRING
           DISPLAY 'CHA0332 <' C-31 '><' D-31 '> ' P-31 N-31.
      *TEST CHA0333
           INSPECT A-32 TALLYING N-32 FOR ALL 'C' AFTER INITIAL 'A'
           DISPLAY 'CHA0333 ' N-32.
      *TEST CHA0334
           STRING A-33 DELIMITED BY 'C'
           B-33 DELIMITED BY SIZE
           INTO C-33 WITH POINTER P-33
           ON OVERFLOW DISPLAY 'CHA0334 OV'
           END-STRING
           DISPLAY 'CHA0334 <' C-33 '> ' P-33.
      *TEST CHA0335
           INSPECT A-34 TALLYING N-34 FOR ALL 'A' AFTER INITIAL 'A'
           DISPLAY 'CHA0335 ' N-34.
      *TEST CHA0336
           INSPECT A-35 REPLACING LEADING 'C' BY 'Z'
           DISPLAY 'CHA0336 <' A-35 '>'.
      *TEST CHA0337
           UNSTRING A-36 DELIMITED BY ALL 'C'
           INTO C-36 D-36 WITH POINTER P-36
           TALLYING IN N-36
           ON OVERFLOW DISPLAY 'CHA0337 OV'
           END-UNSTRING
           DISPLAY 'CHA0337 <' C-36 '><' D-36 '> ' P-36 N-36.
      *TEST CHA0338
           UNSTRING A-37 DELIMITED BY ALL 'C'
           INTO C-37 D-37 WITH POINTER P-37
           TALLYING IN N-37
           ON OVERFLOW DISPLAY 'CHA0338 OV'
           END-UNSTRING
           DISPLAY 'CHA0338 <' C-37 '><' D-37 '> ' P-37 N-37.
      *TEST CHA0339
           STRING A-38 DELIMITED BY 'B'
           B-38 DELIMITED BY SPACE
           INTO C-38 WITH POINTER P-38
           ON OVERFLOW DISPLAY 'CHA0339 OV'
           END-STRING
           DISPLAY 'CHA0339 <' C-38 '> ' P-38.
      *TEST CHA0340
           INSPECT A-39 REPLACING ALL 'A' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0340 <' A-39 '>'.
      *TEST CHA0341
           MOVE A-40(3:3) TO C-40(3:6)
           DISPLAY 'CHA0341 <' C-40 '>'.
      *TEST CHA0342
           UNSTRING A-41 DELIMITED BY 'A'
           INTO C-41 D-41 WITH POINTER P-41
           TALLYING IN N-41
           ON OVERFLOW DISPLAY 'CHA0342 OV'
           END-UNSTRING
           DISPLAY 'CHA0342 <' C-41 '><' D-41 '> ' P-41 N-41.
      *TEST CHA0343
           MOVE A-42(1:8) TO C-42(1:5)
           DISPLAY 'CHA0343 <' C-42 '>'.
      *TEST CHA0344
           MOVE A-43(5:3) TO C-43(1:6)
           DISPLAY 'CHA0344 <' C-43 '>'.
      *TEST CHA0345
           INSPECT A-44 TALLYING N-44 FOR ALL 'A' BEFORE INITIAL 'B'
           DISPLAY 'CHA0345 ' N-44.
      *TEST CHA0346
           UNSTRING A-45 DELIMITED BY ALL ','
           INTO C-45 D-45 WITH POINTER P-45
           TALLYING IN N-45
           ON OVERFLOW DISPLAY 'CHA0346 OV'
           END-UNSTRING
           DISPLAY 'CHA0346 <' C-45 '><' D-45 '> ' P-45 N-45.
      *TEST CHA0347
           INSPECT A-46 REPLACING LEADING 'A' BY 'Z'
           DISPLAY 'CHA0347 <' A-46 '>'.
      *TEST CHA0348
           INSPECT A-47 TALLYING N-47 FOR LEADING 'B' BEFORE INITIAL 'B'
           DISPLAY 'CHA0348 ' N-47.
      *TEST CHA0349
           STRING A-48 DELIMITED BY 'B'
           B-48 DELIMITED BY SIZE
           INTO C-48 WITH POINTER P-48
           ON OVERFLOW DISPLAY 'CHA0349 OV'
           END-STRING
           DISPLAY 'CHA0349 <' C-48 '> ' P-48.
      *TEST CHA0350
           INSPECT A-49 REPLACING LEADING 'C' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0350 <' A-49 '>'.
      *TEST CHA0351
           MOVE A-50(4:1) TO C-50(1:3)
           DISPLAY 'CHA0351 <' C-50 '>'.
      *TEST CHA0352
           INSPECT A-51 TALLYING N-51 FOR ALL 'B' AFTER INITIAL 'A'
           DISPLAY 'CHA0352 ' N-51.
      *TEST CHA0353
           MOVE A-52(4:3) TO C-52(3:1)
           DISPLAY 'CHA0353 <' C-52 '>'.
      *TEST CHA0354
           STRING A-53 DELIMITED BY 'C'
           B-53 DELIMITED BY SPACE
           INTO C-53 WITH POINTER P-53
           ON OVERFLOW DISPLAY 'CHA0354 OV'
           END-STRING
           DISPLAY 'CHA0354 <' C-53 '> ' P-53.
      *TEST CHA0355
           MOVE A-54(5:4) TO C-54(3:3)
           DISPLAY 'CHA0355 <' C-54 '>'.
      *TEST CHA0356
           STRING A-55 DELIMITED BY 'A'
           B-55 DELIMITED BY SIZE
           INTO C-55 WITH POINTER P-55
           ON OVERFLOW DISPLAY 'CHA0356 OV'
           END-STRING
           DISPLAY 'CHA0356 <' C-55 '> ' P-55.
      *TEST CHA0357
           MOVE A-56(2:2) TO C-56(4:5)
           DISPLAY 'CHA0357 <' C-56 '>'.
      *TEST CHA0358
           INSPECT A-57 TALLYING N-57 FOR LEADING 'A' BEFORE INITIAL 'B'
           DISPLAY 'CHA0358 ' N-57.
      *TEST CHA0359
           INSPECT A-58 REPLACING LEADING 'A' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0359 <' A-58 '>'.
      *TEST CHA0360
           INSPECT A-59 TALLYING N-59 FOR ALL 'A'
           DISPLAY 'CHA0360 ' N-59.
      *TEST CHA0361
           UNSTRING A-60 DELIMITED BY 'A'
           INTO C-60 D-60 WITH POINTER P-60
           TALLYING IN N-60
           ON OVERFLOW DISPLAY 'CHA0361 OV'
           END-UNSTRING
           DISPLAY 'CHA0361 <' C-60 '><' D-60 '> ' P-60 N-60.
      *TEST CHA0362
           STRING A-61 DELIMITED BY 'B'
           B-61 DELIMITED BY SIZE
           INTO C-61 WITH POINTER P-61
           ON OVERFLOW DISPLAY 'CHA0362 OV'
           END-STRING
           DISPLAY 'CHA0362 <' C-61 '> ' P-61.
      *TEST CHA0363
           STRING A-62 DELIMITED BY 'B'
           B-62 DELIMITED BY SIZE
           INTO C-62 WITH POINTER P-62
           ON OVERFLOW DISPLAY 'CHA0363 OV'
           END-STRING
           DISPLAY 'CHA0363 <' C-62 '> ' P-62.
      *TEST CHA0364
           INSPECT A-63 TALLYING N-63 FOR LEADING 'C' BEFORE INITIAL 'B'
           DISPLAY 'CHA0364 ' N-63.
      *TEST CHA0365
           INSPECT A-64 TALLYING N-64 FOR LEADING 'C' BEFORE INITIAL 'B'
           DISPLAY 'CHA0365 ' N-64.
      *TEST CHA0366
           INSPECT A-65 REPLACING FIRST 'C' BY 'Z'
           DISPLAY 'CHA0366 <' A-65 '>'.
      *TEST CHA0367
           STRING A-66 DELIMITED BY 'A'
           B-66 DELIMITED BY SPACE
           INTO C-66 WITH POINTER P-66
           ON OVERFLOW DISPLAY 'CHA0367 OV'
           END-STRING
           DISPLAY 'CHA0367 <' C-66 '> ' P-66.
      *TEST CHA0368
           UNSTRING A-67 DELIMITED BY ALL ','
           INTO C-67 D-67 WITH POINTER P-67
           TALLYING IN N-67
           ON OVERFLOW DISPLAY 'CHA0368 OV'
           END-UNSTRING
           DISPLAY 'CHA0368 <' C-67 '><' D-67 '> ' P-67 N-67.
      *TEST CHA0369
           INSPECT A-68 REPLACING FIRST 'A' BY 'Z'
           DISPLAY 'CHA0369 <' A-68 '>'.
      *TEST CHA0370
           INSPECT A-69 REPLACING ALL 'B' BY 'Z'
           DISPLAY 'CHA0370 <' A-69 '>'.
      *TEST CHA0371
           MOVE A-70(1:3) TO C-70(4:1)
           DISPLAY 'CHA0371 <' C-70 '>'.
      *TEST CHA0372
           MOVE A-71(6:3) TO C-71(1:6)
           DISPLAY 'CHA0372 <' C-71 '>'.
      *TEST CHA0373
           INSPECT A-72 TALLYING N-72 FOR LEADING 'B' BEFORE INITIAL 'B'
           DISPLAY 'CHA0373 ' N-72.
      *TEST CHA0374
           INSPECT A-73 REPLACING FIRST 'B' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0374 <' A-73 '>'.
      *TEST CHA0375
           INSPECT A-74 TALLYING N-74 FOR ALL 'A' AFTER INITIAL 'A'
           DISPLAY 'CHA0375 ' N-74.
      *TEST CHA0376
           INSPECT A-75 TALLYING N-75 FOR LEADING 'A'
           DISPLAY 'CHA0376 ' N-75.
      *TEST CHA0377
           INSPECT A-76 REPLACING ALL 'A' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0377 <' A-76 '>'.
      *TEST CHA0378
           INSPECT A-77 REPLACING ALL 'B' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0378 <' A-77 '>'.
      *TEST CHA0379
           UNSTRING A-78 DELIMITED BY 'C'
           INTO C-78 D-78 WITH POINTER P-78
           TALLYING IN N-78
           ON OVERFLOW DISPLAY 'CHA0379 OV'
           END-UNSTRING
           DISPLAY 'CHA0379 <' C-78 '><' D-78 '> ' P-78 N-78.
      *TEST CHA0380
           STRING A-79 DELIMITED BY 'C'
           B-79 DELIMITED BY SPACE
           INTO C-79 WITH POINTER P-79
           ON OVERFLOW DISPLAY 'CHA0380 OV'
           END-STRING
           DISPLAY 'CHA0380 <' C-79 '> ' P-79.
      *TEST CHA0381
           MOVE A-80(4:4) TO C-80(2:5)
           DISPLAY 'CHA0381 <' C-80 '>'.
      *TEST CHA0382
           MOVE A-81(4:3) TO C-81(3:5)
           DISPLAY 'CHA0382 <' C-81 '>'.
      *TEST CHA0383
           MOVE A-82(9:1) TO C-82(3:2)
           DISPLAY 'CHA0383 <' C-82 '>'.
      *TEST CHA0384
           INSPECT A-83 TALLYING N-83 FOR LEADING 'C' AFTER INITIAL 'A'
           DISPLAY 'CHA0384 ' N-83.
      *TEST CHA0385
           UNSTRING A-84 DELIMITED BY ALL 'A'
           INTO C-84 D-84 WITH POINTER P-84
           TALLYING IN N-84
           ON OVERFLOW DISPLAY 'CHA0385 OV'
           END-UNSTRING
           DISPLAY 'CHA0385 <' C-84 '><' D-84 '> ' P-84 N-84.
      *TEST CHA0386
           INSPECT A-85 TALLYING N-85 FOR LEADING 'B' AFTER INITIAL 'A'
           DISPLAY 'CHA0386 ' N-85.
      *TEST CHA0387
           STRING A-86 DELIMITED BY 'A'
           B-86 DELIMITED BY SIZE
           INTO C-86 WITH POINTER P-86
           ON OVERFLOW DISPLAY 'CHA0387 OV'
           END-STRING
           DISPLAY 'CHA0387 <' C-86 '> ' P-86.
      *TEST CHA0388
           UNSTRING A-87 DELIMITED BY 'B'
           INTO C-87 D-87 WITH POINTER P-87
           TALLYING IN N-87
           ON OVERFLOW DISPLAY 'CHA0388 OV'
           END-UNSTRING
           DISPLAY 'CHA0388 <' C-87 '><' D-87 '> ' P-87 N-87.
      *TEST CHA0389
           UNSTRING A-88 DELIMITED BY 'A'
           INTO C-88 D-88 WITH POINTER P-88
           TALLYING IN N-88
           ON OVERFLOW DISPLAY 'CHA0389 OV'
           END-UNSTRING
           DISPLAY 'CHA0389 <' C-88 '><' D-88 '> ' P-88 N-88.
      *TEST CHA0390
           MOVE A-89(4:1) TO C-89(2:1)
           DISPLAY 'CHA0390 <' C-89 '>'.
      *TEST CHA0391
           STRING A-90 DELIMITED BY 'B'
           B-90 DELIMITED BY SPACE
           INTO C-90 WITH POINTER P-90
           ON OVERFLOW DISPLAY 'CHA0391 OV'
           END-STRING
           DISPLAY 'CHA0391 <' C-90 '> ' P-90.
      *TEST CHA0392
           STRING A-91 DELIMITED BY 'B'
           B-91 DELIMITED BY SPACE
           INTO C-91 WITH POINTER P-91
           ON OVERFLOW DISPLAY 'CHA0392 OV'
           END-STRING
           DISPLAY 'CHA0392 <' C-91 '> ' P-91.
      *TEST CHA0393
           STRING A-92 DELIMITED BY 'B'
           B-92 DELIMITED BY SIZE
           INTO C-92 WITH POINTER P-92
           ON OVERFLOW DISPLAY 'CHA0393 OV'
           END-STRING
           DISPLAY 'CHA0393 <' C-92 '> ' P-92.
      *TEST CHA0394
           STRING A-93 DELIMITED BY 'B'
           B-93 DELIMITED BY SPACE
           INTO C-93 WITH POINTER P-93
           ON OVERFLOW DISPLAY 'CHA0394 OV'
           END-STRING
           DISPLAY 'CHA0394 <' C-93 '> ' P-93.
      *TEST CHA0395
           INSPECT A-94 REPLACING FIRST 'C' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0395 <' A-94 '>'.
      *TEST CHA0396
           STRING A-95 DELIMITED BY 'B'
           B-95 DELIMITED BY SPACE
           INTO C-95 WITH POINTER P-95
           ON OVERFLOW DISPLAY 'CHA0396 OV'
           END-STRING
           DISPLAY 'CHA0396 <' C-95 '> ' P-95.
      *TEST CHA0397
           STRING A-96 DELIMITED BY 'A'
           B-96 DELIMITED BY SIZE
           INTO C-96 WITH POINTER P-96
           ON OVERFLOW DISPLAY 'CHA0397 OV'
           END-STRING
           DISPLAY 'CHA0397 <' C-96 '> ' P-96.
      *TEST CHA0398
           UNSTRING A-97 DELIMITED BY ','
           INTO C-97 D-97 WITH POINTER P-97
           TALLYING IN N-97
           ON OVERFLOW DISPLAY 'CHA0398 OV'
           END-UNSTRING
           DISPLAY 'CHA0398 <' C-97 '><' D-97 '> ' P-97 N-97.
      *TEST CHA0399
           UNSTRING A-98 DELIMITED BY 'B'
           INTO C-98 D-98 WITH POINTER P-98
           TALLYING IN N-98
           ON OVERFLOW DISPLAY 'CHA0399 OV'
           END-UNSTRING
           DISPLAY 'CHA0399 <' C-98 '><' D-98 '> ' P-98 N-98.
      *TEST CHA0400
           INSPECT A-99 TALLYING N-99 FOR ALL 'B' BEFORE INITIAL 'B'
           DISPLAY 'CHA0400 ' N-99.
      *ENDTESTS
           DISPLAY '*END KCHA04'
           STOP RUN.
