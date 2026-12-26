identification division.
program-id. p.
data division.
working-storage section.
01 x pic x(6) value "XYZ".
01 d pic xx/xx/xx.
01 d2 pic xx/xx/xx value "12/34/56".
01 g. 05 g1 pic xx/xx value "ab/cd". 05 g2 pic z9. 05 g3 pic x0x occurs 2. 05 filler pic x/x value "a/b".
 05 h occurs 3. 10 h1 pic 99. 10 h2 pic x/. 10 h3 pic x occurs 2.
01 a pic zz9v99.
01 b pic z(3)v99.
01 c pic -(4)9v9.
01 dd pic zz9v99-.
01 n pic s9(5)v999.
01 e pic zzz9.999-.
01 m pic 9(4).
procedure division.
 initialize d display "[" d "]".
 display "[" g "]".
 initialize g display "[" g "]".
 move "qr" to h2(2) move "zz" to h3(2, 1) initialize h(2) display "[" g "]"
 inspect d2 replacing all "/" by "-" display "[" d2 "]".
 inspect d2 replacing all "1" by "9" first "-" by "*" display "[" d2 "]".
 inspect d2 converting "123" to "abc" display "[" d2 "]".
 string "ab" "cd" delimited by size into d2 display "[" d2 "]".
 string "ab" "cd" delimited by size into d2(3:3) display "[" d2 "]".
 initialize g replacing numeric data by 5 display "[" g "]".
 move 12.34 to a move a to n display a " " n move a to e display e
 move 0.05 to a move a to n display a " " n
 move 12.34 to b move b to n display b " " n move b to m display m
 move 0.05 to b move b to n display b " " n move b to e display e
 move -12.3 to c move c to n display c " " n
 move -1.23 to dd move dd to n display dd " " n
 stop run.
