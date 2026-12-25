       identification division.
       program-id. fewer.
       data division.
       working-storage section.
       01 a pic x(5) value "aaaaa". 01 b pic 9(3) value 12.
       01 n pic 9 value 3.
       procedure division.
           call "FEWER2" using n a b.
           move 1 to n.
           call "FEWER2" using n a.
           display a b. move 0 to n.
           call "FEWER2" using n.
           move 3 to n. call "FEWER2" using n a b.
           display a b.
           move 2 to n. display "stop".
           stop run.
       end program fewer.
       identification division.
       program-id. FEWER2.
       data division.
       working-storage section.
       01 c pic 9 value 0.
       linkage section.
       01 n pic 9. 01 a pic x(5). 01 b pic 9(3).
       procedure division using n a b.
           add 1 to c. display "c" c.
           if n > 0 display a move "bbbbb" to a end-if.
           if n > 2 add 1 to b display b end-if.
           goback.
       end program FEWER2.
