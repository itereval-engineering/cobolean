       IDENTIFICATION DIVISION.
       PROGRAM-ID. KTXT03.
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
       01 A-0 PIC X(5) VALUE 'riSQX'.
       01 B-0 PIC X(5) JUSTIFIED RIGHT.
       01 A-1 PIC X(1) VALUE '_'.
       01 B-1 PIC X(5) JUSTIFIED RIGHT.
       01 A-2 PIC X(2) VALUE '>1'.
       01 B-2 PIC X(9) JUSTIFIED RIGHT.
       01 A-3 PIC X(2) VALUE 'rQ'.
       01 B-3 PIC X(3).
       01 A-4 PIC X(2) VALUE '>5'.
       01 B-4 PIC X(10).
       01 A-5 PIC X(1) VALUE '*'.
       01 B-5 PIC X(7).
       01 A-6 PIC X(8) VALUE ')ET3)y-r'.
       01 B-6 PIC X(7) JUSTIFIED RIGHT.
       01 A-7 PIC X(7) VALUE 'cKjH<iW'.
       01 B-7 PIC X(4).
       01 A-8 PIC X(8) VALUE 'V2OUj%-z'.
       01 B-8 PIC X(4).
       01 A-9 PIC X(3) VALUE 'fYD'.
       01 B-9 PIC X(8).
       01 A-10 PIC X(8) VALUE '6>47c(g>'.
       01 B-10 PIC X(7) JUSTIFIED RIGHT.
       01 A-11 PIC X(6) VALUE 'gKuMEm'.
       01 B-11 PIC X(2).
       01 A-12 PIC X(7) VALUE 'jrRG,/<'.
       01 B-12 PIC X(5) JUSTIFIED RIGHT.
       01 A-13 PIC X(4) VALUE 'Qlhy'.
       01 B-13 PIC X(3) JUSTIFIED RIGHT.
       01 A-14 PIC X(8) VALUE '+Dur-n_X'.
       01 B-14 PIC X(5).
       01 A-15 PIC X(2) VALUE '9H'.
       01 B-15 PIC X(2) JUSTIFIED RIGHT.
       01 A-16 PIC X(3) VALUE 'gaF'.
       01 B-16 PIC X(4) JUSTIFIED RIGHT.
       01 A-17 PIC X(1) VALUE 'z'.
       01 B-17 PIC X(5).
       01 A-18 PIC X(3) VALUE 'Ai0'.
       01 B-18 PIC X(4) JUSTIFIED RIGHT.
       01 A-19 PIC X(7) VALUE '513U1.n'.
       01 B-19 PIC X(2).
       01 A-20 PIC X(7) VALUE ',(E3m;M'.
       01 B-20 PIC X(10) JUSTIFIED RIGHT.
       01 A-21 PIC X(3) VALUE 'JZy'.
       01 B-21 PIC X(8) JUSTIFIED RIGHT.
       01 A-22 PIC X(6) VALUE 'cR3CJ>'.
       01 B-22 PIC X(6) JUSTIFIED RIGHT.
       01 A-23 PIC X(3) VALUE 'i&w'.
       01 B-23 PIC X(4).
       01 A-24 PIC X(6) VALUE '/v_OMi'.
       01 B-24 PIC X(4).
       01 A-25 PIC X(2) VALUE ',3'.
       01 B-25 PIC X(5).
       01 A-26 PIC X(2) VALUE ':-'.
       01 B-26 PIC X(7) JUSTIFIED RIGHT.
       01 A-27 PIC X(4) VALUE 'DuG9'.
       01 B-27 PIC X(10).
       01 A-28 PIC X(2) VALUE '_%'.
       01 B-28 PIC X(5).
       01 A-29 PIC X(6) VALUE ')pFznQ'.
       01 B-29 PIC X(4).
       01 A-30 PIC X(2) VALUE 'PE'.
       01 B-30 PIC X(9).
       01 A-31 PIC X(6) VALUE ':Hk< F'.
       01 B-31 PIC X(5).
       01 A-32 PIC X(1) VALUE 'k'.
       01 B-32 PIC X(5).
       01 A-33 PIC X(1) VALUE 'E'.
       01 B-33 PIC X(7).
       01 A-34 PIC X(5) VALUE '+qj24'.
       01 B-34 PIC X(3).
       01 A-35 PIC X(6) VALUE 'OaRsfT'.
       01 B-35 PIC X(9).
       01 A-36 PIC X(8) VALUE 'w?OvhPEd'.
       01 B-36 PIC X(9).
       01 A-37 PIC X(6) VALUE 'h9BwV)'.
       01 B-37 PIC X(3).
       01 A-38 PIC X(5) VALUE 'XKc30'.
       01 B-38 PIC X(10).
       01 A-39 PIC X(8) VALUE 'v2MZ2X9&'.
       01 B-39 PIC X(4).
       01 A-40 PIC X(4) VALUE 'HayJ'.
       01 B-40 PIC X(9) JUSTIFIED RIGHT.
       01 A-41 PIC X(6) VALUE 'x7:EKF'.
       01 B-41 PIC X(1) JUSTIFIED RIGHT.
       01 A-42 PIC X(4) VALUE 'fN+,'.
       01 B-42 PIC X(4).
       01 A-43 PIC X(2) VALUE 'a5'.
       01 B-43 PIC X(7).
       01 A-44 PIC X(4) VALUE 's*IG'.
       01 B-44 PIC X(7).
       01 A-45 PIC X(6) VALUE 'r/igx+'.
       01 B-45 PIC X(10) JUSTIFIED RIGHT.
       01 A-46 PIC X(7) VALUE '7;I4Qet'.
       01 B-46 PIC X(8).
       01 A-47 PIC X(1) VALUE 'm'.
       01 B-47 PIC X(2).
       01 A-48 PIC X(7) VALUE 'xV/k%VS'.
       01 B-48 PIC X(8).
       01 A-49 PIC X(7) VALUE 'Qie?oh&'.
       01 B-49 PIC X(2) JUSTIFIED RIGHT.
       PROCEDURE DIVISION.
       MAIN.
           DISPLAY '*START KTXT03'.
      *TEST TXT0201
           MOVE A-0 TO B-0
           DISPLAY 'TXT0201 <' B-0 '>'.
      *TEST TXT0202
           MOVE ALL 'AB' TO B-1
           DISPLAY 'TXT0202 <' B-1 '>'.
      *TEST TXT0203
           MOVE ALL 'AB' TO B-2
           DISPLAY 'TXT0203 <' B-2 '>'.
      *TEST TXT0204
           MOVE ALL 'AB' TO B-3
           DISPLAY 'TXT0204 <' B-3 '>'.
      *TEST TXT0205
           MOVE SPACES TO B-4
           DISPLAY 'TXT0205 <' B-4 '>'.
      *TEST TXT0206
           MOVE A-5 TO B-5
           DISPLAY 'TXT0206 <' B-5 '>'.
      *TEST TXT0207
           MOVE ZEROS TO B-6
           DISPLAY 'TXT0207 <' B-6 '>'.
      *TEST TXT0208
           MOVE A-7 TO B-7
           DISPLAY 'TXT0208 <' B-7 '>'.
      *TEST TXT0209
           MOVE A-8 TO B-8
           DISPLAY 'TXT0209 <' B-8 '>'.
      *TEST TXT0210
           MOVE A-9 TO B-9
           DISPLAY 'TXT0210 <' B-9 '>'.
      *TEST TXT0211
           MOVE A-10 TO B-10
           DISPLAY 'TXT0211 <' B-10 '>'.
      *TEST TXT0212
           MOVE A-11 TO B-11
           DISPLAY 'TXT0212 <' B-11 '>'.
      *TEST TXT0213
           MOVE A-12 TO B-12
           DISPLAY 'TXT0213 <' B-12 '>'.
      *TEST TXT0214
           MOVE 'XYZ' TO B-13
           DISPLAY 'TXT0214 <' B-13 '>'.
      *TEST TXT0215
           MOVE SPACES TO B-14
           DISPLAY 'TXT0215 <' B-14 '>'.
      *TEST TXT0216
           MOVE A-15 TO B-15
           DISPLAY 'TXT0216 <' B-15 '>'.
      *TEST TXT0217
           MOVE A-16 TO B-16
           DISPLAY 'TXT0217 <' B-16 '>'.
      *TEST TXT0218
           MOVE A-17 TO B-17
           DISPLAY 'TXT0218 <' B-17 '>'.
      *TEST TXT0219
           MOVE A-18 TO B-18
           DISPLAY 'TXT0219 <' B-18 '>'.
      *TEST TXT0220
           MOVE A-19 TO B-19
           DISPLAY 'TXT0220 <' B-19 '>'.
      *TEST TXT0221
           MOVE ZEROS TO B-20
           DISPLAY 'TXT0221 <' B-20 '>'.
      *TEST TXT0222
           MOVE A-21 TO B-21
           DISPLAY 'TXT0222 <' B-21 '>'.
      *TEST TXT0223
           MOVE A-22 TO B-22
           DISPLAY 'TXT0223 <' B-22 '>'.
      *TEST TXT0224
           MOVE ZEROS TO B-23
           DISPLAY 'TXT0224 <' B-23 '>'.
      *TEST TXT0225
           MOVE 'XYZ' TO B-24
           DISPLAY 'TXT0225 <' B-24 '>'.
      *TEST TXT0226
           MOVE ZEROS TO B-25
           DISPLAY 'TXT0226 <' B-25 '>'.
      *TEST TXT0227
           MOVE ALL 'AB' TO B-26
           DISPLAY 'TXT0227 <' B-26 '>'.
      *TEST TXT0228
           MOVE 'XYZ' TO B-27
           DISPLAY 'TXT0228 <' B-27 '>'.
      *TEST TXT0229
           MOVE A-28 TO B-28
           DISPLAY 'TXT0229 <' B-28 '>'.
      *TEST TXT0230
           MOVE A-29 TO B-29
           DISPLAY 'TXT0230 <' B-29 '>'.
      *TEST TXT0231
           MOVE ZEROS TO B-30
           DISPLAY 'TXT0231 <' B-30 '>'.
      *TEST TXT0232
           MOVE ZEROS TO B-31
           DISPLAY 'TXT0232 <' B-31 '>'.
      *TEST TXT0233
           MOVE 'XYZ' TO B-32
           DISPLAY 'TXT0233 <' B-32 '>'.
      *TEST TXT0234
           MOVE A-33 TO B-33
           DISPLAY 'TXT0234 <' B-33 '>'.
      *TEST TXT0235
           MOVE A-34 TO B-34
           DISPLAY 'TXT0235 <' B-34 '>'.
      *TEST TXT0236
           MOVE A-35 TO B-35
           DISPLAY 'TXT0236 <' B-35 '>'.
      *TEST TXT0237
           MOVE A-36 TO B-36
           DISPLAY 'TXT0237 <' B-36 '>'.
      *TEST TXT0238
           MOVE ALL 'AB' TO B-37
           DISPLAY 'TXT0238 <' B-37 '>'.
      *TEST TXT0239
           MOVE A-38 TO B-38
           DISPLAY 'TXT0239 <' B-38 '>'.
      *TEST TXT0240
           MOVE A-39 TO B-39
           DISPLAY 'TXT0240 <' B-39 '>'.
      *TEST TXT0241
           MOVE A-40 TO B-40
           DISPLAY 'TXT0241 <' B-40 '>'.
      *TEST TXT0242
           MOVE A-41 TO B-41
           DISPLAY 'TXT0242 <' B-41 '>'.
      *TEST TXT0243
           MOVE A-42 TO B-42
           DISPLAY 'TXT0243 <' B-42 '>'.
      *TEST TXT0244
           MOVE A-43 TO B-43
           DISPLAY 'TXT0244 <' B-43 '>'.
      *TEST TXT0245
           MOVE A-44 TO B-44
           DISPLAY 'TXT0245 <' B-44 '>'.
      *TEST TXT0246
           MOVE A-45 TO B-45
           DISPLAY 'TXT0246 <' B-45 '>'.
      *TEST TXT0247
           MOVE 'XYZ' TO B-46
           DISPLAY 'TXT0247 <' B-46 '>'.
      *TEST TXT0248
           MOVE ZEROS TO B-47
           DISPLAY 'TXT0248 <' B-47 '>'.
      *TEST TXT0249
           MOVE A-48 TO B-48
           DISPLAY 'TXT0249 <' B-48 '>'.
      *TEST TXT0250
           MOVE SPACES TO B-49
           DISPLAY 'TXT0250 <' B-49 '>'.
      *ENDTESTS
           DISPLAY '*END KTXT03'
           STOP RUN.
