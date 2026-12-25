       identification division.
       program-id. tabdep.
       data division.
       working-storage section.
       01 n pic 99 value 8.
       01 u. 02 t pic 9 occurs 1 to 8 depending on n.
       01 x. 02 xt pic x occurs 1 to 8 depending on n.
       01 m. 02 mt occurs 1 to 8 depending on n.
          03 m1 pic x. 03 m2 pic 9.
       01 b. 02 bt occurs 1 to 8 depending on n. 03 b1 pic 99 comp-3.
          03 b2 pic x.
       01 k pic 9.
       procedure division.
           initialize b.
           perform varying k from 8 by -1 until k = 0
             move all "*" to u x m
             move k to n initialize u x m
             move 8 to n display u "|" x "|" m "|"
           end-perform.
           move all "*" to b m. move 3 to n. initialize b.
           initialize mt(2) t(1).
           move 8 to n. display m "|" u "|" b1(1) b2(3) b2(4) b2(8).
           move 0 to n. initialize x. move 8 to n. display x.
           stop run.
