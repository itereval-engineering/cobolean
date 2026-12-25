       IDENTIFICATION DIVISION.
       PROGRAM-ID. KCHA01.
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
       01 A-0 PIC X(10) VALUE 'BABBC  A C'.
       01 B-0 PIC X(5) VALUE 'AAAC '.
       01 C-0 PIC X(12) VALUE ALL '-'.
       01 D-0 PIC X(12) VALUE ALL '-'.
       01 P-0 PIC 99 VALUE 1.
       01 N-0 PIC 99 VALUE 0.
       01 A-1 PIC X(5) VALUE 'C ,,C'.
       01 B-1 PIC X(4) VALUE 'BB, '.
       01 C-1 PIC X(12) VALUE ALL '-'.
       01 D-1 PIC X(12) VALUE ALL '-'.
       01 P-1 PIC 99 VALUE 1.
       01 N-1 PIC 99 VALUE 0.
       01 A-2 PIC X(4) VALUE ' A B'.
       01 B-2 PIC X(4) VALUE ', AC'.
       01 C-2 PIC X(12) VALUE ALL '-'.
       01 D-2 PIC X(12) VALUE ALL '-'.
       01 P-2 PIC 99 VALUE 1.
       01 N-2 PIC 99 VALUE 0.
       01 A-3 PIC X(4) VALUE ',ABA'.
       01 B-3 PIC X(5) VALUE 'BABCA'.
       01 C-3 PIC X(12) VALUE ALL '-'.
       01 D-3 PIC X(12) VALUE ALL '-'.
       01 P-3 PIC 99 VALUE 1.
       01 N-3 PIC 99 VALUE 0.
       01 A-4 PIC X(7) VALUE 'B,A BC '.
       01 B-4 PIC X(5) VALUE 'BABCB'.
       01 C-4 PIC X(12) VALUE ALL '-'.
       01 D-4 PIC X(12) VALUE ALL '-'.
       01 P-4 PIC 99 VALUE 1.
       01 N-4 PIC 99 VALUE 0.
       01 A-5 PIC X(6) VALUE ',,B,BC'.
       01 B-5 PIC X(8) VALUE 'C ,,CB,B'.
       01 C-5 PIC X(12) VALUE ALL '-'.
       01 D-5 PIC X(12) VALUE ALL '-'.
       01 P-5 PIC 99 VALUE 1.
       01 N-5 PIC 99 VALUE 0.
       01 A-6 PIC X(8) VALUE '  ABBCA,'.
       01 B-6 PIC X(7) VALUE 'ABBAABB'.
       01 C-6 PIC X(12) VALUE ALL '-'.
       01 D-6 PIC X(12) VALUE ALL '-'.
       01 P-6 PIC 99 VALUE 1.
       01 N-6 PIC 99 VALUE 0.
       01 A-7 PIC X(8) VALUE ',CB,A,A '.
       01 B-7 PIC X(9) VALUE ',BC   ,,A'.
       01 C-7 PIC X(12) VALUE ALL '-'.
       01 D-7 PIC X(12) VALUE ALL '-'.
       01 P-7 PIC 99 VALUE 1.
       01 N-7 PIC 99 VALUE 0.
       01 A-8 PIC X(10) VALUE 'AB  BBC  B'.
       01 B-8 PIC X(6) VALUE ' , ,,A'.
       01 C-8 PIC X(12) VALUE ALL '-'.
       01 D-8 PIC X(12) VALUE ALL '-'.
       01 P-8 PIC 99 VALUE 1.
       01 N-8 PIC 99 VALUE 0.
       01 A-9 PIC X(9) VALUE ',CACABC,B'.
       01 B-9 PIC X(5) VALUE ',,, C'.
       01 C-9 PIC X(12) VALUE ALL '-'.
       01 D-9 PIC X(12) VALUE ALL '-'.
       01 P-9 PIC 99 VALUE 1.
       01 N-9 PIC 99 VALUE 0.
       01 A-10 PIC X(8) VALUE ', , ,,AB'.
       01 B-10 PIC X(8) VALUE ',B,BABBC'.
       01 C-10 PIC X(12) VALUE ALL '-'.
       01 D-10 PIC X(12) VALUE ALL '-'.
       01 P-10 PIC 99 VALUE 1.
       01 N-10 PIC 99 VALUE 0.
       01 A-11 PIC X(10) VALUE ',B,B,B,,BA'.
       01 B-11 PIC X(8) VALUE 'BBBBABCB'.
       01 C-11 PIC X(12) VALUE ALL '-'.
       01 D-11 PIC X(12) VALUE ALL '-'.
       01 P-11 PIC 99 VALUE 1.
       01 N-11 PIC 99 VALUE 0.
       01 A-12 PIC X(10) VALUE 'A,BB,    B'.
       01 B-12 PIC X(10) VALUE 'BA CB     '.
       01 C-12 PIC X(12) VALUE ALL '-'.
       01 D-12 PIC X(12) VALUE ALL '-'.
       01 P-12 PIC 99 VALUE 1.
       01 N-12 PIC 99 VALUE 0.
       01 A-13 PIC X(10) VALUE 'BB, ACAB,C'.
       01 B-13 PIC X(5) VALUE ',B CA'.
       01 C-13 PIC X(12) VALUE ALL '-'.
       01 D-13 PIC X(12) VALUE ALL '-'.
       01 P-13 PIC 99 VALUE 1.
       01 N-13 PIC 99 VALUE 0.
       01 A-14 PIC X(7) VALUE 'AA,A, B'.
       01 B-14 PIC X(8) VALUE 'B ,,CA,A'.
       01 C-14 PIC X(12) VALUE ALL '-'.
       01 D-14 PIC X(12) VALUE ALL '-'.
       01 P-14 PIC 99 VALUE 1.
       01 N-14 PIC 99 VALUE 0.
       01 A-15 PIC X(9) VALUE 'AACACC   '.
       01 B-15 PIC X(10) VALUE ',B   CABC '.
       01 C-15 PIC X(12) VALUE ALL '-'.
       01 D-15 PIC X(12) VALUE ALL '-'.
       01 P-15 PIC 99 VALUE 1.
       01 N-15 PIC 99 VALUE 0.
       01 A-16 PIC X(4) VALUE ' ,  '.
       01 B-16 PIC X(9) VALUE ',BAAB BC,'.
       01 C-16 PIC X(12) VALUE ALL '-'.
       01 D-16 PIC X(12) VALUE ALL '-'.
       01 P-16 PIC 99 VALUE 1.
       01 N-16 PIC 99 VALUE 0.
       01 A-17 PIC X(6) VALUE 'B  AAC'.
       01 B-17 PIC X(4) VALUE ',ACB'.
       01 C-17 PIC X(12) VALUE ALL '-'.
       01 D-17 PIC X(12) VALUE ALL '-'.
       01 P-17 PIC 99 VALUE 1.
       01 N-17 PIC 99 VALUE 0.
       01 A-18 PIC X(4) VALUE ', AA'.
       01 B-18 PIC X(4) VALUE 'C B,'.
       01 C-18 PIC X(12) VALUE ALL '-'.
       01 D-18 PIC X(12) VALUE ALL '-'.
       01 P-18 PIC 99 VALUE 1.
       01 N-18 PIC 99 VALUE 0.
       01 A-19 PIC X(9) VALUE 'A,B  CC  '.
       01 B-19 PIC X(5) VALUE 'ABCA,'.
       01 C-19 PIC X(12) VALUE ALL '-'.
       01 D-19 PIC X(12) VALUE ALL '-'.
       01 P-19 PIC 99 VALUE 1.
       01 N-19 PIC 99 VALUE 0.
       01 A-20 PIC X(5) VALUE 'C, , '.
       01 B-20 PIC X(6) VALUE ' BB CC'.
       01 C-20 PIC X(12) VALUE ALL '-'.
       01 D-20 PIC X(12) VALUE ALL '-'.
       01 P-20 PIC 99 VALUE 1.
       01 N-20 PIC 99 VALUE 0.
       01 A-21 PIC X(4) VALUE ',B,C'.
       01 B-21 PIC X(8) VALUE 'A,,BBAAA'.
       01 C-21 PIC X(12) VALUE ALL '-'.
       01 D-21 PIC X(12) VALUE ALL '-'.
       01 P-21 PIC 99 VALUE 1.
       01 N-21 PIC 99 VALUE 0.
       01 A-22 PIC X(7) VALUE 'CBBBCAA'.
       01 B-22 PIC X(10) VALUE ',B AA AB,B'.
       01 C-22 PIC X(12) VALUE ALL '-'.
       01 D-22 PIC X(12) VALUE ALL '-'.
       01 P-22 PIC 99 VALUE 1.
       01 N-22 PIC 99 VALUE 0.
       01 A-23 PIC X(4) VALUE 'B  A'.
       01 B-23 PIC X(9) VALUE 'BA BAAACA'.
       01 C-23 PIC X(12) VALUE ALL '-'.
       01 D-23 PIC X(12) VALUE ALL '-'.
       01 P-23 PIC 99 VALUE 1.
       01 N-23 PIC 99 VALUE 0.
       01 A-24 PIC X(5) VALUE ',AA,,'.
       01 B-24 PIC X(6) VALUE 'AA ABA'.
       01 C-24 PIC X(12) VALUE ALL '-'.
       01 D-24 PIC X(12) VALUE ALL '-'.
       01 P-24 PIC 99 VALUE 1.
       01 N-24 PIC 99 VALUE 0.
       01 A-25 PIC X(6) VALUE 'ABBA A'.
       01 B-25 PIC X(8) VALUE '  B C,C '.
       01 C-25 PIC X(12) VALUE ALL '-'.
       01 D-25 PIC X(12) VALUE ALL '-'.
       01 P-25 PIC 99 VALUE 1.
       01 N-25 PIC 99 VALUE 0.
       01 A-26 PIC X(9) VALUE 'BBBB,ACBC'.
       01 B-26 PIC X(8) VALUE ' CCBC,C '.
       01 C-26 PIC X(12) VALUE ALL '-'.
       01 D-26 PIC X(12) VALUE ALL '-'.
       01 P-26 PIC 99 VALUE 1.
       01 N-26 PIC 99 VALUE 0.
       01 A-27 PIC X(7) VALUE 'CB, A C'.
       01 B-27 PIC X(5) VALUE 'BA,B '.
       01 C-27 PIC X(12) VALUE ALL '-'.
       01 D-27 PIC X(12) VALUE ALL '-'.
       01 P-27 PIC 99 VALUE 1.
       01 N-27 PIC 99 VALUE 0.
       01 A-28 PIC X(9) VALUE ',CCA, AC,'.
       01 B-28 PIC X(4) VALUE 'BC,B'.
       01 C-28 PIC X(12) VALUE ALL '-'.
       01 D-28 PIC X(12) VALUE ALL '-'.
       01 P-28 PIC 99 VALUE 1.
       01 N-28 PIC 99 VALUE 0.
       01 A-29 PIC X(5) VALUE 'C B, '.
       01 B-29 PIC X(7) VALUE 'CA,,BAA'.
       01 C-29 PIC X(12) VALUE ALL '-'.
       01 D-29 PIC X(12) VALUE ALL '-'.
       01 P-29 PIC 99 VALUE 1.
       01 N-29 PIC 99 VALUE 0.
       01 A-30 PIC X(6) VALUE 'CBB , '.
       01 B-30 PIC X(6) VALUE 'AA,BBB'.
       01 C-30 PIC X(12) VALUE ALL '-'.
       01 D-30 PIC X(12) VALUE ALL '-'.
       01 P-30 PIC 99 VALUE 1.
       01 N-30 PIC 99 VALUE 0.
       01 A-31 PIC X(7) VALUE ' ,, C,B'.
       01 B-31 PIC X(10) VALUE ' ,AA ,,CAA'.
       01 C-31 PIC X(12) VALUE ALL '-'.
       01 D-31 PIC X(12) VALUE ALL '-'.
       01 P-31 PIC 99 VALUE 1.
       01 N-31 PIC 99 VALUE 0.
       01 A-32 PIC X(5) VALUE ' BCB,'.
       01 B-32 PIC X(4) VALUE 'CAAA'.
       01 C-32 PIC X(12) VALUE ALL '-'.
       01 D-32 PIC X(12) VALUE ALL '-'.
       01 P-32 PIC 99 VALUE 1.
       01 N-32 PIC 99 VALUE 0.
       01 A-33 PIC X(9) VALUE 'AC ,, BAB'.
       01 B-33 PIC X(4) VALUE 'CACA'.
       01 C-33 PIC X(12) VALUE ALL '-'.
       01 D-33 PIC X(12) VALUE ALL '-'.
       01 P-33 PIC 99 VALUE 1.
       01 N-33 PIC 99 VALUE 0.
       01 A-34 PIC X(5) VALUE 'CAB  '.
       01 B-34 PIC X(8) VALUE 'B AAAA C'.
       01 C-34 PIC X(12) VALUE ALL '-'.
       01 D-34 PIC X(12) VALUE ALL '-'.
       01 P-34 PIC 99 VALUE 1.
       01 N-34 PIC 99 VALUE 0.
       01 A-35 PIC X(6) VALUE 'ACA A,'.
       01 B-35 PIC X(7) VALUE ',AA  AB'.
       01 C-35 PIC X(12) VALUE ALL '-'.
       01 D-35 PIC X(12) VALUE ALL '-'.
       01 P-35 PIC 99 VALUE 1.
       01 N-35 PIC 99 VALUE 0.
       01 A-36 PIC X(6) VALUE 'A,CA  '.
       01 B-36 PIC X(4) VALUE 'A   '.
       01 C-36 PIC X(12) VALUE ALL '-'.
       01 D-36 PIC X(12) VALUE ALL '-'.
       01 P-36 PIC 99 VALUE 1.
       01 N-36 PIC 99 VALUE 0.
       01 A-37 PIC X(9) VALUE 'AB, , B A'.
       01 B-37 PIC X(6) VALUE ' B,CB '.
       01 C-37 PIC X(12) VALUE ALL '-'.
       01 D-37 PIC X(12) VALUE ALL '-'.
       01 P-37 PIC 99 VALUE 1.
       01 N-37 PIC 99 VALUE 0.
       01 A-38 PIC X(10) VALUE 'C,,, ,BC,,'.
       01 B-38 PIC X(9) VALUE 'BBBBC, ,,'.
       01 C-38 PIC X(12) VALUE ALL '-'.
       01 D-38 PIC X(12) VALUE ALL '-'.
       01 P-38 PIC 99 VALUE 1.
       01 N-38 PIC 99 VALUE 0.
       01 A-39 PIC X(5) VALUE ',CB,C'.
       01 B-39 PIC X(9) VALUE 'AC B A CA'.
       01 C-39 PIC X(12) VALUE ALL '-'.
       01 D-39 PIC X(12) VALUE ALL '-'.
       01 P-39 PIC 99 VALUE 1.
       01 N-39 PIC 99 VALUE 0.
       01 A-40 PIC X(9) VALUE 'C A,,,BBC'.
       01 B-40 PIC X(5) VALUE ' ,ABC'.
       01 C-40 PIC X(12) VALUE ALL '-'.
       01 D-40 PIC X(12) VALUE ALL '-'.
       01 P-40 PIC 99 VALUE 1.
       01 N-40 PIC 99 VALUE 0.
       01 A-41 PIC X(9) VALUE '  AB, ,,B'.
       01 B-41 PIC X(7) VALUE ',C  BB '.
       01 C-41 PIC X(12) VALUE ALL '-'.
       01 D-41 PIC X(12) VALUE ALL '-'.
       01 P-41 PIC 99 VALUE 1.
       01 N-41 PIC 99 VALUE 0.
       01 A-42 PIC X(4) VALUE ' C,A'.
       01 B-42 PIC X(7) VALUE ' AA  A,'.
       01 C-42 PIC X(12) VALUE ALL '-'.
       01 D-42 PIC X(12) VALUE ALL '-'.
       01 P-42 PIC 99 VALUE 1.
       01 N-42 PIC 99 VALUE 0.
       01 A-43 PIC X(9) VALUE 'ABBAACC  '.
       01 B-43 PIC X(8) VALUE ' C,,,BB,'.
       01 C-43 PIC X(12) VALUE ALL '-'.
       01 D-43 PIC X(12) VALUE ALL '-'.
       01 P-43 PIC 99 VALUE 1.
       01 N-43 PIC 99 VALUE 0.
       01 A-44 PIC X(9) VALUE ' A  ,CAC '.
       01 B-44 PIC X(7) VALUE 'C,,BCCB'.
       01 C-44 PIC X(12) VALUE ALL '-'.
       01 D-44 PIC X(12) VALUE ALL '-'.
       01 P-44 PIC 99 VALUE 1.
       01 N-44 PIC 99 VALUE 0.
       01 A-45 PIC X(8) VALUE ',,BB CC,'.
       01 B-45 PIC X(4) VALUE ' CBC'.
       01 C-45 PIC X(12) VALUE ALL '-'.
       01 D-45 PIC X(12) VALUE ALL '-'.
       01 P-45 PIC 99 VALUE 1.
       01 N-45 PIC 99 VALUE 0.
       01 A-46 PIC X(10) VALUE 'B,BCB   C '.
       01 B-46 PIC X(4) VALUE 'CAAB'.
       01 C-46 PIC X(12) VALUE ALL '-'.
       01 D-46 PIC X(12) VALUE ALL '-'.
       01 P-46 PIC 99 VALUE 1.
       01 N-46 PIC 99 VALUE 0.
       01 A-47 PIC X(9) VALUE ' A  C,  B'.
       01 B-47 PIC X(5) VALUE ' CBCC'.
       01 C-47 PIC X(12) VALUE ALL '-'.
       01 D-47 PIC X(12) VALUE ALL '-'.
       01 P-47 PIC 99 VALUE 1.
       01 N-47 PIC 99 VALUE 0.
       01 A-48 PIC X(6) VALUE '  B, ,'.
       01 B-48 PIC X(8) VALUE ',A,CAB C'.
       01 C-48 PIC X(12) VALUE ALL '-'.
       01 D-48 PIC X(12) VALUE ALL '-'.
       01 P-48 PIC 99 VALUE 1.
       01 N-48 PIC 99 VALUE 0.
       01 A-49 PIC X(8) VALUE 'CA B, CB'.
       01 B-49 PIC X(5) VALUE 'B CBC'.
       01 C-49 PIC X(12) VALUE ALL '-'.
       01 D-49 PIC X(12) VALUE ALL '-'.
       01 P-49 PIC 99 VALUE 1.
       01 N-49 PIC 99 VALUE 0.
       01 A-50 PIC X(4) VALUE 'AB  '.
       01 B-50 PIC X(5) VALUE 'CBCC '.
       01 C-50 PIC X(12) VALUE ALL '-'.
       01 D-50 PIC X(12) VALUE ALL '-'.
       01 P-50 PIC 99 VALUE 1.
       01 N-50 PIC 99 VALUE 0.
       01 A-51 PIC X(7) VALUE '  BA,AB'.
       01 B-51 PIC X(4) VALUE 'CB B'.
       01 C-51 PIC X(12) VALUE ALL '-'.
       01 D-51 PIC X(12) VALUE ALL '-'.
       01 P-51 PIC 99 VALUE 1.
       01 N-51 PIC 99 VALUE 0.
       01 A-52 PIC X(9) VALUE ',A CCACBA'.
       01 B-52 PIC X(9) VALUE 'CB,,,AA A'.
       01 C-52 PIC X(12) VALUE ALL '-'.
       01 D-52 PIC X(12) VALUE ALL '-'.
       01 P-52 PIC 99 VALUE 1.
       01 N-52 PIC 99 VALUE 0.
       01 A-53 PIC X(6) VALUE 'B CB B'.
       01 B-53 PIC X(5) VALUE 'A,BA '.
       01 C-53 PIC X(12) VALUE ALL '-'.
       01 D-53 PIC X(12) VALUE ALL '-'.
       01 P-53 PIC 99 VALUE 1.
       01 N-53 PIC 99 VALUE 0.
       01 A-54 PIC X(6) VALUE ',,BC,C'.
       01 B-54 PIC X(5) VALUE ', B, '.
       01 C-54 PIC X(12) VALUE ALL '-'.
       01 D-54 PIC X(12) VALUE ALL '-'.
       01 P-54 PIC 99 VALUE 1.
       01 N-54 PIC 99 VALUE 0.
       01 A-55 PIC X(9) VALUE ' ,AC,CAB '.
       01 B-55 PIC X(9) VALUE 'A AC,,AB,'.
       01 C-55 PIC X(12) VALUE ALL '-'.
       01 D-55 PIC X(12) VALUE ALL '-'.
       01 P-55 PIC 99 VALUE 1.
       01 N-55 PIC 99 VALUE 0.
       01 A-56 PIC X(10) VALUE 'AB,BAA   B'.
       01 B-56 PIC X(9) VALUE ' ,B, C,CA'.
       01 C-56 PIC X(12) VALUE ALL '-'.
       01 D-56 PIC X(12) VALUE ALL '-'.
       01 P-56 PIC 99 VALUE 1.
       01 N-56 PIC 99 VALUE 0.
       01 A-57 PIC X(8) VALUE ',C, AAAC'.
       01 B-57 PIC X(7) VALUE ', A A B'.
       01 C-57 PIC X(12) VALUE ALL '-'.
       01 D-57 PIC X(12) VALUE ALL '-'.
       01 P-57 PIC 99 VALUE 1.
       01 N-57 PIC 99 VALUE 0.
       01 A-58 PIC X(4) VALUE 'A,A '.
       01 B-58 PIC X(10) VALUE ',,C AAAB B'.
       01 C-58 PIC X(12) VALUE ALL '-'.
       01 D-58 PIC X(12) VALUE ALL '-'.
       01 P-58 PIC 99 VALUE 1.
       01 N-58 PIC 99 VALUE 0.
       01 A-59 PIC X(8) VALUE 'B ,AC  A'.
       01 B-59 PIC X(10) VALUE ' C,B  ABA,'.
       01 C-59 PIC X(12) VALUE ALL '-'.
       01 D-59 PIC X(12) VALUE ALL '-'.
       01 P-59 PIC 99 VALUE 1.
       01 N-59 PIC 99 VALUE 0.
       01 A-60 PIC X(9) VALUE 'BBB ,AAC,'.
       01 B-60 PIC X(8) VALUE 'A,BAC ,,'.
       01 C-60 PIC X(12) VALUE ALL '-'.
       01 D-60 PIC X(12) VALUE ALL '-'.
       01 P-60 PIC 99 VALUE 1.
       01 N-60 PIC 99 VALUE 0.
       01 A-61 PIC X(8) VALUE 'B  ,,A,,'.
       01 B-61 PIC X(4) VALUE ' C, '.
       01 C-61 PIC X(12) VALUE ALL '-'.
       01 D-61 PIC X(12) VALUE ALL '-'.
       01 P-61 PIC 99 VALUE 1.
       01 N-61 PIC 99 VALUE 0.
       01 A-62 PIC X(4) VALUE 'CCCB'.
       01 B-62 PIC X(6) VALUE ',BBA,,'.
       01 C-62 PIC X(12) VALUE ALL '-'.
       01 D-62 PIC X(12) VALUE ALL '-'.
       01 P-62 PIC 99 VALUE 1.
       01 N-62 PIC 99 VALUE 0.
       01 A-63 PIC X(5) VALUE ', ABB'.
       01 B-63 PIC X(9) VALUE ',,A B B  '.
       01 C-63 PIC X(12) VALUE ALL '-'.
       01 D-63 PIC X(12) VALUE ALL '-'.
       01 P-63 PIC 99 VALUE 1.
       01 N-63 PIC 99 VALUE 0.
       01 A-64 PIC X(8) VALUE 'AAC CA B'.
       01 B-64 PIC X(10) VALUE ', CC  C,B '.
       01 C-64 PIC X(12) VALUE ALL '-'.
       01 D-64 PIC X(12) VALUE ALL '-'.
       01 P-64 PIC 99 VALUE 1.
       01 N-64 PIC 99 VALUE 0.
       01 A-65 PIC X(4) VALUE ' BAA'.
       01 B-65 PIC X(6) VALUE 'BB,BAC'.
       01 C-65 PIC X(12) VALUE ALL '-'.
       01 D-65 PIC X(12) VALUE ALL '-'.
       01 P-65 PIC 99 VALUE 1.
       01 N-65 PIC 99 VALUE 0.
       01 A-66 PIC X(4) VALUE ' ,C '.
       01 B-66 PIC X(5) VALUE 'BC B,'.
       01 C-66 PIC X(12) VALUE ALL '-'.
       01 D-66 PIC X(12) VALUE ALL '-'.
       01 P-66 PIC 99 VALUE 1.
       01 N-66 PIC 99 VALUE 0.
       01 A-67 PIC X(5) VALUE 'AC BA'.
       01 B-67 PIC X(8) VALUE ' CACCBBC'.
       01 C-67 PIC X(12) VALUE ALL '-'.
       01 D-67 PIC X(12) VALUE ALL '-'.
       01 P-67 PIC 99 VALUE 1.
       01 N-67 PIC 99 VALUE 0.
       01 A-68 PIC X(7) VALUE 'ACCCA,C'.
       01 B-68 PIC X(8) VALUE 'B  BAC A'.
       01 C-68 PIC X(12) VALUE ALL '-'.
       01 D-68 PIC X(12) VALUE ALL '-'.
       01 P-68 PIC 99 VALUE 1.
       01 N-68 PIC 99 VALUE 0.
       01 A-69 PIC X(8) VALUE ' B BCAC '.
       01 B-69 PIC X(8) VALUE 'A  A BCC'.
       01 C-69 PIC X(12) VALUE ALL '-'.
       01 D-69 PIC X(12) VALUE ALL '-'.
       01 P-69 PIC 99 VALUE 1.
       01 N-69 PIC 99 VALUE 0.
       01 A-70 PIC X(6) VALUE 'BAA BA'.
       01 B-70 PIC X(9) VALUE 'CBA,BA,AC'.
       01 C-70 PIC X(12) VALUE ALL '-'.
       01 D-70 PIC X(12) VALUE ALL '-'.
       01 P-70 PIC 99 VALUE 1.
       01 N-70 PIC 99 VALUE 0.
       01 A-71 PIC X(9) VALUE 'C,AA, C ,'.
       01 B-71 PIC X(5) VALUE 'CAB,C'.
       01 C-71 PIC X(12) VALUE ALL '-'.
       01 D-71 PIC X(12) VALUE ALL '-'.
       01 P-71 PIC 99 VALUE 1.
       01 N-71 PIC 99 VALUE 0.
       01 A-72 PIC X(10) VALUE 'CBCA BACAA'.
       01 B-72 PIC X(8) VALUE 'C BACBAA'.
       01 C-72 PIC X(12) VALUE ALL '-'.
       01 D-72 PIC X(12) VALUE ALL '-'.
       01 P-72 PIC 99 VALUE 1.
       01 N-72 PIC 99 VALUE 0.
       01 A-73 PIC X(7) VALUE 'A B,A,C'.
       01 B-73 PIC X(8) VALUE ' ,,A, BC'.
       01 C-73 PIC X(12) VALUE ALL '-'.
       01 D-73 PIC X(12) VALUE ALL '-'.
       01 P-73 PIC 99 VALUE 1.
       01 N-73 PIC 99 VALUE 0.
       01 A-74 PIC X(6) VALUE ' BA CA'.
       01 B-74 PIC X(7) VALUE ', C A ,'.
       01 C-74 PIC X(12) VALUE ALL '-'.
       01 D-74 PIC X(12) VALUE ALL '-'.
       01 P-74 PIC 99 VALUE 1.
       01 N-74 PIC 99 VALUE 0.
       01 A-75 PIC X(8) VALUE 'AC,   ,,'.
       01 B-75 PIC X(7) VALUE 'A   ABC'.
       01 C-75 PIC X(12) VALUE ALL '-'.
       01 D-75 PIC X(12) VALUE ALL '-'.
       01 P-75 PIC 99 VALUE 1.
       01 N-75 PIC 99 VALUE 0.
       01 A-76 PIC X(5) VALUE 'C,CC '.
       01 B-76 PIC X(6) VALUE 'AA CBC'.
       01 C-76 PIC X(12) VALUE ALL '-'.
       01 D-76 PIC X(12) VALUE ALL '-'.
       01 P-76 PIC 99 VALUE 1.
       01 N-76 PIC 99 VALUE 0.
       01 A-77 PIC X(8) VALUE 'BB,  B ,'.
       01 B-77 PIC X(10) VALUE 'ACC AAACB '.
       01 C-77 PIC X(12) VALUE ALL '-'.
       01 D-77 PIC X(12) VALUE ALL '-'.
       01 P-77 PIC 99 VALUE 1.
       01 N-77 PIC 99 VALUE 0.
       01 A-78 PIC X(10) VALUE ' BACA CBCB'.
       01 B-78 PIC X(10) VALUE '  ACC,,,BB'.
       01 C-78 PIC X(12) VALUE ALL '-'.
       01 D-78 PIC X(12) VALUE ALL '-'.
       01 P-78 PIC 99 VALUE 1.
       01 N-78 PIC 99 VALUE 0.
       01 A-79 PIC X(8) VALUE 'B,AB,,BB'.
       01 B-79 PIC X(4) VALUE ', ,B'.
       01 C-79 PIC X(12) VALUE ALL '-'.
       01 D-79 PIC X(12) VALUE ALL '-'.
       01 P-79 PIC 99 VALUE 1.
       01 N-79 PIC 99 VALUE 0.
       01 A-80 PIC X(4) VALUE ' ACB'.
       01 B-80 PIC X(5) VALUE 'CBACA'.
       01 C-80 PIC X(12) VALUE ALL '-'.
       01 D-80 PIC X(12) VALUE ALL '-'.
       01 P-80 PIC 99 VALUE 1.
       01 N-80 PIC 99 VALUE 0.
       01 A-81 PIC X(10) VALUE 'B,,BBCCCA '.
       01 B-81 PIC X(7) VALUE 'CAB ,BA'.
       01 C-81 PIC X(12) VALUE ALL '-'.
       01 D-81 PIC X(12) VALUE ALL '-'.
       01 P-81 PIC 99 VALUE 1.
       01 N-81 PIC 99 VALUE 0.
       01 A-82 PIC X(4) VALUE 'B,,C'.
       01 B-82 PIC X(7) VALUE 'B ,AB B'.
       01 C-82 PIC X(12) VALUE ALL '-'.
       01 D-82 PIC X(12) VALUE ALL '-'.
       01 P-82 PIC 99 VALUE 1.
       01 N-82 PIC 99 VALUE 0.
       01 A-83 PIC X(7) VALUE 'B, BA B'.
       01 B-83 PIC X(10) VALUE ' C ,BC  B,'.
       01 C-83 PIC X(12) VALUE ALL '-'.
       01 D-83 PIC X(12) VALUE ALL '-'.
       01 P-83 PIC 99 VALUE 1.
       01 N-83 PIC 99 VALUE 0.
       01 A-84 PIC X(8) VALUE 'C,,A,  B'.
       01 B-84 PIC X(8) VALUE ',A,  CCC'.
       01 C-84 PIC X(12) VALUE ALL '-'.
       01 D-84 PIC X(12) VALUE ALL '-'.
       01 P-84 PIC 99 VALUE 1.
       01 N-84 PIC 99 VALUE 0.
       01 A-85 PIC X(8) VALUE 'B,BA,,C '.
       01 B-85 PIC X(7) VALUE ',CACA, '.
       01 C-85 PIC X(12) VALUE ALL '-'.
       01 D-85 PIC X(12) VALUE ALL '-'.
       01 P-85 PIC 99 VALUE 1.
       01 N-85 PIC 99 VALUE 0.
       01 A-86 PIC X(6) VALUE 'BCBB,B'.
       01 B-86 PIC X(8) VALUE ',BABCBBC'.
       01 C-86 PIC X(12) VALUE ALL '-'.
       01 D-86 PIC X(12) VALUE ALL '-'.
       01 P-86 PIC 99 VALUE 1.
       01 N-86 PIC 99 VALUE 0.
       01 A-87 PIC X(9) VALUE ',CC B BC '.
       01 B-87 PIC X(7) VALUE ', CA,,B'.
       01 C-87 PIC X(12) VALUE ALL '-'.
       01 D-87 PIC X(12) VALUE ALL '-'.
       01 P-87 PIC 99 VALUE 1.
       01 N-87 PIC 99 VALUE 0.
       01 A-88 PIC X(4) VALUE '  CB'.
       01 B-88 PIC X(4) VALUE 'AC,A'.
       01 C-88 PIC X(12) VALUE ALL '-'.
       01 D-88 PIC X(12) VALUE ALL '-'.
       01 P-88 PIC 99 VALUE 1.
       01 N-88 PIC 99 VALUE 0.
       01 A-89 PIC X(6) VALUE 'CAAAA,'.
       01 B-89 PIC X(8) VALUE 'B,,CCACC'.
       01 C-89 PIC X(12) VALUE ALL '-'.
       01 D-89 PIC X(12) VALUE ALL '-'.
       01 P-89 PIC 99 VALUE 1.
       01 N-89 PIC 99 VALUE 0.
       01 A-90 PIC X(8) VALUE 'C  AB AC'.
       01 B-90 PIC X(6) VALUE ',CA,A '.
       01 C-90 PIC X(12) VALUE ALL '-'.
       01 D-90 PIC X(12) VALUE ALL '-'.
       01 P-90 PIC 99 VALUE 1.
       01 N-90 PIC 99 VALUE 0.
       01 A-91 PIC X(6) VALUE ',,AC,A'.
       01 B-91 PIC X(7) VALUE ' ,CBCAA'.
       01 C-91 PIC X(12) VALUE ALL '-'.
       01 D-91 PIC X(12) VALUE ALL '-'.
       01 P-91 PIC 99 VALUE 1.
       01 N-91 PIC 99 VALUE 0.
       01 A-92 PIC X(6) VALUE ' B,BA,'.
       01 B-92 PIC X(8) VALUE ' ,BBC ,C'.
       01 C-92 PIC X(12) VALUE ALL '-'.
       01 D-92 PIC X(12) VALUE ALL '-'.
       01 P-92 PIC 99 VALUE 1.
       01 N-92 PIC 99 VALUE 0.
       01 A-93 PIC X(5) VALUE 'ABAB '.
       01 B-93 PIC X(5) VALUE 'BBC ,'.
       01 C-93 PIC X(12) VALUE ALL '-'.
       01 D-93 PIC X(12) VALUE ALL '-'.
       01 P-93 PIC 99 VALUE 1.
       01 N-93 PIC 99 VALUE 0.
       01 A-94 PIC X(10) VALUE ' ,,CC A ,,'.
       01 B-94 PIC X(8) VALUE 'BCA BA A'.
       01 C-94 PIC X(12) VALUE ALL '-'.
       01 D-94 PIC X(12) VALUE ALL '-'.
       01 P-94 PIC 99 VALUE 1.
       01 N-94 PIC 99 VALUE 0.
       01 A-95 PIC X(6) VALUE 'ACC,BA'.
       01 B-95 PIC X(6) VALUE ' C,C A'.
       01 C-95 PIC X(12) VALUE ALL '-'.
       01 D-95 PIC X(12) VALUE ALL '-'.
       01 P-95 PIC 99 VALUE 1.
       01 N-95 PIC 99 VALUE 0.
       01 A-96 PIC X(10) VALUE 'BBB,CBBBA,'.
       01 B-96 PIC X(8) VALUE ' B, BB, '.
       01 C-96 PIC X(12) VALUE ALL '-'.
       01 D-96 PIC X(12) VALUE ALL '-'.
       01 P-96 PIC 99 VALUE 1.
       01 N-96 PIC 99 VALUE 0.
       01 A-97 PIC X(8) VALUE 'B,CBCBAA'.
       01 B-97 PIC X(5) VALUE ' ,ACC'.
       01 C-97 PIC X(12) VALUE ALL '-'.
       01 D-97 PIC X(12) VALUE ALL '-'.
       01 P-97 PIC 99 VALUE 1.
       01 N-97 PIC 99 VALUE 0.
       01 A-98 PIC X(4) VALUE ',A A'.
       01 B-98 PIC X(6) VALUE 'AB CBB'.
       01 C-98 PIC X(12) VALUE ALL '-'.
       01 D-98 PIC X(12) VALUE ALL '-'.
       01 P-98 PIC 99 VALUE 1.
       01 N-98 PIC 99 VALUE 0.
       01 A-99 PIC X(7) VALUE 'ACBC  ,'.
       01 B-99 PIC X(5) VALUE 'A, AA'.
       01 C-99 PIC X(12) VALUE ALL '-'.
       01 D-99 PIC X(12) VALUE ALL '-'.
       01 P-99 PIC 99 VALUE 1.
       01 N-99 PIC 99 VALUE 0.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KCHA01'.
      *TEST CHA0001
           MOVE A-0(4:3) TO C-0(3:3)
           DISPLAY 'CHA0001 <' C-0 '>'.
      *TEST CHA0002
           INSPECT A-1 REPLACING LEADING 'B' BY 'Z'
           DISPLAY 'CHA0002 <' A-1 '>'.
      *TEST CHA0003
           INSPECT A-2 TALLYING N-2 FOR ALL 'A' BEFORE INITIAL 'B'
           DISPLAY 'CHA0003 ' N-2.
      *TEST CHA0004
           INSPECT A-3 TALLYING N-3 FOR LEADING 'A' BEFORE INITIAL 'B'
           DISPLAY 'CHA0004 ' N-3.
      *TEST CHA0005
           MOVE A-4(6:2) TO C-4(2:1)
           DISPLAY 'CHA0005 <' C-4 '>'.
      *TEST CHA0006
           STRING A-5 DELIMITED BY 'A'
           B-5 DELIMITED BY SPACE
           INTO C-5 WITH POINTER P-5
           ON OVERFLOW DISPLAY 'CHA0006 OV'
           END-STRING
           DISPLAY 'CHA0006 <' C-5 '> ' P-5.
      *TEST CHA0007
           INSPECT A-6 TALLYING N-6 FOR LEADING 'B' BEFORE INITIAL 'B'
           DISPLAY 'CHA0007 ' N-6.
      *TEST CHA0008
           INSPECT A-7 TALLYING N-7 FOR ALL 'A'
           DISPLAY 'CHA0008 ' N-7.
      *TEST CHA0009
           STRING A-8 DELIMITED BY 'A'
           B-8 DELIMITED BY SPACE
           INTO C-8 WITH POINTER P-8
           ON OVERFLOW DISPLAY 'CHA0009 OV'
           END-STRING
           DISPLAY 'CHA0009 <' C-8 '> ' P-8.
      *TEST CHA0010
           INSPECT A-9 TALLYING N-9 FOR ALL 'B' AFTER INITIAL 'A'
           DISPLAY 'CHA0010 ' N-9.
      *TEST CHA0011
           INSPECT A-10 TALLYING N-10 FOR LEADING 'A' AFTER INITIAL 'A'
           DISPLAY 'CHA0011 ' N-10.
      *TEST CHA0012
           UNSTRING A-11 DELIMITED BY 'A'
           INTO C-11 D-11 WITH POINTER P-11
           TALLYING IN N-11
           ON OVERFLOW DISPLAY 'CHA0012 OV'
           END-UNSTRING
           DISPLAY 'CHA0012 <' C-11 '><' D-11 '> ' P-11 N-11.
      *TEST CHA0013
           MOVE A-12(8:2) TO C-12(4:5)
           DISPLAY 'CHA0013 <' C-12 '>'.
      *TEST CHA0014
           INSPECT A-13 TALLYING N-13 FOR LEADING 'A' AFTER INITIAL 'A'
           DISPLAY 'CHA0014 ' N-13.
      *TEST CHA0015
           STRING A-14 DELIMITED BY 'C'
           B-14 DELIMITED BY SIZE
           INTO C-14 WITH POINTER P-14
           ON OVERFLOW DISPLAY 'CHA0015 OV'
           END-STRING
           DISPLAY 'CHA0015 <' C-14 '> ' P-14.
      *TEST CHA0016
           STRING A-15 DELIMITED BY 'A'
           B-15 DELIMITED BY SIZE
           INTO C-15 WITH POINTER P-15
           ON OVERFLOW DISPLAY 'CHA0016 OV'
           END-STRING
           DISPLAY 'CHA0016 <' C-15 '> ' P-15.
      *TEST CHA0017
           MOVE A-16(3:2) TO C-16(3:2)
           DISPLAY 'CHA0017 <' C-16 '>'.
      *TEST CHA0018
           INSPECT A-17 REPLACING FIRST 'A' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0018 <' A-17 '>'.
      *TEST CHA0019
           UNSTRING A-18 DELIMITED BY ','
           INTO C-18 D-18 WITH POINTER P-18
           TALLYING IN N-18
           ON OVERFLOW DISPLAY 'CHA0019 OV'
           END-UNSTRING
           DISPLAY 'CHA0019 <' C-18 '><' D-18 '> ' P-18 N-18.
      *TEST CHA0020
           INSPECT A-19 TALLYING N-19 FOR ALL 'C'
           DISPLAY 'CHA0020 ' N-19.
      *TEST CHA0021
           STRING A-20 DELIMITED BY 'A'
           B-20 DELIMITED BY SPACE
           INTO C-20 WITH POINTER P-20
           ON OVERFLOW DISPLAY 'CHA0021 OV'
           END-STRING
           DISPLAY 'CHA0021 <' C-20 '> ' P-20.
      *TEST CHA0022
           UNSTRING A-21 DELIMITED BY 'A'
           INTO C-21 D-21 WITH POINTER P-21
           TALLYING IN N-21
           ON OVERFLOW DISPLAY 'CHA0022 OV'
           END-UNSTRING
           DISPLAY 'CHA0022 <' C-21 '><' D-21 '> ' P-21 N-21.
      *TEST CHA0023
           STRING A-22 DELIMITED BY 'B'
           B-22 DELIMITED BY SPACE
           INTO C-22 WITH POINTER P-22
           ON OVERFLOW DISPLAY 'CHA0023 OV'
           END-STRING
           DISPLAY 'CHA0023 <' C-22 '> ' P-22.
      *TEST CHA0024
           INSPECT A-23 REPLACING ALL 'C' BY 'Z'
           DISPLAY 'CHA0024 <' A-23 '>'.
      *TEST CHA0025
           STRING A-24 DELIMITED BY 'A'
           B-24 DELIMITED BY SIZE
           INTO C-24 WITH POINTER P-24
           ON OVERFLOW DISPLAY 'CHA0025 OV'
           END-STRING
           DISPLAY 'CHA0025 <' C-24 '> ' P-24.
      *TEST CHA0026
           STRING A-25 DELIMITED BY 'B'
           B-25 DELIMITED BY SPACE
           INTO C-25 WITH POINTER P-25
           ON OVERFLOW DISPLAY 'CHA0026 OV'
           END-STRING
           DISPLAY 'CHA0026 <' C-25 '> ' P-25.
      *TEST CHA0027
           INSPECT A-26 TALLYING N-26 FOR LEADING 'B' AFTER INITIAL 'A'
           DISPLAY 'CHA0027 ' N-26.
      *TEST CHA0028
           MOVE A-27(1:6) TO C-27(3:5)
           DISPLAY 'CHA0028 <' C-27 '>'.
      *TEST CHA0029
           STRING A-28 DELIMITED BY 'C'
           B-28 DELIMITED BY SIZE
           INTO C-28 WITH POINTER P-28
           ON OVERFLOW DISPLAY 'CHA0029 OV'
           END-STRING
           DISPLAY 'CHA0029 <' C-28 '> ' P-28.
      *TEST CHA0030
           STRING A-29 DELIMITED BY 'C'
           B-29 DELIMITED BY SIZE
           INTO C-29 WITH POINTER P-29
           ON OVERFLOW DISPLAY 'CHA0030 OV'
           END-STRING
           DISPLAY 'CHA0030 <' C-29 '> ' P-29.
      *TEST CHA0031
           MOVE A-30(6:1) TO C-30(2:4)
           DISPLAY 'CHA0031 <' C-30 '>'.
      *TEST CHA0032
           INSPECT A-31 TALLYING N-31 FOR ALL 'C' BEFORE INITIAL 'B'
           DISPLAY 'CHA0032 ' N-31.
      *TEST CHA0033
           STRING A-32 DELIMITED BY 'B'
           B-32 DELIMITED BY SPACE
           INTO C-32 WITH POINTER P-32
           ON OVERFLOW DISPLAY 'CHA0033 OV'
           END-STRING
           DISPLAY 'CHA0033 <' C-32 '> ' P-32.
      *TEST CHA0034
           STRING A-33 DELIMITED BY 'C'
           B-33 DELIMITED BY SIZE
           INTO C-33 WITH POINTER P-33
           ON OVERFLOW DISPLAY 'CHA0034 OV'
           END-STRING
           DISPLAY 'CHA0034 <' C-33 '> ' P-33.
      *TEST CHA0035
           INSPECT A-34 REPLACING ALL 'A' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0035 <' A-34 '>'.
      *TEST CHA0036
           MOVE A-35(1:3) TO C-35(1:2)
           DISPLAY 'CHA0036 <' C-35 '>'.
      *TEST CHA0037
           INSPECT A-36 REPLACING ALL 'B' BY 'Z'
           DISPLAY 'CHA0037 <' A-36 '>'.
      *TEST CHA0038
           INSPECT A-37 TALLYING N-37 FOR ALL 'A' AFTER INITIAL 'A'
           DISPLAY 'CHA0038 ' N-37.
      *TEST CHA0039
           INSPECT A-38 TALLYING N-38 FOR ALL 'C' AFTER INITIAL 'A'
           DISPLAY 'CHA0039 ' N-38.
      *TEST CHA0040
           UNSTRING A-39 DELIMITED BY ','
           INTO C-39 D-39 WITH POINTER P-39
           TALLYING IN N-39
           ON OVERFLOW DISPLAY 'CHA0040 OV'
           END-UNSTRING
           DISPLAY 'CHA0040 <' C-39 '><' D-39 '> ' P-39 N-39.
      *TEST CHA0041
           STRING A-40 DELIMITED BY 'B'
           B-40 DELIMITED BY SIZE
           INTO C-40 WITH POINTER P-40
           ON OVERFLOW DISPLAY 'CHA0041 OV'
           END-STRING
           DISPLAY 'CHA0041 <' C-40 '> ' P-40.
      *TEST CHA0042
           INSPECT A-41 TALLYING N-41 FOR ALL 'B' BEFORE INITIAL 'B'
           DISPLAY 'CHA0042 ' N-41.
      *TEST CHA0043
           INSPECT A-42 TALLYING N-42 FOR ALL 'C' BEFORE INITIAL 'B'
           DISPLAY 'CHA0043 ' N-42.
      *TEST CHA0044
           UNSTRING A-43 DELIMITED BY 'A'
           INTO C-43 D-43 WITH POINTER P-43
           TALLYING IN N-43
           ON OVERFLOW DISPLAY 'CHA0044 OV'
           END-UNSTRING
           DISPLAY 'CHA0044 <' C-43 '><' D-43 '> ' P-43 N-43.
      *TEST CHA0045
           STRING A-44 DELIMITED BY 'B'
           B-44 DELIMITED BY SPACE
           INTO C-44 WITH POINTER P-44
           ON OVERFLOW DISPLAY 'CHA0045 OV'
           END-STRING
           DISPLAY 'CHA0045 <' C-44 '> ' P-44.
      *TEST CHA0046
           UNSTRING A-45 DELIMITED BY 'C'
           INTO C-45 D-45 WITH POINTER P-45
           TALLYING IN N-45
           ON OVERFLOW DISPLAY 'CHA0046 OV'
           END-UNSTRING
           DISPLAY 'CHA0046 <' C-45 '><' D-45 '> ' P-45 N-45.
      *TEST CHA0047
           INSPECT A-46 TALLYING N-46 FOR LEADING 'A'
           DISPLAY 'CHA0047 ' N-46.
      *TEST CHA0048
           INSPECT A-47 REPLACING ALL 'C' BY 'Z'
           DISPLAY 'CHA0048 <' A-47 '>'.
      *TEST CHA0049
           MOVE A-48(5:2) TO C-48(1:6)
           DISPLAY 'CHA0049 <' C-48 '>'.
      *TEST CHA0050
           INSPECT A-49 REPLACING FIRST 'C' BY 'Z'
           DISPLAY 'CHA0050 <' A-49 '>'.
      *TEST CHA0051
           UNSTRING A-50 DELIMITED BY 'A'
           INTO C-50 D-50 WITH POINTER P-50
           TALLYING IN N-50
           ON OVERFLOW DISPLAY 'CHA0051 OV'
           END-UNSTRING
           DISPLAY 'CHA0051 <' C-50 '><' D-50 '> ' P-50 N-50.
      *TEST CHA0052
           STRING A-51 DELIMITED BY 'B'
           B-51 DELIMITED BY SIZE
           INTO C-51 WITH POINTER P-51
           ON OVERFLOW DISPLAY 'CHA0052 OV'
           END-STRING
           DISPLAY 'CHA0052 <' C-51 '> ' P-51.
      *TEST CHA0053
           UNSTRING A-52 DELIMITED BY ALL 'A'
           INTO C-52 D-52 WITH POINTER P-52
           TALLYING IN N-52
           ON OVERFLOW DISPLAY 'CHA0053 OV'
           END-UNSTRING
           DISPLAY 'CHA0053 <' C-52 '><' D-52 '> ' P-52 N-52.
      *TEST CHA0054
           INSPECT A-53 TALLYING N-53 FOR LEADING 'A' AFTER INITIAL 'A'
           DISPLAY 'CHA0054 ' N-53.
      *TEST CHA0055
           INSPECT A-54 TALLYING N-54 FOR LEADING 'B'
           DISPLAY 'CHA0055 ' N-54.
      *TEST CHA0056
           INSPECT A-55 TALLYING N-55 FOR ALL 'C' AFTER INITIAL 'A'
           DISPLAY 'CHA0056 ' N-55.
      *TEST CHA0057
           MOVE A-56(7:4) TO C-56(2:5)
           DISPLAY 'CHA0057 <' C-56 '>'.
      *TEST CHA0058
           STRING A-57 DELIMITED BY 'B'
           B-57 DELIMITED BY SIZE
           INTO C-57 WITH POINTER P-57
           ON OVERFLOW DISPLAY 'CHA0058 OV'
           END-STRING
           DISPLAY 'CHA0058 <' C-57 '> ' P-57.
      *TEST CHA0059
           UNSTRING A-58 DELIMITED BY ALL 'A'
           INTO C-58 D-58 WITH POINTER P-58
           TALLYING IN N-58
           ON OVERFLOW DISPLAY 'CHA0059 OV'
           END-UNSTRING
           DISPLAY 'CHA0059 <' C-58 '><' D-58 '> ' P-58 N-58.
      *TEST CHA0060
           INSPECT A-59 TALLYING N-59 FOR LEADING 'C'
           DISPLAY 'CHA0060 ' N-59.
      *TEST CHA0061
           MOVE A-60(7:3) TO C-60(4:1)
           DISPLAY 'CHA0061 <' C-60 '>'.
      *TEST CHA0062
           STRING A-61 DELIMITED BY 'A'
           B-61 DELIMITED BY SIZE
           INTO C-61 WITH POINTER P-61
           ON OVERFLOW DISPLAY 'CHA0062 OV'
           END-STRING
           DISPLAY 'CHA0062 <' C-61 '> ' P-61.
      *TEST CHA0063
           UNSTRING A-62 DELIMITED BY ALL ','
           INTO C-62 D-62 WITH POINTER P-62
           TALLYING IN N-62
           ON OVERFLOW DISPLAY 'CHA0063 OV'
           END-UNSTRING
           DISPLAY 'CHA0063 <' C-62 '><' D-62 '> ' P-62 N-62.
      *TEST CHA0064
           INSPECT A-63 REPLACING FIRST 'C' BY 'Z'
           DISPLAY 'CHA0064 <' A-63 '>'.
      *TEST CHA0065
           INSPECT A-64 TALLYING N-64 FOR ALL 'A' AFTER INITIAL 'A'
           DISPLAY 'CHA0065 ' N-64.
      *TEST CHA0066
           INSPECT A-65 REPLACING FIRST 'C' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0066 <' A-65 '>'.
      *TEST CHA0067
           INSPECT A-66 TALLYING N-66 FOR ALL 'C' BEFORE INITIAL 'B'
           DISPLAY 'CHA0067 ' N-66.
      *TEST CHA0068
           MOVE A-67(2:3) TO C-67(2:6)
           DISPLAY 'CHA0068 <' C-67 '>'.
      *TEST CHA0069
           INSPECT A-68 REPLACING FIRST 'C' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0069 <' A-68 '>'.
      *TEST CHA0070
           INSPECT A-69 REPLACING ALL 'A' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0070 <' A-69 '>'.
      *TEST CHA0071
           MOVE A-70(4:2) TO C-70(3:4)
           DISPLAY 'CHA0071 <' C-70 '>'.
      *TEST CHA0072
           INSPECT A-71 REPLACING LEADING 'C' BY 'Z'
           DISPLAY 'CHA0072 <' A-71 '>'.
      *TEST CHA0073
           INSPECT A-72 REPLACING ALL 'B' BY 'Z'
           DISPLAY 'CHA0073 <' A-72 '>'.
      *TEST CHA0074
           INSPECT A-73 REPLACING FIRST 'A' BY 'Z'
           DISPLAY 'CHA0074 <' A-73 '>'.
      *TEST CHA0075
           UNSTRING A-74 DELIMITED BY ALL 'B'
           INTO C-74 D-74 WITH POINTER P-74
           TALLYING IN N-74
           ON OVERFLOW DISPLAY 'CHA0075 OV'
           END-UNSTRING
           DISPLAY 'CHA0075 <' C-74 '><' D-74 '> ' P-74 N-74.
      *TEST CHA0076
           MOVE A-75(4:1) TO C-75(1:4)
           DISPLAY 'CHA0076 <' C-75 '>'.
      *TEST CHA0077
           STRING A-76 DELIMITED BY 'B'
           B-76 DELIMITED BY SIZE
           INTO C-76 WITH POINTER P-76
           ON OVERFLOW DISPLAY 'CHA0077 OV'
           END-STRING
           DISPLAY 'CHA0077 <' C-76 '> ' P-76.
      *TEST CHA0078
           UNSTRING A-77 DELIMITED BY ALL 'A'
           INTO C-77 D-77 WITH POINTER P-77
           TALLYING IN N-77
           ON OVERFLOW DISPLAY 'CHA0078 OV'
           END-UNSTRING
           DISPLAY 'CHA0078 <' C-77 '><' D-77 '> ' P-77 N-77.
      *TEST CHA0079
           STRING A-78 DELIMITED BY 'A'
           B-78 DELIMITED BY SIZE
           INTO C-78 WITH POINTER P-78
           ON OVERFLOW DISPLAY 'CHA0079 OV'
           END-STRING
           DISPLAY 'CHA0079 <' C-78 '> ' P-78.
      *TEST CHA0080
           STRING A-79 DELIMITED BY 'A'
           B-79 DELIMITED BY SPACE
           INTO C-79 WITH POINTER P-79
           ON OVERFLOW DISPLAY 'CHA0080 OV'
           END-STRING
           DISPLAY 'CHA0080 <' C-79 '> ' P-79.
      *TEST CHA0081
           MOVE A-80(1:4) TO C-80(4:5)
           DISPLAY 'CHA0081 <' C-80 '>'.
      *TEST CHA0082
           INSPECT A-81 REPLACING FIRST 'A' BY 'Z'
           DISPLAY 'CHA0082 <' A-81 '>'.
      *TEST CHA0083
           UNSTRING A-82 DELIMITED BY ALL 'C'
           INTO C-82 D-82 WITH POINTER P-82
           TALLYING IN N-82
           ON OVERFLOW DISPLAY 'CHA0083 OV'
           END-UNSTRING
           DISPLAY 'CHA0083 <' C-82 '><' D-82 '> ' P-82 N-82.
      *TEST CHA0084
           STRING A-83 DELIMITED BY 'C'
           B-83 DELIMITED BY SPACE
           INTO C-83 WITH POINTER P-83
           ON OVERFLOW DISPLAY 'CHA0084 OV'
           END-STRING
           DISPLAY 'CHA0084 <' C-83 '> ' P-83.
      *TEST CHA0085
           INSPECT A-84 TALLYING N-84 FOR ALL 'A' AFTER INITIAL 'A'
           DISPLAY 'CHA0085 ' N-84.
      *TEST CHA0086
           UNSTRING A-85 DELIMITED BY 'B'
           INTO C-85 D-85 WITH POINTER P-85
           TALLYING IN N-85
           ON OVERFLOW DISPLAY 'CHA0086 OV'
           END-UNSTRING
           DISPLAY 'CHA0086 <' C-85 '><' D-85 '> ' P-85 N-85.
      *TEST CHA0087
           INSPECT A-86 REPLACING ALL 'A' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0087 <' A-86 '>'.
      *TEST CHA0088
           INSPECT A-87 REPLACING FIRST 'A' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0088 <' A-87 '>'.
      *TEST CHA0089
           STRING A-88 DELIMITED BY 'A'
           B-88 DELIMITED BY SIZE
           INTO C-88 WITH POINTER P-88
           ON OVERFLOW DISPLAY 'CHA0089 OV'
           END-STRING
           DISPLAY 'CHA0089 <' C-88 '> ' P-88.
      *TEST CHA0090
           UNSTRING A-89 DELIMITED BY ALL 'A'
           INTO C-89 D-89 WITH POINTER P-89
           TALLYING IN N-89
           ON OVERFLOW DISPLAY 'CHA0090 OV'
           END-UNSTRING
           DISPLAY 'CHA0090 <' C-89 '><' D-89 '> ' P-89 N-89.
      *TEST CHA0091
           STRING A-90 DELIMITED BY 'A'
           B-90 DELIMITED BY SIZE
           INTO C-90 WITH POINTER P-90
           ON OVERFLOW DISPLAY 'CHA0091 OV'
           END-STRING
           DISPLAY 'CHA0091 <' C-90 '> ' P-90.
      *TEST CHA0092
           STRING A-91 DELIMITED BY 'B'
           B-91 DELIMITED BY SIZE
           INTO C-91 WITH POINTER P-91
           ON OVERFLOW DISPLAY 'CHA0092 OV'
           END-STRING
           DISPLAY 'CHA0092 <' C-91 '> ' P-91.
      *TEST CHA0093
           INSPECT A-92 REPLACING LEADING 'A' BY 'Z'
           DISPLAY 'CHA0093 <' A-92 '>'.
      *TEST CHA0094
           UNSTRING A-93 DELIMITED BY ALL 'A'
           INTO C-93 D-93 WITH POINTER P-93
           TALLYING IN N-93
           ON OVERFLOW DISPLAY 'CHA0094 OV'
           END-UNSTRING
           DISPLAY 'CHA0094 <' C-93 '><' D-93 '> ' P-93 N-93.
      *TEST CHA0095
           STRING A-94 DELIMITED BY 'A'
           B-94 DELIMITED BY SPACE
           INTO C-94 WITH POINTER P-94
           ON OVERFLOW DISPLAY 'CHA0095 OV'
           END-STRING
           DISPLAY 'CHA0095 <' C-94 '> ' P-94.
      *TEST CHA0096
           STRING A-95 DELIMITED BY 'B'
           B-95 DELIMITED BY SPACE
           INTO C-95 WITH POINTER P-95
           ON OVERFLOW DISPLAY 'CHA0096 OV'
           END-STRING
           DISPLAY 'CHA0096 <' C-95 '> ' P-95.
      *TEST CHA0097
           INSPECT A-96 TALLYING N-96 FOR ALL 'C' AFTER INITIAL 'A'
           DISPLAY 'CHA0097 ' N-96.
      *TEST CHA0098
           INSPECT A-97 TALLYING N-97 FOR LEADING 'C' BEFORE INITIAL 'B'
           DISPLAY 'CHA0098 ' N-97.
      *TEST CHA0099
           INSPECT A-98 REPLACING ALL 'C' BY 'Z' AFTER INITIAL ','
           DISPLAY 'CHA0099 <' A-98 '>'.
      *TEST CHA0100
           UNSTRING A-99 DELIMITED BY 'C'
           INTO C-99 D-99 WITH POINTER P-99
           TALLYING IN N-99
           ON OVERFLOW DISPLAY 'CHA0100 OV'
           END-UNSTRING
           DISPLAY 'CHA0100 <' C-99 '><' D-99 '> ' P-99 N-99.
      *ENDTESTS
           DISPLAY '*END KCHA01'
           STOP RUN.
