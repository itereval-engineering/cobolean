identification division.
program-id. redefines-trim-length.
data division.
working-storage section.
01 a1 pic x(5) value "ABCDE".
01 a2 redefines a1. 03 b1 pic x(5). 03 b2 pic x(6). 03 b3 pic x(4). 03 b4 pic 99 comp.
01 a3 pic x(20) value "next-next-next".
01 g. 03 h pic x(3) value "xyz". 03 h2 redefines h. 05 i1 pic x(2). 05 i2 pic 9(1). 03 j pic x(4) value "jjjj".
01 k pic x(4) value "kkkk".
01 u pic 9(5) value 42. 01 s pic s9(5) value -42. 01 v pic 9(3)v99 value 1.5. 01 c pic 9(5) comp value 42. 01 p pic s9(5) comp-3 value -42. 01 sc pic s9(5) comp-5 value -42. 01 e pic zz9.
01 x pic x(80). 01 n pic 9(6). 01 xn pic x(3) value "012". 01 xs pic x(5) value "12". 01 l pic 9(4) value 7. 01 ix usage index. 01 nb pic s9(4) comp value 5.
procedure division.
 display "[" a2 "]" length of a2 display "[" b2 "][" b3 "][" b4 "]" 
 display "[" g "][" "]" length of g " " length of h2 display k
 display "[" function trim(u) "][" function trim(s) "][" function trim(v) "]"
 display "[" function trim(c) "][" function trim(p) "][" function trim(sc) "]"
 move spaces to x string "L:" function length(a3)   into x display x
 move spaces to x string "o:" function length("abc") "|" length of x "|" delimited by size into x display x
 move function trim(u) to x display "[" x(1:12) "]"


 display function trim(n)
 display "a" no advancing "b" display "c" no advancing "d" no advancing display "e"
 compute v = function pi display v  compute n = function sum(l u) display n
 stop run.
