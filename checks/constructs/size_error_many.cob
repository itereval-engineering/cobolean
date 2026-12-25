       identification division.
       program-id. sizes.
       data division.
       working-storage section.
       01 a pic 99 value 90.
       01 b pic 999 value 95.
       01 c pic 9 value 1.
       01 d pic 999 value 0.
       01 e pic s9(3)v99 comp-3 value 10.
       01 z pic 9 value 0.
       procedure division.
           add 20 to a b c on size error display "se"
             not on size error display "ok" end-add
           display a " " b " " c
           add 1 to a b c on size error display "se"
             not on size error display "ok" end-add
           display a " " b " " c
           compute a b rounded e = 7 / 2 size error
             display "se" end-compute
           display a " " b " " e
           compute a b e = 7 / z size error
             display "se" end-compute
           display a " " b " " e
           divide 1000 by 3 giving a b not size error display "ok"
           end-divide
           display a " " b
           multiply 20 by a b on size error
              display "se" add 5 to a c on size error display "se2"
              end-add
           end-multiply
           display a " " b " " c
           perform 3 times
             subtract 40 from a b e on size error display "se"
               not size error display "ok" end-subtract
             display a " " b " " e
           end-perform
           stop run.
