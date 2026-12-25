       IDENTIFICATION DIVISION.
       PROGRAM-ID. KCHA02.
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
       01 A-0 PIC X(7) VALUE 'AAB,  ,'.
       01 B-0 PIC X(6) VALUE 'ABA,BA'.
       01 C-0 PIC X(12) VALUE ALL '-'.
       01 D-0 PIC X(12) VALUE ALL '-'.
       01 P-0 PIC 99 VALUE 1.
       01 N-0 PIC 99 VALUE 0.
       01 A-1 PIC X(8) VALUE ' BABAACB'.
       01 B-1 PIC X(7) VALUE 'BCAC,,A'.
       01 C-1 PIC X(12) VALUE ALL '-'.
       01 D-1 PIC X(12) VALUE ALL '-'.
       01 P-1 PIC 99 VALUE 1.
       01 N-1 PIC 99 VALUE 0.
       01 A-2 PIC X(10) VALUE ' CAAC BAA,'.
       01 B-2 PIC X(4) VALUE 'B,A '.
       01 C-2 PIC X(12) VALUE ALL '-'.
       01 D-2 PIC X(12) VALUE ALL '-'.
       01 P-2 PIC 99 VALUE 1.
       01 N-2 PIC 99 VALUE 0.
       01 A-3 PIC X(7) VALUE 'B ,C,AA'.
       01 B-3 PIC X(8) VALUE ' ,CA, A,'.
       01 C-3 PIC X(12) VALUE ALL '-'.
       01 D-3 PIC X(12) VALUE ALL '-'.
       01 P-3 PIC 99 VALUE 1.
       01 N-3 PIC 99 VALUE 0.
       01 A-4 PIC X(10) VALUE 'B,,ACB, B,'.
       01 B-4 PIC X(8) VALUE 'BA,,BAC '.
       01 C-4 PIC X(12) VALUE ALL '-'.
       01 D-4 PIC X(12) VALUE ALL '-'.
       01 P-4 PIC 99 VALUE 1.
       01 N-4 PIC 99 VALUE 0.
       01 A-5 PIC X(9) VALUE 'BC AAC B '.
       01 B-5 PIC X(5) VALUE 'C B  '.
       01 C-5 PIC X(12) VALUE ALL '-'.
       01 D-5 PIC X(12) VALUE ALL '-'.
       01 P-5 PIC 99 VALUE 1.
       01 N-5 PIC 99 VALUE 0.
       01 A-6 PIC X(8) VALUE 'CCCCBB,A'.
       01 B-6 PIC X(8) VALUE 'CACCB  ,'.
       01 C-6 PIC X(12) VALUE ALL '-'.
       01 D-6 PIC X(12) VALUE ALL '-'.
       01 P-6 PIC 99 VALUE 1.
       01 N-6 PIC 99 VALUE 0.
       01 A-7 PIC X(8) VALUE 'C ,ABBAA'.
       01 B-7 PIC X(9) VALUE 'A B,,  A '.
       01 C-7 PIC X(12) VALUE ALL '-'.
       01 D-7 PIC X(12) VALUE ALL '-'.
       01 P-7 PIC 99 VALUE 1.
       01 N-7 PIC 99 VALUE 0.
       01 A-8 PIC X(10) VALUE 'CB,A,A,,A '.
       01 B-8 PIC X(9) VALUE ', BAB,A,B'.
       01 C-8 PIC X(12) VALUE ALL '-'.
       01 D-8 PIC X(12) VALUE ALL '-'.
       01 P-8 PIC 99 VALUE 1.
       01 N-8 PIC 99 VALUE 0.
       01 A-9 PIC X(7) VALUE 'BA BABC'.
       01 B-9 PIC X(6) VALUE 'BBAC ,'.
       01 C-9 PIC X(12) VALUE ALL '-'.
       01 D-9 PIC X(12) VALUE ALL '-'.
       01 P-9 PIC 99 VALUE 1.
       01 N-9 PIC 99 VALUE 0.
       01 A-10 PIC X(6) VALUE 'AB,C ,'.
       01 B-10 PIC X(5) VALUE 'C,,B '.
       01 C-10 PIC X(12) VALUE ALL '-'.
       01 D-10 PIC X(12) VALUE ALL '-'.
       01 P-10 PIC 99 VALUE 1.
       01 N-10 PIC 99 VALUE 0.
       01 A-11 PIC X(8) VALUE 'C BBCACA'.
       01 B-11 PIC X(8) VALUE 'ABB ,,,A'.
       01 C-11 PIC X(12) VALUE ALL '-'.
       01 D-11 PIC X(12) VALUE ALL '-'.
       01 P-11 PIC 99 VALUE 1.
       01 N-11 PIC 99 VALUE 0.
       01 A-12 PIC X(9) VALUE 'A CCB,  C'.
       01 B-12 PIC X(8) VALUE 'ABBCACA '.
       01 C-12 PIC X(12) VALUE ALL '-'.
       01 D-12 PIC X(12) VALUE ALL '-'.
       01 P-12 PIC 99 VALUE 1.
       01 N-12 PIC 99 VALUE 0.
       01 A-13 PIC X(10) VALUE '  ABA  B B'.
       01 B-13 PIC X(4) VALUE 'A ,,'.
       01 C-13 PIC X(12) VALUE ALL '-'.
       01 D-13 PIC X(12) VALUE ALL '-'.
       01 P-13 PIC 99 VALUE 1.
       01 N-13 PIC 99 VALUE 0.
       01 A-14 PIC X(10) VALUE 'A,BA ,,AC,'.
       01 B-14 PIC X(7) VALUE 'AAA, CC'.
       01 C-14 PIC X(12) VALUE ALL '-'.
       01 D-14 PIC X(12) VALUE ALL '-'.
       01 P-14 PIC 99 VALUE 1.
       01 N-14 PIC 99 VALUE 0.
       01 A-15 PIC X(9) VALUE 'CA,C , AA'.
       01 B-15 PIC X(5) VALUE 'CABAC'.
       01 C-15 PIC X(12) VALUE ALL '-'.
       01 D-15 PIC X(12) VALUE ALL '-'.
       01 P-15 PIC 99 VALUE 1.
       01 N-15 PIC 99 VALUE 0.
       01 A-16 PIC X(5) VALUE 'A, CA'.
       01 B-16 PIC X(10) VALUE 'AA, C , ,,'.
       01 C-16 PIC X(12) VALUE ALL '-'.
       01 D-16 PIC X(12) VALUE ALL '-'.
       01 P-16 PIC 99 VALUE 1.
       01 N-16 PIC 99 VALUE 0.
       01 A-17 PIC X(7) VALUE 'C,ACAAA'.
       01 B-17 PIC X(10) VALUE 'A C  ,,BCA'.
       01 C-17 PIC X(12) VALUE ALL '-'.
       01 D-17 PIC X(12) VALUE ALL '-'.
       01 P-17 PIC 99 VALUE 1.
       01 N-17 PIC 99 VALUE 0.
       01 A-18 PIC X(6) VALUE 'BB AB,'.
       01 B-18 PIC X(9) VALUE ' ,AA,CAB,'.
       01 C-18 PIC X(12) VALUE ALL '-'.
       01 D-18 PIC X(12) VALUE ALL '-'.
       01 P-18 PIC 99 VALUE 1.
       01 N-18 PIC 99 VALUE 0.
       01 A-19 PIC X(9) VALUE ',  B,BCAB'.
       01 B-19 PIC X(7) VALUE 'C A, B,'.
       01 C-19 PIC X(12) VALUE ALL '-'.
       01 D-19 PIC X(12) VALUE ALL '-'.
       01 P-19 PIC 99 VALUE 1.
       01 N-19 PIC 99 VALUE 0.
       01 A-20 PIC X(5) VALUE 'A,C,,'.
       01 B-20 PIC X(5) VALUE 'A, B,'.
       01 C-20 PIC X(12) VALUE ALL '-'.
       01 D-20 PIC X(12) VALUE ALL '-'.
       01 P-20 PIC 99 VALUE 1.
       01 N-20 PIC 99 VALUE 0.
       01 A-21 PIC X(9) VALUE 'C,B,C,CBA'.
       01 B-21 PIC X(8) VALUE 'B C,A,A '.
       01 C-21 PIC X(12) VALUE ALL '-'.
       01 D-21 PIC X(12) VALUE ALL '-'.
       01 P-21 PIC 99 VALUE 1.
       01 N-21 PIC 99 VALUE 0.
       01 A-22 PIC X(5) VALUE 'C CBB'.
       01 B-22 PIC X(7) VALUE 'B,B,,,,'.
       01 C-22 PIC X(12) VALUE ALL '-'.
       01 D-22 PIC X(12) VALUE ALL '-'.
       01 P-22 PIC 99 VALUE 1.
       01 N-22 PIC 99 VALUE 0.
       01 A-23 PIC X(10) VALUE 'ABA BA,B A'.
       01 B-23 PIC X(9) VALUE 'B A BBA B'.
       01 C-23 PIC X(12) VALUE ALL '-'.
       01 D-23 PIC X(12) VALUE ALL '-'.
       01 P-23 PIC 99 VALUE 1.
       01 N-23 PIC 99 VALUE 0.
       01 A-24 PIC X(9) VALUE 'A,CBB,CCC'.
       01 B-24 PIC X(10) VALUE ' BB  C, CB'.
       01 C-24 PIC X(12) VALUE ALL '-'.
       01 D-24 PIC X(12) VALUE ALL '-'.
       01 P-24 PIC 99 VALUE 1.
       01 N-24 PIC 99 VALUE 0.
       01 A-25 PIC X(6) VALUE ' ,B CA'.
       01 B-25 PIC X(5) VALUE 'B CC,'.
       01 C-25 PIC X(12) VALUE ALL '-'.
       01 D-25 PIC X(12) VALUE ALL '-'.
       01 P-25 PIC 99 VALUE 1.
       01 N-25 PIC 99 VALUE 0.
       01 A-26 PIC X(7) VALUE '  BA CC'.
       01 B-26 PIC X(10) VALUE 'A  C,CBCCC'.
       01 C-26 PIC X(12) VALUE ALL '-'.
       01 D-26 PIC X(12) VALUE ALL '-'.
       01 P-26 PIC 99 VALUE 1.
       01 N-26 PIC 99 VALUE 0.
       01 A-27 PIC X(4) VALUE 'C,CA'.
       01 B-27 PIC X(6) VALUE ' CCA  '.
       01 C-27 PIC X(12) VALUE ALL '-'.
       01 D-27 PIC X(12) VALUE ALL '-'.
       01 P-27 PIC 99 VALUE 1.
       01 N-27 PIC 99 VALUE 0.
       01 A-28 PIC X(7) VALUE 'A,  A C'.
       01 B-28 PIC X(9) VALUE 'A , , B,C'.
       01 C-28 PIC X(12) VALUE ALL '-'.
       01 D-28 PIC X(12) VALUE ALL '-'.
       01 P-28 PIC 99 VALUE 1.
       01 N-28 PIC 99 VALUE 0.
       01 A-29 PIC X(5) VALUE 'AC,CB'.
       01 B-29 PIC X(7) VALUE ' ,BC BC'.
       01 C-29 PIC X(12) VALUE ALL '-'.
       01 D-29 PIC X(12) VALUE ALL '-'.
       01 P-29 PIC 99 VALUE 1.
       01 N-29 PIC 99 VALUE 0.
       01 A-30 PIC X(7) VALUE 'BCBC BB'.
       01 B-30 PIC X(4) VALUE 'CC A'.
       01 C-30 PIC X(12) VALUE ALL '-'.
       01 D-30 PIC X(12) VALUE ALL '-'.
       01 P-30 PIC 99 VALUE 1.
       01 N-30 PIC 99 VALUE 0.
       01 A-31 PIC X(4) VALUE 'A A,'.
       01 B-31 PIC X(7) VALUE ',AB ,A,'.
       01 C-31 PIC X(12) VALUE ALL '-'.
       01 D-31 PIC X(12) VALUE ALL '-'.
       01 P-31 PIC 99 VALUE 1.
       01 N-31 PIC 99 VALUE 0.
       01 A-32 PIC X(7) VALUE 'CBAB,C '.
       01 B-32 PIC X(5) VALUE 'BC BC'.
       01 C-32 PIC X(12) VALUE ALL '-'.
       01 D-32 PIC X(12) VALUE ALL '-'.
       01 P-32 PIC 99 VALUE 1.
       01 N-32 PIC 99 VALUE 0.
       01 A-33 PIC X(6) VALUE 'C CB B'.
       01 B-33 PIC X(10) VALUE ',, BC AC C'.
       01 C-33 PIC X(12) VALUE ALL '-'.
       01 D-33 PIC X(12) VALUE ALL '-'.
       01 P-33 PIC 99 VALUE 1.
       01 N-33 PIC 99 VALUE 0.
       01 A-34 PIC X(6) VALUE 'C,AA B'.
       01 B-34 PIC X(5) VALUE 'C,CAB'.
       01 C-34 PIC X(12) VALUE ALL '-'.
       01 D-34 PIC X(12) VALUE ALL '-'.
       01 P-34 PIC 99 VALUE 1.
       01 N-34 PIC 99 VALUE 0.
       01 A-35 PIC X(7) VALUE ' B A BC'.
       01 B-35 PIC X(8) VALUE ' , BCBA '.
       01 C-35 PIC X(12) VALUE ALL '-'.
       01 D-35 PIC X(12) VALUE ALL '-'.
       01 P-35 PIC 99 VALUE 1.
       01 N-35 PIC 99 VALUE 0.
       01 A-36 PIC X(4) VALUE 'B CC'.
       01 B-36 PIC X(5) VALUE 'CACCB'.
       01 C-36 PIC X(12) VALUE ALL '-'.
       01 D-36 PIC X(12) VALUE ALL '-'.
       01 P-36 PIC 99 VALUE 1.
       01 N-36 PIC 99 VALUE 0.
       01 A-37 PIC X(5) VALUE 'B ABA'.
       01 B-37 PIC X(6) VALUE ',CCBB,'.
       01 C-37 PIC X(12) VALUE ALL '-'.
       01 D-37 PIC X(12) VALUE ALL '-'.
       01 P-37 PIC 99 VALUE 1.
       01 N-37 PIC 99 VALUE 0.
       01 A-38 PIC X(5) VALUE ',,BB,'.
       01 B-38 PIC X(5) VALUE 'ACB,A'.
       01 C-38 PIC X(12) VALUE ALL '-'.
       01 D-38 PIC X(12) VALUE ALL '-'.
       01 P-38 PIC 99 VALUE 1.
       01 N-38 PIC 99 VALUE 0.
       01 A-39 PIC X(6) VALUE 'B , ,A'.
       01 B-39 PIC X(8) VALUE 'AABB,B,C'.
       01 C-39 PIC X(12) VALUE ALL '-'.
       01 D-39 PIC X(12) VALUE ALL '-'.
       01 P-39 PIC 99 VALUE 1.
       01 N-39 PIC 99 VALUE 0.
       01 A-40 PIC X(4) VALUE ' BA,'.
       01 B-40 PIC X(6) VALUE 'CB  CB'.
       01 C-40 PIC X(12) VALUE ALL '-'.
       01 D-40 PIC X(12) VALUE ALL '-'.
       01 P-40 PIC 99 VALUE 1.
       01 N-40 PIC 99 VALUE 0.
       01 A-41 PIC X(5) VALUE ' CB,A'.
       01 B-41 PIC X(6) VALUE 'A CCB '.
       01 C-41 PIC X(12) VALUE ALL '-'.
       01 D-41 PIC X(12) VALUE ALL '-'.
       01 P-41 PIC 99 VALUE 1.
       01 N-41 PIC 99 VALUE 0.
       01 A-42 PIC X(10) VALUE 'C A  C,, C'.
       01 B-42 PIC X(9) VALUE ',B   ,, ,'.
       01 C-42 PIC X(12) VALUE ALL '-'.
       01 D-42 PIC X(12) VALUE ALL '-'.
       01 P-42 PIC 99 VALUE 1.
       01 N-42 PIC 99 VALUE 0.
       01 A-43 PIC X(10) VALUE 'BBBCC C,AA'.
       01 B-43 PIC X(5) VALUE 'A  BC'.
       01 C-43 PIC X(12) VALUE ALL '-'.
       01 D-43 PIC X(12) VALUE ALL '-'.
       01 P-43 PIC 99 VALUE 1.
       01 N-43 PIC 99 VALUE 0.
       01 A-44 PIC X(6) VALUE 'C  AC,'.
       01 B-44 PIC X(10) VALUE 'CC,A BBB,,'.
       01 C-44 PIC X(12) VALUE ALL '-'.
       01 D-44 PIC X(12) VALUE ALL '-'.
       01 P-44 PIC 99 VALUE 1.
       01 N-44 PIC 99 VALUE 0.
       01 A-45 PIC X(9) VALUE 'B,  ABACB'.
       01 B-45 PIC X(5) VALUE 'BB BA'.
       01 C-45 PIC X(12) VALUE ALL '-'.
       01 D-45 PIC X(12) VALUE ALL '-'.
       01 P-45 PIC 99 VALUE 1.
       01 N-45 PIC 99 VALUE 0.
       01 A-46 PIC X(5) VALUE 'BB,, '.
       01 B-46 PIC X(5) VALUE ', CBA'.
       01 C-46 PIC X(12) VALUE ALL '-'.
       01 D-46 PIC X(12) VALUE ALL '-'.
       01 P-46 PIC 99 VALUE 1.
       01 N-46 PIC 99 VALUE 0.
       01 A-47 PIC X(8) VALUE 'C   ,,AA'.
       01 B-47 PIC X(7) VALUE 'C,ABB C'.
       01 C-47 PIC X(12) VALUE ALL '-'.
       01 D-47 PIC X(12) VALUE ALL '-'.
       01 P-47 PIC 99 VALUE 1.
       01 N-47 PIC 99 VALUE 0.
       01 A-48 PIC X(10) VALUE 'CCC,, ,,BB'.
       01 B-48 PIC X(4) VALUE 'CBB '.
       01 C-48 PIC X(12) VALUE ALL '-'.
       01 D-48 PIC X(12) VALUE ALL '-'.
       01 P-48 PIC 99 VALUE 1.
       01 N-48 PIC 99 VALUE 0.
       01 A-49 PIC X(9) VALUE 'CBCAC, BA'.
       01 B-49 PIC X(4) VALUE 'C  C'.
       01 C-49 PIC X(12) VALUE ALL '-'.
       01 D-49 PIC X(12) VALUE ALL '-'.
       01 P-49 PIC 99 VALUE 1.
       01 N-49 PIC 99 VALUE 0.
       01 A-50 PIC X(9) VALUE ' B BB, BB'.
       01 B-50 PIC X(4) VALUE ',,B,'.
       01 C-50 PIC X(12) VALUE ALL '-'.
       01 D-50 PIC X(12) VALUE ALL '-'.
       01 P-50 PIC 99 VALUE 1.
       01 N-50 PIC 99 VALUE 0.
       01 A-51 PIC X(8) VALUE 'BAABBB,A'.
       01 B-51 PIC X(9) VALUE ',CCBBBC ,'.
       01 C-51 PIC X(12) VALUE ALL '-'.
       01 D-51 PIC X(12) VALUE ALL '-'.
       01 P-51 PIC 99 VALUE 1.
       01 N-51 PIC 99 VALUE 0.
       01 A-52 PIC X(7) VALUE ',,CA,  '.
       01 B-52 PIC X(7) VALUE 'C,,C,  '.
       01 C-52 PIC X(12) VALUE ALL '-'.
       01 D-52 PIC X(12) VALUE ALL '-'.
       01 P-52 PIC 99 VALUE 1.
       01 N-52 PIC 99 VALUE 0.
       01 A-53 PIC X(8) VALUE 'A,,ABABA'.
       01 B-53 PIC X(9) VALUE 'BA ,B  AB'.
       01 C-53 PIC X(12) VALUE ALL '-'.
       01 D-53 PIC X(12) VALUE ALL '-'.
       01 P-53 PIC 99 VALUE 1.
       01 N-53 PIC 99 VALUE 0.
       01 A-54 PIC X(7) VALUE 'C A  C '.
       01 B-54 PIC X(9) VALUE 'CB,A ABAC'.
       01 C-54 PIC X(12) VALUE ALL '-'.
       01 D-54 PIC X(12) VALUE ALL '-'.
       01 P-54 PIC 99 VALUE 1.
       01 N-54 PIC 99 VALUE 0.
       01 A-55 PIC X(9) VALUE 'BB  AC,AB'.
       01 B-55 PIC X(6) VALUE 'A  ,BB'.
       01 C-55 PIC X(12) VALUE ALL '-'.
       01 D-55 PIC X(12) VALUE ALL '-'.
       01 P-55 PIC 99 VALUE 1.
       01 N-55 PIC 99 VALUE 0.
       01 A-56 PIC X(7) VALUE ',BBC,BC'.
       01 B-56 PIC X(9) VALUE 'AACCCCAB,'.
       01 C-56 PIC X(12) VALUE ALL '-'.
       01 D-56 PIC X(12) VALUE ALL '-'.
       01 P-56 PIC 99 VALUE 1.
       01 N-56 PIC 99 VALUE 0.
       01 A-57 PIC X(8) VALUE ', ,AC,BA'.
       01 B-57 PIC X(6) VALUE ',,,  ,'.
       01 C-57 PIC X(12) VALUE ALL '-'.
       01 D-57 PIC X(12) VALUE ALL '-'.
       01 P-57 PIC 99 VALUE 1.
       01 N-57 PIC 99 VALUE 0.
       01 A-58 PIC X(6) VALUE 'ACCCA,'.
       01 B-58 PIC X(5) VALUE 'A,CCA'.
       01 C-58 PIC X(12) VALUE ALL '-'.
       01 D-58 PIC X(12) VALUE ALL '-'.
       01 P-58 PIC 99 VALUE 1.
       01 N-58 PIC 99 VALUE 0.
       01 A-59 PIC X(10) VALUE 'B BC CCCBC'.
       01 B-59 PIC X(6) VALUE ' CCABB'.
       01 C-59 PIC X(12) VALUE ALL '-'.
       01 D-59 PIC X(12) VALUE ALL '-'.
       01 P-59 PIC 99 VALUE 1.
       01 N-59 PIC 99 VALUE 0.
       01 A-60 PIC X(8) VALUE ' ,B A A,'.
       01 B-60 PIC X(4) VALUE 'CABB'.
       01 C-60 PIC X(12) VALUE ALL '-'.
       01 D-60 PIC X(12) VALUE ALL '-'.
       01 P-60 PIC 99 VALUE 1.
       01 N-60 PIC 99 VALUE 0.
       01 A-61 PIC X(4) VALUE 'CABA'.
       01 B-61 PIC X(4) VALUE 'B,,A'.
       01 C-61 PIC X(12) VALUE ALL '-'.
       01 D-61 PIC X(12) VALUE ALL '-'.
       01 P-61 PIC 99 VALUE 1.
       01 N-61 PIC 99 VALUE 0.
       01 A-62 PIC X(8) VALUE ',B BCC B'.
       01 B-62 PIC X(7) VALUE 'A BAB B'.
       01 C-62 PIC X(12) VALUE ALL '-'.
       01 D-62 PIC X(12) VALUE ALL '-'.
       01 P-62 PIC 99 VALUE 1.
       01 N-62 PIC 99 VALUE 0.
       01 A-63 PIC X(10) VALUE ' ,ACAA,,CA'.
       01 B-63 PIC X(6) VALUE '  ,CBC'.
       01 C-63 PIC X(12) VALUE ALL '-'.
       01 D-63 PIC X(12) VALUE ALL '-'.
       01 P-63 PIC 99 VALUE 1.
       01 N-63 PIC 99 VALUE 0.
       01 A-64 PIC X(5) VALUE ',AB ,'.
       01 B-64 PIC X(4) VALUE 'AAAC'.
       01 C-64 PIC X(12) VALUE ALL '-'.
       01 D-64 PIC X(12) VALUE ALL '-'.
       01 P-64 PIC 99 VALUE 1.
       01 N-64 PIC 99 VALUE 0.
       01 A-65 PIC X(9) VALUE ',,C ,A,, '.
       01 B-65 PIC X(9) VALUE ',ABCC, AB'.
       01 C-65 PIC X(12) VALUE ALL '-'.
       01 D-65 PIC X(12) VALUE ALL '-'.
       01 P-65 PIC 99 VALUE 1.
       01 N-65 PIC 99 VALUE 0.
       01 A-66 PIC X(7) VALUE 'BACA,AC'.
       01 B-66 PIC X(6) VALUE 'AB C C'.
       01 C-66 PIC X(12) VALUE ALL '-'.
       01 D-66 PIC X(12) VALUE ALL '-'.
       01 P-66 PIC 99 VALUE 1.
       01 N-66 PIC 99 VALUE 0.
       01 A-67 PIC X(9) VALUE 'CCBCA,,, '.
       01 B-67 PIC X(8) VALUE 'CCAACC C'.
       01 C-67 PIC X(12) VALUE ALL '-'.
       01 D-67 PIC X(12) VALUE ALL '-'.
       01 P-67 PIC 99 VALUE 1.
       01 N-67 PIC 99 VALUE 0.
       01 A-68 PIC X(6) VALUE 'CCB,A '.
       01 B-68 PIC X(9) VALUE 'B,CABA  B'.
       01 C-68 PIC X(12) VALUE ALL '-'.
       01 D-68 PIC X(12) VALUE ALL '-'.
       01 P-68 PIC 99 VALUE 1.
       01 N-68 PIC 99 VALUE 0.
       01 A-69 PIC X(4) VALUE ',,AB'.
       01 B-69 PIC X(4) VALUE 'CBAB'.
       01 C-69 PIC X(12) VALUE ALL '-'.
       01 D-69 PIC X(12) VALUE ALL '-'.
       01 P-69 PIC 99 VALUE 1.
       01 N-69 PIC 99 VALUE 0.
       01 A-70 PIC X(4) VALUE 'ABCC'.
       01 B-70 PIC X(10) VALUE 'C,CBAAACCB'.
       01 C-70 PIC X(12) VALUE ALL '-'.
       01 D-70 PIC X(12) VALUE ALL '-'.
       01 P-70 PIC 99 VALUE 1.
       01 N-70 PIC 99 VALUE 0.
       01 A-71 PIC X(6) VALUE 'CB  CA'.
       01 B-71 PIC X(9) VALUE 'C,AACABA '.
       01 C-71 PIC X(12) VALUE ALL '-'.
       01 D-71 PIC X(12) VALUE ALL '-'.
       01 P-71 PIC 99 VALUE 1.
       01 N-71 PIC 99 VALUE 0.
       01 A-72 PIC X(10) VALUE 'C,C, A CCA'.
       01 B-72 PIC X(10) VALUE ' ,,CBC,AB '.
       01 C-72 PIC X(12) VALUE ALL '-'.
       01 D-72 PIC X(12) VALUE ALL '-'.
       01 P-72 PIC 99 VALUE 1.
       01 N-72 PIC 99 VALUE 0.
       01 A-73 PIC X(9) VALUE 'ABACABCCA'.
       01 B-73 PIC X(5) VALUE 'BC  A'.
       01 C-73 PIC X(12) VALUE ALL '-'.
       01 D-73 PIC X(12) VALUE ALL '-'.
       01 P-73 PIC 99 VALUE 1.
       01 N-73 PIC 99 VALUE 0.
       01 A-74 PIC X(7) VALUE 'ACACABC'.
       01 B-74 PIC X(10) VALUE ',A,CCA   ,'.
       01 C-74 PIC X(12) VALUE ALL '-'.
       01 D-74 PIC X(12) VALUE ALL '-'.
       01 P-74 PIC 99 VALUE 1.
       01 N-74 PIC 99 VALUE 0.
       01 A-75 PIC X(9) VALUE ' A  A,, B'.
       01 B-75 PIC X(7) VALUE 'B C BAA'.
       01 C-75 PIC X(12) VALUE ALL '-'.
       01 D-75 PIC X(12) VALUE ALL '-'.
       01 P-75 PIC 99 VALUE 1.
       01 N-75 PIC 99 VALUE 0.
       01 A-76 PIC X(10) VALUE '    A , , '.
       01 B-76 PIC X(7) VALUE 'BC  BAC'.
       01 C-76 PIC X(12) VALUE ALL '-'.
       01 D-76 PIC X(12) VALUE ALL '-'.
       01 P-76 PIC 99 VALUE 1.
       01 N-76 PIC 99 VALUE 0.
       01 A-77 PIC X(5) VALUE ' ,BC,'.
       01 B-77 PIC X(7) VALUE 'C,BACB,'.
       01 C-77 PIC X(12) VALUE ALL '-'.
       01 D-77 PIC X(12) VALUE ALL '-'.
       01 P-77 PIC 99 VALUE 1.
       01 N-77 PIC 99 VALUE 0.
       01 A-78 PIC X(6) VALUE 'B  CB,'.
       01 B-78 PIC X(8) VALUE ',A  ACCB'.
       01 C-78 PIC X(12) VALUE ALL '-'.
       01 D-78 PIC X(12) VALUE ALL '-'.
       01 P-78 PIC 99 VALUE 1.
       01 N-78 PIC 99 VALUE 0.
       01 A-79 PIC X(5) VALUE 'C B C'.
       01 B-79 PIC X(7) VALUE 'A,,B B,'.
       01 C-79 PIC X(12) VALUE ALL '-'.
       01 D-79 PIC X(12) VALUE ALL '-'.
       01 P-79 PIC 99 VALUE 1.
       01 N-79 PIC 99 VALUE 0.
       01 A-80 PIC X(5) VALUE 'B C,A'.
       01 B-80 PIC X(8) VALUE 'BCBBABB '.
       01 C-80 PIC X(12) VALUE ALL '-'.
       01 D-80 PIC X(12) VALUE ALL '-'.
       01 P-80 PIC 99 VALUE 1.
       01 N-80 PIC 99 VALUE 0.
       01 A-81 PIC X(9) VALUE ',AB A   C'.
       01 B-81 PIC X(10) VALUE ' BB C  ,,,'.
       01 C-81 PIC X(12) VALUE ALL '-'.
       01 D-81 PIC X(12) VALUE ALL '-'.
       01 P-81 PIC 99 VALUE 1.
       01 N-81 PIC 99 VALUE 0.
       01 A-82 PIC X(5) VALUE ' C A,'.
       01 B-82 PIC X(6) VALUE 'CB, A '.
       01 C-82 PIC X(12) VALUE ALL '-'.
       01 D-82 PIC X(12) VALUE ALL '-'.
       01 P-82 PIC 99 VALUE 1.
       01 N-82 PIC 99 VALUE 0.
       01 A-83 PIC X(8) VALUE 'AB BA,BC'.
       01 B-83 PIC X(4) VALUE 'BB  '.
       01 C-83 PIC X(12) VALUE ALL '-'.
       01 D-83 PIC X(12) VALUE ALL '-'.
       01 P-83 PIC 99 VALUE 1.
       01 N-83 PIC 99 VALUE 0.
       01 A-84 PIC X(7) VALUE 'AA,,C ,'.
       01 B-84 PIC X(5) VALUE 'BA  ,'.
       01 C-84 PIC X(12) VALUE ALL '-'.
       01 D-84 PIC X(12) VALUE ALL '-'.
       01 P-84 PIC 99 VALUE 1.
       01 N-84 PIC 99 VALUE 0.
       01 A-85 PIC X(10) VALUE 'ACB,CACCCA'.
       01 B-85 PIC X(6) VALUE 'BCAB C'.
       01 C-85 PIC X(12) VALUE ALL '-'.
       01 D-85 PIC X(12) VALUE ALL '-'.
       01 P-85 PIC 99 VALUE 1.
       01 N-85 PIC 99 VALUE 0.
       01 A-86 PIC X(7) VALUE ' A  ACA'.
       01 B-86 PIC X(9) VALUE 'AC,A,A ,,'.
       01 C-86 PIC X(12) VALUE ALL '-'.
       01 D-86 PIC X(12) VALUE ALL '-'.
       01 P-86 PIC 99 VALUE 1.
       01 N-86 PIC 99 VALUE 0.
       01 A-87 PIC X(6) VALUE 'C CBAA'.
       01 B-87 PIC X(4) VALUE ', A '.
       01 C-87 PIC X(12) VALUE ALL '-'.
       01 D-87 PIC X(12) VALUE ALL '-'.
       01 P-87 PIC 99 VALUE 1.
       01 N-87 PIC 99 VALUE 0.
       01 A-88 PIC X(5) VALUE ', ,,C'.
       01 B-88 PIC X(5) VALUE ',B,BA'.
       01 C-88 PIC X(12) VALUE ALL '-'.
       01 D-88 PIC X(12) VALUE ALL '-'.
       01 P-88 PIC 99 VALUE 1.
       01 N-88 PIC 99 VALUE 0.
       01 A-89 PIC X(10) VALUE 'B ,C,,A ,A'.
       01 B-89 PIC X(10) VALUE 'AABCB,BC ,'.
       01 C-89 PIC X(12) VALUE ALL '-'.
       01 D-89 PIC X(12) VALUE ALL '-'.
       01 P-89 PIC 99 VALUE 1.
       01 N-89 PIC 99 VALUE 0.
       01 A-90 PIC X(8) VALUE 'C,CBAA,A'.
       01 B-90 PIC X(9) VALUE 'CCCA  BCC'.
       01 C-90 PIC X(12) VALUE ALL '-'.
       01 D-90 PIC X(12) VALUE ALL '-'.
       01 P-90 PIC 99 VALUE 1.
       01 N-90 PIC 99 VALUE 0.
       01 A-91 PIC X(4) VALUE 'A BA'.
       01 B-91 PIC X(5) VALUE ',BB,A'.
       01 C-91 PIC X(12) VALUE ALL '-'.
       01 D-91 PIC X(12) VALUE ALL '-'.
       01 P-91 PIC 99 VALUE 1.
       01 N-91 PIC 99 VALUE 0.
       01 A-92 PIC X(6) VALUE 'B,C,C,'.
       01 B-92 PIC X(9) VALUE 'BABC,ABBC'.
       01 C-92 PIC X(12) VALUE ALL '-'.
       01 D-92 PIC X(12) VALUE ALL '-'.
       01 P-92 PIC 99 VALUE 1.
       01 N-92 PIC 99 VALUE 0.
       01 A-93 PIC X(10) VALUE ' CCA CCACB'.
       01 B-93 PIC X(6) VALUE ',,,C C'.
       01 C-93 PIC X(12) VALUE ALL '-'.
       01 D-93 PIC X(12) VALUE ALL '-'.
       01 P-93 PIC 99 VALUE 1.
       01 N-93 PIC 99 VALUE 0.
       01 A-94 PIC X(7) VALUE 'ACCCCB '.
       01 B-94 PIC X(7) VALUE 'B,BC ,A'.
       01 C-94 PIC X(12) VALUE ALL '-'.
       01 D-94 PIC X(12) VALUE ALL '-'.
       01 P-94 PIC 99 VALUE 1.
       01 N-94 PIC 99 VALUE 0.
       01 A-95 PIC X(4) VALUE 'CB,C'.
       01 B-95 PIC X(4) VALUE 'A AC'.
       01 C-95 PIC X(12) VALUE ALL '-'.
       01 D-95 PIC X(12) VALUE ALL '-'.
       01 P-95 PIC 99 VALUE 1.
       01 N-95 PIC 99 VALUE 0.
       01 A-96 PIC X(8) VALUE ' BCB BAA'.
       01 B-96 PIC X(9) VALUE ' ACB,BCC,'.
       01 C-96 PIC X(12) VALUE ALL '-'.
       01 D-96 PIC X(12) VALUE ALL '-'.
       01 P-96 PIC 99 VALUE 1.
       01 N-96 PIC 99 VALUE 0.
       01 A-97 PIC X(10) VALUE ',BCA,,C A '.
       01 B-97 PIC X(8) VALUE ',CB, ,AC'.
       01 C-97 PIC X(12) VALUE ALL '-'.
       01 D-97 PIC X(12) VALUE ALL '-'.
       01 P-97 PIC 99 VALUE 1.
       01 N-97 PIC 99 VALUE 0.
       01 A-98 PIC X(4) VALUE 'B ,C'.
       01 B-98 PIC X(6) VALUE ',C,, C'.
       01 C-98 PIC X(12) VALUE ALL '-'.
       01 D-98 PIC X(12) VALUE ALL '-'.
       01 P-98 PIC 99 VALUE 1.
       01 N-98 PIC 99 VALUE 0.
       01 A-99 PIC X(9) VALUE 'B,B CCBCA'.
       01 B-99 PIC X(10) VALUE 'C, A ,,BBB'.
       01 C-99 PIC X(12) VALUE ALL '-'.
       01 D-99 PIC X(12) VALUE ALL '-'.
       01 P-99 PIC 99 VALUE 1.
       01 N-99 PIC 99 VALUE 0.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KCHA02'.
      *TEST CHA0101
           STRING A-0 DELIMITED BY 'A'
           B-0 DELIMITED BY SIZE
           INTO C-0 WITH POINTER P-0
           ON OVERFLOW DISPLAY 'CHA0101 OV'
           END-STRING
           DISPLAY 'CHA0101 <' C-0 '> ' P-0.
      *TEST CHA0102
           STRING A-1 DELIMITED BY 'B'
           B-1 DELIMITED BY SPACE
           INTO C-1 WITH POINTER P-1
           ON OVERFLOW DISPLAY 'CHA0102 OV'
           END-STRING
           DISPLAY 'CHA0102 <' C-1 '> ' P-1.
      *TEST CHA0103
           INSPECT A-2 TALLYING N-2 FOR ALL 'B' AFTER INITIAL 'A'
           DISPLAY 'CHA0103 ' N-2.
      *TEST CHA0104
           STRING A-3 DELIMITED BY 'C'
           B-3 DELIMITED BY SPACE
           INTO C-3 WITH POINTER P-3
           ON OVERFLOW DISPLAY 'CHA0104 OV'
           END-STRING
           DISPLAY 'CHA0104 <' C-3 '> ' P-3.
      *TEST CHA0105
           INSPECT A-4 TALLYING N-4 FOR LEADING 'B' BEFORE INITIAL 'B'
           DISPLAY 'CHA0105 ' N-4.
      *TEST CHA0106
           INSPECT A-5 REPLACING LEADING 'B' BY 'Z'
           DISPLAY 'CHA0106 <' A-5 '>'.
      *TEST CHA0107
           MOVE A-6(8:1) TO C-6(2:4)
           DISPLAY 'CHA0107 <' C-6 '>'.
      *TEST CHA0108
           STRING A-7 DELIMITED BY 'A'
           B-7 DELIMITED BY SPACE
           INTO C-7 WITH POINTER P-7
           ON OVERFLOW DISPLAY 'CHA0108 OV'
           END-STRING
           DISPLAY 'CHA0108 <' C-7 '> ' P-7.
      *TEST CHA0109
           MOVE A-8(6:3) TO C-8(4:2)
           DISPLAY 'CHA0109 <' C-8 '>'.
      *TEST CHA0110
           INSPECT A-9 REPLACING ALL 'C' BY 'Z'
           DISPLAY 'CHA0110 <' A-9 '>'.
      *TEST CHA0111
           UNSTRING A-10 DELIMITED BY ALL 'B'
           INTO C-10 D-10 WITH POINTER P-10
           TALLYING IN N-10
           ON OVERFLOW DISPLAY 'CHA0111 OV'
           END-UNSTRING
           DISPLAY 'CHA0111 <' C-10 '><' D-10 '> ' P-10 N-10.
      *TEST CHA0112
           INSPECT A-11 REPLACING LEADING 'C' BY 'Z'
           DISPLAY 'CHA0112 <' A-11 '>'.
      *TEST CHA0113
           INSPECT A-12 TALLYING N-12 FOR ALL 'B'
           DISPLAY 'CHA0113 ' N-12.
      *TEST CHA0114
           UNSTRING A-13 DELIMITED BY ALL 'B'
           INTO C-13 D-13 WITH POINTER P-13
           TALLYING IN N-13
           ON OVERFLOW DISPLAY 'CHA0114 OV'
           END-UNSTRING
           DISPLAY 'CHA0114 <' C-13 '><' D-13 '> ' P-13 N-13.
      *TEST CHA0115
           MOVE A-14(2:4) TO C-14(3:5)
           DISPLAY 'CHA0115 <' C-14 '>'.
      *TEST CHA0116
           INSPECT A-15 TALLYING N-15 FOR LEADING 'A' BEFORE INITIAL 'B'
           DISPLAY 'CHA0116 ' N-15.
      *TEST CHA0117
           UNSTRING A-16 DELIMITED BY 'B'
           INTO C-16 D-16 WITH POINTER P-16
           TALLYING IN N-16
           ON OVERFLOW DISPLAY 'CHA0117 OV'
           END-UNSTRING
           DISPLAY 'CHA0117 <' C-16 '><' D-16 '> ' P-16 N-16.
      *TEST CHA0118
           INSPECT A-17 TALLYING N-17 FOR LEADING 'C' AFTER INITIAL 'A'
           DISPLAY 'CHA0118 ' N-17.
      *TEST CHA0119
           INSPECT A-18 REPLACING LEADING 'B' BY 'Z'
           DISPLAY 'CHA0119 <' A-18 '>'.
      *TEST CHA0120
           MOVE A-19(9:1) TO C-19(4:3)
           DISPLAY 'CHA0120 <' C-19 '>'.
      *TEST CHA0121
           INSPECT A-20 REPLACING ALL 'A' BY 'Z'
           DISPLAY 'CHA0121 <' A-20 '>'.
      *TEST CHA0122
           INSPECT A-21 TALLYING N-21 FOR ALL 'B'
           DISPLAY 'CHA0122 ' N-21.
      *TEST CHA0123
           STRING A-22 DELIMITED BY 'C'
           B-22 DELIMITED BY SIZE
           INTO C-22 WITH POINTER P-22
           ON OVERFLOW DISPLAY 'CHA0123 OV'
           END-STRING
           DISPLAY 'CHA0123 <' C-22 '> ' P-22.
      *TEST CHA0124
           UNSTRING A-23 DELIMITED BY 'C'
           INTO C-23 D-23 WITH POINTER P-23
           TALLYING IN N-23
           ON OVERFLOW DISPLAY 'CHA0124 OV'
           END-UNSTRING
           DISPLAY 'CHA0124 <' C-23 '><' D-23 '> ' P-23 N-23.
      *TEST CHA0125
           MOVE A-24(8:2) TO C-24(1:4)
           DISPLAY 'CHA0125 <' C-24 '>'.
      *TEST CHA0126
           STRING A-25 DELIMITED BY 'A'
           B-25 DELIMITED BY SPACE
           INTO C-25 WITH POINTER P-25
           ON OVERFLOW DISPLAY 'CHA0126 OV'
           END-STRING
           DISPLAY 'CHA0126 <' C-25 '> ' P-25.
      *TEST CHA0127
           STRING A-26 DELIMITED BY 'C'
           B-26 DELIMITED BY SIZE
           INTO C-26 WITH POINTER P-26
           ON OVERFLOW DISPLAY 'CHA0127 OV'
           END-STRING
           DISPLAY 'CHA0127 <' C-26 '> ' P-26.
      *TEST CHA0128
           MOVE A-27(1:1) TO C-27(4:1)
           DISPLAY 'CHA0128 <' C-27 '>'.
      *TEST CHA0129
           MOVE A-28(6:2) TO C-28(3:4)
           DISPLAY 'CHA0129 <' C-28 '>'.
      *TEST CHA0130
           STRING A-29 DELIMITED BY 'C'
           B-29 DELIMITED BY SPACE
           INTO C-29 WITH POINTER P-29
           ON OVERFLOW DISPLAY 'CHA0130 OV'
           END-STRING
           DISPLAY 'CHA0130 <' C-29 '> ' P-29.
      *TEST CHA0131
           UNSTRING A-30 DELIMITED BY ','
           INTO C-30 D-30 WITH POINTER P-30
           TALLYING IN N-30
           ON OVERFLOW DISPLAY 'CHA0131 OV'
           END-UNSTRING
           DISPLAY 'CHA0131 <' C-30 '><' D-30 '> ' P-30 N-30.
      *TEST CHA0132
           STRING A-31 DELIMITED BY 'C'
           B-31 DELIMITED BY SPACE
           INTO C-31 WITH POINTER P-31
           ON OVERFLOW DISPLAY 'CHA0132 OV'
           END-STRING
           DISPLAY 'CHA0132 <' C-31 '> ' P-31.
      *TEST CHA0133
           UNSTRING A-32 DELIMITED BY ','
           INTO C-32 D-32 WITH POINTER P-32
           TALLYING IN N-32
           ON OVERFLOW DISPLAY 'CHA0133 OV'
           END-UNSTRING
           DISPLAY 'CHA0133 <' C-32 '><' D-32 '> ' P-32 N-32.
      *TEST CHA0134
           UNSTRING A-33 DELIMITED BY ALL 'C'
           INTO C-33 D-33 WITH POINTER P-33
           TALLYING IN N-33
           ON OVERFLOW DISPLAY 'CHA0134 OV'
           END-UNSTRING
           DISPLAY 'CHA0134 <' C-33 '><' D-33 '> ' P-33 N-33.
      *TEST CHA0135
           STRING A-34 DELIMITED BY 'B'
           B-34 DELIMITED BY SPACE
           INTO C-34 WITH POINTER P-34
           ON OVERFLOW DISPLAY 'CHA0135 OV'
           END-STRING
           DISPLAY 'CHA0135 <' C-34 '> ' P-34.
      *TEST CHA0136
           STRING A-35 DELIMITED BY 'B'
           B-35 DELIMITED BY SPACE
           INTO C-35 WITH POINTER P-35
           ON OVERFLOW DISPLAY 'CHA0136 OV'
           END-STRING
           DISPLAY 'CHA0136 <' C-35 '> ' P-35.
      *TEST CHA0137
           INSPECT A-36 TALLYING N-36 FOR LEADING 'C' AFTER INITIAL 'A'
           DISPLAY 'CHA0137 ' N-36.
      *TEST CHA0138
           INSPECT A-37 REPLACING ALL 'C' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0138 <' A-37 '>'.
      *TEST CHA0139
           INSPECT A-38 TALLYING N-38 FOR ALL 'B' BEFORE INITIAL 'B'
           DISPLAY 'CHA0139 ' N-38.
      *TEST CHA0140
           UNSTRING A-39 DELIMITED BY 'C'
           INTO C-39 D-39 WITH POINTER P-39
           TALLYING IN N-39
           ON OVERFLOW DISPLAY 'CHA0140 OV'
           END-UNSTRING
           DISPLAY 'CHA0140 <' C-39 '><' D-39 '> ' P-39 N-39.
      *TEST CHA0141
           INSPECT A-40 TALLYING N-40 FOR LEADING 'B' BEFORE INITIAL 'B'
           DISPLAY 'CHA0141 ' N-40.
      *TEST CHA0142
           INSPECT A-41 TALLYING N-41 FOR LEADING 'A' AFTER INITIAL 'A'
           DISPLAY 'CHA0142 ' N-41.
      *TEST CHA0143
           MOVE A-42(2:3) TO C-42(2:1)
           DISPLAY 'CHA0143 <' C-42 '>'.
      *TEST CHA0144
           INSPECT A-43 REPLACING FIRST 'C' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0144 <' A-43 '>'.
      *TEST CHA0145
           INSPECT A-44 REPLACING ALL 'B' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0145 <' A-44 '>'.
      *TEST CHA0146
           INSPECT A-45 TALLYING N-45 FOR ALL 'C' AFTER INITIAL 'A'
           DISPLAY 'CHA0146 ' N-45.
      *TEST CHA0147
           MOVE A-46(2:1) TO C-46(4:1)
           DISPLAY 'CHA0147 <' C-46 '>'.
      *TEST CHA0148
           INSPECT A-47 TALLYING N-47 FOR ALL 'A'
           DISPLAY 'CHA0148 ' N-47.
      *TEST CHA0149
           MOVE A-48(1:7) TO C-48(2:6)
           DISPLAY 'CHA0149 <' C-48 '>'.
      *TEST CHA0150
           STRING A-49 DELIMITED BY 'B'
           B-49 DELIMITED BY SPACE
           INTO C-49 WITH POINTER P-49
           ON OVERFLOW DISPLAY 'CHA0150 OV'
           END-STRING
           DISPLAY 'CHA0150 <' C-49 '> ' P-49.
      *TEST CHA0151
           INSPECT A-50 REPLACING ALL 'C' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0151 <' A-50 '>'.
      *TEST CHA0152
           INSPECT A-51 TALLYING N-51 FOR ALL 'C'
           DISPLAY 'CHA0152 ' N-51.
      *TEST CHA0153
           MOVE A-52(5:2) TO C-52(2:5)
           DISPLAY 'CHA0153 <' C-52 '>'.
      *TEST CHA0154
           INSPECT A-53 TALLYING N-53 FOR LEADING 'A'
           DISPLAY 'CHA0154 ' N-53.
      *TEST CHA0155
           STRING A-54 DELIMITED BY 'A'
           B-54 DELIMITED BY SPACE
           INTO C-54 WITH POINTER P-54
           ON OVERFLOW DISPLAY 'CHA0155 OV'
           END-STRING
           DISPLAY 'CHA0155 <' C-54 '> ' P-54.
      *TEST CHA0156
           INSPECT A-55 TALLYING N-55 FOR ALL 'B'
           DISPLAY 'CHA0156 ' N-55.
      *TEST CHA0157
           INSPECT A-56 REPLACING LEADING 'C' BY 'Z'
           DISPLAY 'CHA0157 <' A-56 '>'.
      *TEST CHA0158
           INSPECT A-57 TALLYING N-57 FOR ALL 'C' BEFORE INITIAL 'B'
           DISPLAY 'CHA0158 ' N-57.
      *TEST CHA0159
           INSPECT A-58 REPLACING ALL 'B' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0159 <' A-58 '>'.
      *TEST CHA0160
           INSPECT A-59 TALLYING N-59 FOR LEADING 'B' AFTER INITIAL 'A'
           DISPLAY 'CHA0160 ' N-59.
      *TEST CHA0161
           UNSTRING A-60 DELIMITED BY ','
           INTO C-60 D-60 WITH POINTER P-60
           TALLYING IN N-60
           ON OVERFLOW DISPLAY 'CHA0161 OV'
           END-UNSTRING
           DISPLAY 'CHA0161 <' C-60 '><' D-60 '> ' P-60 N-60.
      *TEST CHA0162
           STRING A-61 DELIMITED BY 'A'
           B-61 DELIMITED BY SPACE
           INTO C-61 WITH POINTER P-61
           ON OVERFLOW DISPLAY 'CHA0162 OV'
           END-STRING
           DISPLAY 'CHA0162 <' C-61 '> ' P-61.
      *TEST CHA0163
           STRING A-62 DELIMITED BY 'C'
           B-62 DELIMITED BY SPACE
           INTO C-62 WITH POINTER P-62
           ON OVERFLOW DISPLAY 'CHA0163 OV'
           END-STRING
           DISPLAY 'CHA0163 <' C-62 '> ' P-62.
      *TEST CHA0164
           UNSTRING A-63 DELIMITED BY ','
           INTO C-63 D-63 WITH POINTER P-63
           TALLYING IN N-63
           ON OVERFLOW DISPLAY 'CHA0164 OV'
           END-UNSTRING
           DISPLAY 'CHA0164 <' C-63 '><' D-63 '> ' P-63 N-63.
      *TEST CHA0165
           UNSTRING A-64 DELIMITED BY 'A'
           INTO C-64 D-64 WITH POINTER P-64
           TALLYING IN N-64
           ON OVERFLOW DISPLAY 'CHA0165 OV'
           END-UNSTRING
           DISPLAY 'CHA0165 <' C-64 '><' D-64 '> ' P-64 N-64.
      *TEST CHA0166
           INSPECT A-65 TALLYING N-65 FOR LEADING 'A'
           DISPLAY 'CHA0166 ' N-65.
      *TEST CHA0167
           INSPECT A-66 TALLYING N-66 FOR ALL 'B'
           DISPLAY 'CHA0167 ' N-66.
      *TEST CHA0168
           MOVE A-67(3:5) TO C-67(2:6)
           DISPLAY 'CHA0168 <' C-67 '>'.
      *TEST CHA0169
           UNSTRING A-68 DELIMITED BY ALL 'B'
           INTO C-68 D-68 WITH POINTER P-68
           TALLYING IN N-68
           ON OVERFLOW DISPLAY 'CHA0169 OV'
           END-UNSTRING
           DISPLAY 'CHA0169 <' C-68 '><' D-68 '> ' P-68 N-68.
      *TEST CHA0170
           MOVE A-69(2:2) TO C-69(1:6)
           DISPLAY 'CHA0170 <' C-69 '>'.
      *TEST CHA0171
           INSPECT A-70 TALLYING N-70 FOR LEADING 'B'
           DISPLAY 'CHA0171 ' N-70.
      *TEST CHA0172
           UNSTRING A-71 DELIMITED BY 'A'
           INTO C-71 D-71 WITH POINTER P-71
           TALLYING IN N-71
           ON OVERFLOW DISPLAY 'CHA0172 OV'
           END-UNSTRING
           DISPLAY 'CHA0172 <' C-71 '><' D-71 '> ' P-71 N-71.
      *TEST CHA0173
           UNSTRING A-72 DELIMITED BY ALL 'A'
           INTO C-72 D-72 WITH POINTER P-72
           TALLYING IN N-72
           ON OVERFLOW DISPLAY 'CHA0173 OV'
           END-UNSTRING
           DISPLAY 'CHA0173 <' C-72 '><' D-72 '> ' P-72 N-72.
      *TEST CHA0174
           UNSTRING A-73 DELIMITED BY ALL 'C'
           INTO C-73 D-73 WITH POINTER P-73
           TALLYING IN N-73
           ON OVERFLOW DISPLAY 'CHA0174 OV'
           END-UNSTRING
           DISPLAY 'CHA0174 <' C-73 '><' D-73 '> ' P-73 N-73.
      *TEST CHA0175
           MOVE A-74(7:1) TO C-74(1:2)
           DISPLAY 'CHA0175 <' C-74 '>'.
      *TEST CHA0176
           MOVE A-75(9:1) TO C-75(4:1)
           DISPLAY 'CHA0176 <' C-75 '>'.
      *TEST CHA0177
           MOVE A-76(3:3) TO C-76(1:4)
           DISPLAY 'CHA0177 <' C-76 '>'.
      *TEST CHA0178
           INSPECT A-77 REPLACING FIRST 'C' BY 'Z'
           DISPLAY 'CHA0178 <' A-77 '>'.
      *TEST CHA0179
           INSPECT A-78 REPLACING FIRST 'C' BY 'Z'
           DISPLAY 'CHA0179 <' A-78 '>'.
      *TEST CHA0180
           INSPECT A-79 TALLYING N-79 FOR LEADING 'B'
           DISPLAY 'CHA0180 ' N-79.
      *TEST CHA0181
           INSPECT A-80 REPLACING LEADING 'B' BY 'Z'
           DISPLAY 'CHA0181 <' A-80 '>'.
      *TEST CHA0182
           MOVE A-81(4:1) TO C-81(1:3)
           DISPLAY 'CHA0182 <' C-81 '>'.
      *TEST CHA0183
           STRING A-82 DELIMITED BY 'A'
           B-82 DELIMITED BY SPACE
           INTO C-82 WITH POINTER P-82
           ON OVERFLOW DISPLAY 'CHA0183 OV'
           END-STRING
           DISPLAY 'CHA0183 <' C-82 '> ' P-82.
      *TEST CHA0184
           UNSTRING A-83 DELIMITED BY 'B'
           INTO C-83 D-83 WITH POINTER P-83
           TALLYING IN N-83
           ON OVERFLOW DISPLAY 'CHA0184 OV'
           END-UNSTRING
           DISPLAY 'CHA0184 <' C-83 '><' D-83 '> ' P-83 N-83.
      *TEST CHA0185
           MOVE A-84(7:1) TO C-84(3:3)
           DISPLAY 'CHA0185 <' C-84 '>'.
      *TEST CHA0186
           INSPECT A-85 TALLYING N-85 FOR ALL 'B' BEFORE INITIAL 'B'
           DISPLAY 'CHA0186 ' N-85.
      *TEST CHA0187
           INSPECT A-86 REPLACING FIRST 'C' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0187 <' A-86 '>'.
      *TEST CHA0188
           INSPECT A-87 TALLYING N-87 FOR ALL 'B' BEFORE INITIAL 'B'
           DISPLAY 'CHA0188 ' N-87.
      *TEST CHA0189
           INSPECT A-88 REPLACING ALL 'B' BY 'Z'
           DISPLAY 'CHA0189 <' A-88 '>'.
      *TEST CHA0190
           STRING A-89 DELIMITED BY 'A'
           B-89 DELIMITED BY SIZE
           INTO C-89 WITH POINTER P-89
           ON OVERFLOW DISPLAY 'CHA0190 OV'
           END-STRING
           DISPLAY 'CHA0190 <' C-89 '> ' P-89.
      *TEST CHA0191
           INSPECT A-90 TALLYING N-90 FOR LEADING 'C' AFTER INITIAL 'A'
           DISPLAY 'CHA0191 ' N-90.
      *TEST CHA0192
           UNSTRING A-91 DELIMITED BY 'A'
           INTO C-91 D-91 WITH POINTER P-91
           TALLYING IN N-91
           ON OVERFLOW DISPLAY 'CHA0192 OV'
           END-UNSTRING
           DISPLAY 'CHA0192 <' C-91 '><' D-91 '> ' P-91 N-91.
      *TEST CHA0193
           UNSTRING A-92 DELIMITED BY ALL 'B'
           INTO C-92 D-92 WITH POINTER P-92
           TALLYING IN N-92
           ON OVERFLOW DISPLAY 'CHA0193 OV'
           END-UNSTRING
           DISPLAY 'CHA0193 <' C-92 '><' D-92 '> ' P-92 N-92.
      *TEST CHA0194
           INSPECT A-93 REPLACING ALL 'C' BY 'Z'
           DISPLAY 'CHA0194 <' A-93 '>'.
      *TEST CHA0195
           UNSTRING A-94 DELIMITED BY ALL 'A'
           INTO C-94 D-94 WITH POINTER P-94
           TALLYING IN N-94
           ON OVERFLOW DISPLAY 'CHA0195 OV'
           END-UNSTRING
           DISPLAY 'CHA0195 <' C-94 '><' D-94 '> ' P-94 N-94.
      *TEST CHA0196
           STRING A-95 DELIMITED BY 'A'
           B-95 DELIMITED BY SPACE
           INTO C-95 WITH POINTER P-95
           ON OVERFLOW DISPLAY 'CHA0196 OV'
           END-STRING
           DISPLAY 'CHA0196 <' C-95 '> ' P-95.
      *TEST CHA0197
           INSPECT A-96 REPLACING FIRST 'B' BY 'Z'
           DISPLAY 'CHA0197 <' A-96 '>'.
      *TEST CHA0198
           UNSTRING A-97 DELIMITED BY 'A'
           INTO C-97 D-97 WITH POINTER P-97
           TALLYING IN N-97
           ON OVERFLOW DISPLAY 'CHA0198 OV'
           END-UNSTRING
           DISPLAY 'CHA0198 <' C-97 '><' D-97 '> ' P-97 N-97.
      *TEST CHA0199
           MOVE A-98(2:3) TO C-98(1:4)
           DISPLAY 'CHA0199 <' C-98 '>'.
      *TEST CHA0200
           INSPECT A-99 TALLYING N-99 FOR LEADING 'B' BEFORE INITIAL 'B'
           DISPLAY 'CHA0200 ' N-99.
      *ENDTESTS
           DISPLAY '*END KCHA02'
           STOP RUN.
