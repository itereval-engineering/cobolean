       identification division.
       program-id. edited.
       data division.
       working-storage section.
       01 l.
          05 a pic bbbx(5).
          05 b pic xx/xx/xxxx.
          05 c pic xb0x.
          05 d pic a(3)bx(2) value "ABCDEF".
       01 m.
          05 a2 pic bbx(3).
          05 b2 pic x(3)b.
       01 t pic x(12) value "ABCDEFGHIJKL".
       01 n pic 9(8) value 31122024.
       01 s pic s9(3) value -45.
       procedure division.
           display "[" l "]".
           move t to a b c d. display "[" l "]".
           move n to b. display "[" b "]".
           move s to a. display "[" a "]".
           move "Q" to a b c d. display "[" l "]".
           move spaces to a b c. display "[" l "]".
           move zero to a b c. display "[" l "]".
           move all "xy" to a b c d. display "[" l "]".
           move spaces to l. display "[" l "]".
           move "abc" to a2 b2. display "[" m "]".
           initialize m. display "[" m "]".
           move "abc" to a2. initialize a2. display "[" m "]".
           move t to b.
           if b = "AB/CD/EFGH" display "same".
           move b to t. display t.
           move b to a. display a.
           move t(2:3) to a. display a.
           move "zz" to a(2:2). display a.
           stop run.
