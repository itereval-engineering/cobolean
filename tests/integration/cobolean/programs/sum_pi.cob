identification division.
program-id. sum-pi.
data division.
working-storage section. 01 a pic 99v99 value 2.5. 01 b pic s99 value -3. 01 r pic s9(5)v9(5). 01 x pic x(20).
procedure division.
 compute r = function sum(a b 1.25) display r. compute r = function sum(a, b * 2, a / 4) display r.
 compute r = function pi * a display r.
 if function sum(a b) < 0 display "neg" end-if.
 compute r = function sum(a) display r.
 move function pi to r display r. move function sum(a b) to r display r.
