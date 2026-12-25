       IDENTIFICATION DIVISION.
       PROGRAM-ID. KORD01.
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
       01 A-0 PIC X(2) VALUE 'uA'.
       01 B-0 PIC X(1) VALUE 'k'.
       01 A-1 PIC X(2) VALUE 'in'.
       01 B-1 PIC X(4) VALUE '5S;b'.
       01 A-2 PIC X(2) VALUE 'Kw'.
       01 B-2 PIC X(2) VALUE ',:'.
       01 A-3 PIC X(3) VALUE 'BDm'.
       01 B-3 PIC X(3) VALUE '%=7'.
       01 A-4 PIC X(2) VALUE '5/'.
       01 B-4 PIC X(4) VALUE '5/Q2'.
       01 A-5 PIC X(1) VALUE 'n'.
       01 B-5 PIC X(1) VALUE 'b'.
       01 A-6 PIC X(2) VALUE 'Z<'.
       01 B-6 PIC X(1) VALUE 'Z'.
       01 A-7 PIC X(1) VALUE 'j'.
       01 B-7 PIC X(1) VALUE 'j'.
       01 A-8 PIC X(1) VALUE 'z'.
       01 B-8 PIC X(3) VALUE '+F)'.
       01 A-9 PIC X(1) VALUE 'U'.
       01 B-9 PIC X(4) VALUE 'F.wQ'.
       01 A-10 PIC X(4) VALUE 'dO8c'.
       01 B-10 PIC X(1) VALUE 'p'.
       01 A-11 PIC X(1) VALUE 't'.
       01 B-11 PIC X(3) VALUE '/.m'.
       01 A-12 PIC X(4) VALUE '1WHh'.
       01 B-12 PIC X(2) VALUE '+v'.
       01 A-13 PIC X(2) VALUE ',U'.
       01 B-13 PIC X(1) VALUE ','.
       01 A-14 PIC X(2) VALUE 'Fr'.
       01 B-14 PIC X(2) VALUE 'tr'.
       01 A-15 PIC X(3) VALUE 'jVg'.
       01 B-15 PIC X(1) VALUE '.'.
       01 A-16 PIC X(2) VALUE 'xY'.
       01 B-16 PIC X(2) VALUE 's='.
       01 A-17 PIC X(4) VALUE 'aY/4'.
       01 B-17 PIC X(2) VALUE 'aY'.
       01 A-18 PIC X(4) VALUE 'YUs9'.
       01 B-18 PIC X(4) VALUE 'L*D7'.
       01 A-19 PIC X(2) VALUE '/G'.
       01 B-19 PIC X(2) VALUE '/G'.
       01 A-20 PIC X(2) VALUE 'KC'.
       01 B-20 PIC X(1) VALUE 'g'.
       01 A-21 PIC X(4) VALUE 'Jozi'.
       01 B-21 PIC X(1) VALUE 'J'.
       01 A-22 PIC X(2) VALUE 'Z6'.
       01 B-22 PIC X(4) VALUE 'Z67K'.
       01 A-23 PIC X(2) VALUE 'cC'.
       01 B-23 PIC X(3) VALUE '&Np'.
       01 A-24 PIC X(4) VALUE '0RBV'.
       01 B-24 PIC X(4) VALUE '<V_t'.
       01 A-25 PIC X(1) VALUE '_'.
       01 B-25 PIC X(3) VALUE 'g9t'.
       01 A-26 PIC X(1) VALUE 'W'.
       01 B-26 PIC X(2) VALUE 'Oe'.
       01 A-27 PIC X(3) VALUE 'sQZ'.
       01 B-27 PIC X(3) VALUE 'Bc7'.
       01 A-28 PIC X(4) VALUE '/%:H'.
       01 B-28 PIC X(3) VALUE 'dpR'.
       01 A-29 PIC X(1) VALUE 'L'.
       01 B-29 PIC X(3) VALUE 'A8S'.
       01 A-30 PIC X(4) VALUE 'lO*F'.
       01 B-30 PIC X(1) VALUE 'l'.
       01 A-31 PIC X(4) VALUE 'a*m='.
       01 B-31 PIC X(3) VALUE 'a*m'.
       01 A-32 PIC X(2) VALUE 'jz'.
       01 B-32 PIC X(3) VALUE 'CtJ'.
       01 A-33 PIC X(1) VALUE '-'.
       01 B-33 PIC X(4) VALUE '-60/'.
       01 A-34 PIC X(4) VALUE 'Ns0k'.
       01 B-34 PIC X(2) VALUE 'n9'.
       01 A-35 PIC X(4) VALUE ';GB*'.
       01 B-35 PIC X(2) VALUE '?e'.
       01 A-36 PIC X(2) VALUE 'S7'.
       01 B-36 PIC X(4) VALUE 'g,)j'.
       01 A-37 PIC X(1) VALUE 'a'.
       01 B-37 PIC X(3) VALUE 'mSo'.
       01 A-38 PIC X(1) VALUE 'V'.
       01 B-38 PIC X(4) VALUE '+xXv'.
       01 A-39 PIC X(1) VALUE '*'.
       01 B-39 PIC X(2) VALUE '/Q'.
       01 A-40 PIC X(4) VALUE 'P-Fq'.
       01 B-40 PIC X(4) VALUE 'P-Fq'.
       01 A-41 PIC X(4) VALUE 'Hvo7'.
       01 B-41 PIC X(2) VALUE 'Hv'.
       01 A-42 PIC X(1) VALUE '+'.
       01 B-42 PIC X(3) VALUE 'Rtr'.
       01 A-43 PIC X(2) VALUE 'N&'.
       01 B-43 PIC X(3) VALUE 'N&L'.
       01 A-44 PIC X(3) VALUE '4P0'.
       01 B-44 PIC X(1) VALUE '4'.
       01 A-45 PIC X(2) VALUE 'X/'.
       01 B-45 PIC X(1) VALUE 'X'.
       01 A-46 PIC X(3) VALUE 'dk4'.
       01 B-46 PIC X(3) VALUE '%U;'.
       01 A-47 PIC X(3) VALUE '.c%'.
       01 B-47 PIC X(2) VALUE '.c'.
       01 A-48 PIC X(3) VALUE 'zIJ'.
       01 B-48 PIC X(2) VALUE 'M+'.
       01 A-49 PIC X(4) VALUE 'EH)f'.
       01 B-49 PIC X(3) VALUE '/ip'.
       01 A-50 PIC X(4) VALUE '6lh*'.
       01 B-50 PIC X(1) VALUE 'B'.
       01 A-51 PIC X(4) VALUE 'BFd-'.
       01 B-51 PIC X(2) VALUE 'BF'.
       01 A-52 PIC X(3) VALUE 'riW'.
       01 B-52 PIC X(4) VALUE 'riW4'.
       01 A-53 PIC X(3) VALUE '2)<'.
       01 B-53 PIC X(3) VALUE 'i41'.
       01 A-54 PIC X(3) VALUE '-TC'.
       01 B-54 PIC X(1) VALUE '-'.
       01 A-55 PIC X(4) VALUE 'NE0Z'.
       01 B-55 PIC X(4) VALUE 'B9AY'.
       01 A-56 PIC X(1) VALUE 'e'.
       01 B-56 PIC X(4) VALUE 'exC-'.
       01 A-57 PIC X(2) VALUE '?-'.
       01 B-57 PIC X(2) VALUE 'j3'.
       01 A-58 PIC X(2) VALUE 'Xp'.
       01 B-58 PIC X(4) VALUE 'XpD>'.
       01 A-59 PIC X(1) VALUE 'h'.
       01 B-59 PIC X(3) VALUE 'D05'.
       01 A-60 PIC X(1) VALUE 'Y'.
       01 B-60 PIC X(2) VALUE 'B '.
       01 A-61 PIC X(2) VALUE 'ic'.
       01 B-61 PIC X(4) VALUE 'icAE'.
       01 A-62 PIC X(1) VALUE 'P'.
       01 B-62 PIC X(2) VALUE 'xz'.
       01 A-63 PIC X(3) VALUE 'U<g'.
       01 B-63 PIC X(3) VALUE 'k-_'.
       01 A-64 PIC X(4) VALUE 'epBo'.
       01 B-64 PIC X(2) VALUE '/d'.
       01 A-65 PIC X(2) VALUE 'Bh'.
       01 B-65 PIC X(3) VALUE 'BhU'.
       01 A-66 PIC X(2) VALUE 'GQ'.
       01 B-66 PIC X(2) VALUE 'GQ'.
       01 A-67 PIC X(4) VALUE '=+Ju'.
       01 B-67 PIC X(4) VALUE '%gW>'.
       01 A-68 PIC X(3) VALUE ':>J'.
       01 B-68 PIC X(2) VALUE 'i+'.
       01 A-69 PIC X(2) VALUE 'K4'.
       01 B-69 PIC X(3) VALUE 'JtR'.
       01 A-70 PIC X(2) VALUE 'PR'.
       01 B-70 PIC X(3) VALUE 'PR+'.
       01 A-71 PIC X(2) VALUE '-U'.
       01 B-71 PIC X(3) VALUE '-Ux'.
       01 A-72 PIC X(3) VALUE 'Gmj'.
       01 B-72 PIC X(4) VALUE 'i8rA'.
       01 A-73 PIC X(1) VALUE '_'.
       01 B-73 PIC X(2) VALUE 'QR'.
       01 A-74 PIC X(3) VALUE ';hK'.
       01 B-74 PIC X(1) VALUE '('.
       01 A-75 PIC X(3) VALUE '&);'.
       01 B-75 PIC X(2) VALUE ',l'.
       01 A-76 PIC X(3) VALUE '.0P'.
       01 B-76 PIC X(3) VALUE '.0P'.
       01 A-77 PIC X(4) VALUE 'd0:A'.
       01 B-77 PIC X(2) VALUE '(h'.
       01 A-78 PIC X(2) VALUE '3?'.
       01 B-78 PIC X(2) VALUE '3?'.
       01 A-79 PIC X(4) VALUE 'vt(F'.
       01 B-79 PIC X(2) VALUE 'vt'.
       01 A-80 PIC X(4) VALUE 'zZuo'.
       01 B-80 PIC X(1) VALUE '-'.
       01 A-81 PIC X(2) VALUE 'H)'.
       01 B-81 PIC X(4) VALUE '/HE '.
       01 A-82 PIC X(4) VALUE '_>zA'.
       01 B-82 PIC X(4) VALUE ',L3I'.
       01 A-83 PIC X(4) VALUE 'xulQ'.
       01 B-83 PIC X(3) VALUE 'xul'.
       01 A-84 PIC X(2) VALUE 'xt'.
       01 B-84 PIC X(4) VALUE 'k;e1'.
       01 A-85 PIC X(4) VALUE '5ixR'.
       01 B-85 PIC X(1) VALUE 'D'.
       01 A-86 PIC X(1) VALUE 'U'.
       01 B-86 PIC X(3) VALUE ')Iy'.
       01 A-87 PIC X(3) VALUE '9lo'.
       01 B-87 PIC X(2) VALUE '/x'.
       01 A-88 PIC X(4) VALUE 'nw(+'.
       01 B-88 PIC X(1) VALUE 'p'.
       01 A-89 PIC X(3) VALUE '9A<'.
       01 B-89 PIC X(1) VALUE 'a'.
       01 A-90 PIC X(2) VALUE '4q'.
       01 B-90 PIC X(4) VALUE 'lhBK'.
       01 A-91 PIC X(3) VALUE '(= '.
       01 B-91 PIC X(4) VALUE 'B+<9'.
       01 A-92 PIC X(4) VALUE 'Yj%j'.
       01 B-92 PIC X(3) VALUE '9M1'.
       01 A-93 PIC X(4) VALUE 'Du1<'.
       01 B-93 PIC X(4) VALUE '%GDx'.
       01 A-94 PIC X(3) VALUE 'TON'.
       01 B-94 PIC X(3) VALUE '4lW'.
       01 A-95 PIC X(1) VALUE 'R'.
       01 B-95 PIC X(3) VALUE 'd<n'.
       01 A-96 PIC X(1) VALUE 'q'.
       01 B-96 PIC X(1) VALUE 'q'.
       01 A-97 PIC X(4) VALUE 'Eq&('.
       01 B-97 PIC X(2) VALUE 'FL'.
       01 A-98 PIC X(4) VALUE '=S:&'.
       01 B-98 PIC X(1) VALUE '='.
       01 A-99 PIC X(1) VALUE 'n'.
       01 B-99 PIC X(1) VALUE 'n'.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KORD01'.
      *TEST ORD0001
           IF A-0 < B-0 DISPLAY 'ORD0001 <' ELSE
           IF A-0 > B-0 DISPLAY 'ORD0001 >' ELSE
           DISPLAY 'ORD0001 =' END-IF END-IF.
      *TEST ORD0002
           IF A-1 < B-1 DISPLAY 'ORD0002 <' ELSE
           IF A-1 > B-1 DISPLAY 'ORD0002 >' ELSE
           DISPLAY 'ORD0002 =' END-IF END-IF.
      *TEST ORD0003
           IF A-2 < B-2 DISPLAY 'ORD0003 <' ELSE
           IF A-2 > B-2 DISPLAY 'ORD0003 >' ELSE
           DISPLAY 'ORD0003 =' END-IF END-IF.
      *TEST ORD0004
           IF A-3 < B-3 DISPLAY 'ORD0004 <' ELSE
           IF A-3 > B-3 DISPLAY 'ORD0004 >' ELSE
           DISPLAY 'ORD0004 =' END-IF END-IF.
      *TEST ORD0005
           IF A-4 < B-4 DISPLAY 'ORD0005 <' ELSE
           IF A-4 > B-4 DISPLAY 'ORD0005 >' ELSE
           DISPLAY 'ORD0005 =' END-IF END-IF.
      *TEST ORD0006
           IF A-5 < B-5 DISPLAY 'ORD0006 <' ELSE
           IF A-5 > B-5 DISPLAY 'ORD0006 >' ELSE
           DISPLAY 'ORD0006 =' END-IF END-IF.
      *TEST ORD0007
           IF A-6 < B-6 DISPLAY 'ORD0007 <' ELSE
           IF A-6 > B-6 DISPLAY 'ORD0007 >' ELSE
           DISPLAY 'ORD0007 =' END-IF END-IF.
      *TEST ORD0008
           IF A-7 < B-7 DISPLAY 'ORD0008 <' ELSE
           IF A-7 > B-7 DISPLAY 'ORD0008 >' ELSE
           DISPLAY 'ORD0008 =' END-IF END-IF.
      *TEST ORD0009
           IF A-8 < B-8 DISPLAY 'ORD0009 <' ELSE
           IF A-8 > B-8 DISPLAY 'ORD0009 >' ELSE
           DISPLAY 'ORD0009 =' END-IF END-IF.
      *TEST ORD0010
           IF A-9 < B-9 DISPLAY 'ORD0010 <' ELSE
           IF A-9 > B-9 DISPLAY 'ORD0010 >' ELSE
           DISPLAY 'ORD0010 =' END-IF END-IF.
      *TEST ORD0011
           IF A-10 < B-10 DISPLAY 'ORD0011 <' ELSE
           IF A-10 > B-10 DISPLAY 'ORD0011 >' ELSE
           DISPLAY 'ORD0011 =' END-IF END-IF.
      *TEST ORD0012
           IF A-11 < B-11 DISPLAY 'ORD0012 <' ELSE
           IF A-11 > B-11 DISPLAY 'ORD0012 >' ELSE
           DISPLAY 'ORD0012 =' END-IF END-IF.
      *TEST ORD0013
           IF A-12 < B-12 DISPLAY 'ORD0013 <' ELSE
           IF A-12 > B-12 DISPLAY 'ORD0013 >' ELSE
           DISPLAY 'ORD0013 =' END-IF END-IF.
      *TEST ORD0014
           IF A-13 < B-13 DISPLAY 'ORD0014 <' ELSE
           IF A-13 > B-13 DISPLAY 'ORD0014 >' ELSE
           DISPLAY 'ORD0014 =' END-IF END-IF.
      *TEST ORD0015
           IF A-14 < B-14 DISPLAY 'ORD0015 <' ELSE
           IF A-14 > B-14 DISPLAY 'ORD0015 >' ELSE
           DISPLAY 'ORD0015 =' END-IF END-IF.
      *TEST ORD0016
           IF A-15 < B-15 DISPLAY 'ORD0016 <' ELSE
           IF A-15 > B-15 DISPLAY 'ORD0016 >' ELSE
           DISPLAY 'ORD0016 =' END-IF END-IF.
      *TEST ORD0017
           IF A-16 < B-16 DISPLAY 'ORD0017 <' ELSE
           IF A-16 > B-16 DISPLAY 'ORD0017 >' ELSE
           DISPLAY 'ORD0017 =' END-IF END-IF.
      *TEST ORD0018
           IF A-17 < B-17 DISPLAY 'ORD0018 <' ELSE
           IF A-17 > B-17 DISPLAY 'ORD0018 >' ELSE
           DISPLAY 'ORD0018 =' END-IF END-IF.
      *TEST ORD0019
           IF A-18 < B-18 DISPLAY 'ORD0019 <' ELSE
           IF A-18 > B-18 DISPLAY 'ORD0019 >' ELSE
           DISPLAY 'ORD0019 =' END-IF END-IF.
      *TEST ORD0020
           IF A-19 < B-19 DISPLAY 'ORD0020 <' ELSE
           IF A-19 > B-19 DISPLAY 'ORD0020 >' ELSE
           DISPLAY 'ORD0020 =' END-IF END-IF.
      *TEST ORD0021
           IF A-20 < B-20 DISPLAY 'ORD0021 <' ELSE
           IF A-20 > B-20 DISPLAY 'ORD0021 >' ELSE
           DISPLAY 'ORD0021 =' END-IF END-IF.
      *TEST ORD0022
           IF A-21 < B-21 DISPLAY 'ORD0022 <' ELSE
           IF A-21 > B-21 DISPLAY 'ORD0022 >' ELSE
           DISPLAY 'ORD0022 =' END-IF END-IF.
      *TEST ORD0023
           IF A-22 < B-22 DISPLAY 'ORD0023 <' ELSE
           IF A-22 > B-22 DISPLAY 'ORD0023 >' ELSE
           DISPLAY 'ORD0023 =' END-IF END-IF.
      *TEST ORD0024
           IF A-23 < B-23 DISPLAY 'ORD0024 <' ELSE
           IF A-23 > B-23 DISPLAY 'ORD0024 >' ELSE
           DISPLAY 'ORD0024 =' END-IF END-IF.
      *TEST ORD0025
           IF A-24 < B-24 DISPLAY 'ORD0025 <' ELSE
           IF A-24 > B-24 DISPLAY 'ORD0025 >' ELSE
           DISPLAY 'ORD0025 =' END-IF END-IF.
      *TEST ORD0026
           IF A-25 < B-25 DISPLAY 'ORD0026 <' ELSE
           IF A-25 > B-25 DISPLAY 'ORD0026 >' ELSE
           DISPLAY 'ORD0026 =' END-IF END-IF.
      *TEST ORD0027
           IF A-26 < B-26 DISPLAY 'ORD0027 <' ELSE
           IF A-26 > B-26 DISPLAY 'ORD0027 >' ELSE
           DISPLAY 'ORD0027 =' END-IF END-IF.
      *TEST ORD0028
           IF A-27 < B-27 DISPLAY 'ORD0028 <' ELSE
           IF A-27 > B-27 DISPLAY 'ORD0028 >' ELSE
           DISPLAY 'ORD0028 =' END-IF END-IF.
      *TEST ORD0029
           IF A-28 < B-28 DISPLAY 'ORD0029 <' ELSE
           IF A-28 > B-28 DISPLAY 'ORD0029 >' ELSE
           DISPLAY 'ORD0029 =' END-IF END-IF.
      *TEST ORD0030
           IF A-29 < B-29 DISPLAY 'ORD0030 <' ELSE
           IF A-29 > B-29 DISPLAY 'ORD0030 >' ELSE
           DISPLAY 'ORD0030 =' END-IF END-IF.
      *TEST ORD0031
           IF A-30 < B-30 DISPLAY 'ORD0031 <' ELSE
           IF A-30 > B-30 DISPLAY 'ORD0031 >' ELSE
           DISPLAY 'ORD0031 =' END-IF END-IF.
      *TEST ORD0032
           IF A-31 < B-31 DISPLAY 'ORD0032 <' ELSE
           IF A-31 > B-31 DISPLAY 'ORD0032 >' ELSE
           DISPLAY 'ORD0032 =' END-IF END-IF.
      *TEST ORD0033
           IF A-32 < B-32 DISPLAY 'ORD0033 <' ELSE
           IF A-32 > B-32 DISPLAY 'ORD0033 >' ELSE
           DISPLAY 'ORD0033 =' END-IF END-IF.
      *TEST ORD0034
           IF A-33 < B-33 DISPLAY 'ORD0034 <' ELSE
           IF A-33 > B-33 DISPLAY 'ORD0034 >' ELSE
           DISPLAY 'ORD0034 =' END-IF END-IF.
      *TEST ORD0035
           IF A-34 < B-34 DISPLAY 'ORD0035 <' ELSE
           IF A-34 > B-34 DISPLAY 'ORD0035 >' ELSE
           DISPLAY 'ORD0035 =' END-IF END-IF.
      *TEST ORD0036
           IF A-35 < B-35 DISPLAY 'ORD0036 <' ELSE
           IF A-35 > B-35 DISPLAY 'ORD0036 >' ELSE
           DISPLAY 'ORD0036 =' END-IF END-IF.
      *TEST ORD0037
           IF A-36 < B-36 DISPLAY 'ORD0037 <' ELSE
           IF A-36 > B-36 DISPLAY 'ORD0037 >' ELSE
           DISPLAY 'ORD0037 =' END-IF END-IF.
      *TEST ORD0038
           IF A-37 < B-37 DISPLAY 'ORD0038 <' ELSE
           IF A-37 > B-37 DISPLAY 'ORD0038 >' ELSE
           DISPLAY 'ORD0038 =' END-IF END-IF.
      *TEST ORD0039
           IF A-38 < B-38 DISPLAY 'ORD0039 <' ELSE
           IF A-38 > B-38 DISPLAY 'ORD0039 >' ELSE
           DISPLAY 'ORD0039 =' END-IF END-IF.
      *TEST ORD0040
           IF A-39 < B-39 DISPLAY 'ORD0040 <' ELSE
           IF A-39 > B-39 DISPLAY 'ORD0040 >' ELSE
           DISPLAY 'ORD0040 =' END-IF END-IF.
      *TEST ORD0041
           IF A-40 < B-40 DISPLAY 'ORD0041 <' ELSE
           IF A-40 > B-40 DISPLAY 'ORD0041 >' ELSE
           DISPLAY 'ORD0041 =' END-IF END-IF.
      *TEST ORD0042
           IF A-41 < B-41 DISPLAY 'ORD0042 <' ELSE
           IF A-41 > B-41 DISPLAY 'ORD0042 >' ELSE
           DISPLAY 'ORD0042 =' END-IF END-IF.
      *TEST ORD0043
           IF A-42 < B-42 DISPLAY 'ORD0043 <' ELSE
           IF A-42 > B-42 DISPLAY 'ORD0043 >' ELSE
           DISPLAY 'ORD0043 =' END-IF END-IF.
      *TEST ORD0044
           IF A-43 < B-43 DISPLAY 'ORD0044 <' ELSE
           IF A-43 > B-43 DISPLAY 'ORD0044 >' ELSE
           DISPLAY 'ORD0044 =' END-IF END-IF.
      *TEST ORD0045
           IF A-44 < B-44 DISPLAY 'ORD0045 <' ELSE
           IF A-44 > B-44 DISPLAY 'ORD0045 >' ELSE
           DISPLAY 'ORD0045 =' END-IF END-IF.
      *TEST ORD0046
           IF A-45 < B-45 DISPLAY 'ORD0046 <' ELSE
           IF A-45 > B-45 DISPLAY 'ORD0046 >' ELSE
           DISPLAY 'ORD0046 =' END-IF END-IF.
      *TEST ORD0047
           IF A-46 < B-46 DISPLAY 'ORD0047 <' ELSE
           IF A-46 > B-46 DISPLAY 'ORD0047 >' ELSE
           DISPLAY 'ORD0047 =' END-IF END-IF.
      *TEST ORD0048
           IF A-47 < B-47 DISPLAY 'ORD0048 <' ELSE
           IF A-47 > B-47 DISPLAY 'ORD0048 >' ELSE
           DISPLAY 'ORD0048 =' END-IF END-IF.
      *TEST ORD0049
           IF A-48 < B-48 DISPLAY 'ORD0049 <' ELSE
           IF A-48 > B-48 DISPLAY 'ORD0049 >' ELSE
           DISPLAY 'ORD0049 =' END-IF END-IF.
      *TEST ORD0050
           IF A-49 < B-49 DISPLAY 'ORD0050 <' ELSE
           IF A-49 > B-49 DISPLAY 'ORD0050 >' ELSE
           DISPLAY 'ORD0050 =' END-IF END-IF.
      *TEST ORD0051
           IF A-50 < B-50 DISPLAY 'ORD0051 <' ELSE
           IF A-50 > B-50 DISPLAY 'ORD0051 >' ELSE
           DISPLAY 'ORD0051 =' END-IF END-IF.
      *TEST ORD0052
           IF A-51 < B-51 DISPLAY 'ORD0052 <' ELSE
           IF A-51 > B-51 DISPLAY 'ORD0052 >' ELSE
           DISPLAY 'ORD0052 =' END-IF END-IF.
      *TEST ORD0053
           IF A-52 < B-52 DISPLAY 'ORD0053 <' ELSE
           IF A-52 > B-52 DISPLAY 'ORD0053 >' ELSE
           DISPLAY 'ORD0053 =' END-IF END-IF.
      *TEST ORD0054
           IF A-53 < B-53 DISPLAY 'ORD0054 <' ELSE
           IF A-53 > B-53 DISPLAY 'ORD0054 >' ELSE
           DISPLAY 'ORD0054 =' END-IF END-IF.
      *TEST ORD0055
           IF A-54 < B-54 DISPLAY 'ORD0055 <' ELSE
           IF A-54 > B-54 DISPLAY 'ORD0055 >' ELSE
           DISPLAY 'ORD0055 =' END-IF END-IF.
      *TEST ORD0056
           IF A-55 < B-55 DISPLAY 'ORD0056 <' ELSE
           IF A-55 > B-55 DISPLAY 'ORD0056 >' ELSE
           DISPLAY 'ORD0056 =' END-IF END-IF.
      *TEST ORD0057
           IF A-56 < B-56 DISPLAY 'ORD0057 <' ELSE
           IF A-56 > B-56 DISPLAY 'ORD0057 >' ELSE
           DISPLAY 'ORD0057 =' END-IF END-IF.
      *TEST ORD0058
           IF A-57 < B-57 DISPLAY 'ORD0058 <' ELSE
           IF A-57 > B-57 DISPLAY 'ORD0058 >' ELSE
           DISPLAY 'ORD0058 =' END-IF END-IF.
      *TEST ORD0059
           IF A-58 < B-58 DISPLAY 'ORD0059 <' ELSE
           IF A-58 > B-58 DISPLAY 'ORD0059 >' ELSE
           DISPLAY 'ORD0059 =' END-IF END-IF.
      *TEST ORD0060
           IF A-59 < B-59 DISPLAY 'ORD0060 <' ELSE
           IF A-59 > B-59 DISPLAY 'ORD0060 >' ELSE
           DISPLAY 'ORD0060 =' END-IF END-IF.
      *TEST ORD0061
           IF A-60 < B-60 DISPLAY 'ORD0061 <' ELSE
           IF A-60 > B-60 DISPLAY 'ORD0061 >' ELSE
           DISPLAY 'ORD0061 =' END-IF END-IF.
      *TEST ORD0062
           IF A-61 < B-61 DISPLAY 'ORD0062 <' ELSE
           IF A-61 > B-61 DISPLAY 'ORD0062 >' ELSE
           DISPLAY 'ORD0062 =' END-IF END-IF.
      *TEST ORD0063
           IF A-62 < B-62 DISPLAY 'ORD0063 <' ELSE
           IF A-62 > B-62 DISPLAY 'ORD0063 >' ELSE
           DISPLAY 'ORD0063 =' END-IF END-IF.
      *TEST ORD0064
           IF A-63 < B-63 DISPLAY 'ORD0064 <' ELSE
           IF A-63 > B-63 DISPLAY 'ORD0064 >' ELSE
           DISPLAY 'ORD0064 =' END-IF END-IF.
      *TEST ORD0065
           IF A-64 < B-64 DISPLAY 'ORD0065 <' ELSE
           IF A-64 > B-64 DISPLAY 'ORD0065 >' ELSE
           DISPLAY 'ORD0065 =' END-IF END-IF.
      *TEST ORD0066
           IF A-65 < B-65 DISPLAY 'ORD0066 <' ELSE
           IF A-65 > B-65 DISPLAY 'ORD0066 >' ELSE
           DISPLAY 'ORD0066 =' END-IF END-IF.
      *TEST ORD0067
           IF A-66 < B-66 DISPLAY 'ORD0067 <' ELSE
           IF A-66 > B-66 DISPLAY 'ORD0067 >' ELSE
           DISPLAY 'ORD0067 =' END-IF END-IF.
      *TEST ORD0068
           IF A-67 < B-67 DISPLAY 'ORD0068 <' ELSE
           IF A-67 > B-67 DISPLAY 'ORD0068 >' ELSE
           DISPLAY 'ORD0068 =' END-IF END-IF.
      *TEST ORD0069
           IF A-68 < B-68 DISPLAY 'ORD0069 <' ELSE
           IF A-68 > B-68 DISPLAY 'ORD0069 >' ELSE
           DISPLAY 'ORD0069 =' END-IF END-IF.
      *TEST ORD0070
           IF A-69 < B-69 DISPLAY 'ORD0070 <' ELSE
           IF A-69 > B-69 DISPLAY 'ORD0070 >' ELSE
           DISPLAY 'ORD0070 =' END-IF END-IF.
      *TEST ORD0071
           IF A-70 < B-70 DISPLAY 'ORD0071 <' ELSE
           IF A-70 > B-70 DISPLAY 'ORD0071 >' ELSE
           DISPLAY 'ORD0071 =' END-IF END-IF.
      *TEST ORD0072
           IF A-71 < B-71 DISPLAY 'ORD0072 <' ELSE
           IF A-71 > B-71 DISPLAY 'ORD0072 >' ELSE
           DISPLAY 'ORD0072 =' END-IF END-IF.
      *TEST ORD0073
           IF A-72 < B-72 DISPLAY 'ORD0073 <' ELSE
           IF A-72 > B-72 DISPLAY 'ORD0073 >' ELSE
           DISPLAY 'ORD0073 =' END-IF END-IF.
      *TEST ORD0074
           IF A-73 < B-73 DISPLAY 'ORD0074 <' ELSE
           IF A-73 > B-73 DISPLAY 'ORD0074 >' ELSE
           DISPLAY 'ORD0074 =' END-IF END-IF.
      *TEST ORD0075
           IF A-74 < B-74 DISPLAY 'ORD0075 <' ELSE
           IF A-74 > B-74 DISPLAY 'ORD0075 >' ELSE
           DISPLAY 'ORD0075 =' END-IF END-IF.
      *TEST ORD0076
           IF A-75 < B-75 DISPLAY 'ORD0076 <' ELSE
           IF A-75 > B-75 DISPLAY 'ORD0076 >' ELSE
           DISPLAY 'ORD0076 =' END-IF END-IF.
      *TEST ORD0077
           IF A-76 < B-76 DISPLAY 'ORD0077 <' ELSE
           IF A-76 > B-76 DISPLAY 'ORD0077 >' ELSE
           DISPLAY 'ORD0077 =' END-IF END-IF.
      *TEST ORD0078
           IF A-77 < B-77 DISPLAY 'ORD0078 <' ELSE
           IF A-77 > B-77 DISPLAY 'ORD0078 >' ELSE
           DISPLAY 'ORD0078 =' END-IF END-IF.
      *TEST ORD0079
           IF A-78 < B-78 DISPLAY 'ORD0079 <' ELSE
           IF A-78 > B-78 DISPLAY 'ORD0079 >' ELSE
           DISPLAY 'ORD0079 =' END-IF END-IF.
      *TEST ORD0080
           IF A-79 < B-79 DISPLAY 'ORD0080 <' ELSE
           IF A-79 > B-79 DISPLAY 'ORD0080 >' ELSE
           DISPLAY 'ORD0080 =' END-IF END-IF.
      *TEST ORD0081
           IF A-80 < B-80 DISPLAY 'ORD0081 <' ELSE
           IF A-80 > B-80 DISPLAY 'ORD0081 >' ELSE
           DISPLAY 'ORD0081 =' END-IF END-IF.
      *TEST ORD0082
           IF A-81 < B-81 DISPLAY 'ORD0082 <' ELSE
           IF A-81 > B-81 DISPLAY 'ORD0082 >' ELSE
           DISPLAY 'ORD0082 =' END-IF END-IF.
      *TEST ORD0083
           IF A-82 < B-82 DISPLAY 'ORD0083 <' ELSE
           IF A-82 > B-82 DISPLAY 'ORD0083 >' ELSE
           DISPLAY 'ORD0083 =' END-IF END-IF.
      *TEST ORD0084
           IF A-83 < B-83 DISPLAY 'ORD0084 <' ELSE
           IF A-83 > B-83 DISPLAY 'ORD0084 >' ELSE
           DISPLAY 'ORD0084 =' END-IF END-IF.
      *TEST ORD0085
           IF A-84 < B-84 DISPLAY 'ORD0085 <' ELSE
           IF A-84 > B-84 DISPLAY 'ORD0085 >' ELSE
           DISPLAY 'ORD0085 =' END-IF END-IF.
      *TEST ORD0086
           IF A-85 < B-85 DISPLAY 'ORD0086 <' ELSE
           IF A-85 > B-85 DISPLAY 'ORD0086 >' ELSE
           DISPLAY 'ORD0086 =' END-IF END-IF.
      *TEST ORD0087
           IF A-86 < B-86 DISPLAY 'ORD0087 <' ELSE
           IF A-86 > B-86 DISPLAY 'ORD0087 >' ELSE
           DISPLAY 'ORD0087 =' END-IF END-IF.
      *TEST ORD0088
           IF A-87 < B-87 DISPLAY 'ORD0088 <' ELSE
           IF A-87 > B-87 DISPLAY 'ORD0088 >' ELSE
           DISPLAY 'ORD0088 =' END-IF END-IF.
      *TEST ORD0089
           IF A-88 < B-88 DISPLAY 'ORD0089 <' ELSE
           IF A-88 > B-88 DISPLAY 'ORD0089 >' ELSE
           DISPLAY 'ORD0089 =' END-IF END-IF.
      *TEST ORD0090
           IF A-89 < B-89 DISPLAY 'ORD0090 <' ELSE
           IF A-89 > B-89 DISPLAY 'ORD0090 >' ELSE
           DISPLAY 'ORD0090 =' END-IF END-IF.
      *TEST ORD0091
           IF A-90 < B-90 DISPLAY 'ORD0091 <' ELSE
           IF A-90 > B-90 DISPLAY 'ORD0091 >' ELSE
           DISPLAY 'ORD0091 =' END-IF END-IF.
      *TEST ORD0092
           IF A-91 < B-91 DISPLAY 'ORD0092 <' ELSE
           IF A-91 > B-91 DISPLAY 'ORD0092 >' ELSE
           DISPLAY 'ORD0092 =' END-IF END-IF.
      *TEST ORD0093
           IF A-92 < B-92 DISPLAY 'ORD0093 <' ELSE
           IF A-92 > B-92 DISPLAY 'ORD0093 >' ELSE
           DISPLAY 'ORD0093 =' END-IF END-IF.
      *TEST ORD0094
           IF A-93 < B-93 DISPLAY 'ORD0094 <' ELSE
           IF A-93 > B-93 DISPLAY 'ORD0094 >' ELSE
           DISPLAY 'ORD0094 =' END-IF END-IF.
      *TEST ORD0095
           IF A-94 < B-94 DISPLAY 'ORD0095 <' ELSE
           IF A-94 > B-94 DISPLAY 'ORD0095 >' ELSE
           DISPLAY 'ORD0095 =' END-IF END-IF.
      *TEST ORD0096
           IF A-95 < B-95 DISPLAY 'ORD0096 <' ELSE
           IF A-95 > B-95 DISPLAY 'ORD0096 >' ELSE
           DISPLAY 'ORD0096 =' END-IF END-IF.
      *TEST ORD0097
           IF A-96 < B-96 DISPLAY 'ORD0097 <' ELSE
           IF A-96 > B-96 DISPLAY 'ORD0097 >' ELSE
           DISPLAY 'ORD0097 =' END-IF END-IF.
      *TEST ORD0098
           IF A-97 < B-97 DISPLAY 'ORD0098 <' ELSE
           IF A-97 > B-97 DISPLAY 'ORD0098 >' ELSE
           DISPLAY 'ORD0098 =' END-IF END-IF.
      *TEST ORD0099
           IF A-98 < B-98 DISPLAY 'ORD0099 <' ELSE
           IF A-98 > B-98 DISPLAY 'ORD0099 >' ELSE
           DISPLAY 'ORD0099 =' END-IF END-IF.
      *TEST ORD0100
           IF A-99 < B-99 DISPLAY 'ORD0100 <' ELSE
           IF A-99 > B-99 DISPLAY 'ORD0100 >' ELSE
           DISPLAY 'ORD0100 =' END-IF END-IF.
      *ENDTESTS
           DISPLAY '*END KORD01'
           STOP RUN.
