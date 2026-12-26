       >>SOURCE FORMAT FREE
identification division.
program-id. mt.
data division.
working-storage section.
01 a pic 9(4) value 3.
01 b pic 9(4) value 4.
01 c pic 9(4) value 5.
01 i pic 99.
01 j pic 99.
01 k pic 99.
01 n pic 99 value 2.
procedure division.
 multiply a by a b c. display a " " b " " c.
 move 3 to a. move 9 to b c. divide a into a b c. display a " " b " " c.
 move 3 to a. add a to a b c. display a " " b " " c.
 move 3 to a. subtract a from a b c. display a " " b " " c.
 move 3 to a. add a b giving a b c. display a " " b " " c.
 move 3 to a. move 5 to b. compute a b c = a + b. display a " " b " " c.
 move 3 to a. move 5 to b. multiply a by b giving a b c. display a " " b " " c.
 move 3 to a. move 5 to b. divide b by a giving a b c. display a " " b " " c.
 move 3 to a. move 5 to b. subtract a from b giving a b c. display a " " b " " c.
 perform with test after varying i from 1 by 1 until i > 2 after j from i by 1 until j >= n after k from 5 by 2 until k > 6
   display "(" i j k ")" no advancing
 end-perform.
 display " " i j k.
 stop run.
