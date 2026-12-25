       IDENTIFICATION DIVISION.
       PROGRAM-ID. KJUT01.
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
       01 B-0 PIC X(18) JUSTIFIED RIGHT.
       01 B-1 PIC X(14).
       01 B-2 PIC X(13).
       01 B-3 PIC X(16) JUSTIFIED RIGHT.
       01 B-4 PIC X(19) JUSTIFIED RIGHT.
       01 B-5 PIC X(16) JUSTIFIED RIGHT.
       01 B-6 PIC X(14) JUSTIFIED RIGHT.
       01 B-7 PIC X(16).
       01 B-8 PIC X(11) JUSTIFIED RIGHT.
       01 B-9 PIC X(19) JUSTIFIED RIGHT.
       01 B-10 PIC X(18).
       01 B-11 PIC X(9) JUSTIFIED RIGHT.
       01 B-12 PIC X(2).
       01 B-13 PIC X(8) JUSTIFIED RIGHT.
       01 B-14 PIC X(19).
       01 B-15 PIC X(19).
       01 B-16 PIC X(1) JUSTIFIED RIGHT.
       01 B-17 PIC X(18).
       01 B-18 PIC X(13) JUSTIFIED RIGHT.
       01 B-19 PIC X(7).
       01 B-20 PIC X(20) JUSTIFIED RIGHT.
       01 B-21 PIC X(1) JUSTIFIED RIGHT.
       01 B-22 PIC X(11).
       01 B-23 PIC X(8).
       01 B-24 PIC X(17) JUSTIFIED RIGHT.
       01 B-25 PIC X(8) JUSTIFIED RIGHT.
       01 B-26 PIC X(2) JUSTIFIED RIGHT.
       01 B-27 PIC X(4) JUSTIFIED RIGHT.
       01 B-28 PIC X(9) JUSTIFIED RIGHT.
       01 B-29 PIC X(3) JUSTIFIED RIGHT.
       01 B-30 PIC X(18).
       01 B-31 PIC X(17) JUSTIFIED RIGHT.
       01 B-32 PIC X(12) JUSTIFIED RIGHT.
       01 B-33 PIC X(12).
       01 B-34 PIC X(4) JUSTIFIED RIGHT.
       01 B-35 PIC X(6) JUSTIFIED RIGHT.
       01 B-36 PIC X(15) JUSTIFIED RIGHT.
       01 B-37 PIC X(14) JUSTIFIED RIGHT.
       01 B-38 PIC X(15).
       01 B-39 PIC X(11) JUSTIFIED RIGHT.
       01 B-40 PIC X(6).
       01 B-41 PIC X(2) JUSTIFIED RIGHT.
       01 B-42 PIC X(12) JUSTIFIED RIGHT.
       01 B-43 PIC X(4) JUSTIFIED RIGHT.
       01 B-44 PIC X(2) JUSTIFIED RIGHT.
       01 B-45 PIC X(12) JUSTIFIED RIGHT.
       01 B-46 PIC X(14).
       01 B-47 PIC X(18) JUSTIFIED RIGHT.
       01 B-48 PIC X(9).
       01 B-49 PIC X(4).
       01 B-50 PIC X(7).
       01 B-51 PIC X(2).
       01 B-52 PIC X(7) JUSTIFIED RIGHT.
       01 B-53 PIC X(13) JUSTIFIED RIGHT.
       01 B-54 PIC X(7) JUSTIFIED RIGHT.
       01 B-55 PIC X(1).
       01 B-56 PIC X(9) JUSTIFIED RIGHT.
       01 B-57 PIC X(16).
       01 B-58 PIC X(12).
       01 B-59 PIC X(20) JUSTIFIED RIGHT.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KJUT01'.
      *TEST JUT0001
           MOVE ALL 'PQ' TO B-0
           DISPLAY 'JUT0001 <' B-0 '>'.
      *TEST JUT0002
           MOVE ALL 'PQRSTU' TO B-1
           DISPLAY 'JUT0002 <' B-1 '>'.
      *TEST JUT0003
           MOVE ALL 'PQRSTU' TO B-2
           DISPLAY 'JUT0003 <' B-2 '>'.
      *TEST JUT0004
           MOVE ALL 'PQRS' TO B-3
           DISPLAY 'JUT0004 <' B-3 '>'.
      *TEST JUT0005
           MOVE ALL 'PQRST' TO B-4
           DISPLAY 'JUT0005 <' B-4 '>'.
      *TEST JUT0006
           MOVE ALL 'PQRSTU' TO B-5
           DISPLAY 'JUT0006 <' B-5 '>'.
      *TEST JUT0007
           MOVE ALL 'PQ' TO B-6
           DISPLAY 'JUT0007 <' B-6 '>'.
      *TEST JUT0008
           MOVE ALL 'PQR' TO B-7
           DISPLAY 'JUT0008 <' B-7 '>'.
      *TEST JUT0009
           MOVE ALL 'PQRSTU' TO B-8
           DISPLAY 'JUT0009 <' B-8 '>'.
      *TEST JUT0010
           MOVE ALL 'PQR' TO B-9
           DISPLAY 'JUT0010 <' B-9 '>'.
      *TEST JUT0011
           MOVE ALL 'PQRSTU' TO B-10
           DISPLAY 'JUT0011 <' B-10 '>'.
      *TEST JUT0012
           MOVE ALL 'PQRST' TO B-11
           DISPLAY 'JUT0012 <' B-11 '>'.
      *TEST JUT0013
           MOVE ALL 'PQ' TO B-12
           DISPLAY 'JUT0013 <' B-12 '>'.
      *TEST JUT0014
           MOVE ALL 'PQR' TO B-13
           DISPLAY 'JUT0014 <' B-13 '>'.
      *TEST JUT0015
           MOVE ALL 'PQRST' TO B-14
           DISPLAY 'JUT0015 <' B-14 '>'.
      *TEST JUT0016
           MOVE ALL 'PQ' TO B-15
           DISPLAY 'JUT0016 <' B-15 '>'.
      *TEST JUT0017
           MOVE ALL 'PQ' TO B-16
           DISPLAY 'JUT0017 <' B-16 '>'.
      *TEST JUT0018
           MOVE ALL 'PQR' TO B-17
           DISPLAY 'JUT0018 <' B-17 '>'.
      *TEST JUT0019
           MOVE ALL 'PQRSTU' TO B-18
           DISPLAY 'JUT0019 <' B-18 '>'.
      *TEST JUT0020
           MOVE ALL 'PQ' TO B-19
           DISPLAY 'JUT0020 <' B-19 '>'.
      *TEST JUT0021
           MOVE ALL 'PQR' TO B-20
           DISPLAY 'JUT0021 <' B-20 '>'.
      *TEST JUT0022
           MOVE ALL 'PQRST' TO B-21
           DISPLAY 'JUT0022 <' B-21 '>'.
      *TEST JUT0023
           MOVE ALL 'PQRST' TO B-22
           DISPLAY 'JUT0023 <' B-22 '>'.
      *TEST JUT0024
           MOVE ALL 'PQRST' TO B-23
           DISPLAY 'JUT0024 <' B-23 '>'.
      *TEST JUT0025
           MOVE ALL 'PQRST' TO B-24
           DISPLAY 'JUT0025 <' B-24 '>'.
      *TEST JUT0026
           MOVE ALL 'PQ' TO B-25
           DISPLAY 'JUT0026 <' B-25 '>'.
      *TEST JUT0027
           MOVE ALL 'PQR' TO B-26
           DISPLAY 'JUT0027 <' B-26 '>'.
      *TEST JUT0028
           MOVE ALL 'PQRST' TO B-27
           DISPLAY 'JUT0028 <' B-27 '>'.
      *TEST JUT0029
           MOVE ALL 'PQRSTU' TO B-28
           DISPLAY 'JUT0029 <' B-28 '>'.
      *TEST JUT0030
           MOVE ALL 'PQRS' TO B-29
           DISPLAY 'JUT0030 <' B-29 '>'.
      *TEST JUT0031
           MOVE ALL 'PQ' TO B-30
           DISPLAY 'JUT0031 <' B-30 '>'.
      *TEST JUT0032
           MOVE ALL 'PQ' TO B-31
           DISPLAY 'JUT0032 <' B-31 '>'.
      *TEST JUT0033
           MOVE ALL 'PQR' TO B-32
           DISPLAY 'JUT0033 <' B-32 '>'.
      *TEST JUT0034
           MOVE ALL 'PQRS' TO B-33
           DISPLAY 'JUT0034 <' B-33 '>'.
      *TEST JUT0035
           MOVE ALL 'PQRSTU' TO B-34
           DISPLAY 'JUT0035 <' B-34 '>'.
      *TEST JUT0036
           MOVE ALL 'PQR' TO B-35
           DISPLAY 'JUT0036 <' B-35 '>'.
      *TEST JUT0037
           MOVE ALL 'PQ' TO B-36
           DISPLAY 'JUT0037 <' B-36 '>'.
      *TEST JUT0038
           MOVE ALL 'PQRSTU' TO B-37
           DISPLAY 'JUT0038 <' B-37 '>'.
      *TEST JUT0039
           MOVE ALL 'PQ' TO B-38
           DISPLAY 'JUT0039 <' B-38 '>'.
      *TEST JUT0040
           MOVE ALL 'PQ' TO B-39
           DISPLAY 'JUT0040 <' B-39 '>'.
      *TEST JUT0041
           MOVE ALL 'PQRST' TO B-40
           DISPLAY 'JUT0041 <' B-40 '>'.
      *TEST JUT0042
           MOVE ALL 'PQRSTU' TO B-41
           DISPLAY 'JUT0042 <' B-41 '>'.
      *TEST JUT0043
           MOVE ALL 'PQ' TO B-42
           DISPLAY 'JUT0043 <' B-42 '>'.
      *TEST JUT0044
           MOVE ALL 'PQR' TO B-43
           DISPLAY 'JUT0044 <' B-43 '>'.
      *TEST JUT0045
           MOVE ALL 'PQ' TO B-44
           DISPLAY 'JUT0045 <' B-44 '>'.
      *TEST JUT0046
           MOVE ALL 'PQRST' TO B-45
           DISPLAY 'JUT0046 <' B-45 '>'.
      *TEST JUT0047
           MOVE ALL 'PQ' TO B-46
           DISPLAY 'JUT0047 <' B-46 '>'.
      *TEST JUT0048
           MOVE ALL 'PQRS' TO B-47
           DISPLAY 'JUT0048 <' B-47 '>'.
      *TEST JUT0049
           MOVE ALL 'PQRST' TO B-48
           DISPLAY 'JUT0049 <' B-48 '>'.
      *TEST JUT0050
           MOVE ALL 'PQ' TO B-49
           DISPLAY 'JUT0050 <' B-49 '>'.
      *TEST JUT0051
           MOVE ALL 'PQRST' TO B-50
           DISPLAY 'JUT0051 <' B-50 '>'.
      *TEST JUT0052
           MOVE ALL 'PQR' TO B-51
           DISPLAY 'JUT0052 <' B-51 '>'.
      *TEST JUT0053
           MOVE ALL 'PQRST' TO B-52
           DISPLAY 'JUT0053 <' B-52 '>'.
      *TEST JUT0054
           MOVE ALL 'PQRST' TO B-53
           DISPLAY 'JUT0054 <' B-53 '>'.
      *TEST JUT0055
           MOVE ALL 'PQ' TO B-54
           DISPLAY 'JUT0055 <' B-54 '>'.
      *TEST JUT0056
           MOVE ALL 'PQRSTU' TO B-55
           DISPLAY 'JUT0056 <' B-55 '>'.
      *TEST JUT0057
           MOVE ALL 'PQR' TO B-56
           DISPLAY 'JUT0057 <' B-56 '>'.
      *TEST JUT0058
           MOVE ALL 'PQRST' TO B-57
           DISPLAY 'JUT0058 <' B-57 '>'.
      *TEST JUT0059
           MOVE ALL 'PQRSTU' TO B-58
           DISPLAY 'JUT0059 <' B-58 '>'.
      *TEST JUT0060
           MOVE ALL 'PQRS' TO B-59
           DISPLAY 'JUT0060 <' B-59 '>'.
      *ENDTESTS
           DISPLAY '*END KJUT01'
           STOP RUN.
