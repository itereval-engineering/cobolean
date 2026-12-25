       IDENTIFICATION DIVISION.
       PROGRAM-ID. KTRI01.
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
       01 T-0.
           05 X-0 PIC X(2) OCCURS 6.
       01 T-1.
           05 X-1 PIC X(2) OCCURS 4.
       01 T-2.
           05 X-2 PIC X(2) OCCURS 8.
       01 T-3.
           05 X-3 PIC X(2) OCCURS 8.
       01 T-4.
           05 X-4 PIC X(2) OCCURS 7.
       01 T-5.
           05 X-5 PIC X(2) OCCURS 6.
       01 T-6.
           05 X-6 PIC X(2) OCCURS 5.
       01 T-7.
           05 X-7 PIC X(2) OCCURS 4.
       01 T-8.
           05 X-8 PIC X(2) OCCURS 7.
       01 T-9.
           05 X-9 PIC X(2) OCCURS 4.
       01 T-10.
           05 X-10 PIC X(2) OCCURS 4.
       01 T-11.
           05 X-11 PIC X(2) OCCURS 6.
       01 T-12.
           05 X-12 PIC X(2) OCCURS 5.
       01 T-13.
           05 X-13 PIC X(2) OCCURS 4.
       01 T-14.
           05 X-14 PIC X(2) OCCURS 7.
       01 T-15.
           05 X-15 PIC X(2) OCCURS 6.
       01 T-16.
           05 X-16 PIC X(2) OCCURS 4.
       01 T-17.
           05 X-17 PIC X(2) OCCURS 4.
       01 T-18.
           05 X-18 PIC X(2) OCCURS 6.
       01 T-19.
           05 X-19 PIC X(2) OCCURS 4.
       01 T-20.
           05 X-20 PIC X(2) OCCURS 4.
       01 T-21.
           05 X-21 PIC X(2) OCCURS 5.
       01 T-22.
           05 X-22 PIC X(2) OCCURS 4.
       01 T-23.
           05 X-23 PIC X(2) OCCURS 8.
       01 T-24.
           05 X-24 PIC X(2) OCCURS 6.
       01 T-25.
           05 X-25 PIC X(2) OCCURS 6.
       01 T-26.
           05 X-26 PIC X(2) OCCURS 8.
       01 T-27.
           05 X-27 PIC X(2) OCCURS 7.
       01 T-28.
           05 X-28 PIC X(2) OCCURS 5.
       01 T-29.
           05 X-29 PIC X(2) OCCURS 6.
       01 T-30.
           05 X-30 PIC X(2) OCCURS 5.
       01 T-31.
           05 X-31 PIC X(2) OCCURS 8.
       01 T-32.
           05 X-32 PIC X(2) OCCURS 4.
       01 T-33.
           05 X-33 PIC X(2) OCCURS 6.
       01 T-34.
           05 X-34 PIC X(2) OCCURS 7.
       01 T-35.
           05 X-35 PIC X(2) OCCURS 7.
       01 T-36.
           05 X-36 PIC X(2) OCCURS 6.
       01 T-37.
           05 X-37 PIC X(2) OCCURS 7.
       01 T-38.
           05 X-38 PIC X(2) OCCURS 4.
       01 T-39.
           05 X-39 PIC X(2) OCCURS 8.
       01 T-40.
           05 X-40 PIC X(2) OCCURS 7.
       01 T-41.
           05 X-41 PIC X(2) OCCURS 8.
       01 T-42.
           05 X-42 PIC X(2) OCCURS 8.
       01 T-43.
           05 X-43 PIC X(2) OCCURS 7.
       01 T-44.
           05 X-44 PIC X(2) OCCURS 7.
       01 T-45.
           05 X-45 PIC X(2) OCCURS 5.
       01 T-46.
           05 X-46 PIC X(2) OCCURS 7.
       01 T-47.
           05 X-47 PIC X(2) OCCURS 6.
       01 T-48.
           05 X-48 PIC X(2) OCCURS 5.
       01 T-49.
           05 X-49 PIC X(2) OCCURS 7.
       01 T-50.
           05 X-50 PIC X(2) OCCURS 6.
       01 T-51.
           05 X-51 PIC X(2) OCCURS 4.
       01 T-52.
           05 X-52 PIC X(2) OCCURS 7.
       01 T-53.
           05 X-53 PIC X(2) OCCURS 8.
       01 T-54.
           05 X-54 PIC X(2) OCCURS 4.
       01 T-55.
           05 X-55 PIC X(2) OCCURS 8.
       01 T-56.
           05 X-56 PIC X(2) OCCURS 6.
       01 T-57.
           05 X-57 PIC X(2) OCCURS 7.
       01 T-58.
           05 X-58 PIC X(2) OCCURS 6.
       01 T-59.
           05 X-59 PIC X(2) OCCURS 8.
       01 T-60.
           05 X-60 PIC X(2) OCCURS 7.
       01 T-61.
           05 X-61 PIC X(2) OCCURS 8.
       01 T-62.
           05 X-62 PIC X(2) OCCURS 8.
       01 T-63.
           05 X-63 PIC X(2) OCCURS 7.
       01 T-64.
           05 X-64 PIC X(2) OCCURS 7.
       01 T-65.
           05 X-65 PIC X(2) OCCURS 7.
       01 T-66.
           05 X-66 PIC X(2) OCCURS 8.
       01 T-67.
           05 X-67 PIC X(2) OCCURS 4.
       01 T-68.
           05 X-68 PIC X(2) OCCURS 5.
       01 T-69.
           05 X-69 PIC X(2) OCCURS 6.
       01 T-70.
           05 X-70 PIC X(2) OCCURS 4.
       01 T-71.
           05 X-71 PIC X(2) OCCURS 6.
       01 T-72.
           05 X-72 PIC X(2) OCCURS 6.
       01 T-73.
           05 X-73 PIC X(2) OCCURS 8.
       01 T-74.
           05 X-74 PIC X(2) OCCURS 5.
       01 T-75.
           05 X-75 PIC X(2) OCCURS 7.
       01 T-76.
           05 X-76 PIC X(2) OCCURS 8.
       01 T-77.
           05 X-77 PIC X(2) OCCURS 6.
       01 T-78.
           05 X-78 PIC X(2) OCCURS 4.
       01 T-79.
           05 X-79 PIC X(2) OCCURS 4.
       01 T-80.
           05 X-80 PIC X(2) OCCURS 4.
       01 T-81.
           05 X-81 PIC X(2) OCCURS 6.
       01 T-82.
           05 X-82 PIC X(2) OCCURS 4.
       01 T-83.
           05 X-83 PIC X(2) OCCURS 4.
       01 T-84.
           05 X-84 PIC X(2) OCCURS 8.
       01 T-85.
           05 X-85 PIC X(2) OCCURS 5.
       01 T-86.
           05 X-86 PIC X(2) OCCURS 7.
       01 T-87.
           05 X-87 PIC X(2) OCCURS 5.
       01 T-88.
           05 X-88 PIC X(2) OCCURS 4.
       01 T-89.
           05 X-89 PIC X(2) OCCURS 6.
       01 T-90.
           05 X-90 PIC X(2) OCCURS 6.
       01 T-91.
           05 X-91 PIC X(2) OCCURS 6.
       01 T-92.
           05 X-92 PIC X(2) OCCURS 7.
       01 T-93.
           05 X-93 PIC X(2) OCCURS 5.
       01 T-94.
           05 X-94 PIC X(2) OCCURS 5.
       01 T-95.
           05 X-95 PIC X(2) OCCURS 8.
       01 T-96.
           05 X-96 PIC X(2) OCCURS 8.
       01 T-97.
           05 X-97 PIC X(2) OCCURS 7.
       01 T-98.
           05 X-98 PIC X(2) OCCURS 6.
       01 T-99.
           05 X-99 PIC X(2) OCCURS 4.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KTRI01'.
      *TEST TRI0001
           MOVE 'UFtwQY=qlnP:' TO T-0
           SORT X-0 DESCENDING KEY X-0
           DISPLAY 'TRI0001 <' T-0 '>'.
      *TEST TRI0002
           MOVE 'dxhOh3/I' TO T-1
           SORT X-1 DESCENDING KEY X-1
           DISPLAY 'TRI0002 <' T-1 '>'.
      *TEST TRI0003
           MOVE '?o?HjL)C+P70E_S/' TO T-2
           SORT X-2 DESCENDING KEY X-2
           DISPLAY 'TRI0003 <' T-2 '>'.
      *TEST TRI0004
           MOVE '1Q&IO2okDy?Z EBJ' TO T-3
           SORT X-3 DESCENDING KEY X-3
           DISPLAY 'TRI0004 <' T-3 '>'.
      *TEST TRI0005
           MOVE 'g2(lUjJ/j=Nk6T' TO T-4
           SORT X-4 ASCENDING KEY X-4
           DISPLAY 'TRI0005 <' T-4 '>'.
      *TEST TRI0006
           MOVE 'XjnDl2e)eSOB' TO T-5
           SORT X-5 DESCENDING KEY X-5
           DISPLAY 'TRI0006 <' T-5 '>'.
      *TEST TRI0007
           MOVE 'Vx2-8.<qAD' TO T-6
           SORT X-6 DESCENDING KEY X-6
           DISPLAY 'TRI0007 <' T-6 '>'.
      *TEST TRI0008
           MOVE '4qhDlM*O' TO T-7
           SORT X-7 DESCENDING KEY X-7
           DISPLAY 'TRI0008 <' T-7 '>'.
      *TEST TRI0009
           MOVE 'e_I<-Lae>LEhYc' TO T-8
           SORT X-8 ASCENDING KEY X-8
           DISPLAY 'TRI0009 <' T-8 '>'.
      *TEST TRI0010
           MOVE ':I6B5hJ5' TO T-9
           SORT X-9 ASCENDING KEY X-9
           DISPLAY 'TRI0010 <' T-9 '>'.
      *TEST TRI0011
           MOVE '(*Uul*d0' TO T-10
           SORT X-10 DESCENDING KEY X-10
           DISPLAY 'TRI0011 <' T-10 '>'.
      *TEST TRI0012
           MOVE 'f0yRM?SN<?.>' TO T-11
           SORT X-11 DESCENDING KEY X-11
           DISPLAY 'TRI0012 <' T-11 '>'.
      *TEST TRI0013
           MOVE 'K%zf?HrR:1' TO T-12
           SORT X-12 DESCENDING KEY X-12
           DISPLAY 'TRI0013 <' T-12 '>'.
      *TEST TRI0014
           MOVE '>L%,(G-b' TO T-13
           SORT X-13 ASCENDING KEY X-13
           DISPLAY 'TRI0014 <' T-13 '>'.
      *TEST TRI0015
           MOVE 'j1OJ8lZoH%:VWx' TO T-14
           SORT X-14 ASCENDING KEY X-14
           DISPLAY 'TRI0015 <' T-14 '>'.
      *TEST TRI0016
           MOVE ',z8T<<ossD:p' TO T-15
           SORT X-15 ASCENDING KEY X-15
           DISPLAY 'TRI0016 <' T-15 '>'.
      *TEST TRI0017
           MOVE 'xQUtVZ9.' TO T-16
           SORT X-16 DESCENDING KEY X-16
           DISPLAY 'TRI0017 <' T-16 '>'.
      *TEST TRI0018
           MOVE 'Lb2q:51T' TO T-17
           SORT X-17 ASCENDING KEY X-17
           DISPLAY 'TRI0018 <' T-17 '>'.
      *TEST TRI0019
           MOVE 'PL,f&EKn,&(0' TO T-18
           SORT X-18 DESCENDING KEY X-18
           DISPLAY 'TRI0019 <' T-18 '>'.
      *TEST TRI0020
           MOVE ' nWRn%kp' TO T-19
           SORT X-19 DESCENDING KEY X-19
           DISPLAY 'TRI0020 <' T-19 '>'.
      *TEST TRI0021
           MOVE 'YsG1MGsT' TO T-20
           SORT X-20 DESCENDING KEY X-20
           DISPLAY 'TRI0021 <' T-20 '>'.
      *TEST TRI0022
           MOVE 'mBkJg4Q)l.' TO T-21
           SORT X-21 ASCENDING KEY X-21
           DISPLAY 'TRI0022 <' T-21 '>'.
      *TEST TRI0023
           MOVE 'MeE*gp(M' TO T-22
           SORT X-22 DESCENDING KEY X-22
           DISPLAY 'TRI0023 <' T-22 '>'.
      *TEST TRI0024
           MOVE 'BKvGRm6:hpg4;,fo' TO T-23
           SORT X-23 ASCENDING KEY X-23
           DISPLAY 'TRI0024 <' T-23 '>'.
      *TEST TRI0025
           MOVE 'ImliC2Pb:0Yh' TO T-24
           SORT X-24 DESCENDING KEY X-24
           DISPLAY 'TRI0025 <' T-24 '>'.
      *TEST TRI0026
           MOVE 'Ym.ZA1YOkUcg' TO T-25
           SORT X-25 DESCENDING KEY X-25
           DISPLAY 'TRI0026 <' T-25 '>'.
      *TEST TRI0027
           MOVE 'tcmK)%w:VOUqv+iD' TO T-26
           SORT X-26 DESCENDING KEY X-26
           DISPLAY 'TRI0027 <' T-26 '>'.
      *TEST TRI0028
           MOVE 'Xd(vDOMdKwZcfp' TO T-27
           SORT X-27 ASCENDING KEY X-27
           DISPLAY 'TRI0028 <' T-27 '>'.
      *TEST TRI0029
           MOVE '0l_bwsFc()' TO T-28
           SORT X-28 ASCENDING KEY X-28
           DISPLAY 'TRI0029 <' T-28 '>'.
      *TEST TRI0030
           MOVE '2DnKyGVJ/c(n' TO T-29
           SORT X-29 ASCENDING KEY X-29
           DISPLAY 'TRI0030 <' T-29 '>'.
      *TEST TRI0031
           MOVE 'SlGN3znhUr' TO T-30
           SORT X-30 DESCENDING KEY X-30
           DISPLAY 'TRI0031 <' T-30 '>'.
      *TEST TRI0032
           MOVE '2MLTs4sio;DMCZ1Y' TO T-31
           SORT X-31 ASCENDING KEY X-31
           DISPLAY 'TRI0032 <' T-31 '>'.
      *TEST TRI0033
           MOVE '?mNKHJ-6' TO T-32
           SORT X-32 ASCENDING KEY X-32
           DISPLAY 'TRI0033 <' T-32 '>'.
      *TEST TRI0034
           MOVE '_93ZNZfd1kPg' TO T-33
           SORT X-33 ASCENDING KEY X-33
           DISPLAY 'TRI0034 <' T-33 '>'.
      *TEST TRI0035
           MOVE 'h>XL8wFH9m_;jj' TO T-34
           SORT X-34 ASCENDING KEY X-34
           DISPLAY 'TRI0035 <' T-34 '>'.
      *TEST TRI0036
           MOVE ',(D*7D:ydzrCu<' TO T-35
           SORT X-35 DESCENDING KEY X-35
           DISPLAY 'TRI0036 <' T-35 '>'.
      *TEST TRI0037
           MOVE 'j,6s5&KPX&xe' TO T-36
           SORT X-36 ASCENDING KEY X-36
           DISPLAY 'TRI0037 <' T-36 '>'.
      *TEST TRI0038
           MOVE 'K7is*Z>ZnvuQpo' TO T-37
           SORT X-37 ASCENDING KEY X-37
           DISPLAY 'TRI0038 <' T-37 '>'.
      *TEST TRI0039
           MOVE 'yCE2/IUt' TO T-38
           SORT X-38 DESCENDING KEY X-38
           DISPLAY 'TRI0039 <' T-38 '>'.
      *TEST TRI0040
           MOVE '17I rKVng:53r*q0' TO T-39
           SORT X-39 ASCENDING KEY X-39
           DISPLAY 'TRI0040 <' T-39 '>'.
      *TEST TRI0041
           MOVE '3JZzz<K8g)cEhX' TO T-40
           SORT X-40 ASCENDING KEY X-40
           DISPLAY 'TRI0041 <' T-40 '>'.
      *TEST TRI0042
           MOVE 'fuDi/Wr3Ni8,<9?q' TO T-41
           SORT X-41 ASCENDING KEY X-41
           DISPLAY 'TRI0042 <' T-41 '>'.
      *TEST TRI0043
           MOVE 'ZlN9t.X&9NX6aVEw' TO T-42
           SORT X-42 ASCENDING KEY X-42
           DISPLAY 'TRI0043 <' T-42 '>'.
      *TEST TRI0044
           MOVE 'T6E/MY;I6WLbj-' TO T-43
           SORT X-43 ASCENDING KEY X-43
           DISPLAY 'TRI0044 <' T-43 '>'.
      *TEST TRI0045
           MOVE 'v(IqLqFgpeMtJ%' TO T-44
           SORT X-44 ASCENDING KEY X-44
           DISPLAY 'TRI0045 <' T-44 '>'.
      *TEST TRI0046
           MOVE '&<duyT4BVI' TO T-45
           SORT X-45 ASCENDING KEY X-45
           DISPLAY 'TRI0046 <' T-45 '>'.
      *TEST TRI0047
           MOVE 'Mj(0e+4O%i;4K<' TO T-46
           SORT X-46 ASCENDING KEY X-46
           DISPLAY 'TRI0047 <' T-46 '>'.
      *TEST TRI0048
           MOVE 'T%H5yt5mevGe' TO T-47
           SORT X-47 ASCENDING KEY X-47
           DISPLAY 'TRI0048 <' T-47 '>'.
      *TEST TRI0049
           MOVE '<JOa?P:O?0' TO T-48
           SORT X-48 ASCENDING KEY X-48
           DISPLAY 'TRI0049 <' T-48 '>'.
      *TEST TRI0050
           MOVE 'H1/qALJ5XCOmjV' TO T-49
           SORT X-49 ASCENDING KEY X-49
           DISPLAY 'TRI0050 <' T-49 '>'.
      *TEST TRI0051
           MOVE 'eu89.+t,W5Ko' TO T-50
           SORT X-50 ASCENDING KEY X-50
           DISPLAY 'TRI0051 <' T-50 '>'.
      *TEST TRI0052
           MOVE 'gKabSnK*' TO T-51
           SORT X-51 ASCENDING KEY X-51
           DISPLAY 'TRI0052 <' T-51 '>'.
      *TEST TRI0053
           MOVE 'I j0&8rEx<YBzn' TO T-52
           SORT X-52 DESCENDING KEY X-52
           DISPLAY 'TRI0053 <' T-52 '>'.
      *TEST TRI0054
           MOVE '+u<KrA%sSf9S(o%A' TO T-53
           SORT X-53 DESCENDING KEY X-53
           DISPLAY 'TRI0054 <' T-53 '>'.
      *TEST TRI0055
           MOVE '.?=N8nIs' TO T-54
           SORT X-54 ASCENDING KEY X-54
           DISPLAY 'TRI0055 <' T-54 '>'.
      *TEST TRI0056
           MOVE 'NB01(RbqwSLI(ow_' TO T-55
           SORT X-55 DESCENDING KEY X-55
           DISPLAY 'TRI0056 <' T-55 '>'.
      *TEST TRI0057
           MOVE '(n5:OlgiW=ds' TO T-56
           SORT X-56 DESCENDING KEY X-56
           DISPLAY 'TRI0057 <' T-56 '>'.
      *TEST TRI0058
           MOVE 'PvX P-:wsxm+u5' TO T-57
           SORT X-57 DESCENDING KEY X-57
           DISPLAY 'TRI0058 <' T-57 '>'.
      *TEST TRI0059
           MOVE 'nVY,9D=+*L-2' TO T-58
           SORT X-58 ASCENDING KEY X-58
           DISPLAY 'TRI0059 <' T-58 '>'.
      *TEST TRI0060
           MOVE '// _.6VQ9Y.&N_gT' TO T-59
           SORT X-59 DESCENDING KEY X-59
           DISPLAY 'TRI0060 <' T-59 '>'.
      *TEST TRI0061
           MOVE 'Qg5WiOhcagb8ea' TO T-60
           SORT X-60 ASCENDING KEY X-60
           DISPLAY 'TRI0061 <' T-60 '>'.
      *TEST TRI0062
           MOVE '(fh1xAHZBpGb/PJ&' TO T-61
           SORT X-61 DESCENDING KEY X-61
           DISPLAY 'TRI0062 <' T-61 '>'.
      *TEST TRI0063
           MOVE 'NRaM0zqAkyOZMA?o' TO T-62
           SORT X-62 ASCENDING KEY X-62
           DISPLAY 'TRI0063 <' T-62 '>'.
      *TEST TRI0064
           MOVE ',bI6&cqb;?<HOs' TO T-63
           SORT X-63 DESCENDING KEY X-63
           DISPLAY 'TRI0064 <' T-63 '>'.
      *TEST TRI0065
           MOVE '4:EX>)2GRWc?Sq' TO T-64
           SORT X-64 DESCENDING KEY X-64
           DISPLAY 'TRI0065 <' T-64 '>'.
      *TEST TRI0066
           MOVE 'h;L)/N-<yZh&Om' TO T-65
           SORT X-65 DESCENDING KEY X-65
           DISPLAY 'TRI0066 <' T-65 '>'.
      *TEST TRI0067
           MOVE 'rqkhpfVjoJz-R?IB' TO T-66
           SORT X-66 DESCENDING KEY X-66
           DISPLAY 'TRI0067 <' T-66 '>'.
      *TEST TRI0068
           MOVE 'b,5s,Crl' TO T-67
           SORT X-67 DESCENDING KEY X-67
           DISPLAY 'TRI0068 <' T-67 '>'.
      *TEST TRI0069
           MOVE ':1Q&oIwOeg' TO T-68
           SORT X-68 DESCENDING KEY X-68
           DISPLAY 'TRI0069 <' T-68 '>'.
      *TEST TRI0070
           MOVE 'ulv_L-=TlbFG' TO T-69
           SORT X-69 ASCENDING KEY X-69
           DISPLAY 'TRI0070 <' T-69 '>'.
      *TEST TRI0071
           MOVE '?BMJL5:Z' TO T-70
           SORT X-70 ASCENDING KEY X-70
           DISPLAY 'TRI0071 <' T-70 '>'.
      *TEST TRI0072
           MOVE 'IxapH;uni2kx' TO T-71
           SORT X-71 DESCENDING KEY X-71
           DISPLAY 'TRI0072 <' T-71 '>'.
      *TEST TRI0073
           MOVE '%9j;0Tw=KsxI' TO T-72
           SORT X-72 DESCENDING KEY X-72
           DISPLAY 'TRI0073 <' T-72 '>'.
      *TEST TRI0074
           MOVE '>g:-jU(Inu/fs*S5' TO T-73
           SORT X-73 DESCENDING KEY X-73
           DISPLAY 'TRI0074 <' T-73 '>'.
      *TEST TRI0075
           MOVE '%pJll:P*P/' TO T-74
           SORT X-74 ASCENDING KEY X-74
           DISPLAY 'TRI0075 <' T-74 '>'.
      *TEST TRI0076
           MOVE 'v.xQ/NAvFyG.hX' TO T-75
           SORT X-75 DESCENDING KEY X-75
           DISPLAY 'TRI0076 <' T-75 '>'.
      *TEST TRI0077
           MOVE 'spm>rTUeftg)PRl+' TO T-76
           SORT X-76 ASCENDING KEY X-76
           DISPLAY 'TRI0077 <' T-76 '>'.
      *TEST TRI0078
           MOVE '58*YvP)(jU2P' TO T-77
           SORT X-77 ASCENDING KEY X-77
           DISPLAY 'TRI0078 <' T-77 '>'.
      *TEST TRI0079
           MOVE 'B7-/-Nb8' TO T-78
           SORT X-78 ASCENDING KEY X-78
           DISPLAY 'TRI0079 <' T-78 '>'.
      *TEST TRI0080
           MOVE 'CO3(D-Kl' TO T-79
           SORT X-79 ASCENDING KEY X-79
           DISPLAY 'TRI0080 <' T-79 '>'.
      *TEST TRI0081
           MOVE 'HQ7C+)K=' TO T-80
           SORT X-80 ASCENDING KEY X-80
           DISPLAY 'TRI0081 <' T-80 '>'.
      *TEST TRI0082
           MOVE 'MtqsQWu3-8l+' TO T-81
           SORT X-81 ASCENDING KEY X-81
           DISPLAY 'TRI0082 <' T-81 '>'.
      *TEST TRI0083
           MOVE 'UiO1KJbl' TO T-82
           SORT X-82 ASCENDING KEY X-82
           DISPLAY 'TRI0083 <' T-82 '>'.
      *TEST TRI0084
           MOVE 'g7Fbn6R7' TO T-83
           SORT X-83 DESCENDING KEY X-83
           DISPLAY 'TRI0084 <' T-83 '>'.
      *TEST TRI0085
           MOVE '>E7F3d+c00i&ynRL' TO T-84
           SORT X-84 DESCENDING KEY X-84
           DISPLAY 'TRI0085 <' T-84 '>'.
      *TEST TRI0086
           MOVE 'iwVNmy6xX&' TO T-85
           SORT X-85 ASCENDING KEY X-85
           DISPLAY 'TRI0086 <' T-85 '>'.
      *TEST TRI0087
           MOVE 'iY_e+0o2<XkwOO' TO T-86
           SORT X-86 DESCENDING KEY X-86
           DISPLAY 'TRI0087 <' T-86 '>'.
      *TEST TRI0088
           MOVE 'kDY=LwC=GI' TO T-87
           SORT X-87 DESCENDING KEY X-87
           DISPLAY 'TRI0088 <' T-87 '>'.
      *TEST TRI0089
           MOVE 'R=.liNjr' TO T-88
           SORT X-88 DESCENDING KEY X-88
           DISPLAY 'TRI0089 <' T-88 '>'.
      *TEST TRI0090
           MOVE '_TT_7gR BXF4' TO T-89
           SORT X-89 ASCENDING KEY X-89
           DISPLAY 'TRI0090 <' T-89 '>'.
      *TEST TRI0091
           MOVE 'LR(7fEapPNjh' TO T-90
           SORT X-90 DESCENDING KEY X-90
           DISPLAY 'TRI0091 <' T-90 '>'.
      *TEST TRI0092
           MOVE '4yCb5J<F;a:E' TO T-91
           SORT X-91 DESCENDING KEY X-91
           DISPLAY 'TRI0092 <' T-91 '>'.
      *TEST TRI0093
           MOVE 'NsO)1&b6EfMw.g' TO T-92
           SORT X-92 ASCENDING KEY X-92
           DISPLAY 'TRI0093 <' T-92 '>'.
      *TEST TRI0094
           MOVE 'xa85tLnh<Q' TO T-93
           SORT X-93 ASCENDING KEY X-93
           DISPLAY 'TRI0094 <' T-93 '>'.
      *TEST TRI0095
           MOVE ' 2k&+gUteL' TO T-94
           SORT X-94 ASCENDING KEY X-94
           DISPLAY 'TRI0095 <' T-94 '>'.
      *TEST TRI0096
           MOVE '*/>gKj?Vlst;OyVI' TO T-95
           SORT X-95 ASCENDING KEY X-95
           DISPLAY 'TRI0096 <' T-95 '>'.
      *TEST TRI0097
           MOVE ')+jqwUWl,Gx%)-eK' TO T-96
           SORT X-96 ASCENDING KEY X-96
           DISPLAY 'TRI0097 <' T-96 '>'.
      *TEST TRI0098
           MOVE 'HFNC7Es=H)egaX' TO T-97
           SORT X-97 ASCENDING KEY X-97
           DISPLAY 'TRI0098 <' T-97 '>'.
      *TEST TRI0099
           MOVE 'hf5*?xVpsQqL' TO T-98
           SORT X-98 ASCENDING KEY X-98
           DISPLAY 'TRI0099 <' T-98 '>'.
      *TEST TRI0100
           MOVE 'zVAVF;%T' TO T-99
           SORT X-99 DESCENDING KEY X-99
           DISPLAY 'TRI0100 <' T-99 '>'.
      *ENDTESTS
           DISPLAY '*END KTRI01'
           STOP RUN.
