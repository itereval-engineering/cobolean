       >>SOURCE FORMAT FREE
identification division.
program-id. so.
data division.
working-storage section.
77 a1 pic s9(6)v9(6) value 123456.789012.
77 a2 redefines a1 pic s9(11) sign leading separate.
77 b1 pic x(6) value "ABCDEF".
77 b2 redefines b1 pic s9(5) sign trailing separate.
77 c1 pic x(8) value "ABCDEFGH".
77 c2 redefines c1 pic s9(5) sign trailing separate.
01 h1 pic x(4).
01 h2 redefines h1 pic s999 sign leading separate.
01 e1 pic zz9.99.
01 e2 pic -(4)9.9.
01 e3 pic $$$9.99.
01 n1 pic 999v99 value 123.45.
01 n2 pic s9(3) value -45.
procedure division.
 display b1 "|" c1 "|" h1 "|".
 move -77 to a2. display a2 "|". move "abcdefgh" to c1. display c1.
 move 12 to c2. display c1.
 perform 6 times
  multiply 3 by n1 giving e1 on size error display "big " e1 not on size error display "ok " e1 end-multiply
  compute e2 rounded = n1 * n2 / 7 on size error display "big " e2 not on size error display "ok " e2 end-compute
  compute e1 n2 rounded = n2 * n1 / 10 on size error display "big " e1 n2 not on size error display "ok " e1 n2 end-compute
  divide n2 by n2 giving e1 on size error display "zero " e1 end-divide
  add 1 to n2 giving n2
 end-perform.
 stop run.
