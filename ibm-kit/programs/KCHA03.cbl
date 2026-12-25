       IDENTIFICATION DIVISION.
       PROGRAM-ID. KCHA03.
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
       01 A-0 PIC X(6) VALUE 'AB ,CC'.
       01 B-0 PIC X(6) VALUE ' AB  ,'.
       01 C-0 PIC X(12) VALUE ALL '-'.
       01 D-0 PIC X(12) VALUE ALL '-'.
       01 P-0 PIC 99 VALUE 1.
       01 N-0 PIC 99 VALUE 0.
       01 A-1 PIC X(4) VALUE 'ACBB'.
       01 B-1 PIC X(6) VALUE ' A ACA'.
       01 C-1 PIC X(12) VALUE ALL '-'.
       01 D-1 PIC X(12) VALUE ALL '-'.
       01 P-1 PIC 99 VALUE 1.
       01 N-1 PIC 99 VALUE 0.
       01 A-2 PIC X(8) VALUE 'AA A,CC '.
       01 B-2 PIC X(9) VALUE ',BC ,A,AA'.
       01 C-2 PIC X(12) VALUE ALL '-'.
       01 D-2 PIC X(12) VALUE ALL '-'.
       01 P-2 PIC 99 VALUE 1.
       01 N-2 PIC 99 VALUE 0.
       01 A-3 PIC X(5) VALUE 'ABAB '.
       01 B-3 PIC X(9) VALUE ',C,AACCCC'.
       01 C-3 PIC X(12) VALUE ALL '-'.
       01 D-3 PIC X(12) VALUE ALL '-'.
       01 P-3 PIC 99 VALUE 1.
       01 N-3 PIC 99 VALUE 0.
       01 A-4 PIC X(9) VALUE 'A,,BCB A '.
       01 B-4 PIC X(10) VALUE 'BABB,B   A'.
       01 C-4 PIC X(12) VALUE ALL '-'.
       01 D-4 PIC X(12) VALUE ALL '-'.
       01 P-4 PIC 99 VALUE 1.
       01 N-4 PIC 99 VALUE 0.
       01 A-5 PIC X(8) VALUE 'CBCA,AAB'.
       01 B-5 PIC X(6) VALUE 'C,AC,C'.
       01 C-5 PIC X(12) VALUE ALL '-'.
       01 D-5 PIC X(12) VALUE ALL '-'.
       01 P-5 PIC 99 VALUE 1.
       01 N-5 PIC 99 VALUE 0.
       01 A-6 PIC X(6) VALUE 'BAB,B,'.
       01 B-6 PIC X(7) VALUE ',,CB ,A'.
       01 C-6 PIC X(12) VALUE ALL '-'.
       01 D-6 PIC X(12) VALUE ALL '-'.
       01 P-6 PIC 99 VALUE 1.
       01 N-6 PIC 99 VALUE 0.
       01 A-7 PIC X(9) VALUE 'B,BC   ,,'.
       01 B-7 PIC X(7) VALUE 'AC  CC '.
       01 C-7 PIC X(12) VALUE ALL '-'.
       01 D-7 PIC X(12) VALUE ALL '-'.
       01 P-7 PIC 99 VALUE 1.
       01 N-7 PIC 99 VALUE 0.
       01 A-8 PIC X(6) VALUE ', C,A '.
       01 B-8 PIC X(9) VALUE 'CC, ,CCA '.
       01 C-8 PIC X(12) VALUE ALL '-'.
       01 D-8 PIC X(12) VALUE ALL '-'.
       01 P-8 PIC 99 VALUE 1.
       01 N-8 PIC 99 VALUE 0.
       01 A-9 PIC X(5) VALUE 'BA A '.
       01 B-9 PIC X(4) VALUE 'ACAB'.
       01 C-9 PIC X(12) VALUE ALL '-'.
       01 D-9 PIC X(12) VALUE ALL '-'.
       01 P-9 PIC 99 VALUE 1.
       01 N-9 PIC 99 VALUE 0.
       01 A-10 PIC X(7) VALUE ', BBA  '.
       01 B-10 PIC X(7) VALUE ',,  , B'.
       01 C-10 PIC X(12) VALUE ALL '-'.
       01 D-10 PIC X(12) VALUE ALL '-'.
       01 P-10 PIC 99 VALUE 1.
       01 N-10 PIC 99 VALUE 0.
       01 A-11 PIC X(4) VALUE '  A,'.
       01 B-11 PIC X(9) VALUE ' ,CBAABBA'.
       01 C-11 PIC X(12) VALUE ALL '-'.
       01 D-11 PIC X(12) VALUE ALL '-'.
       01 P-11 PIC 99 VALUE 1.
       01 N-11 PIC 99 VALUE 0.
       01 A-12 PIC X(5) VALUE 'CABCB'.
       01 B-12 PIC X(9) VALUE 'C,ACBB,,A'.
       01 C-12 PIC X(12) VALUE ALL '-'.
       01 D-12 PIC X(12) VALUE ALL '-'.
       01 P-12 PIC 99 VALUE 1.
       01 N-12 PIC 99 VALUE 0.
       01 A-13 PIC X(8) VALUE 'C, ,A  ,'.
       01 B-13 PIC X(6) VALUE 'B,C,CA'.
       01 C-13 PIC X(12) VALUE ALL '-'.
       01 D-13 PIC X(12) VALUE ALL '-'.
       01 P-13 PIC 99 VALUE 1.
       01 N-13 PIC 99 VALUE 0.
       01 A-14 PIC X(8) VALUE 'BA,CBA B'.
       01 B-14 PIC X(9) VALUE 'ABA ,C  C'.
       01 C-14 PIC X(12) VALUE ALL '-'.
       01 D-14 PIC X(12) VALUE ALL '-'.
       01 P-14 PIC 99 VALUE 1.
       01 N-14 PIC 99 VALUE 0.
       01 A-15 PIC X(4) VALUE '   A'.
       01 B-15 PIC X(8) VALUE ', ,BAB C'.
       01 C-15 PIC X(12) VALUE ALL '-'.
       01 D-15 PIC X(12) VALUE ALL '-'.
       01 P-15 PIC 99 VALUE 1.
       01 N-15 PIC 99 VALUE 0.
       01 A-16 PIC X(7) VALUE ' BCCA, '.
       01 B-16 PIC X(6) VALUE ',C  ,A'.
       01 C-16 PIC X(12) VALUE ALL '-'.
       01 D-16 PIC X(12) VALUE ALL '-'.
       01 P-16 PIC 99 VALUE 1.
       01 N-16 PIC 99 VALUE 0.
       01 A-17 PIC X(7) VALUE 'AB, CA '.
       01 B-17 PIC X(4) VALUE ' CC,'.
       01 C-17 PIC X(12) VALUE ALL '-'.
       01 D-17 PIC X(12) VALUE ALL '-'.
       01 P-17 PIC 99 VALUE 1.
       01 N-17 PIC 99 VALUE 0.
       01 A-18 PIC X(5) VALUE ' BACC'.
       01 B-18 PIC X(8) VALUE ', B,CC ,'.
       01 C-18 PIC X(12) VALUE ALL '-'.
       01 D-18 PIC X(12) VALUE ALL '-'.
       01 P-18 PIC 99 VALUE 1.
       01 N-18 PIC 99 VALUE 0.
       01 A-19 PIC X(9) VALUE 'BA ,C, A '.
       01 B-19 PIC X(7) VALUE ' CA ,, '.
       01 C-19 PIC X(12) VALUE ALL '-'.
       01 D-19 PIC X(12) VALUE ALL '-'.
       01 P-19 PIC 99 VALUE 1.
       01 N-19 PIC 99 VALUE 0.
       01 A-20 PIC X(9) VALUE 'CCB,B BCA'.
       01 B-20 PIC X(10) VALUE 'CC,C A,BC,'.
       01 C-20 PIC X(12) VALUE ALL '-'.
       01 D-20 PIC X(12) VALUE ALL '-'.
       01 P-20 PIC 99 VALUE 1.
       01 N-20 PIC 99 VALUE 0.
       01 A-21 PIC X(4) VALUE 'AB,,'.
       01 B-21 PIC X(6) VALUE 'A BBCB'.
       01 C-21 PIC X(12) VALUE ALL '-'.
       01 D-21 PIC X(12) VALUE ALL '-'.
       01 P-21 PIC 99 VALUE 1.
       01 N-21 PIC 99 VALUE 0.
       01 A-22 PIC X(6) VALUE 'B  AC '.
       01 B-22 PIC X(10) VALUE ' A,AAC,  A'.
       01 C-22 PIC X(12) VALUE ALL '-'.
       01 D-22 PIC X(12) VALUE ALL '-'.
       01 P-22 PIC 99 VALUE 1.
       01 N-22 PIC 99 VALUE 0.
       01 A-23 PIC X(6) VALUE 'BABAAB'.
       01 B-23 PIC X(6) VALUE 'AAABC '.
       01 C-23 PIC X(12) VALUE ALL '-'.
       01 D-23 PIC X(12) VALUE ALL '-'.
       01 P-23 PIC 99 VALUE 1.
       01 N-23 PIC 99 VALUE 0.
       01 A-24 PIC X(7) VALUE ' AAC AB'.
       01 B-24 PIC X(4) VALUE 'B  A'.
       01 C-24 PIC X(12) VALUE ALL '-'.
       01 D-24 PIC X(12) VALUE ALL '-'.
       01 P-24 PIC 99 VALUE 1.
       01 N-24 PIC 99 VALUE 0.
       01 A-25 PIC X(5) VALUE '  BCA'.
       01 B-25 PIC X(6) VALUE ' ,A A,'.
       01 C-25 PIC X(12) VALUE ALL '-'.
       01 D-25 PIC X(12) VALUE ALL '-'.
       01 P-25 PIC 99 VALUE 1.
       01 N-25 PIC 99 VALUE 0.
       01 A-26 PIC X(6) VALUE ',B  C,'.
       01 B-26 PIC X(6) VALUE 'CC C,,'.
       01 C-26 PIC X(12) VALUE ALL '-'.
       01 D-26 PIC X(12) VALUE ALL '-'.
       01 P-26 PIC 99 VALUE 1.
       01 N-26 PIC 99 VALUE 0.
       01 A-27 PIC X(9) VALUE 'BBCBBBA ,'.
       01 B-27 PIC X(7) VALUE 'ABB  CB'.
       01 C-27 PIC X(12) VALUE ALL '-'.
       01 D-27 PIC X(12) VALUE ALL '-'.
       01 P-27 PIC 99 VALUE 1.
       01 N-27 PIC 99 VALUE 0.
       01 A-28 PIC X(7) VALUE 'ACBA, C'.
       01 B-28 PIC X(7) VALUE ',AACAB '.
       01 C-28 PIC X(12) VALUE ALL '-'.
       01 D-28 PIC X(12) VALUE ALL '-'.
       01 P-28 PIC 99 VALUE 1.
       01 N-28 PIC 99 VALUE 0.
       01 A-29 PIC X(9) VALUE 'A ,ACABA,'.
       01 B-29 PIC X(7) VALUE ' CAC CA'.
       01 C-29 PIC X(12) VALUE ALL '-'.
       01 D-29 PIC X(12) VALUE ALL '-'.
       01 P-29 PIC 99 VALUE 1.
       01 N-29 PIC 99 VALUE 0.
       01 A-30 PIC X(9) VALUE ' ,A A A ,'.
       01 B-30 PIC X(9) VALUE ',CC ABAB,'.
       01 C-30 PIC X(12) VALUE ALL '-'.
       01 D-30 PIC X(12) VALUE ALL '-'.
       01 P-30 PIC 99 VALUE 1.
       01 N-30 PIC 99 VALUE 0.
       01 A-31 PIC X(9) VALUE ',A BCB, B'.
       01 B-31 PIC X(7) VALUE ',CA B, '.
       01 C-31 PIC X(12) VALUE ALL '-'.
       01 D-31 PIC X(12) VALUE ALL '-'.
       01 P-31 PIC 99 VALUE 1.
       01 N-31 PIC 99 VALUE 0.
       01 A-32 PIC X(7) VALUE ',B,,C,B'.
       01 B-32 PIC X(10) VALUE ' BBAA,  AC'.
       01 C-32 PIC X(12) VALUE ALL '-'.
       01 D-32 PIC X(12) VALUE ALL '-'.
       01 P-32 PIC 99 VALUE 1.
       01 N-32 PIC 99 VALUE 0.
       01 A-33 PIC X(6) VALUE ',ABB,B'.
       01 B-33 PIC X(10) VALUE 'ABA ,B CCA'.
       01 C-33 PIC X(12) VALUE ALL '-'.
       01 D-33 PIC X(12) VALUE ALL '-'.
       01 P-33 PIC 99 VALUE 1.
       01 N-33 PIC 99 VALUE 0.
       01 A-34 PIC X(9) VALUE 'CAB  CAA '.
       01 B-34 PIC X(4) VALUE 'ACB,'.
       01 C-34 PIC X(12) VALUE ALL '-'.
       01 D-34 PIC X(12) VALUE ALL '-'.
       01 P-34 PIC 99 VALUE 1.
       01 N-34 PIC 99 VALUE 0.
       01 A-35 PIC X(10) VALUE 'C,, C A  A'.
       01 B-35 PIC X(7) VALUE 'ABA  A '.
       01 C-35 PIC X(12) VALUE ALL '-'.
       01 D-35 PIC X(12) VALUE ALL '-'.
       01 P-35 PIC 99 VALUE 1.
       01 N-35 PIC 99 VALUE 0.
       01 A-36 PIC X(4) VALUE ' AA,'.
       01 B-36 PIC X(9) VALUE 'C,B,A,AAB'.
       01 C-36 PIC X(12) VALUE ALL '-'.
       01 D-36 PIC X(12) VALUE ALL '-'.
       01 P-36 PIC 99 VALUE 1.
       01 N-36 PIC 99 VALUE 0.
       01 A-37 PIC X(9) VALUE ' AB  CCBC'.
       01 B-37 PIC X(7) VALUE ',A BC,,'.
       01 C-37 PIC X(12) VALUE ALL '-'.
       01 D-37 PIC X(12) VALUE ALL '-'.
       01 P-37 PIC 99 VALUE 1.
       01 N-37 PIC 99 VALUE 0.
       01 A-38 PIC X(7) VALUE 'A CBBBC'.
       01 B-38 PIC X(10) VALUE ' BABBB,A  '.
       01 C-38 PIC X(12) VALUE ALL '-'.
       01 D-38 PIC X(12) VALUE ALL '-'.
       01 P-38 PIC 99 VALUE 1.
       01 N-38 PIC 99 VALUE 0.
       01 A-39 PIC X(4) VALUE 'BBA '.
       01 B-39 PIC X(6) VALUE 'A AABC'.
       01 C-39 PIC X(12) VALUE ALL '-'.
       01 D-39 PIC X(12) VALUE ALL '-'.
       01 P-39 PIC 99 VALUE 1.
       01 N-39 PIC 99 VALUE 0.
       01 A-40 PIC X(7) VALUE ',,,BCB '.
       01 B-40 PIC X(4) VALUE ' CCB'.
       01 C-40 PIC X(12) VALUE ALL '-'.
       01 D-40 PIC X(12) VALUE ALL '-'.
       01 P-40 PIC 99 VALUE 1.
       01 N-40 PIC 99 VALUE 0.
       01 A-41 PIC X(6) VALUE 'BABCB,'.
       01 B-41 PIC X(4) VALUE '  , '.
       01 C-41 PIC X(12) VALUE ALL '-'.
       01 D-41 PIC X(12) VALUE ALL '-'.
       01 P-41 PIC 99 VALUE 1.
       01 N-41 PIC 99 VALUE 0.
       01 A-42 PIC X(10) VALUE ', C BAB,,,'.
       01 B-42 PIC X(9) VALUE 'A,,,C A C'.
       01 C-42 PIC X(12) VALUE ALL '-'.
       01 D-42 PIC X(12) VALUE ALL '-'.
       01 P-42 PIC 99 VALUE 1.
       01 N-42 PIC 99 VALUE 0.
       01 A-43 PIC X(6) VALUE 'A, C B'.
       01 B-43 PIC X(9) VALUE 'B A ,AABB'.
       01 C-43 PIC X(12) VALUE ALL '-'.
       01 D-43 PIC X(12) VALUE ALL '-'.
       01 P-43 PIC 99 VALUE 1.
       01 N-43 PIC 99 VALUE 0.
       01 A-44 PIC X(9) VALUE ' BCA ,, B'.
       01 B-44 PIC X(10) VALUE 'AA ,C,A ,B'.
       01 C-44 PIC X(12) VALUE ALL '-'.
       01 D-44 PIC X(12) VALUE ALL '-'.
       01 P-44 PIC 99 VALUE 1.
       01 N-44 PIC 99 VALUE 0.
       01 A-45 PIC X(7) VALUE ' ,,BC,C'.
       01 B-45 PIC X(5) VALUE ',,,AA'.
       01 C-45 PIC X(12) VALUE ALL '-'.
       01 D-45 PIC X(12) VALUE ALL '-'.
       01 P-45 PIC 99 VALUE 1.
       01 N-45 PIC 99 VALUE 0.
       01 A-46 PIC X(7) VALUE '   B,A '.
       01 B-46 PIC X(5) VALUE ' , A '.
       01 C-46 PIC X(12) VALUE ALL '-'.
       01 D-46 PIC X(12) VALUE ALL '-'.
       01 P-46 PIC 99 VALUE 1.
       01 N-46 PIC 99 VALUE 0.
       01 A-47 PIC X(10) VALUE '  CB BCAAA'.
       01 B-47 PIC X(7) VALUE 'CCA ABA'.
       01 C-47 PIC X(12) VALUE ALL '-'.
       01 D-47 PIC X(12) VALUE ALL '-'.
       01 P-47 PIC 99 VALUE 1.
       01 N-47 PIC 99 VALUE 0.
       01 A-48 PIC X(7) VALUE ',,B CB '.
       01 B-48 PIC X(7) VALUE 'B, ,A,,'.
       01 C-48 PIC X(12) VALUE ALL '-'.
       01 D-48 PIC X(12) VALUE ALL '-'.
       01 P-48 PIC 99 VALUE 1.
       01 N-48 PIC 99 VALUE 0.
       01 A-49 PIC X(6) VALUE 'AA,BCA'.
       01 B-49 PIC X(7) VALUE '  BC, A'.
       01 C-49 PIC X(12) VALUE ALL '-'.
       01 D-49 PIC X(12) VALUE ALL '-'.
       01 P-49 PIC 99 VALUE 1.
       01 N-49 PIC 99 VALUE 0.
       01 A-50 PIC X(6) VALUE 'CC CBB'.
       01 B-50 PIC X(6) VALUE ',, BB '.
       01 C-50 PIC X(12) VALUE ALL '-'.
       01 D-50 PIC X(12) VALUE ALL '-'.
       01 P-50 PIC 99 VALUE 1.
       01 N-50 PIC 99 VALUE 0.
       01 A-51 PIC X(4) VALUE 'AACA'.
       01 B-51 PIC X(8) VALUE 'ABB,B A,'.
       01 C-51 PIC X(12) VALUE ALL '-'.
       01 D-51 PIC X(12) VALUE ALL '-'.
       01 P-51 PIC 99 VALUE 1.
       01 N-51 PIC 99 VALUE 0.
       01 A-52 PIC X(5) VALUE ' A,C,'.
       01 B-52 PIC X(4) VALUE ' AC '.
       01 C-52 PIC X(12) VALUE ALL '-'.
       01 D-52 PIC X(12) VALUE ALL '-'.
       01 P-52 PIC 99 VALUE 1.
       01 N-52 PIC 99 VALUE 0.
       01 A-53 PIC X(10) VALUE 'C  , C,AA,'.
       01 B-53 PIC X(4) VALUE ', ,A'.
       01 C-53 PIC X(12) VALUE ALL '-'.
       01 D-53 PIC X(12) VALUE ALL '-'.
       01 P-53 PIC 99 VALUE 1.
       01 N-53 PIC 99 VALUE 0.
       01 A-54 PIC X(5) VALUE ', C,C'.
       01 B-54 PIC X(4) VALUE '  AB'.
       01 C-54 PIC X(12) VALUE ALL '-'.
       01 D-54 PIC X(12) VALUE ALL '-'.
       01 P-54 PIC 99 VALUE 1.
       01 N-54 PIC 99 VALUE 0.
       01 A-55 PIC X(6) VALUE 'B,BBBB'.
       01 B-55 PIC X(4) VALUE 'A ,B'.
       01 C-55 PIC X(12) VALUE ALL '-'.
       01 D-55 PIC X(12) VALUE ALL '-'.
       01 P-55 PIC 99 VALUE 1.
       01 N-55 PIC 99 VALUE 0.
       01 A-56 PIC X(9) VALUE 'BA  ,A,CB'.
       01 B-56 PIC X(7) VALUE 'CB ,,BC'.
       01 C-56 PIC X(12) VALUE ALL '-'.
       01 D-56 PIC X(12) VALUE ALL '-'.
       01 P-56 PIC 99 VALUE 1.
       01 N-56 PIC 99 VALUE 0.
       01 A-57 PIC X(7) VALUE 'BB  CBA'.
       01 B-57 PIC X(4) VALUE ',CB '.
       01 C-57 PIC X(12) VALUE ALL '-'.
       01 D-57 PIC X(12) VALUE ALL '-'.
       01 P-57 PIC 99 VALUE 1.
       01 N-57 PIC 99 VALUE 0.
       01 A-58 PIC X(4) VALUE ' BA,'.
       01 B-58 PIC X(7) VALUE 'A AC B,'.
       01 C-58 PIC X(12) VALUE ALL '-'.
       01 D-58 PIC X(12) VALUE ALL '-'.
       01 P-58 PIC 99 VALUE 1.
       01 N-58 PIC 99 VALUE 0.
       01 A-59 PIC X(5) VALUE 'C ACA'.
       01 B-59 PIC X(8) VALUE 'BA   ABB'.
       01 C-59 PIC X(12) VALUE ALL '-'.
       01 D-59 PIC X(12) VALUE ALL '-'.
       01 P-59 PIC 99 VALUE 1.
       01 N-59 PIC 99 VALUE 0.
       01 A-60 PIC X(8) VALUE 'B CC, ,,'.
       01 B-60 PIC X(5) VALUE 'A  CB'.
       01 C-60 PIC X(12) VALUE ALL '-'.
       01 D-60 PIC X(12) VALUE ALL '-'.
       01 P-60 PIC 99 VALUE 1.
       01 N-60 PIC 99 VALUE 0.
       01 A-61 PIC X(4) VALUE ' B,,'.
       01 B-61 PIC X(7) VALUE 'B CBAAC'.
       01 C-61 PIC X(12) VALUE ALL '-'.
       01 D-61 PIC X(12) VALUE ALL '-'.
       01 P-61 PIC 99 VALUE 1.
       01 N-61 PIC 99 VALUE 0.
       01 A-62 PIC X(10) VALUE 'B,,AA BA,C'.
       01 B-62 PIC X(4) VALUE ' CAB'.
       01 C-62 PIC X(12) VALUE ALL '-'.
       01 D-62 PIC X(12) VALUE ALL '-'.
       01 P-62 PIC 99 VALUE 1.
       01 N-62 PIC 99 VALUE 0.
       01 A-63 PIC X(6) VALUE 'BBC,AB'.
       01 B-63 PIC X(6) VALUE ',BA ,B'.
       01 C-63 PIC X(12) VALUE ALL '-'.
       01 D-63 PIC X(12) VALUE ALL '-'.
       01 P-63 PIC 99 VALUE 1.
       01 N-63 PIC 99 VALUE 0.
       01 A-64 PIC X(6) VALUE ',,BBA '.
       01 B-64 PIC X(6) VALUE ' ,CACA'.
       01 C-64 PIC X(12) VALUE ALL '-'.
       01 D-64 PIC X(12) VALUE ALL '-'.
       01 P-64 PIC 99 VALUE 1.
       01 N-64 PIC 99 VALUE 0.
       01 A-65 PIC X(9) VALUE 'B,C,B, ,A'.
       01 B-65 PIC X(7) VALUE 'C B,B B'.
       01 C-65 PIC X(12) VALUE ALL '-'.
       01 D-65 PIC X(12) VALUE ALL '-'.
       01 P-65 PIC 99 VALUE 1.
       01 N-65 PIC 99 VALUE 0.
       01 A-66 PIC X(7) VALUE 'CBA,,CC'.
       01 B-66 PIC X(4) VALUE 'CABC'.
       01 C-66 PIC X(12) VALUE ALL '-'.
       01 D-66 PIC X(12) VALUE ALL '-'.
       01 P-66 PIC 99 VALUE 1.
       01 N-66 PIC 99 VALUE 0.
       01 A-67 PIC X(5) VALUE 'BAC A'.
       01 B-67 PIC X(4) VALUE '  AC'.
       01 C-67 PIC X(12) VALUE ALL '-'.
       01 D-67 PIC X(12) VALUE ALL '-'.
       01 P-67 PIC 99 VALUE 1.
       01 N-67 PIC 99 VALUE 0.
       01 A-68 PIC X(6) VALUE 'BBBAAC'.
       01 B-68 PIC X(10) VALUE ',ACC,    B'.
       01 C-68 PIC X(12) VALUE ALL '-'.
       01 D-68 PIC X(12) VALUE ALL '-'.
       01 P-68 PIC 99 VALUE 1.
       01 N-68 PIC 99 VALUE 0.
       01 A-69 PIC X(10) VALUE 'A CA  ,, ,'.
       01 B-69 PIC X(9) VALUE 'CB,C,AABC'.
       01 C-69 PIC X(12) VALUE ALL '-'.
       01 D-69 PIC X(12) VALUE ALL '-'.
       01 P-69 PIC 99 VALUE 1.
       01 N-69 PIC 99 VALUE 0.
       01 A-70 PIC X(9) VALUE 'BC CB ,C,'.
       01 B-70 PIC X(9) VALUE ', B,BBB C'.
       01 C-70 PIC X(12) VALUE ALL '-'.
       01 D-70 PIC X(12) VALUE ALL '-'.
       01 P-70 PIC 99 VALUE 1.
       01 N-70 PIC 99 VALUE 0.
       01 A-71 PIC X(10) VALUE ',  B C ,CA'.
       01 B-71 PIC X(8) VALUE 'ACC,,,A,'.
       01 C-71 PIC X(12) VALUE ALL '-'.
       01 D-71 PIC X(12) VALUE ALL '-'.
       01 P-71 PIC 99 VALUE 1.
       01 N-71 PIC 99 VALUE 0.
       01 A-72 PIC X(6) VALUE ' A BB '.
       01 B-72 PIC X(5) VALUE ',B  C'.
       01 C-72 PIC X(12) VALUE ALL '-'.
       01 D-72 PIC X(12) VALUE ALL '-'.
       01 P-72 PIC 99 VALUE 1.
       01 N-72 PIC 99 VALUE 0.
       01 A-73 PIC X(7) VALUE 'CBAA AA'.
       01 B-73 PIC X(5) VALUE ' A,C '.
       01 C-73 PIC X(12) VALUE ALL '-'.
       01 D-73 PIC X(12) VALUE ALL '-'.
       01 P-73 PIC 99 VALUE 1.
       01 N-73 PIC 99 VALUE 0.
       01 A-74 PIC X(4) VALUE 'ABAB'.
       01 B-74 PIC X(7) VALUE 'BC A,A,'.
       01 C-74 PIC X(12) VALUE ALL '-'.
       01 D-74 PIC X(12) VALUE ALL '-'.
       01 P-74 PIC 99 VALUE 1.
       01 N-74 PIC 99 VALUE 0.
       01 A-75 PIC X(7) VALUE ',BC,AA,'.
       01 B-75 PIC X(7) VALUE 'A A BA,'.
       01 C-75 PIC X(12) VALUE ALL '-'.
       01 D-75 PIC X(12) VALUE ALL '-'.
       01 P-75 PIC 99 VALUE 1.
       01 N-75 PIC 99 VALUE 0.
       01 A-76 PIC X(9) VALUE '  ACBB,  '.
       01 B-76 PIC X(7) VALUE ' ,CABC,'.
       01 C-76 PIC X(12) VALUE ALL '-'.
       01 D-76 PIC X(12) VALUE ALL '-'.
       01 P-76 PIC 99 VALUE 1.
       01 N-76 PIC 99 VALUE 0.
       01 A-77 PIC X(4) VALUE ',,A '.
       01 B-77 PIC X(10) VALUE 'B CAC ,BBB'.
       01 C-77 PIC X(12) VALUE ALL '-'.
       01 D-77 PIC X(12) VALUE ALL '-'.
       01 P-77 PIC 99 VALUE 1.
       01 N-77 PIC 99 VALUE 0.
       01 A-78 PIC X(9) VALUE ',,,A,,,B '.
       01 B-78 PIC X(9) VALUE 'CCAABB C,'.
       01 C-78 PIC X(12) VALUE ALL '-'.
       01 D-78 PIC X(12) VALUE ALL '-'.
       01 P-78 PIC 99 VALUE 1.
       01 N-78 PIC 99 VALUE 0.
       01 A-79 PIC X(10) VALUE 'AACA, B A '.
       01 B-79 PIC X(10) VALUE 'ABB,,BCBA,'.
       01 C-79 PIC X(12) VALUE ALL '-'.
       01 D-79 PIC X(12) VALUE ALL '-'.
       01 P-79 PIC 99 VALUE 1.
       01 N-79 PIC 99 VALUE 0.
       01 A-80 PIC X(5) VALUE ' ACCA'.
       01 B-80 PIC X(7) VALUE 'AA,A ,C'.
       01 C-80 PIC X(12) VALUE ALL '-'.
       01 D-80 PIC X(12) VALUE ALL '-'.
       01 P-80 PIC 99 VALUE 1.
       01 N-80 PIC 99 VALUE 0.
       01 A-81 PIC X(9) VALUE 'BBA  , A '.
       01 B-81 PIC X(6) VALUE ' CB, A'.
       01 C-81 PIC X(12) VALUE ALL '-'.
       01 D-81 PIC X(12) VALUE ALL '-'.
       01 P-81 PIC 99 VALUE 1.
       01 N-81 PIC 99 VALUE 0.
       01 A-82 PIC X(5) VALUE ' B, C'.
       01 B-82 PIC X(9) VALUE 'A,,ACB  A'.
       01 C-82 PIC X(12) VALUE ALL '-'.
       01 D-82 PIC X(12) VALUE ALL '-'.
       01 P-82 PIC 99 VALUE 1.
       01 N-82 PIC 99 VALUE 0.
       01 A-83 PIC X(8) VALUE 'C, ABCBA'.
       01 B-83 PIC X(5) VALUE 'B  B,'.
       01 C-83 PIC X(12) VALUE ALL '-'.
       01 D-83 PIC X(12) VALUE ALL '-'.
       01 P-83 PIC 99 VALUE 1.
       01 N-83 PIC 99 VALUE 0.
       01 A-84 PIC X(4) VALUE ',ABA'.
       01 B-84 PIC X(4) VALUE 'AA,B'.
       01 C-84 PIC X(12) VALUE ALL '-'.
       01 D-84 PIC X(12) VALUE ALL '-'.
       01 P-84 PIC 99 VALUE 1.
       01 N-84 PIC 99 VALUE 0.
       01 A-85 PIC X(6) VALUE 'B,,CB,'.
       01 B-85 PIC X(5) VALUE 'AA,AC'.
       01 C-85 PIC X(12) VALUE ALL '-'.
       01 D-85 PIC X(12) VALUE ALL '-'.
       01 P-85 PIC 99 VALUE 1.
       01 N-85 PIC 99 VALUE 0.
       01 A-86 PIC X(7) VALUE ',AC, A,'.
       01 B-86 PIC X(9) VALUE ',B C,CACC'.
       01 C-86 PIC X(12) VALUE ALL '-'.
       01 D-86 PIC X(12) VALUE ALL '-'.
       01 P-86 PIC 99 VALUE 1.
       01 N-86 PIC 99 VALUE 0.
       01 A-87 PIC X(9) VALUE ',A ABBCC,'.
       01 B-87 PIC X(5) VALUE ' A ,C'.
       01 C-87 PIC X(12) VALUE ALL '-'.
       01 D-87 PIC X(12) VALUE ALL '-'.
       01 P-87 PIC 99 VALUE 1.
       01 N-87 PIC 99 VALUE 0.
       01 A-88 PIC X(6) VALUE 'CCA ,A'.
       01 B-88 PIC X(6) VALUE 'C ABB,'.
       01 C-88 PIC X(12) VALUE ALL '-'.
       01 D-88 PIC X(12) VALUE ALL '-'.
       01 P-88 PIC 99 VALUE 1.
       01 N-88 PIC 99 VALUE 0.
       01 A-89 PIC X(4) VALUE 'BABB'.
       01 B-89 PIC X(10) VALUE ' ACBBB CCB'.
       01 C-89 PIC X(12) VALUE ALL '-'.
       01 D-89 PIC X(12) VALUE ALL '-'.
       01 P-89 PIC 99 VALUE 1.
       01 N-89 PIC 99 VALUE 0.
       01 A-90 PIC X(5) VALUE '  ,,,'.
       01 B-90 PIC X(5) VALUE 'BC,,,'.
       01 C-90 PIC X(12) VALUE ALL '-'.
       01 D-90 PIC X(12) VALUE ALL '-'.
       01 P-90 PIC 99 VALUE 1.
       01 N-90 PIC 99 VALUE 0.
       01 A-91 PIC X(4) VALUE 'BA,,'.
       01 B-91 PIC X(5) VALUE ',,AA,'.
       01 C-91 PIC X(12) VALUE ALL '-'.
       01 D-91 PIC X(12) VALUE ALL '-'.
       01 P-91 PIC 99 VALUE 1.
       01 N-91 PIC 99 VALUE 0.
       01 A-92 PIC X(5) VALUE 'C,AA '.
       01 B-92 PIC X(5) VALUE ', ,,C'.
       01 C-92 PIC X(12) VALUE ALL '-'.
       01 D-92 PIC X(12) VALUE ALL '-'.
       01 P-92 PIC 99 VALUE 1.
       01 N-92 PIC 99 VALUE 0.
       01 A-93 PIC X(7) VALUE 'BC, A ,'.
       01 B-93 PIC X(9) VALUE 'CA B,A  C'.
       01 C-93 PIC X(12) VALUE ALL '-'.
       01 D-93 PIC X(12) VALUE ALL '-'.
       01 P-93 PIC 99 VALUE 1.
       01 N-93 PIC 99 VALUE 0.
       01 A-94 PIC X(8) VALUE 'B,CCBACB'.
       01 B-94 PIC X(5) VALUE 'C  AC'.
       01 C-94 PIC X(12) VALUE ALL '-'.
       01 D-94 PIC X(12) VALUE ALL '-'.
       01 P-94 PIC 99 VALUE 1.
       01 N-94 PIC 99 VALUE 0.
       01 A-95 PIC X(8) VALUE 'A ABCCCB'.
       01 B-95 PIC X(4) VALUE ' ,,A'.
       01 C-95 PIC X(12) VALUE ALL '-'.
       01 D-95 PIC X(12) VALUE ALL '-'.
       01 P-95 PIC 99 VALUE 1.
       01 N-95 PIC 99 VALUE 0.
       01 A-96 PIC X(10) VALUE ' ACBBB A  '.
       01 B-96 PIC X(6) VALUE 'AA,,AC'.
       01 C-96 PIC X(12) VALUE ALL '-'.
       01 D-96 PIC X(12) VALUE ALL '-'.
       01 P-96 PIC 99 VALUE 1.
       01 N-96 PIC 99 VALUE 0.
       01 A-97 PIC X(7) VALUE ', BBC,C'.
       01 B-97 PIC X(8) VALUE 'AABCBBB,'.
       01 C-97 PIC X(12) VALUE ALL '-'.
       01 D-97 PIC X(12) VALUE ALL '-'.
       01 P-97 PIC 99 VALUE 1.
       01 N-97 PIC 99 VALUE 0.
       01 A-98 PIC X(8) VALUE 'CCABB ,A'.
       01 B-98 PIC X(4) VALUE ',,CA'.
       01 C-98 PIC X(12) VALUE ALL '-'.
       01 D-98 PIC X(12) VALUE ALL '-'.
       01 P-98 PIC 99 VALUE 1.
       01 N-98 PIC 99 VALUE 0.
       01 A-99 PIC X(4) VALUE 'C,CA'.
       01 B-99 PIC X(4) VALUE 'ACAB'.
       01 C-99 PIC X(12) VALUE ALL '-'.
       01 D-99 PIC X(12) VALUE ALL '-'.
       01 P-99 PIC 99 VALUE 1.
       01 N-99 PIC 99 VALUE 0.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KCHA03'.
      *TEST CHA0201
           UNSTRING A-0 DELIMITED BY ALL 'C'
           INTO C-0 D-0 WITH POINTER P-0
           TALLYING IN N-0
           ON OVERFLOW DISPLAY 'CHA0201 OV'
           END-UNSTRING
           DISPLAY 'CHA0201 <' C-0 '><' D-0 '> ' P-0 N-0.
      *TEST CHA0202
           MOVE A-1(2:1) TO C-1(2:1)
           DISPLAY 'CHA0202 <' C-1 '>'.
      *TEST CHA0203
           MOVE A-2(5:4) TO C-2(1:3)
           DISPLAY 'CHA0203 <' C-2 '>'.
      *TEST CHA0204
           INSPECT A-3 TALLYING N-3 FOR LEADING 'C' AFTER INITIAL 'A'
           DISPLAY 'CHA0204 ' N-3.
      *TEST CHA0205
           UNSTRING A-4 DELIMITED BY ALL 'B'
           INTO C-4 D-4 WITH POINTER P-4
           TALLYING IN N-4
           ON OVERFLOW DISPLAY 'CHA0205 OV'
           END-UNSTRING
           DISPLAY 'CHA0205 <' C-4 '><' D-4 '> ' P-4 N-4.
      *TEST CHA0206
           UNSTRING A-5 DELIMITED BY 'C'
           INTO C-5 D-5 WITH POINTER P-5
           TALLYING IN N-5
           ON OVERFLOW DISPLAY 'CHA0206 OV'
           END-UNSTRING
           DISPLAY 'CHA0206 <' C-5 '><' D-5 '> ' P-5 N-5.
      *TEST CHA0207
           MOVE A-6(6:1) TO C-6(4:2)
           DISPLAY 'CHA0207 <' C-6 '>'.
      *TEST CHA0208
           MOVE A-7(3:7) TO C-7(3:1)
           DISPLAY 'CHA0208 <' C-7 '>'.
      *TEST CHA0209
           UNSTRING A-8 DELIMITED BY 'B'
           INTO C-8 D-8 WITH POINTER P-8
           TALLYING IN N-8
           ON OVERFLOW DISPLAY 'CHA0209 OV'
           END-UNSTRING
           DISPLAY 'CHA0209 <' C-8 '><' D-8 '> ' P-8 N-8.
      *TEST CHA0210
           INSPECT A-9 REPLACING FIRST 'B' BY 'Z'
           DISPLAY 'CHA0210 <' A-9 '>'.
      *TEST CHA0211
           STRING A-10 DELIMITED BY 'B'
           B-10 DELIMITED BY SPACE
           INTO C-10 WITH POINTER P-10
           ON OVERFLOW DISPLAY 'CHA0211 OV'
           END-STRING
           DISPLAY 'CHA0211 <' C-10 '> ' P-10.
      *TEST CHA0212
           UNSTRING A-11 DELIMITED BY 'A'
           INTO C-11 D-11 WITH POINTER P-11
           TALLYING IN N-11
           ON OVERFLOW DISPLAY 'CHA0212 OV'
           END-UNSTRING
           DISPLAY 'CHA0212 <' C-11 '><' D-11 '> ' P-11 N-11.
      *TEST CHA0213
           STRING A-12 DELIMITED BY 'A'
           B-12 DELIMITED BY SPACE
           INTO C-12 WITH POINTER P-12
           ON OVERFLOW DISPLAY 'CHA0213 OV'
           END-STRING
           DISPLAY 'CHA0213 <' C-12 '> ' P-12.
      *TEST CHA0214
           UNSTRING A-13 DELIMITED BY 'B'
           INTO C-13 D-13 WITH POINTER P-13
           TALLYING IN N-13
           ON OVERFLOW DISPLAY 'CHA0214 OV'
           END-UNSTRING
           DISPLAY 'CHA0214 <' C-13 '><' D-13 '> ' P-13 N-13.
      *TEST CHA0215
           INSPECT A-14 REPLACING LEADING 'B' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0215 <' A-14 '>'.
      *TEST CHA0216
           STRING A-15 DELIMITED BY 'B'
           B-15 DELIMITED BY SIZE
           INTO C-15 WITH POINTER P-15
           ON OVERFLOW DISPLAY 'CHA0216 OV'
           END-STRING
           DISPLAY 'CHA0216 <' C-15 '> ' P-15.
      *TEST CHA0217
           MOVE A-16(4:1) TO C-16(3:3)
           DISPLAY 'CHA0217 <' C-16 '>'.
      *TEST CHA0218
           STRING A-17 DELIMITED BY 'A'
           B-17 DELIMITED BY SIZE
           INTO C-17 WITH POINTER P-17
           ON OVERFLOW DISPLAY 'CHA0218 OV'
           END-STRING
           DISPLAY 'CHA0218 <' C-17 '> ' P-17.
      *TEST CHA0219
           UNSTRING A-18 DELIMITED BY 'B'
           INTO C-18 D-18 WITH POINTER P-18
           TALLYING IN N-18
           ON OVERFLOW DISPLAY 'CHA0219 OV'
           END-UNSTRING
           DISPLAY 'CHA0219 <' C-18 '><' D-18 '> ' P-18 N-18.
      *TEST CHA0220
           STRING A-19 DELIMITED BY 'C'
           B-19 DELIMITED BY SIZE
           INTO C-19 WITH POINTER P-19
           ON OVERFLOW DISPLAY 'CHA0220 OV'
           END-STRING
           DISPLAY 'CHA0220 <' C-19 '> ' P-19.
      *TEST CHA0221
           MOVE A-20(2:6) TO C-20(1:2)
           DISPLAY 'CHA0221 <' C-20 '>'.
      *TEST CHA0222
           INSPECT A-21 TALLYING N-21 FOR LEADING 'C' BEFORE INITIAL 'B'
           DISPLAY 'CHA0222 ' N-21.
      *TEST CHA0223
           MOVE A-22(1:6) TO C-22(4:6)
           DISPLAY 'CHA0223 <' C-22 '>'.
      *TEST CHA0224
           INSPECT A-23 TALLYING N-23 FOR ALL 'A' AFTER INITIAL 'A'
           DISPLAY 'CHA0224 ' N-23.
      *TEST CHA0225
           INSPECT A-24 REPLACING LEADING 'C' BY 'Z'
           DISPLAY 'CHA0225 <' A-24 '>'.
      *TEST CHA0226
           INSPECT A-25 TALLYING N-25 FOR ALL 'B'
           DISPLAY 'CHA0226 ' N-25.
      *TEST CHA0227
           UNSTRING A-26 DELIMITED BY ALL ','
           INTO C-26 D-26 WITH POINTER P-26
           TALLYING IN N-26
           ON OVERFLOW DISPLAY 'CHA0227 OV'
           END-UNSTRING
           DISPLAY 'CHA0227 <' C-26 '><' D-26 '> ' P-26 N-26.
      *TEST CHA0228
           INSPECT A-27 TALLYING N-27 FOR LEADING 'B'
           DISPLAY 'CHA0228 ' N-27.
      *TEST CHA0229
           MOVE A-28(7:1) TO C-28(1:3)
           DISPLAY 'CHA0229 <' C-28 '>'.
      *TEST CHA0230
           UNSTRING A-29 DELIMITED BY 'C'
           INTO C-29 D-29 WITH POINTER P-29
           TALLYING IN N-29
           ON OVERFLOW DISPLAY 'CHA0230 OV'
           END-UNSTRING
           DISPLAY 'CHA0230 <' C-29 '><' D-29 '> ' P-29 N-29.
      *TEST CHA0231
           INSPECT A-30 TALLYING N-30 FOR ALL 'C'
           DISPLAY 'CHA0231 ' N-30.
      *TEST CHA0232
           INSPECT A-31 TALLYING N-31 FOR ALL 'B'
           DISPLAY 'CHA0232 ' N-31.
      *TEST CHA0233
           INSPECT A-32 TALLYING N-32 FOR LEADING 'A'
           DISPLAY 'CHA0233 ' N-32.
      *TEST CHA0234
           UNSTRING A-33 DELIMITED BY 'B'
           INTO C-33 D-33 WITH POINTER P-33
           TALLYING IN N-33
           ON OVERFLOW DISPLAY 'CHA0234 OV'
           END-UNSTRING
           DISPLAY 'CHA0234 <' C-33 '><' D-33 '> ' P-33 N-33.
      *TEST CHA0235
           UNSTRING A-34 DELIMITED BY ','
           INTO C-34 D-34 WITH POINTER P-34
           TALLYING IN N-34
           ON OVERFLOW DISPLAY 'CHA0235 OV'
           END-UNSTRING
           DISPLAY 'CHA0235 <' C-34 '><' D-34 '> ' P-34 N-34.
      *TEST CHA0236
           UNSTRING A-35 DELIMITED BY 'B'
           INTO C-35 D-35 WITH POINTER P-35
           TALLYING IN N-35
           ON OVERFLOW DISPLAY 'CHA0236 OV'
           END-UNSTRING
           DISPLAY 'CHA0236 <' C-35 '><' D-35 '> ' P-35 N-35.
      *TEST CHA0237
           STRING A-36 DELIMITED BY 'A'
           B-36 DELIMITED BY SIZE
           INTO C-36 WITH POINTER P-36
           ON OVERFLOW DISPLAY 'CHA0237 OV'
           END-STRING
           DISPLAY 'CHA0237 <' C-36 '> ' P-36.
      *TEST CHA0238
           STRING A-37 DELIMITED BY 'B'
           B-37 DELIMITED BY SIZE
           INTO C-37 WITH POINTER P-37
           ON OVERFLOW DISPLAY 'CHA0238 OV'
           END-STRING
           DISPLAY 'CHA0238 <' C-37 '> ' P-37.
      *TEST CHA0239
           STRING A-38 DELIMITED BY 'B'
           B-38 DELIMITED BY SPACE
           INTO C-38 WITH POINTER P-38
           ON OVERFLOW DISPLAY 'CHA0239 OV'
           END-STRING
           DISPLAY 'CHA0239 <' C-38 '> ' P-38.
      *TEST CHA0240
           MOVE A-39(1:3) TO C-39(3:2)
           DISPLAY 'CHA0240 <' C-39 '>'.
      *TEST CHA0241
           STRING A-40 DELIMITED BY 'B'
           B-40 DELIMITED BY SIZE
           INTO C-40 WITH POINTER P-40
           ON OVERFLOW DISPLAY 'CHA0241 OV'
           END-STRING
           DISPLAY 'CHA0241 <' C-40 '> ' P-40.
      *TEST CHA0242
           STRING A-41 DELIMITED BY 'A'
           B-41 DELIMITED BY SPACE
           INTO C-41 WITH POINTER P-41
           ON OVERFLOW DISPLAY 'CHA0242 OV'
           END-STRING
           DISPLAY 'CHA0242 <' C-41 '> ' P-41.
      *TEST CHA0243
           INSPECT A-42 REPLACING LEADING 'C' BY 'Z'
           DISPLAY 'CHA0243 <' A-42 '>'.
      *TEST CHA0244
           UNSTRING A-43 DELIMITED BY 'B'
           INTO C-43 D-43 WITH POINTER P-43
           TALLYING IN N-43
           ON OVERFLOW DISPLAY 'CHA0244 OV'
           END-UNSTRING
           DISPLAY 'CHA0244 <' C-43 '><' D-43 '> ' P-43 N-43.
      *TEST CHA0245
           STRING A-44 DELIMITED BY 'C'
           B-44 DELIMITED BY SPACE
           INTO C-44 WITH POINTER P-44
           ON OVERFLOW DISPLAY 'CHA0245 OV'
           END-STRING
           DISPLAY 'CHA0245 <' C-44 '> ' P-44.
      *TEST CHA0246
           INSPECT A-45 REPLACING LEADING 'C' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0246 <' A-45 '>'.
      *TEST CHA0247
           INSPECT A-46 REPLACING LEADING 'C' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0247 <' A-46 '>'.
      *TEST CHA0248
           INSPECT A-47 REPLACING LEADING 'C' BY 'Z'
           DISPLAY 'CHA0248 <' A-47 '>'.
      *TEST CHA0249
           INSPECT A-48 REPLACING LEADING 'C' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0249 <' A-48 '>'.
      *TEST CHA0250
           INSPECT A-49 TALLYING N-49 FOR LEADING 'B' AFTER INITIAL 'A'
           DISPLAY 'CHA0250 ' N-49.
      *TEST CHA0251
           UNSTRING A-50 DELIMITED BY 'C'
           INTO C-50 D-50 WITH POINTER P-50
           TALLYING IN N-50
           ON OVERFLOW DISPLAY 'CHA0251 OV'
           END-UNSTRING
           DISPLAY 'CHA0251 <' C-50 '><' D-50 '> ' P-50 N-50.
      *TEST CHA0252
           INSPECT A-51 REPLACING ALL 'A' BY 'Z'
           DISPLAY 'CHA0252 <' A-51 '>'.
      *TEST CHA0253
           INSPECT A-52 TALLYING N-52 FOR LEADING 'B' AFTER INITIAL 'A'
           DISPLAY 'CHA0253 ' N-52.
      *TEST CHA0254
           INSPECT A-53 REPLACING FIRST 'A' BY 'Z'
           DISPLAY 'CHA0254 <' A-53 '>'.
      *TEST CHA0255
           INSPECT A-54 REPLACING FIRST 'A' BY 'Z'
           DISPLAY 'CHA0255 <' A-54 '>'.
      *TEST CHA0256
           UNSTRING A-55 DELIMITED BY ALL 'C'
           INTO C-55 D-55 WITH POINTER P-55
           TALLYING IN N-55
           ON OVERFLOW DISPLAY 'CHA0256 OV'
           END-UNSTRING
           DISPLAY 'CHA0256 <' C-55 '><' D-55 '> ' P-55 N-55.
      *TEST CHA0257
           UNSTRING A-56 DELIMITED BY 'B'
           INTO C-56 D-56 WITH POINTER P-56
           TALLYING IN N-56
           ON OVERFLOW DISPLAY 'CHA0257 OV'
           END-UNSTRING
           DISPLAY 'CHA0257 <' C-56 '><' D-56 '> ' P-56 N-56.
      *TEST CHA0258
           MOVE A-57(6:1) TO C-57(3:3)
           DISPLAY 'CHA0258 <' C-57 '>'.
      *TEST CHA0259
           INSPECT A-58 TALLYING N-58 FOR LEADING 'C' BEFORE INITIAL 'B'
           DISPLAY 'CHA0259 ' N-58.
      *TEST CHA0260
           STRING A-59 DELIMITED BY 'A'
           B-59 DELIMITED BY SIZE
           INTO C-59 WITH POINTER P-59
           ON OVERFLOW DISPLAY 'CHA0260 OV'
           END-STRING
           DISPLAY 'CHA0260 <' C-59 '> ' P-59.
      *TEST CHA0261
           INSPECT A-60 TALLYING N-60 FOR LEADING 'C' AFTER INITIAL 'A'
           DISPLAY 'CHA0261 ' N-60.
      *TEST CHA0262
           INSPECT A-61 TALLYING N-61 FOR ALL 'A' AFTER INITIAL 'A'
           DISPLAY 'CHA0262 ' N-61.
      *TEST CHA0263
           STRING A-62 DELIMITED BY 'C'
           B-62 DELIMITED BY SIZE
           INTO C-62 WITH POINTER P-62
           ON OVERFLOW DISPLAY 'CHA0263 OV'
           END-STRING
           DISPLAY 'CHA0263 <' C-62 '> ' P-62.
      *TEST CHA0264
           INSPECT A-63 TALLYING N-63 FOR LEADING 'C'
           DISPLAY 'CHA0264 ' N-63.
      *TEST CHA0265
           INSPECT A-64 TALLYING N-64 FOR LEADING 'A'
           DISPLAY 'CHA0265 ' N-64.
      *TEST CHA0266
           STRING A-65 DELIMITED BY 'A'
           B-65 DELIMITED BY SPACE
           INTO C-65 WITH POINTER P-65
           ON OVERFLOW DISPLAY 'CHA0266 OV'
           END-STRING
           DISPLAY 'CHA0266 <' C-65 '> ' P-65.
      *TEST CHA0267
           INSPECT A-66 REPLACING ALL 'A' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0267 <' A-66 '>'.
      *TEST CHA0268
           MOVE A-67(5:1) TO C-67(4:6)
           DISPLAY 'CHA0268 <' C-67 '>'.
      *TEST CHA0269
           UNSTRING A-68 DELIMITED BY ALL ','
           INTO C-68 D-68 WITH POINTER P-68
           TALLYING IN N-68
           ON OVERFLOW DISPLAY 'CHA0269 OV'
           END-UNSTRING
           DISPLAY 'CHA0269 <' C-68 '><' D-68 '> ' P-68 N-68.
      *TEST CHA0270
           MOVE A-69(3:1) TO C-69(2:6)
           DISPLAY 'CHA0270 <' C-69 '>'.
      *TEST CHA0271
           UNSTRING A-70 DELIMITED BY 'C'
           INTO C-70 D-70 WITH POINTER P-70
           TALLYING IN N-70
           ON OVERFLOW DISPLAY 'CHA0271 OV'
           END-UNSTRING
           DISPLAY 'CHA0271 <' C-70 '><' D-70 '> ' P-70 N-70.
      *TEST CHA0272
           INSPECT A-71 REPLACING ALL 'A' BY 'Z'
           DISPLAY 'CHA0272 <' A-71 '>'.
      *TEST CHA0273
           STRING A-72 DELIMITED BY 'A'
           B-72 DELIMITED BY SPACE
           INTO C-72 WITH POINTER P-72
           ON OVERFLOW DISPLAY 'CHA0273 OV'
           END-STRING
           DISPLAY 'CHA0273 <' C-72 '> ' P-72.
      *TEST CHA0274
           INSPECT A-73 REPLACING FIRST 'B' BY 'Z'
           DISPLAY 'CHA0274 <' A-73 '>'.
      *TEST CHA0275
           MOVE A-74(1:3) TO C-74(4:1)
           DISPLAY 'CHA0275 <' C-74 '>'.
      *TEST CHA0276
           MOVE A-75(7:1) TO C-75(2:1)
           DISPLAY 'CHA0276 <' C-75 '>'.
      *TEST CHA0277
           MOVE A-76(6:2) TO C-76(1:3)
           DISPLAY 'CHA0277 <' C-76 '>'.
      *TEST CHA0278
           INSPECT A-77 TALLYING N-77 FOR ALL 'A' AFTER INITIAL 'A'
           DISPLAY 'CHA0278 ' N-77.
      *TEST CHA0279
           MOVE A-78(1:1) TO C-78(4:4)
           DISPLAY 'CHA0279 <' C-78 '>'.
      *TEST CHA0280
           INSPECT A-79 REPLACING FIRST 'A' BY 'Z'
           DISPLAY 'CHA0280 <' A-79 '>'.
      *TEST CHA0281
           INSPECT A-80 TALLYING N-80 FOR LEADING 'C'
           DISPLAY 'CHA0281 ' N-80.
      *TEST CHA0282
           UNSTRING A-81 DELIMITED BY 'A'
           INTO C-81 D-81 WITH POINTER P-81
           TALLYING IN N-81
           ON OVERFLOW DISPLAY 'CHA0282 OV'
           END-UNSTRING
           DISPLAY 'CHA0282 <' C-81 '><' D-81 '> ' P-81 N-81.
      *TEST CHA0283
           INSPECT A-82 TALLYING N-82 FOR LEADING 'C'
           DISPLAY 'CHA0283 ' N-82.
      *TEST CHA0284
           MOVE A-83(8:1) TO C-83(4:1)
           DISPLAY 'CHA0284 <' C-83 '>'.
      *TEST CHA0285
           STRING A-84 DELIMITED BY 'B'
           B-84 DELIMITED BY SPACE
           INTO C-84 WITH POINTER P-84
           ON OVERFLOW DISPLAY 'CHA0285 OV'
           END-STRING
           DISPLAY 'CHA0285 <' C-84 '> ' P-84.
      *TEST CHA0286
           INSPECT A-85 TALLYING N-85 FOR LEADING 'B'
           DISPLAY 'CHA0286 ' N-85.
      *TEST CHA0287
           MOVE A-86(1:7) TO C-86(3:2)
           DISPLAY 'CHA0287 <' C-86 '>'.
      *TEST CHA0288
           INSPECT A-87 REPLACING FIRST 'C' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0288 <' A-87 '>'.
      *TEST CHA0289
           MOVE A-88(4:1) TO C-88(4:1)
           DISPLAY 'CHA0289 <' C-88 '>'.
      *TEST CHA0290
           STRING A-89 DELIMITED BY 'A'
           B-89 DELIMITED BY SPACE
           INTO C-89 WITH POINTER P-89
           ON OVERFLOW DISPLAY 'CHA0290 OV'
           END-STRING
           DISPLAY 'CHA0290 <' C-89 '> ' P-89.
      *TEST CHA0291
           INSPECT A-90 REPLACING LEADING 'C' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0291 <' A-90 '>'.
      *TEST CHA0292
           INSPECT A-91 REPLACING LEADING 'C' BY 'Z'
           DISPLAY 'CHA0292 <' A-91 '>'.
      *TEST CHA0293
           INSPECT A-92 REPLACING FIRST 'C' BY 'Z'
           DISPLAY 'CHA0293 <' A-92 '>'.
      *TEST CHA0294
           STRING A-93 DELIMITED BY 'B'
           B-93 DELIMITED BY SPACE
           INTO C-93 WITH POINTER P-93
           ON OVERFLOW DISPLAY 'CHA0294 OV'
           END-STRING
           DISPLAY 'CHA0294 <' C-93 '> ' P-93.
      *TEST CHA0295
           STRING A-94 DELIMITED BY 'B'
           B-94 DELIMITED BY SIZE
           INTO C-94 WITH POINTER P-94
           ON OVERFLOW DISPLAY 'CHA0295 OV'
           END-STRING
           DISPLAY 'CHA0295 <' C-94 '> ' P-94.
      *TEST CHA0296
           UNSTRING A-95 DELIMITED BY 'A'
           INTO C-95 D-95 WITH POINTER P-95
           TALLYING IN N-95
           ON OVERFLOW DISPLAY 'CHA0296 OV'
           END-UNSTRING
           DISPLAY 'CHA0296 <' C-95 '><' D-95 '> ' P-95 N-95.
      *TEST CHA0297
           STRING A-96 DELIMITED BY 'C'
           B-96 DELIMITED BY SPACE
           INTO C-96 WITH POINTER P-96
           ON OVERFLOW DISPLAY 'CHA0297 OV'
           END-STRING
           DISPLAY 'CHA0297 <' C-96 '> ' P-96.
      *TEST CHA0298
           STRING A-97 DELIMITED BY 'B'
           B-97 DELIMITED BY SIZE
           INTO C-97 WITH POINTER P-97
           ON OVERFLOW DISPLAY 'CHA0298 OV'
           END-STRING
           DISPLAY 'CHA0298 <' C-97 '> ' P-97.
      *TEST CHA0299
           MOVE A-98(6:1) TO C-98(3:2)
           DISPLAY 'CHA0299 <' C-98 '>'.
      *TEST CHA0300
           UNSTRING A-99 DELIMITED BY ALL ','
           INTO C-99 D-99 WITH POINTER P-99
           TALLYING IN N-99
           ON OVERFLOW DISPLAY 'CHA0300 OV'
           END-UNSTRING
           DISPLAY 'CHA0300 <' C-99 '><' D-99 '> ' P-99 N-99.
      *ENDTESTS
           DISPLAY '*END KCHA03'
           STOP RUN.
