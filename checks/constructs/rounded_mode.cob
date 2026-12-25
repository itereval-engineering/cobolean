       identification division.
       program-id. rounding.
       data division.
       working-storage section.
       01 v pic s9(4)v9(4).
       01 tv.
         05 filler pic s9(4)v9(4) value 2.5.
         05 filler pic s9(4)v9(4) value -2.5.
         05 filler pic s9(4)v9(4) value 3.5.
         05 filler pic s9(4)v9(4) value -3.5.
         05 filler pic s9(4)v9(4) value 2.4999.
         05 filler pic s9(4)v9(4) value 2.5001.
         05 filler pic s9(4)v9(4) value -2.0001.
         05 filler pic s9(4)v9(4) value 7.
         05 filler pic s9(4)v9(4) value 0.
         05 filler pic s9(4)v9(4) value 999.5.
         05 filler pic s9(4)v9(4) value -1002.5.
       01 tr redefines tv.
         05 t pic s9(4)v9(4) occurs 11.
       01 i pic 99.
       01 r pic s9(3).
       01 r1 pic s9(3)v9 comp-3.
       01 r2 pic s9(4) comp-5.
       01 e pic -(4)9.9.
       procedure division.
           perform varying i from 1 by 1 until i > 11
             move t(i) to v
             compute r rounded mode is nearest-even = v
             display "even " r
             compute r rounded mode nearest-away-from-zero = v
             display "away-n " r
             compute r rounded mode truncation = v
             display "trunc " r
             compute r rounded mode nearest-toward-zero = v
             display "near0 " r
             compute r rounded mode away-from-zero = v
             display "away " r
             compute r rounded mode toward-greater = v
             display "up " r
             compute r rounded mode toward-lesser = v
             display "down " r
             compute r1 rounded mode nearest-even = v / 3
             display "r1 " r1
             divide v by 7 giving r2 rounded mode toward-lesser
             display "r2 " r2
             multiply v by 1.5 giving e rounded mode is nearest-even
             display "e " e
             move 5 to r
             add v to r rounded mode is nearest-even
               on size error display "se" not size error display "ok"
             end-add
             display r
             move 10 to r1
             subtract v from r1 rounded mode is away-from-zero
             display r1
           end-perform
           stop run.
