       >>SOURCE FORMAT FREE
identification division.
program-id. mr.
data division.
working-storage section.
01 a pic s9(4)v99 value -12.25.
01 b pic 9(3) value 7.
01 c pic s9(3)v999 comp-3 value 3.125.
01 r pic s9(6)v9(6).
procedure division.
 compute r = function range(a b c). display r.
 compute r = function midrange(a b c). display r.
 compute r = function midrange(a b c) * 2 + function range(b c 2). display r.
 compute r = function range(b). display r.
 compute r = function midrange(7, a * b, (b + 3) / 2). display r.
 stop run.
