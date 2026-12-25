       identification division.
       program-id. various.
       data division.
       working-storage section.
       01 t pic x(20) value "  one,two;three  ".
       01 a pic x(6). 01 b pic x(6). 01 c pic x(6).
       01 k pic x value "C". 01 n pic 99 value 0.
       01 cb pic s9(4) comp value 16706.
       01 c5 pic 9(4) comp-5 value 16706.
       01 c3 pic 9(3) comp-3 value 123.
       01 r pic x(10) value spaces.
       01 s pic s9(3) value -5.
       01 z pic 9(3)v9 value 7.
       procedure division.
           unstring function trim(t) delimited by "," or ";"
             into a b c. display a "|" b "|" c "|".
           unstring function upper-case(t) delimited by all space
             into a b c tallying in n. display a "|" b "|" c "|" n.
           evaluate k when = "A" or "B" display "ab"
             when = "C" or "D" display "cd" when other display "o"
           end-evaluate.
           evaluate n when > 5 or = 3 display "x"
             when < 1 or > 1 display "y" end-evaluate.
           inspect t tallying n for all characters before ",".
           display n.
           display function module-id "|".
           move function module-id to r. display r.
           compute n = function length(function trim(t)) * 2. display n.
           move length of function trim(t) to n. display n.
           string cb c5 delimited by size into r. display r.
           string c3 "x" delimited by size into r.
           display r(2:9).
           if s < -1 display "l1".
           if s = -1000 display "l2" else display "l2n".
           if s not = -1000 display "l3" else display "l3n".
           if s > 1000 display "l4" else display "l4n".
           if z = 7.05 display "l5" else display "l5n".
           if z < 7.05 display "l6" else display "l6n".
           if z > 1234567.25 display "l7" else display "l7n".
           stop run.
