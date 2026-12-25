       identification division.
       program-id. initval.
       data division.
       working-storage section.
       01 g.
          05 a pic x(3) value "ABC".
          05 b pic 9(3) value 7.
          05 filler pic x(2) value "ZZ".
          05 d pic x(4).
          05 d9 pic 99.
          05 p pic s9(5) comp-3 value -12.
          05 e pic zz9.
          05 e2 pic zz9 value " 12".
          05 tb occurs 2.
             10 q pic x value "Q".
             10 q2 pic 9.
          05 f pic x(2) value spaces.
          05 h pic x(3) value all "*".
       procedure division.
           display "[" a b d d9 p e e2 tb(1) tb(2) f h "]".
           perform clear-all. initialize g all to value.
           perform show-it.
           perform clear-all. initialize g with filler all to value.
           perform show-it.
           perform clear-all. initialize g all to value then to default.
           perform show-it.
           perform clear-all. initialize g with filler. perform show-it.
           perform clear-all. initialize g to default. perform show-it.
           perform clear-all. initialize a b tb(2) d all value.
           perform show-it.
           perform clear-all. initialize g. perform show-it.
           stop run.
       clear-all.
           move all "9" to g. move 5 to p.
       show-it.
           display "[" a "|" b "|" g(7:2) "|" d "|" d9 "|" p "|" e "|"
             e2 "|" tb(1) "|" tb(2) "|" f "|" h "]".
