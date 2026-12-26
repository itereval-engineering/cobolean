identification division.
program-id. p.
data division.
working-storage section.. .
01 x pic x(6) value "XY"-"Z".
01 n pic 9(4) value 12 . .
01 s pic s9(3)v99 value -1.5..
01 e pic zz9.99.
01 r pic x(20) value "a" & "b"-
  "c".
 88 r-ok value "ab" & "c".
01 t.
 05 w pic x(3) occurs 4.
01 m.
 05 q occurs 3. 10 q1 pic 9. 10 q2 pic x.
01 h pic 999 value 100. 01 c1 pic 999v99 value 101.55. 01 c2 pic 9(4)v99 value 2000.55.
procedure division.
main-p.
 display r "|" x.
 move "abcd"-
 "e" to r display r.
 string "a"- "b" delimited by size into r display r.
 if r = "abb"- "e" display "eq".
 evaluate n when numeric display "num" when other display "oth" end-evaluate
 evaluate x when not numeric display "not" when other display "oth" end-evaluate
 evaluate x when alphabetic display "al" when other display "oth" end-evaluate
 evaluate s when negative display "neg" when zero display "oth" end-evaluate
 evaluate s when positive display "pos" when not negative display "nn" when other display "ot" end-evaluate
 evaluate n also s when numeric also negative display "yes" when other display "ot" end-evaluate
 evaluate true also true when x = "XYZ" also true display 1 when x = "a" also false display 2 end-evaluate
 evaluate true also false when x = "XYZ" also true display 1 when false also false display 2 end-evaluate
 evaluate true when false display 2 when other display 3 end-evaluate
 evaluate true also n when true also 12 display 1 end-evaluate
 evaluate n = 12 when true display "t" when false display "f" end-evaluate
 evaluate n = 12 and x = "a" when true display "t" when false display "f" end-evaluate
 evaluate r-ok also n when true also 12 display "t" when false also 12 display "f" end-evaluate
 if (x) = "XYZ" display 1 end-if if (x) = x display 2 end-if if ("a") = "a" display 3 end-if
 if (x) = "XYZ" and (x) not = "a" display 1 end-if if x = (x) display 2 end-if
 if (x) not = "XYZ" or n = 3 display 1 else display 5 end-if
 divide 7 into h giving e remainder n display e "|" n
 divide 7 into c1 giving e rounded remainder s display e "|" s
 divide 7 into c1 giving s rounded remainder e display e "|" s
 divide 7 into c2 giving e remainder s display e "|" s
 divide -7 into c2 giving e remainder s display e "|" s
 move 0 to n
 divide n into c2 giving e remainder s display e "|" s
 divide n into c2 giving s rounded remainder e display e "|" s
 move "cabbabaac" to t sort w descending display t sort w ascending display t
 move "3a1b2c" to m sort q ascending display m sort q descending key display m.
 perform 'q-p'
 perform "Q-P" thru "r-p" display "x".
 go to 'r-p'.
q-p. display "in".
r-p. display "in2". if n = 1 stop run. move 1 to n.
s-p. display "z". go to "r-p".
